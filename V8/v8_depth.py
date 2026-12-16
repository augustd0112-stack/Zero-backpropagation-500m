"""Read-only scan of frozen V8-500m. Run py -B v8_depth.py (x64 MSVC)."""
import ctypes as ct
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import zipfile

os.environ['OPENBLAS_NUM_THREADS'] = '1'
import numpy as np

ROOT = Path(__file__).resolve().parent
MODEL = 'models/v8-500m.npz'
NAMES = ['arithmetic', 'language', 'list_processing', 'clause_encoder', 'edge_memory',
         'relational_readout', 'decoder', 'dialogue_encoder', 'dialogue_generator',
         'reachability_and_proof']
PATHS = ['read', 'final_active', 'final_bypass']

# A phase has one writer per threshold destination. Register updates are
# simultaneous AFTER all rows. A previous phase's output has depth zero.
SCAN = r"""
typedef unsigned short u16;
typedef struct { u16 phase, section, full, bypass, local; } Node;
typedef struct {
    int rows, edges, dependent, internal, max_depth, max_local, max_fanin;
    int first_source, first_destination;
} Stats;
__declspec(dllexport) int scan(const int *p, int words, int phase, int section,
                              int edge_start, Node *nodes, int size, Stats *stats,
                              int (*width)[65536], int *prev) {
    const int *end = p + words;
    while (p < end) {
        if (end-p < 3) return 1;
        int dst=p[0], n=p[2]; p+=3;
        if (dst<=*prev || dst>=size || n<1 || n>(end-p)/2) return 2;
        *prev=dst;
        if (section==3 && dst>=edge_start) section=4;
        Node *out=nodes+dst;
        out->phase=phase;
        out->section=section;
        int skip=section==5 || section==9, local=1;
        for(int j=0; j<n; j++,p+=2) {
            if(p[0]<0 || p[0]>=dst || !p[1]) return 3;
            Node src=nodes[p[0]];
            if(src.phase!=phase) continue;
            if(src.section==section && src.local>=local) local=src.local+1;
        }
        if(local>=65536) return 4;
        out->local=(u16)local;
        for(int mode=phase==1?0:1; mode<=(phase==1?0:skip?1:2); mode++) {
            Stats *s=stats+mode*10+section;
            int depth=1;
            for(const int *q=p-2*n; q<p; q+=2) {
                Node src=nodes[q[0]];
                if(src.phase!=phase) continue;
                int d=mode==2?src.bypass:src.full;
                if(!d) continue;
                if(!s->dependent) {s->first_source=q[0]; s->first_destination=dst;}
                s->dependent++;
                s->internal+=(src.section==section);
                if(d>=depth) depth=d+1;
            }
            if(depth>=65536) return 5;
            if(mode==2) out->bypass=(u16)depth;
            else out->full=(u16)depth;
            width[mode][depth]++;
            s->rows++; s->edges+=n;
            if(depth>s->max_depth) s->max_depth=depth;
            if(local>s->max_local) s->max_local=local;
            if(n>s->max_fanin) s->max_fanin=n;
        }
    }
    return 0;
}
"""


def compiler():
    root = Path(os.environ['ProgramFiles(x86)']) / 'Microsoft Visual Studio'
    found = sorted(root.glob('*/*/VC/Tools/MSVC/*/bin/Hostx64/x64/cl.exe'))
    return found[-1] if found else 'cl.exe'


def measure(scan, data, meta):
    blocks = data['blocks']
    lo, hi = data['conditional'][:2]
    # Section order follows dialogue_v8/chat_compile.py. The graph store
    # begins with the contiguous persistent edge register bank in block 10.
    assert blocks[:17, 0].tolist() == [3, 8]*5 + [3, 16, 28, 8, 8, 3, 16]
    assert lo == blocks[11, 1] and hi == blocks[13, 2]
    assert np.all(blocks[1:, 1] == blocks[:-1, 2])
    regs = data['persist']
    bank = max(np.split(regs, np.flatnonzero(np.diff(regs) != 1)+1), key=len)
    assert len(bank) == meta['edges']*92
    fields = 'rows synapses same_phase_edges within_section_edges layers_through_section local_layers max_fanin first_source first_destination'.split()
    stats = np.zeros((3, len(NAMES), len(fields)), np.int32)
    width = np.zeros((3, 65536), np.int32)
    nodes = np.zeros((meta['size'], 5), np.uint16)
    prev = ct.c_int(1)
    scan.argtypes = [ct.c_char_p, ct.c_int, ct.c_int, ct.c_int, ct.c_int, ct.c_void_p,
                     ct.c_int, ct.c_void_p, ct.c_void_p, ct.POINTER(ct.c_int)]
    with zipfile.ZipFile(ROOT / MODEL) as archive, archive.open('rows.npy') as stream:
        assert np.lib.format.read_magic(stream) == (1, 0)
        shape, _, dtype = np.lib.format.read_array_header_1_0(stream)
        assert shape == (blocks[-1, 2],) and dtype == np.int32
        for i, (mask, start, end) in enumerate(blocks.tolist()):
            if mask == 16:
                left = 4*(end-start)
                while left:
                    chunk = stream.read(min(left, 4 << 20))
                    if not chunk:
                        raise EOFError
                    left -= len(chunk)
                continue
            assert mask in (3, 8, 28)
            section = ([0]*6 + [1]*2 + [2]*2 + [3, None, 9, 5, 6, 7])[i] if i<16 else 8
            raw = stream.read(4*(end-start))
            if len(raw) != 4*(end-start):
                raise EOFError
            err = scan(raw, end-start, mask & 9, section, int(bank[0]), nodes.ctypes.data,
                       len(nodes), stats.ctypes.data, width.ctypes.data, ct.byref(prev))
            if err:
                raise ValueError(f'block {i}, scanner error {err}')
        assert not stream.read(1)
    # Reconcile serialized thresholds with the compiler's parameter counts.
    counts = stats[:2, :, :2].sum(axis=(0, 2))
    links = [int(meta['sections'][k]-v) for k, v in zip(NAMES, counts)]
    assert min(links) >= 0 and links[4] == len(bank)
    assert sum(links) == np.count_nonzero(data['links'][:, 0] & 9)
    assert np.array_equal(stats[1, :, :2].sum(axis=0) - stats[1, [5,9], :2].sum(axis=0),
                          stats[2, :, :2].sum(axis=0))
    result = {}
    for mode, path in enumerate(PATHS):
        rows = stats[mode]
        layers = int(rows[:, 4].max())
        widths = width[mode, 1:layers+1]
        assert widths.min() > 0 and widths.sum() == rows[:, 0].sum()
        result[path] = dict(phase=1 if mode==0 else 8, layers=layers,
            rows=int(widths.sum()), synapses=int(rows[:, 1].sum()),
            same_phase_edges=int(rows[:, 2].sum()), flat_dispatch_safe=layers==1,
            sections={name:dict(zip(fields, row)) for name, row in zip(NAMES, rows.tolist()) if row[0]},
            rows_per_layer=widths.tolist())
    return result


def main():
    lock = json.loads((ROOT / 'v8_results/freeze.json').read_bytes())
    with (ROOT / MODEL).open('rb') as source:
        digest = hashlib.file_digest(source, 'sha256').hexdigest()
    if digest != lock['sha256'][MODEL]:
        raise ValueError('Model differs from freeze')
    with tempfile.TemporaryDirectory(dir=ROOT/'build', prefix='dag8') as folder:
        src = Path(folder) / 'dag8.c'
        src.write_text(SCAN, encoding='ascii')
        subprocess.run([compiler(), '/nologo', '/O2', '/GS-', '/LD', src.name,
                        '/link', '/NOENTRY', '/NODEFAULTLIB'], cwd=folder, check=True)
        lib = ct.CDLL(str(src.with_suffix('.dll')))
        try:
            with np.load(ROOT / MODEL) as data:
                paths = measure(lib.scan, data, json.loads(data['meta'].tobytes()))
        finally:
            import _ctypes
            _ctypes.FreeLibrary(lib._handle)
    report = dict(model=MODEL, sha256=digest,
        method='Longest same-phase dependency path per tick, 1-based. Inputs and registers are ready. Excludes link commit and attention. Local layers ignore other sections. Counts are structural, before circuit rewrites.',
        paths=paths)
    (ROOT/'v8_results/depth.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf8')
    for name, p in paths.items():
        print(name, p['layers'], 'layers,', p['rows'], 'rows,', p['same_phase_edges'], 'same-phase edges')


if __name__ == '__main__':
    main()

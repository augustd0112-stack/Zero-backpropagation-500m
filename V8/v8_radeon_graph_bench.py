"""Time live V8 activations and check every output bit against turn.dll."""
import time, json
import numpy as np
from v8_radeon import load_cl
cl=load_cl()
from v5_engine import Dialogue, ROOT
from v8_radeon_graph import Graph


def main():
    net = Dialogue(ROOT/'models/v8-500m.npz')
    device = next(d for p in cl.get_platforms() for d in p.get_devices()
                  if getattr(d, 'board_name_amd', '').endswith('R9700'))
    print(device.board_name_amd, flush=True)
    graph = Graph(net, cl.Context([device]))
    d = net.data
    rows=[]
    scratch = np.empty(len(d['links']), np.uint8)
    for prompt in ('Amy is in Paris. Where is Amy?', 'What is a dog?',
                   'A connects to B. B connects to C. Path from A to C?',
                   'What is the capital of Japan?'):
        tape = net.encode(prompt)
        split = len(tape)-net.meta['ticks']
        x = np.zeros(net.meta['size'], np.uint8)
        x[d['persist']] = net.prior
        x[d['boundary'][:,0]] = net.context
        def phase(index, start, end):
            b, l = net.stages[index]
            net.lib.runphase(x.ctypes.data, tape.ctypes.data, len(tape), tape.shape[1],
                             d['rows'].ctypes.data, b.ctypes.data, len(b), l.ctypes.data,
                             len(l), net.meta['ticks'], scratch.ctypes.data, start, end)
        phase(0, 0, split)
        assert np.any(x[d['gate_inputs']])
        other = x.copy()
        t0 = time.perf_counter()
        phase(1, split, len(tape)-1)
        t1 = time.perf_counter()
        graph.phase(other, tape, split, len(tape)-1)
        t2 = time.perf_counter()
        print(prompt, f"CPU {(t1-t0)*1000:.2f} ms, GPU {(t2-t1)*1000:.2f} ms, "
              f"differing bits {np.count_nonzero(x != other)}", flush=True)
        assert np.array_equal(x, other)
        rows.append(dict(prompt=prompt,cpu_ms=round(1000*(t1-t0),3),gpu_ms=round(1000*(t2-t1),3),
                         bits=int(x.size),mismatches=int(np.count_nonzero(x!=other))))
    (ROOT/'v8_results/radeon_graph.json').write_text(json.dumps(rows,indent=2),encoding='utf8')


if __name__ == '__main__':
    main()

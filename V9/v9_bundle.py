"""Create a source and research kit. Weights and executable are separate."""
from pathlib import Path
import zipfile,json,hashlib
from v9_lock import verify,sha
def build():
    record=verify()
    for p,digest in json.loads(Path('results/transfer_lock.json').read_bytes()).items():
        if p.endswith('.py'):assert sha(p)==digest
    files=[Path(s) for s in record['sha256'] if not s.endswith('.npz')]
    files+=sorted(Path('third_party').rglob('*'))
    files+=sorted(Path('results').glob('*.json'))
    files+=sorted(Path().glob('*.cmd'))
    files+=sorted(Path('results/baseline').glob('*.json'))
    files+=sorted(Path('results/preview').rglob('*'))
    files+=list(map(Path,'v9_environment.py v9_transfer.py transfer_eval.py v9_context.py v9_baselines.py v9_audit.py v9_kit_check.py TRANSFER.md AUDIT.md'.split()))
    files+=[Path('build/prepare.py'),Path('build/probe.py')]
    for item in ('build/transfer.log','build/olddev.log','build/context.log','build/dev.log','build/account.log','build/arith.log','build/parity.log','build/memory.log','build/stages.log','build/rest.log','build/gsm.log','build/client.log'):
        if Path(item).is_file():files.append(Path(item))
    files+=[Path(p) for p in '''README.md RESULTS.md RESEARCH.md results/rebuilt.txt
       neural.dll chat_dev.py chat_freeze.py v3_freeze.py v8_freeze.py freeze.py v8_pack_gpu.py
       x_count.c build/x_count.dll v9_account.py v9_shared_check.py x_stages.py v9_report.py v9_bundle.py v9_control.py
       build/prefix.log build/final9.log build/recheck.log build/share.log'''.split()]
    out=Path('dist/V9-Research.zip')
    with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        for p in sorted(set(files)):
            if not p.is_dir() and p.name not in ('packed-development.json','near-v9dev.json'):z.write(p,p.as_posix())
    with zipfile.ZipFile(out) as f:
        assert f.testzip() is None
        for path,digest in record['sha256'].items():
            if not path.endswith('.npz'):assert hashlib.sha256(f.read(path)).hexdigest()==digest
    print(out,out.stat().st_size)
    artifacts=[Path('models/v9.npz'),Path('dist/Zero-backpropagation-500m-V9.exe'),out]
    Path('dist/SHA256SUMS.txt').write_text(''.join(f'{sha(p)}  {p.as_posix()}\n' for p in artifacts))
if __name__=='__main__':build()

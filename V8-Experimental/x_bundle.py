"""Create a source and research kit. Weights and executable are separate."""
from pathlib import Path
import zipfile,json,hashlib
from x_lock import verify,sha
def build():
    record=verify()
    files=[Path(s) for s in record['sha256'] if not s.endswith('.npz')]
    files+=sorted(Path('third_party').rglob('*'))
    files+=sorted(Path('results').glob('*.json'))
    files+=sorted(Path().glob('*.cmd'))
    files+=[Path(p) for p in '''README.md RESULTS.md RESEARCH.md results/rebuilt.txt
       neural.dll chat_dev.py chat_freeze.py v3_freeze.py v8_freeze.py freeze.py v8_pack_gpu.py
       x_count.c build/x_count.dll x_account.py x_dev_reference.py x_stages.py x_report.py x_bundle.py
       build/check.log build/final.log build/base.log build/other27.log'''.split()]
    out=Path('dist/V8-Experimental-Research.zip')
    with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        for p in sorted(set(files)):
            if not p.is_dir() and p.name!='packed-development.json':z.write(p,p.as_posix())
    with zipfile.ZipFile(out) as f:
        assert f.testzip() is None
        for path,digest in record['sha256'].items():
            if not path.endswith('.npz'):assert hashlib.sha256(f.read(path)).hexdigest()==digest
    print(out,out.stat().st_size)
    artifacts=[Path('models/v8x.npz'),Path('dist/Zero-backpropagation-500m-V8-Experimental.exe'),out]
    Path('dist/SHA256SUMS.txt').write_text(''.join(f'{sha(p)}  {p.as_posix()}\n' for p in artifacts))
if __name__=='__main__':build()

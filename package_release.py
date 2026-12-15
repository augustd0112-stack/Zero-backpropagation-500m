"""Create and verify the portable research release from the frozen workspace."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import json,hashlib
from freeze import digest,manifest
def main():
    info=json.loads(Path('results/freeze.json').read_text())
    assert manifest()==info
    files=[]
    for pattern in ['*.py','*.cmd','*.md','*.txt','*.spec','kernel.c','neural.dll','models/*.npz',
                    'dist/NeuralLego.exe','results/*.json','results/*.jsonl','results/arithmetic.log',
                    'results/language.log','results/order.log']:
        files.extend(Path('.').glob(pattern))
    files=sorted(set(files))
    checksums={p.as_posix():digest(p) for p in files}
    folder=Path('dist')
    archive=folder/'NeuralLego-Research.zip'
    with ZipFile(archive,'w',compression=ZIP_DEFLATED,compresslevel=1) as z:
        for p in files: z.write(p,'NeuralLego/'+p.as_posix())
        z.writestr('NeuralLego/SHA256SUMS.txt',''.join(f'{v}  {k}\n' for k,v in checksums.items()))
    with ZipFile(archive) as z:
        assert len(z.namelist())==len(files)+1
        for k,v in checksums.items():
            with z.open('NeuralLego/'+k) as f:
                assert hashlib.file_digest(f,'sha256').hexdigest()==v,k
    evidence={k:dict(bytes=(folder/k).stat().st_size,sha256=digest(folder/k)) for k in [archive.name,'NeuralLego.exe']}
    evidence['verified_files']=len(files)
    (folder/'release.json').write_text(json.dumps(evidence,indent=2)+'\n')
    print(evidence)
if __name__=='__main__': main()

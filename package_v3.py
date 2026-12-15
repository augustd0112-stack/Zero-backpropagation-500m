"""Verified Windows package. Use only from the project root after generating all reports."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys
import tempfile
import zipfile
from v3_freeze import verify, digest
from v3_identity import NAME, STEM

DEST=Path('dist')/(STEM+'.zip')
PREFIX=STEM+'/'
APP='dist/'+STEM+'.exe'

def smoke(root):
    # Run from a clean extraction, without PYTHONPATH or the user's site-packages.
    launch="""import runpy,sys
sys.path.insert(0,'.')
sys.argv=sys.argv[1:]
runpy.run_path(sys.argv[0],run_name='__main__')"""
    def invoke(*args,lines=''):
        cp=subprocess.run([sys.executable,'-I','-B','-X','utf8','-c',launch,*args],cwd=root,
                          text=True,encoding='utf8',capture_output=True,input=lines,timeout=150)
        if cp.returncode: raise RuntimeError(cp.stdout+cp.stderr)
        return cp.stdout.strip()
    invoke('v3_freeze.py')
    invoke('v3_rates.py')
    invoke('v3_report.py')
    invoke('evaluate.py','rules')
    invoke('evaluate.py','random')
    lines='My name is Rowan\n(8 - 3) * (2 + 3)\ndouble that\nwhat is my name?\n:new\nwhat is my name?\n:new\nWhat is your name?\n:quit\n'
    output=invoke('v3.py',lines=lines).splitlines()
    assert len(output)==6 and output[1:3]==['25','50'] and 'Rowan' in output[3] and 'Rowan' not in output[4],output
    assert NAME in output[5]
    exe=subprocess.run([str(root/APP)],cwd=root,input=lines,
                       capture_output=True,text=True,timeout=90,check=True)
    assert exe.stdout.strip().splitlines()==output,exe.stdout
    return output

def main():
    paths=set(verify()['sha256'])
    paths.update((STEM+'.spec',APP))
    paths.update("""V3.md V3_RESULTS.md v3_package.cmd
    Run-V3.cmd Run-V3-Window.cmd
    chat.py chat_window.py chat_freeze.py chat_dev.py voice_dev.py chat_engine.py
    freeze.py graph.py conversation.py evaluate.py holdout.py challenge.py baselines.py
    models/core.npz neural.dll native.cmd turn_native.cmd
    requirements.txt verification-requirements.txt verify_attention.py gpu_verify.py
    package_v3.py dialogue_v3/GRAPH.md results/freeze.json results/random.json
    results/core.json results/rules.json voice_results/regression.json""".split())
    for pattern in ('v3*.py','dialogue_v3/*.py','v3_results/*.json'):
        paths.update(p.as_posix() for p in Path('.').glob(pattern))
    checks={p:digest(p) for p in sorted(paths)}
    with zipfile.ZipFile(DEST,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=1) as z:
        for p in checks:
            z.write(p,PREFIX+p,compress_type=zipfile.ZIP_STORED if p.endswith('.exe') else zipfile.ZIP_DEFLATED)
        z.writestr(PREFIX+'SHA256.json',json.dumps(checks,indent=2)+'\n')
    with tempfile.TemporaryDirectory(prefix='lego-package-') as tmp:
        with zipfile.ZipFile(DEST) as z:
            assert len(z.infolist())==len(checks)+1
            assert json.loads(z.read(PREFIX+'SHA256.json'))==checks
            z.extractall(tmp)
        root=Path(tmp)/PREFIX
        for name,h in checks.items():
            assert digest(root/name)==h,name
        test=smoke(root)
    result=dict(model=NAME,archive=DEST.name,bytes=DEST.stat().st_size,files_verified=len(checks),
                sha256=digest(DEST),app_sha256=checks[APP],weights_sha256=checks['models/v3-500m.npz'],smoke=test)
    DEST.with_name('v3-release.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)
if __name__=='__main__': main()

"""Reconstruct from a short allowlist of sources in an empty directory."""
import json, shutil, subprocess, sys, tempfile
from pathlib import Path
from v4_freeze import verify, digest, OUT

def main():
    verify()
    sources = """circuits.py arithmetic.py language.py knowledge.py build.py
    order.py engine.py chat_tech.py chat_world.py chat_tech_more.py chat_world_more.py""".split()
    sources.extend(sorted(path.as_posix() for path in Path('dialogue_v4').glob('*.py')
                          if not path.name.startswith('dev_')))
    results = {}
    with tempfile.TemporaryDirectory(prefix='lego-verify-') as tmp:
        dest=Path(tmp)
        for src in sources:
            path=dest/src
            path.parent.mkdir(exist_ok=True)
            shutil.copyfile(src,path)
        assert not list(dest.rglob('*.npz'))
        # Isolated Python ignores PYTHONPATH and excludes user site-packages.
        # The compiler needs only the source tree and the installed NumPy.
        launcher = """import sys,runpy
from pathlib import Path
def deny(event,args):
    if event in ('socket.connect','socket.getaddrinfo','socket.sendto'): raise RuntimeError(event)
    if event=='open' and isinstance(args[0],str):
        file=Path(args[0])
        if file.suffix.lower() in ('.json','.jsonl','.npz','.pt','.gguf','.safetensors','.onnx') and 'r' in str(args[1]):
            raise RuntimeError('unexpected input: '+str(file))
sys.addaudithook(deny)
sys.path.insert(0,str(Path('dialogue_v4').resolve()))
runpy.run_path('dialogue_v4/compile_v4.py',run_name='__main__')"""
        for profile, extra in [('v4-small',['--small']),('v4-500m',[])]:
            target=profile+'.npz'
            subprocess.run([sys.executable,'-I','-B','-c',launcher,'--out',target]+extra,cwd=dest,check=True)
            a,b=digest(dest/target),digest('models/'+target)
            results[profile]=dict(rebuilt=a,release=b,match=a==b)
            print(profile,results[profile],flush=True)
    (OUT/'rebuild.json').write_text(json.dumps(dict(inputs=sources,results=results),indent=2)+'\n')
    assert all(v['match'] for v in results.values())
if __name__=="__main__": main()

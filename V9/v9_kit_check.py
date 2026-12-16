"""Check a clean research archive in its own process and temporary directory."""
from pathlib import Path
import subprocess,sys,zipfile,tempfile,os,shutil,json

CODE=r'''
import sys,importlib,json,hashlib
from pathlib import Path
sys.path[:0]=['dialogue_v8','.']
import v9_lock
manifest=json.loads(Path('results/locked.json').read_bytes())
# Verify the separate archive and every frozen file after extraction.
v9_lock.verify()
for k,w in json.loads(Path('results/preview_manifest.json').read_bytes())['sha256'].items():
    if k.endswith('.npz'):continue
    source=Path('results/preview/source')/k
    assert v9_lock.sha(source if source.exists() else k)==w,k
import compile_experimental,chat_compile,conversation,arbiter7
import x_development,v9_eval,x_parity,v8_external,story9,batches9,strings9,deduce9,discourse9,verify9,proportion9
import v8,v8_radeon,v8_client,v8_window,x_memory,v9_dev,v9_account,v9_context,v9_control
import v9_baselines,transfer_eval,v9_report,v3_gsm,v5_eval,x_fresh,v8_sealed,v9_sealed
for label,n in [('easy',200),('reasoning',180),('stress',160)]:
    assert len(v5_eval.prepare(label))==n
for k,w in json.loads(Path('results/transfer_lock.json').read_bytes()).items():
    if k.endswith('.py'):assert v9_lock.sha(k)==w
for label in arbiter7.MODULES:importlib.import_module(label)
for label in ('dev_xother','dev_xsearch','dev_xevents','dev_xratio','dev_xunits','dev_xlogic','dev_xcomparative'):importlib.import_module(label)
for p in Path('.').rglob('*.py'):compile(p.read_bytes(),str(p),'exec')
transfer_eval.report()
v9_report.run()
import v9_audit
v9_audit.write()
print('Clean kit verified')
'''
if __name__=='__main__':
    with tempfile.TemporaryDirectory(prefix='v9-source-') as temp:
        with zipfile.ZipFile('dist/V9-Research.zip') as z:
            assert z.testzip() is None
            z.extractall(temp)
        weights=Path(temp)/'models/v9.npz'
        weights.parent.mkdir(exist_ok=True)
        shutil.copyfile('models/v9.npz',weights)
        subprocess.run([sys.executable,'-I','-B','-c',CODE],cwd=temp,check=True)
        run=subprocess.run([sys.executable,'-B','v8_radeon.py','--cpu','--json'],input='What is 37 + 8?\n:quit\n',text=True,capture_output=True,check=True,cwd=temp)
        assert json.loads(run.stdout)['content']=='45'
        print('Extracted CPU client smoke test passed')


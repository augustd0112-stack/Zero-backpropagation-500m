"""Freeze exact inference artifacts and record parameter accounting before evaluation."""
from pathlib import Path
import hashlib
import json
import numpy as np
import sys

NAMES=('seed','syntax','core','wide','long','atlas')
SOURCES='arithmetic.py order.py language.py knowledge.py graph.py circuits.py build.py engine.py kernel.c baselines.py holdout.py'.split()
BLIND='a2cf7efe6aec2cf5cdb36aa7ef61dbea01b0d1a5cd2e781a920303d309661961'
def digest(path):
    with open(path,'rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()

def manifest():
    sources={p:digest(p) for p in SOURCES}
    assert sources['holdout.py']==BLIND
    info={}
    for name in NAMES:
        path=Path('models')/(name+'.npz')
        with np.load(path,allow_pickle=False) as z:
            m=json.loads(z['meta'].tobytes())
            m['vocab_size']=len(m.pop('lex'))
            m['output_slots']=len(m.pop('outputs'))
            assert m['parameters']==m['neurons']+m['synapses']+m['registers']==sum(m['sections'].values())
            assert m['parameters']<=500_000_000
            assert m['profile']==name
            m['archive_bytes']=path.stat().st_size
            m['sha256']=digest(path)
            info[name]=m
    return dict(models=info,sha256=sources)
if __name__=='__main__':
    lock=Path('results/freeze.json')
    new=manifest()
    if lock.exists():
        if json.loads(lock.read_text())!=new: raise RuntimeError('Frozen inputs changed')
        print('All inference sources, baseline, holdout and archives verified')
    else:
        lock.parent.mkdir(exist_ok=True)
        lock.write_text(json.dumps(new,indent=2)+'\n')
        print('Recorded lock',digest(lock))
    for name,m in new['models'].items():
        print(name,m['parameters'],m['sha256'])

"""Post-freeze diagnostic. Never part of model generation or inference.

The map stage observes wiring indices during byte-identical reconstruction.
The count stage reads those wires in the normal v5_engine forward pass. It
compares the candidate set with the numeric label only after inference and
writes only counts. No chosen outputs are changed or returned to the network.
"""
from concurrent.futures import ThreadPoolExecutor
import copy
from decimal import Decimal
import json
from pathlib import Path
import sys
import tempfile
import numpy as np
from freeze import digest
from v6_freeze import verify, OUT

CACHE=Path('build/quantity-wires.json')

def observe():
    sys.path.insert(0,str(Path('dialogue_v6').resolve()))
    import compile_v6
    import witness
    raw_project=witness.project
    captured={}
    def watch(*args):
        frame=sys._getframe(1)
        if not captured and frame.f_code.co_name=='add' and Path(frame.f_code.co_filename).name=='quantities.py':
            local=frame.f_locals
            captured.update(integer=local['selections'].copy(),cents=local['decimal_selections'].copy())
        return raw_project(*args)
    witness.project=watch
    argv=sys.argv
    with tempfile.TemporaryDirectory() as tmp:
        dest=Path(tmp)/'rebuild.npz'
        sys.argv=['compile_v6.py','--out',str(dest)]
        try:compile_v6.main()
        finally:
            sys.argv=argv
            witness.project=raw_project
        assert captured and captured['cents'] and captured['integer']
        captured['sha256']=digest(dest)
    CACHE.parent.mkdir(exist_ok=True)
    CACHE.write_text(json.dumps(captured),encoding='utf8')
    print('Wiring captured',len(captured['integer']),len(captured['cents']),captured['sha256'])

def count():
    lock=verify()
    from v5_engine import Dialogue
    from v5_eval import prepare, score
    src='models/v6-500m.npz'
    info=json.loads(CACHE.read_bytes())
    assert info['sha256']==digest(src)==lock['sha256'][src]
    # Upper bound for a change of priority among currently enabled
    # integer and hundredth-unit candidates. Allow either signed or
    # unsigned magnitude when an operation uses its high bit.
    def wires(name):
        masks,outputs=zip(*info[name])
        assert all(len(a)==32 for a in outputs)
        return np.array(masks,np.int32),np.array(outputs,np.int32)
    whole=wires('integer')
    cents=wires('cents')
    class Observer(Dialogue):
        def _readout(self,x):
            self.values=set()
            for (enabled,words),factor in [(whole,100),(cents,1)]:
                for value in x[words[x[enabled].astype(bool)]] @ self.powers:
                    v=int(value)
                    self.values.add(v*factor)
                    if v>=2**31:self.values.add((v-2**32)*factor)
            return super()._readout(x)
    network=Observer(src)
    result={'sha256':info['sha256'],'integer_wires':len(whole[0]),'hundredth_wires':len(cents[0])}
    for suite in ('gsm','svamp'):
        archived=json.loads((OUT/('v6-500m-'+suite+'.json')).read_bytes())
        tests=prepare(suite)
        assert len(tests)==len(archived['cases'])
        def run(item):
            i,(_,turns,key,_)=item
            assert len(turns)==1
            d=copy.copy(network)
            d.reset()
            reply=d.reply(turns[0])
            success=score(reply,key,suite)
            assert success==archived['cases'][i]['ok']
            expected=Decimal(key)*100
            return success,expected in d.values,len(d.values)
        with ThreadPoolExecutor(6) as pool:rows=list(pool.map(run,enumerate(tests)))
        n=len(rows)
        ok=sum(a for a,_,_ in rows)
        alternate=sum(not a and b for a,b,_ in rows)
        empty=sum(not a and k==0 for a,b,k in rows)
        result[suite]=dict(n=n,correct=ok,miss_with_matching_candidate=alternate,
            miss_without_candidate=empty,miss_with_only_wrong_candidates=n-ok-alternate-empty,
            distinct_counts={str(k):sum(z==k for _,_,z in rows) for k in sorted({z for _,_,z in rows})})
        print(suite,result[suite],flush=True)
    (OUT/'paths.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')

if __name__=='__main__':
    if sys.argv[1:]==['map']:observe()
    elif sys.argv[1:]==['count']:count()
    else:raise SystemExit('Run v6_paths.py map and then v6_paths.py count after freezing and evaluating.')


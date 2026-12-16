"""One more disjoint generator, sealed separately from the frozen compiler."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import copy
import json, sys
from v5_engine import Dialogue
from v5_eval import score
from v7_freeze import verify, digest, OUT, LOCK
from v7_eval import save

def main():
    lock=verify()
    paths=['v7_finaltest.py','v7_finalblind.py',str(LOCK.as_posix()),'v5_eval.py','v5_engine.py']
    pin=OUT/'final-freeze.json'
    sums={f:digest(f) for f in paths}
    if sys.argv[1:]==['seal']:
        with pin.open('x',encoding='utf8') as fp:
            json.dump(sums,fp,indent=2)
        return
    assert sums==json.loads(pin.read_bytes())
    import v7_finalblind
    cases=list(v7_finalblind.cases())
    assert len(cases)==len({p[0] for _,p,_,_ in cases})==120
    assert set(Counter(cat for cat,_,_,_ in cases).values())=={4}
    assert cases==list(v7_finalblind.cases())
    assert Counter(cat.split('-')[0] for cat,_,_,_ in cases)==dict(inventory=40,units=40,mixed=40)
    all_runs={}
    for profile in ('v6-500m','v7-500m'):
        path='models/'+profile+'.npz'
        net=Dialogue(path)
        def trial(indexed):
            index,(cat,turns,answer,depth)=indexed
            d=copy.copy(net)
            d.reset()
            assert len(turns)==1
            try:reply=d.reply(turns[0])
            except (ValueError,KeyError):reply=None
            return dict(index=index,category=cat,depth=depth,ok=score(reply,answer,'gsm'))
        with ThreadPoolExecutor(6) as pool:
            rows=list(pool.map(trial,enumerate(cases)))
        correct=sum(r['ok'] for r in rows)
        counts=Counter(r['category'] for r in rows if r['ok'])
        summary=dict(n=len(rows),correct=correct,perfect_templates=sum(n==4 for n in counts.values()),
                     any_templates=len(counts),model_sha256=lock['sha256'][path])
        all_runs[profile]=dict(summary=summary,cases=rows)
        print(profile,summary,flush=True)
        del net
    save('finalblind',all_runs)

if __name__=='__main__':main()


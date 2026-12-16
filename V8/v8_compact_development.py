"""Standalone reproduction of both compact probes, using the final development drivers."""
from v8_freeze import verify

if __name__ == "__main__":
    verify()
    import sys,copy,re,importlib
    from pathlib import Path
    from concurrent.futures import ThreadPoolExecutor
    from v5_engine import Dialogue
    m=Dialogue('models/v8-small.npz')
    def run(case):
        kind,turns,key=case
        d=copy.copy(m)
        d.reset()
        out=[d.reply(p) for p in turns]
        ok=out[-1].strip().casefold()==str(key).strip().casefold() if str(key).isdigit() else re.search(r'(?<!\w)'+re.escape(key.strip())+r'(?!\w)',out[-1],re.I)
        return None if ok else (kind,turns,key,out[-1])
    with ThreadPoolExecutor(8) as pool:
     for n in 'continuation companion words logic'.split():
        cases=list(importlib.import_module('dialogue_v8.dev_'+n+'8').cases())
        misses=[r for r in pool.map(run,cases) if r]
        print(n,len(cases)-len(misses),len(cases),flush=True)
        for fail in misses[:5]:print(*fail,flush=True)

    del m
    from pathlib import Path
    import sys,copy
    from decimal import Decimal
    from fractions import Fraction
    from v5_engine import Dialogue
    import importlib
    from concurrent.futures import ThreadPoolExecutor
    m=Dialogue('models/v8-small.npz')
    def run(row):
        d=copy.copy(m)
        d.reset()
        q,a=row[-2:]
        r=d.reply(q)
        try:ok=Fraction(Decimal(r))==Fraction(str(a))
        except:ok=a=='' and not r.isdigit()
        return None if ok else (q,'wanted',a,'got',r,d.last_reasoning[:75].replace('\n','|'))
    with ThreadPoolExecutor(6) as pool:
        for group in 'focus8 scope7 affine7 chart7 math conservation story6 rates6 shares6 accounts partitions timeline7 finance7 rational7'.split():
            mod=importlib.import_module('dialogue_v8.dev_'+group)
            f=getattr(mod,'examples',getattr(mod,'cases',None))
            rows=list(f(1)) if callable(f) else f
            fails=[it for it in pool.map(run,rows) if it]
            print(group,len(rows)-len(fails),len(rows),flush=True)
            for f in fails[:24 if group in ('chart7','focus8') else 4]:print(*f)

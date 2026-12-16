"""Small-model and software controls on the independent test. Offline evaluation only."""
import copy
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal,InvalidOperation
import re
import numpy as np
from baselines import rules, random_network
from v8_freeze import verify
from v5_engine import Dialogue
from v8_eval import score, save
from v8_unseen import cases

def arithmetic_control(prompt):
    """Weak single-operation heuristic using numeric tokens and a few cue words."""
    values=[Decimal(s) for s in re.findall(r'\d+(?:\.\d+)?',prompt.replace(',',''))]
    if len(values)<2:return None
    low=prompt.lower()
    if 'percent' in low or '%' in low:return str(values[0]*values[1]/100)
    if re.search(r'\beach\b|\bper\b|\btimes\b',low):
        val=Decimal(1)
        for x in values:val*=x
        return str(val)
    if re.search(r'\bleft\b|\bremaining\b|\bfewer\b|\bless\b',low):
        return str(values[0]-sum(values[1:]))
    return str(sum(values))

def main():
    verify()
    tests=list(cases())
    results={}
    d=Dialogue('models/v8-small.npz',dense=True)
    for mode in ('rules','compact','random_compact'):
        if mode=='random_compact':
            d.data['rows']=random_network(d,seed=231573).data['rows']
            w=d.data['attention']
            w*=np.random.default_rng(231574).integers(0,2,w.shape,dtype=np.int8)*2-1
        def trial(entry):
            j,(category,turns,gold,depth)=entry
            math=category.startswith('math-')
            if mode=='rules':
                ans=arithmetic_control(' '.join(turns)) if math else rules(' '.join(turns))
            else:
                net=copy.copy(d)
                net.reset()
                try:
                    for text in turns:ans=net.reply(text)
                except (KeyError,ValueError):ans=None
            return dict(index=j,category=category,actual=ans,ok=score(ans,gold,'gsm' if math else 'unseen'))
        with ThreadPoolExecutor(4) as workers:
            rows=list(workers.map(trial,enumerate(tests)))
        stats={}
        for math in (True,False):
            sub=[r for r in rows if r['category'].startswith('math-')==math]
            stats['math' if math else 'other']=dict(n=len(sub),correct=sum(r['ok'] for r in sub),invalid=sum(r['actual'] is None for r in sub))
        results[mode]=dict(summary=stats,cases=rows)
        print(mode,stats,flush=True)
    save('baselines',results)
if __name__=='__main__':main()


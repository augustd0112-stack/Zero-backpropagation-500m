"""Mechanism probes chosen for the new capabilities, separate from the blind suites."""
import copy
from concurrent.futures import ThreadPoolExecutor
from random import Random
from datetime import date,timedelta
import calendar
from v5_engine import Dialogue
from v7_eval import score,save
from v7_freeze import verify
SEED=191193431

def cases():
    rng=Random(SEED)
    nouns="coin mirror kite disc cup jar flag scarf bowl plate cube ball glove mug book drum".split()
    colors="purple blue green yellow red gray brown teal silver gold pink black white violet".split()
    # No prompt is sent to a model until both the questions and labels have been produced.
    for j in range(40):
        d=date(rng.randint(1650,2320),rng.randint(1,12),rng.randint(1,28))
        delta=rng.randint(1,830)
        f=1 if j%2 else -1
        t=d+timedelta(days=f*delta)
        yield 'calendar shifts',[f"What date is {delta} days {'after' if f>0 else 'before'} {d.isoformat()}?"],f"{calendar.month_name[t.month]} {t.day}, {t.year}"
        n=rng.randint(4,12)
        items=rng.sample(nouns,n)
        shades=rng.sample(colors,n)
        k=rng.randrange(1,n-1)
        step=rng.choice((-1,1))
        sentence="From left to right there is "+', '.join(f'a {x} {w}' for x,w in zip(shades,items))+'.'
        question=f"What color is the object to the {'left' if step<0 else 'right'} of the {items[k]}?"
        yield "adjacency",[sentence+' '+question] if j%2==0 else [sentence,question],shades[k+step]
        names=['K'+''.join(rng.choices('abcdefghijklmnopqrstuvw',k=6)) for _ in range(5)]
        weights=rng.sample(range(2,200),len(names))
        askmax=rng.choice((True,False))
        yield 'measurements',[' '.join(f'{name} weighs {w} kg.' for name,w in zip(names,weights))+' Who is the '+('heaviest' if askmax else 'lightest')+'?'],names[weights.index((max if askmax else min)(weights))]
        yield 'possessives',[f"{names[0]}'s friend is {names[1]}.",f"{names[2]}'s friend is {names[3]}.",f"Who is {names[0]}'s friend?"],names[1]
        w,x,y=['vo'+''.join(rng.choices('abcdefghiklmnoprt',k=6)) for _ in range(3)]
        yield 'invented plural nouns',[f"{names[1]} is a {w}. All {w}s are {x}s. All {x}s are {y}s. Is {names[1]} a {y}?"], 'yes'
        n=rng.randrange(3,18)
        a,b=rng.sample(range(1,24),2)
        c=rng.randint(1,n*a+b)
        yield 'inventory',[f"I have {n} boxes of {a} pencils each. I bought {b} more pencils and gave away {c} pencils. How many pencils do I have now?"],str(n*a+b-c)

def main():
    verify()
    problems=list(cases())
    results={}
    for name in ('v6-500m','v7-500m'):
        net=Dialogue('models/'+name+'.npz')
        def trial(case):
            cat,turns,gold=case
            d=copy.copy(net)
            d.reset()
            ans=[d.reply(p) for p in turns]
            return dict(category=cat,input=turns,key=gold,replies=ans,ok=score(ans[-1],gold,'reasoning'))
        with ThreadPoolExecutor(3) as pool:
            rows=list(pool.map(trial,problems))
        summary={k:sum(r['ok'] for r in rows if r['category']==k) for k in sorted({r['category'] for r in rows})}
        print(name,summary,flush=True)
        results[name]=dict(summary=summary,cases=rows)
        del net
    save('properties',dict(seed=SEED,results=results))

if __name__=='__main__': main()

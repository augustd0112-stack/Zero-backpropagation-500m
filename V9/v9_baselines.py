"""External arithmetic controls. They never interact with the model."""
from pathlib import Path
import json,re,statistics
from decimal import Decimal
import numpy as np
from v5_eval import prepare,score

def features(prompt):
    s=prompt.casefold().replace(',','')
    v=[Decimal(x) for x in re.findall(r'\d+(?:\.\d+)?',s)]
    cues=[int(bool(re.search(x,s))) for x in
          (r'percent|%',r'\beach\b|\bper\b|\btimes\b',r'\bleft\b|\bremaining\b|\bfewer\b|\bless\b')]
    return v,np.asarray(cues+[int(len(v)==2),int(len(v)>=3),1],np.int32)
def value(v,mode):
    if len(v)<2:return None
    if mode==0:return str(v[0]*v[1]/100)
    if mode==1:
        ans=Decimal(1)
        for x in v:ans*=x
        return str(ans)
    if mode==2:return str(v[0]-sum(v[1:]))
    return str(sum(v))
def controls(prompt,weights):
    v,x=features(prompt)
    rules=next((i for i in range(3) if x[i]),3)
    channels=(weights@x).argmax(axis=-1)
    return value(v,rules),[value(v,j) for j in channels]
def main():
    # Fixed, untrained 6 by 4 linear readouts, each with independent signed weights.
    rng=np.random.default_rng(524711)
    weights=rng.integers(-128,129,(32,4,6),dtype=np.int32)
    results={}
    for test in ('gsm','svamp'):
        cases=prepare(test)
        count=0
        trials=[0]*len(weights)
        for _,turns,key,depth in cases:
            guess,others=controls(turns[0],weights)
            count+=score(guess,key,test)
            for i,o in enumerate(others):trials[i]+=score(o,key,test)
        results[test]=dict(n=len(cases),cue_rule=count,random_correct=trials,mean=statistics.mean(trials),std=statistics.stdev(trials))
        print(test,count,statistics.mean(trials))
    Path('results/controls.json').write_text(json.dumps(results,indent=2))
if __name__=='__main__':main()

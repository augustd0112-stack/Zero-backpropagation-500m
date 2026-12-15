"""One pass per frozen system. Run from the directory containing this script."""
from collections import defaultdict
from pathlib import Path
import json
import platform
import re
import sys
from time import perf_counter
import numpy as np
import psutil
from engine import Network,tokenize
from freeze import digest,NAMES
from baselines import random_network,rules

def normalize(text):
    # Strip final sentence punctuation, case and repeated whitespace only.
    return ' '.join(str(text).lower().split()).rstrip('.?!').strip()

def stats(records):
    n=len(records)
    k=sum(r['ok'] for r in records)
    return dict(count=n,correct=k,accuracy=k/n if n else None)
def run(name):
    lock=Path('results/freeze.json')
    stamp=json.loads(lock.read_text())
    for p,sha in stamp['sha256'].items():
        if digest(p)!=sha: raise RuntimeError(f'Frozen source mismatch: {p}')
    from holdout import cases
    tests=list(cases())
    assert len(tests)==224 and len(set(p for k,p,a,d in tests))==224
    process=psutil.Process()
    base=process.memory_info().rss
    params=None
    elapsed_load=0
    if name=='rules': predict=rules
    else:
        profile='core' if name=='random' else name
        path='models/'+profile+'.npz'
        if digest(path)!=stamp['models'][profile]['sha256']: raise RuntimeError('Weight file mismatch')
        start=perf_counter()
        model=Network(path)
        if name=='random': model=random_network(model)
        elapsed_load=perf_counter()-start
        params=model.meta['parameters']
        predict=model.predict
    predict('2 + 3')
    records=[]
    rss=process.memory_info().rss
    for cat,text,gold,depth in tests:
        start=perf_counter()
        response=predict(text)
        elapsed=perf_counter()-start
        rss=max(rss,process.memory_info().rss)
        records.append(dict(category=cat,prompt=text,expected=gold,actual=response,ok=normalize(response)==normalize(gold),
                            depth=depth,input_tokens=len(tokenize(text)),seconds=elapsed))
    mem=process.memory_info()
    durations=[r['seconds'] for r in records]
    core=[r for r in records if not r['category'].startswith('open/')]
    other=[r for r in records if r['category'].startswith('open/')]
    def grouped(field,data):
        groups=defaultdict(list)
        for r in data: groups[r[field]].append(r)
        return {k:stats(groups[k]) for k in sorted(groups)}
    out=dict(system=name,params=params,lock_sha256=digest(lock),os=platform.platform(),python=platform.python_version(),
             numpy=np.__version__,all=stats(records),in_grammar_suite=stats(core),open=stats(other),
             by_category=grouped('category',records),by_depth=grouped('depth',core),
             per_million=(stats(records)['correct']*1e6/params if params else None),
             runtime=dict(load_seconds=elapsed_load,total_seconds=sum(durations),median_ms=1000*np.median(durations).item(),
                          p95_ms=1000*np.percentile(durations,95).item(),prompts_per_second=len(records)/sum(durations),
                          input_tokens_per_second=sum(r['input_tokens'] for r in records)/sum(durations),
                          process_before_bytes=base,sampled_rss_bytes=rss,process_peak_working_set_bytes=getattr(mem,'peak_wset',None)))
    print(json.dumps(out,indent=2),flush=True)
    out['records']=records
    Path('results/'+name+'.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')

if __name__=='__main__':
    if len(sys.argv)!=2 or sys.argv[1] not in NAMES+('random','rules'): raise SystemExit('evaluate.py PROFILE | random | rules')
    run(sys.argv[1])

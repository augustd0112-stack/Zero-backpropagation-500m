"""Evaluate turn-level lexical proxies, the same model after reset, and the old single-turn system."""
from collections import Counter
from pathlib import Path
import json,sys
from time import perf_counter
import numpy as np
import psutil
from chat_freeze import verify,OUT
from chat_engine import Dialogue
from engine import Network

def score(name):
    verify()
    from chat_blind import dialogues,grade
    start=perf_counter()
    if name=='old-core':
        net=Network('models/core.npz')
        reset=lambda:None
        infer=net.predict
    else:
        net=Dialogue('models/'+('chat-500m' if name=='reset' else name)+'.npz')
        reset=net.reset
        infer=net.reply
    sec=perf_counter()-start
    records=[]
    success=Counter()
    totals=Counter()
    whole=0
    times=[]
    for cat,messages in dialogues():
        reset()
        replies=[]
        for text in messages:
            if name=='reset': reset()
            t=perf_counter()
            replies.append(infer(text))
            times.append(1000*(perf_counter()-t))
        grades=grade(cat,messages,replies)
        assert len(grades)==len(messages)
        whole+=int(all(r[0] for r in grades))
        for j,(prompt,out,(ok,reason)) in enumerate(zip(messages,replies,grades)):
            totals[cat]+=1
            success[cat]+=bool(ok)
            records.append(dict(category=cat,turn=j+1,prompt=prompt,answer=out,passed=bool(ok),criterion=reason))
    memory=psutil.Process().memory_info()
    info=dict(system=name,passed=sum(success.values()),turns=len(records),complete=whole,dialogues=sum(r['turn']==1 for r in records),
              followups=sum(r['turn']>1 and r['passed'] for r in records),nonempty=sum(bool(r['answer']) for r in records),
              unknown=sum(r['answer'].strip().lower() in ['unknown','error'] for r in records),
              distinct_replies=len({r['answer'] for r in records}),categories={k:[success[k],totals[k]] for k in totals},
              load_seconds=sec,median_ms=float(np.median(times)),p95_ms=float(np.percentile(times,95)),replies_per_second=1000*len(times)/sum(times),
              rss_bytes=memory.rss,peak_process_bytes=getattr(memory,'peak_wset',None))
    print(info,flush=True)
    info['turn_log']=records
    (OUT/(name+'.json')).write_text(json.dumps(info,indent=2,ensure_ascii=False),encoding='utf-8')
if __name__=='__main__':
    assert sys.argv[1] in ('chat-500m','chat-small','old-core','reset')
    score(sys.argv[1])

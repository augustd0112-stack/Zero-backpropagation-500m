"""Read-only replay. Questions and scoring stay outside the forward pass."""
from pathlib import Path
import sys, time, json, hashlib, statistics, re, os
os.environ['OMP_NUM_THREADS']=os.environ['OPENBLAS_NUM_THREADS']='1'
import psutil
import numpy as np

def sha(file):
    with open(file,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def benchmark(name,tests):
    root=Path({'reference':'../V8','control':'../V8X-Control'}.get(name,'.')).resolve()
    sys.path.insert(0,str(root))
    from v8_radeon import RadeonDialogue
    from v8_external import judge
    import v5_eval
    weights=root/'models'/({'reference':'v8-500m','control':'trial'}.get(name,name)+'.npz')
    fingerprint=sha(weights)
    if name=='v8x':
        from x_lock import verify
        verify(fingerprint)
    start=time.perf_counter()
    net=RadeonDialogue(weights,require=True)
    load=time.perf_counter()-start
    print(name,net.board,net.meta['parameters'],net.meta['size'],'activation bytes',round(load,2),'load seconds',flush=True)
    for suite in tests:
        if suite in ('fresh','external'):
            if suite=='fresh':from x_fresh import cases
            else:from v8_sealed import cases
            rows=[(k,t,v,len(t)) for k,t,v in cases()]
        else:rows=v5_eval.prepare(suite)
        start=time.perf_counter()
        initial=net.lib.graph_calls
        per=[]
        timings=[]
        for i,(category,turns,key,depth) in enumerate(rows):
            net.reset()
            errs=0
            for turn in turns:
                then=time.perf_counter()
                try:answer=net.reply(turn)
                except (ValueError,KeyError):
                    answer=None
                    errs+=1
                timings.append((time.perf_counter()-then)*1000)
            if suite in ('fresh','external'):passed,exact=judge(category,answer,str(key))
            else:passed=exact=v5_eval.score(answer,key,suite)
            rec=dict(index=i,category=category,ok=bool(passed),exact=bool(exact),depth=depth,errors=errs,
                     readout_lines=len(net.last_reasoning.splitlines()))
            if suite in ('gsm','svamp'):
                rec['numeric_reply']=answer if answer and re.fullmatch(r'[+-]?\d+(?:\.\d+)?',answer.strip()) else None
            else:rec['reply']=answer
            per.append(rec)
            if (i+1)%100==0:print(name,suite,i+1,'/',len(rows),round(time.perf_counter()-start,1),flush=True)
        wall=time.perf_counter()-start
        def stats(x):return dict(n=len(x),correct=sum(r['ok'] for r in x),exact=sum(r['exact'] for r in x))
        details={g:stats([r for r in per if r['category']==g]) for g in sorted({r['category'] for r in per})}
        process=psutil.Process()
        info=process.memory_info()
        summary=dict(**stats(per),model_sha256=fingerprint,parameters=net.meta['parameters'],activation_bytes=net.meta['size'],
                seconds=wall,load_seconds=load,turns=len(timings),median_ms=statistics.median(timings),
                p95_ms=float(np.percentile(timings,95)),board=net.board,graph_calls=net.lib.graph_calls-initial,
                peak_bytes=getattr(info,'peak_wset',info.rss),errors=sum(x['errors'] for x in per),affinity=process.cpu_affinity())
        print(name,suite,summary,flush=True)
        Path('results',name+'-'+suite+'.json').write_text(json.dumps(dict(summary=summary,categories=details,cases=per),indent=2),encoding='utf8')
if __name__=='__main__':benchmark(sys.argv[1],sys.argv[2:])

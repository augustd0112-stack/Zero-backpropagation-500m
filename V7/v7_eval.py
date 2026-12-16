"""V7 post-freeze evaluation. Reuse V5 question sources and scorers unchanged."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import copy,json,sys,re,statistics,time,psutil
from freeze import digest
from v5_engine import Dialogue
from v5_eval import prepare,score
from v7_freeze import verify,OUT

def save(name,obj):
    (OUT/(name+'.json')).write_bytes((json.dumps(obj,ensure_ascii=False,indent=2)+'\n').encode('utf8'))

def run(profile,suite,threads=10):
    path='models/'+profile+'.npz'
    assert profile in ('v7-500m','v7-small','v6-500m')
    verify()
    if suite=='unseen':
        import v7_unseen
        cases=list(v7_unseen.cases())
    else:cases=prepare(suite)
    if suite=='reasoning':assert len(cases)==180
    if suite=='easy':assert len(cases)==200
    if suite=='chat':assert len(cases)==30
    cold=time.perf_counter()
    net=Dialogue(path)
    load=time.perf_counter()-cold
    def trial(entry):
        i,(cat,turns,key,depth)=entry
        d=copy.copy(net)
        d.reset()
        replies=[]
        for turn in turns:
            try:r=d.reply(turn)
            except (ValueError,KeyError):r=None
            replies.append(r)
        ok=score(replies[-1],key,'gsm' if suite=='unseen' and cat.startswith('math-') else suite)
        row=dict(index=i,category=cat,depth=depth,ok=ok)
        if suite in ('unseen','chat','reasoning','stress','regression','legacy','easy','previous'):
            row.update(input=list(turns),replies=replies,key=key)
        elif suite!='bbh' and replies[-1] and re.fullmatch(r'[+-]?\d+(?:\.\d+)?',replies[-1]):
            row.update(numeric_reply=replies[-1])
        if suite in ('gsm','svamp','unseen'):
            row.update(numeric=bool(replies[-1] and re.fullmatch(r'[+-]?\d+(?:\.\d+)?',replies[-1].strip())),
                       equations=sum(' = ' in line for line in d.last_reasoning.splitlines()))
        return row
    start=time.perf_counter()
    results=[]
    with ThreadPoolExecutor(threads) as pool:
        for row in pool.map(trial,enumerate(cases)):
            results.append(row)
            if len(results)%500==0:print(profile,suite,len(results),'/',len(cases),flush=True)
    def stats(subset):
        return dict(correct=sum(r['ok']==True for r in subset) if suite!='chat' else None,n=len(subset))
    def group(field):
        return {k:stats([r for r in results if r[field]==k]) for k in sorted(set(r[field] for r in results))}
    cats=group('category')
    info=dict(**stats(results),seconds=time.perf_counter()-start,workers=threads,load_seconds=load,model_sha256=digest(path),
              parameters=net.meta['parameters'],peak_bytes=psutil.Process().memory_info().peak_wset)
    if suite=='bbh':info['macro']=statistics.mean(v['correct']/v['n'] for v in cats.values())
    save(profile+'-'+suite,dict(summary=info,categories=cats,depths=group('depth'),cases=results))
    print(profile,suite,info,flush=True)

if __name__=='__main__':
    for suite in sys.argv[2:]:
        run(sys.argv[1],suite)

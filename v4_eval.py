"""External evaluations. The inference side sees only raw turns."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from decimal import Decimal
import copy,json,sys,re,statistics,time,random,urllib.request
import psutil
from freeze import digest
from v4_engine import Dialogue

OUT=Path('v4_results')
TESTS='16d60576c3f2704b98597346fcbfbe29ff6397c3802672fb749d100743123094'
PREVIOUS='ed76af9e66edf48a9079806afc2d544221252f8b4941ff617ff0bb88fd9dc8f9'
SVAMP='https://raw.githubusercontent.com/arkilpatel/SVAMP/main/SVAMP.json'
SV_HASH='5be77703a6d891ae476d7c082787ad361392aa02453b132516cdd5f4e7934e3e'

def save(name,obj):
    (OUT/(name+'.json')).write_bytes((json.dumps(obj,ensure_ascii=False,indent=2)+'\n').encode('utf8'))

def read(name):
    return json.loads((OUT/(name+'.json')).read_bytes())

def fetch(path,url,sha):
    path=Path(path)
    if not path.exists():
        path.parent.mkdir(exist_ok=True,parents=True)
        path.write_bytes(urllib.request.urlopen(url,timeout=60).read())
    if digest(path)!=sha:raise ValueError(path)
    return path.read_bytes()

def prepare(suite):
    if suite in ('reasoning','chat'):
        assert digest('v4_blind.py')==TESTS
        import v4_blind
        if suite=='reasoning':return list(v4_blind.cases())
        return [(k,list(ts),None,4) for k,ts in v4_blind.dialogues()]
    if suite=='stress':
        import v3_stress
        return [(k,[p],key,d) for k,d,i,p,key in v3_stress.cases()]
    if suite=='regression':
        import v3_blind
        return list(v3_blind.cases())
    if suite=='legacy':
        import holdout,challenge
        return [(label,[p],key,d) for label,cases in [('primary',holdout.cases),('supplementary',challenge.cases)] for k,p,key,d in cases()]
    if suite=='svamp':
        raw=json.loads(fetch('build/svamp-public.json',SVAMP,SV_HASH))
        assert len(raw)==1000
        return [(row['Type'],[row['Body'].strip()+' '+row['Question'].strip()],str(row['Answer']),0) for row in raw]
    if suite=='gsm':
        from v3_gsm import URL,SHA
        raw=[json.loads(line) for line in fetch('build/gsm8k-public-test.jsonl',URL,SHA).splitlines()]
        assert len(raw)==1319
        return [('GSM8K',[r['question']],r['answer'].split('####')[-1].strip().replace(',',''),0) for r in raw]
    if suite=='bbh':
        import v3_bbh
        with ThreadPoolExecutor(4) as pool:
            tasks=list(pool.map(v3_bbh.read,v3_bbh.NAMES))
        assert {k:h for k,h,rows in tasks}==read('bbh_checksums')
        return [(k,[r['input']],str(r['target']),0) for k,h,rows in tasks for r in rows]
    raise ValueError(suite)

def score(reply,key,suite):
    if reply is None:return False
    if suite=='chat':return None
    if suite in ('gsm','svamp'):
        return bool(re.fullmatch(r'[+-]?\d+(?:\.\d+)?',reply.strip())) and Decimal(reply.strip())==Decimal(key)
    if suite=='bbh':return ' '.join(reply.lower().split())==' '.join(key.lower().split())
    if suite=='stress':return reply.strip().casefold()==key.casefold()
    def norm(t):return ' '.join(str(t).casefold().split()).rstrip('.?!').strip()
    return norm(reply)==norm(key)

def run(profile,suite,threads=6):
    path='models/'+profile+'.npz'
    assert digest('models/v3-500m.npz')==PREVIOUS
    if profile!='v3-500m':
        from v4_freeze import verify
        verify()
    cases=prepare(suite)
    if suite=='reasoning':assert len(cases)==180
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
        ok=score(replies[-1],key,suite)
        row=dict(index=i,category=cat,depth=depth,ok=ok)
        if suite in ('chat','reasoning','stress','regression','legacy'):
            row.update(input=list(turns),replies=replies,key=key)
        elif suite!='bbh' and replies[-1] and re.fullmatch(r'[+-]?\d+(?:\.\d+)?',replies[-1]):
            row.update(numeric_reply=replies[-1])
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

def blind():
    models=['before','after']
    results=dict(zip(models,[read('v3-500m-chat'),read('v4-500m-chat')]))
    packet={'dialogues':[]}
    rng=random.Random(0xA81619574AE)
    key={}
    for i in range(30):
        ident=f'D{i+1:02d}'
        order=dict(zip("AB",rng.sample(models,2)))
        key[ident]=order
        rows={k:results[v]['cases'][i] for k,v in order.items()}
        assert rows['A']['input']==rows['B']['input']
        packet['dialogues'].append(dict(id=ident,turns=[dict(turn=j+1,user=p,**{k:r['replies'][j] for k,r in rows.items()}) for j,p in enumerate(rows['A']['input'])]))
    save('blind',packet)
    save('key',dict(assignments=key,blind_sha256=digest(OUT/'blind.json')))

if __name__=='__main__':
    if sys.argv[1]=='blind':blind()
    else:
        for suite in sys.argv[2:]:
            run(sys.argv[1],suite)


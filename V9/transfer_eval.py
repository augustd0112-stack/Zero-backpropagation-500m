"""Targeted transfer probes. Playback in a fresh interpreter per model."""
from pathlib import Path
import json,hashlib,sys,time
from collections import defaultdict

here=Path(__file__).resolve().parent
result=here/'results'
def digest(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def lock():
    from v9_lock import verify
    record=verify()
    data={k:digest(here/k) for k in ('transfer_eval.py','v9_transfer.py')}
    data['v9']=record['sha256']['models/v9.npz']
    data['previous']='43a92535a56c8c32b5418291d2c7a3f6b193de498b7136467c04210fa2791ab8'
    with (result/'transfer_lock.json').open('x') as f:json.dump(data,f,indent=2)

def run(name):
    record=json.loads((result/'transfer_lock.json').read_bytes())
    for k in ('v9_transfer.py','transfer_eval.py'):assert digest(here/k)==record[k]
    from v9_transfer import cases
    rows=list(cases())
    root=here if name=='v9' else here.parent/'V8-Experimental'
    path=root/'models'/('v9.npz' if name=='v9' else 'v8x.npz')
    assert digest(path)==record[name]
    sys.path.insert(0,str(root))
    from v8_radeon import RadeonDialogue
    from v8_external import judge
    net=RadeonDialogue(path,require=True)
    out=[]
    t=time.perf_counter()
    seen=set()
    for index,(category,turns,expected) in enumerate(rows):
        assert len(turns) and isinstance(turns,list)
        assert tuple(turns) not in seen
        seen.add(tuple(turns))
        net.reset()
        for turn in turns:
            reply=net.reply(turn)
        ok,exact=judge('math' if category.startswith('math_') else 'logic',reply,str(expected))
        if category.startswith('seq_'):ok=exact
        out.append(dict(index=index,category=category,ok=ok,exact=exact,reply=reply))
    data=dict(summary=dict(board=net.board,sha256=record[name],n=len(out),correct=sum(x['ok'] for x in out),
            exact=sum(x['exact'] for x in out),seconds=time.perf_counter()-t),cases=out)
    (result/(name+'-transfer.json')).write_text(json.dumps(data,indent=2),encoding='utf8')
    print(name,data['summary'],flush=True)

def report():
    from v9_report import compare
    a,b=[json.loads((result/(name+'-transfer.json')).read_bytes())['cases'] for name in ('previous','v9')]
    v=compare(a,b)
    out=['# Targeted transfer tests','',
      'An independent author wrote these prompts after the V9 freeze, given a list of the new capabilities. They target those features. They do not estimate open-domain conversation quality. Both models used fresh sessions for each test. For numerical tasks a bare number is required. Sequence answers require a normalized exact match. For a factual word the primary score accepts a whole-word occurrence, and for yes, no or unknown a leading match. Exact columns use the stricter normalized answer.','',
      '| Group | V8 Experimental | V9 | Earlier exact | V9 exact | Gained | Lost |','|---|---:|---:|---:|---:|---:|---:|']
    for k in sorted(set(x['category'] for x in a))+['All']:
        s=compare([x for x in a if x['category']==k],[x for x in b if x['category']==k]) if k!='All' else v
        n=s['n']
        out.append(f"| {k} | {s['prior']}/{n} | {s['now']}/{n} | {s['strict_prior']}/{n} | {s['strict_now']}/{n} | {s['gains']} | {s['losses']} |")
    (here/'TRANSFER.md').write_text('\n'.join(out)+'\n',encoding='utf8')
    print('\n'.join(out[6:]))
if __name__=='__main__':
    name=sys.argv[1]
    if name=='seal':lock()
    elif name=='report':report()
    else:
        assert name in ('v9','previous')
        run(name)

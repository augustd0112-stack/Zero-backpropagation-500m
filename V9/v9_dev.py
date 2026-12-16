"""Paired development comparison only. Excludes unsupported isolated cases."""
import sys, json
from pathlib import Path
import hashlib
def groups():
    sys.path.insert(1,str(Path('dialogue_v8').resolve()))
    import dev_v9math,dev_strings9,dev_discourse9,dev_deduce9,dev_story9
    return dict(events=dev_story9.examples(2),composition=dev_v9math.cases(),relations=dev_discourse9.cases(),
                conditions=(('conditions',row[1:],row[0]) for row in dev_deduce9.probes()),
                sequences=dev_strings9.cases())

def run(name):
    if name=='previous':sys.path.insert(0,str(Path('../V8-Experimental').resolve()))
    from v8_radeon import RadeonDialogue
    from v8_external import judge
    path=Path('../V8-Experimental/models/v8x.npz') if name=='previous' else Path('models')/(name+'.npz')
    net=RadeonDialogue(path,require=True)
    with path.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
    res={}
    for group,examples in groups().items():
        rows=[]
        for task,turns,key in examples:
            if key is None or key=='':continue
            if isinstance(turns,str):turns=[turns]
            net.reset()
            replies=[net.reply(turn) for turn in turns]
            if group=='sequences':
                ok=' '.join(replies[-1].lower().split()).rstrip('.?!')==' '.join(str(key).lower().split()).rstrip('.?!')
            else:
                ok=judge('math' if group in ('composition','events') else 'logic',replies[-1],str(key))[0]
            rows.append(dict(task=task,turns=turns,expected=key,replies=replies,ok=bool(ok),trace=net.last_reasoning))
            if not ok:print(group,task,str(key)[:35],replies[-1][:42],flush=True)
        res[group]=dict(n=len(rows),correct=sum(x['ok'] for x in rows),cases=rows)
        print(group,len(rows),res[group]['correct'],flush=True)
    Path('results/'+name+'-v9dev.json').write_text(json.dumps(dict(sha256=sha,board=net.board,groups=res),indent=2))
if __name__=='__main__':run(sys.argv[1])


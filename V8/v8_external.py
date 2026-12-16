"""Seal and replay the same independently authored problems on both frozen models."""
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
import copy, json, re, sys
from pathlib import Path
from v5_engine import Dialogue
from v8_freeze import OUT, LOCK, digest, verify
from v8_eval import score, save

def clean(x):
    return ' '.join(x.casefold().split()).strip(' .?!')

def judge(area,reply,expect):
    if not reply:return False,False
    a,b=clean(reply),clean(expect)
    strict=(a==b)
    if area=='math':
        exact=bool(score(reply,expect,'gsm'))
        return exact,exact
    if b in ('yes','no','unknown'):
        return bool(re.match(re.escape(b)+r'\b',a)),strict
    return bool(re.search(r'(?<!\w)'+re.escape(b)+r'(?!\w)',a)),strict

def main():
    lock=verify()
    hashes={p:digest(p) for p in ['v8_external.py','v8_sealed.py',LOCK.as_posix(),'v5_engine.py','v5_eval.py','v8_eval.py']}
    path=OUT/'external-freeze.json'
    if sys.argv[1:]==['seal']:
        with path.open('x',encoding='utf8') as fp:json.dump(hashes,fp,indent=2)
        return
    assert hashes==json.loads(path.read_bytes())
    from v8_sealed import cases
    bank=list(cases())
    assert bank==list(cases()) and len(set(tuple(t) for a,t,k in bank))==160
    assert Counter(r[0] for r in bank)=={k:40 for k in ('logic','math','memory','language')}
    reports={}
    for profile in ('v7-500m','v8-500m'):
        file='models/'+profile+'.npz'
        net=Dialogue(file)
        def trial(row):
            idx,(area,turns,key)=row
            model=copy.copy(net)
            model.reset()
            answers=[]
            for prompt in turns:
                try:answers.append(model.reply(prompt))
                except (ValueError,KeyError):answers.append(None)
            ok,exact=judge(area,answers[-1],key)
            return dict(index=idx,category=area,depth=len(turns),replies=answers,ok=ok,exact=exact)
        with ThreadPoolExecutor(5) as pool:
            results=list(pool.map(trial,enumerate(bank)))
        counts={}
        for name in ['logic','language','memory','math','all']:
            rows=[r for r in results if r['category']==name or name=='all']
            counts[name]=dict(correct=sum(r['ok'] for r in rows),exact=sum(r['exact'] for r in rows),n=len(rows))
        reports[profile]=dict(model_sha256=lock['sha256'][file],summary=counts,cases=results)
        print(profile,counts,flush=True)
        del net
    save('external',reports)
if __name__=='__main__':main()

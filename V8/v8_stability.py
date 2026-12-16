"""Stress the two frozen models with meaning-preserving context changes."""
import copy
import json
import sys
from concurrent.futures import ThreadPoolExecutor

from v8_freeze import digest, verify, OUT
from v8_eval import save
from v5_eval import score
from v5_engine import Dialogue

PREFIXES = {"plain": "", "intro": "Please solve this problem. ",
            "irrelevant": "This is exercise 731. "}


def main():
    verify()
    blind = OUT / 'blind-freeze.json'
    for name, sha in json.loads(blind.read_bytes()).items():
        assert digest(name) == sha
    pin = OUT / 'stability-freeze.json'
    hashes = {str(p):digest(p) for p in ('v8_stability.py', blind.as_posix())}
    if sys.argv[1:] == ['seal']:
        with pin.open('x',encoding='utf8') as fp:
            json.dump(hashes,fp,indent=2)
        return
    assert json.loads(pin.read_bytes()) == hashes
    from v8_blind import cases
    prompts = list(cases())
    assert len(prompts) == 200
    result = {}
    for model in ('v7-500m','v8-500m'):
        net = Dialogue('models/'+model+'.npz')
        def run(row):
            i,(_,turns,key,_) = row
            answers = {}
            for k,prefix in PREFIXES.items():
                chat = copy.copy(net)
                chat.reset()
                try:
                    answers[k] = chat.reply(prefix+turns[0])
                except (ValueError,KeyError):
                    answers[k] = None
            return dict(index=i,
                correct={k:score(r,key,'gsm') for k,r in answers.items()},
                changed={k:r!=answers['plain'] for k,r in answers.items()})
        with ThreadPoolExecutor(4) as pool:
            rows = list(pool.map(run,enumerate(prompts)))
        summary = {}
        for k in PREFIXES:
            pairs = [(x['correct']['plain'],x['correct'][k]) for x in rows]
            summary[k] = dict(n=len(rows), correct=sum(y for _,y in pairs),
                changed=sum(x['changed'][k] for x in rows), lost=pairs.count((True,False)),
                gained=pairs.count((False,True)))
        result[model] = dict(summary=summary, cases=rows)
        print(model,summary,flush=True)
        del net
    save('stability',result)

if __name__ == '__main__':
    main()

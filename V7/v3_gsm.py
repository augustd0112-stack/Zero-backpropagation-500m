"""External evaluation, never imported by the compiler. Retrieves only the test split."""
import json, hashlib, copy, time, sys, re, urllib.request
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from chat_engine import Dialogue
from freeze import digest
URL = "https://raw.githubusercontent.com/openai/grade-school-math/master/grade_school_math/data/test.jsonl"
SHA = "3730d312f6e3440559ace48831e51066acaca737f6eabec99bccb9e4b3c39d14"
def main(profile):
    assert profile in ('listener-500m','v3-500m','v3-small')
    if profile.startswith('v3') or Path('v3_results/freeze.json').exists():
        from v3_freeze import verify
        verify()
    else:
        from voice_freeze import verify
        verify()
    f=Path('build/gsm8k-public-test.jsonl')
    if not f.exists():
        f.parent.mkdir(exist_ok=True)
        f.write_bytes(urllib.request.urlopen(URL,timeout=45).read())
    assert digest(f)==SHA
    cases=list(map(json.loads,f.read_text(encoding='utf8').splitlines()))
    assert len(cases)==1319
    model='models/'+profile+'.npz'
    net=Dialogue(model)
    def solve(entry):
        i,row=entry
        session=copy.copy(net)
        session.reset()
        # Only the raw question enters the neural executor.
        try: reply=session.reply(row['question']).strip()
        except (KeyError,ValueError) as e: reply='INVALID'
        ref=row['answer'].split('####')[-1].strip().replace(',','')
        numeric=bool(re.fullmatch(r'[+-]?\d+(?:\.\d+)?', reply))
        return dict(index=i,answer=reply if numeric else None,exact=numeric and Decimal(reply)==Decimal(ref))
    start=time.perf_counter()
    with ThreadPoolExecutor(8) as pool:
        results=list(pool.map(solve,enumerate(cases)))
    info=dict(profile=profile,source=URL,sha256=SHA,weights_sha256=digest(model),count=len(cases),
              numerical=sum(r['answer'] is not None for r in results),
              correct=sum(r['exact'] for r in results),elapsed_seconds=time.perf_counter()-start)
    print(info)
    Path('v3_results',profile+'-gsm.json').write_text(json.dumps(dict(summary=info,records=results),indent=2)+'\n')
if __name__=='__main__': main(sys.argv[1])

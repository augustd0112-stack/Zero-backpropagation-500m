"""All 27 files in BIG-Bench Hard. Raw prompts and strict direct answers."""
import json, copy, hashlib, sys, urllib.request, time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from chat_engine import Dialogue
from freeze import digest
BASE='https://raw.githubusercontent.com/suzgunmirac/BIG-Bench-Hard/main/bbh/'
NAMES="""boolean_expressions causal_judgement date_understanding disambiguation_qa dyck_languages formal_fallacies geometric_shapes hyperbaton logical_deduction_five_objects logical_deduction_seven_objects logical_deduction_three_objects movie_recommendation multistep_arithmetic_two navigate object_counting penguins_in_a_table reasoning_about_colored_objects ruin_names salient_translation_error_detection snarks sports_understanding temporal_sequences tracking_shuffled_objects_five_objects tracking_shuffled_objects_seven_objects tracking_shuffled_objects_three_objects web_of_lies word_sorting""".split()
def read(name):
    p=Path('build/bbh',name+'.json')
    p.parent.mkdir(exist_ok=True,parents=True)
    if not p.exists():
        for i in range(3):
            try:
                data=urllib.request.urlopen(BASE+p.name,timeout=40).read()
                json.loads(data)
                p.write_bytes(data)
                break
            except OSError:
                if i==2: raise
                time.sleep(1)
    return name,digest(p),json.loads(p.read_bytes())['examples']

def main(profile):
    assert profile in ('listener-500m','v3-500m','v3-small')
    if profile.startswith('v3') or Path('v3_results/freeze.json').exists():
        from v3_freeze import verify
    else:
        from voice_freeze import verify
    verify()
    with ThreadPoolExecutor(4) as pool: data=list(pool.map(read,NAMES))
    sums={name:h for name,h,_ in data}
    proof=Path('v3_results/bbh_checksums.json')
    if proof.exists(): assert json.loads(proof.read_text())==sums
    else: proof.write_text(json.dumps(sums,indent=2)+'\n')
    model='models/'+profile+'.npz'
    net=Dialogue(model)
    def grade(row):
        session=copy.copy(net)
        session.reset()
        try: answer=session.reply(row['input'])
        except (ValueError,KeyError): return -1
        return int(' '.join(answer.lower().split())==' '.join(str(row['target']).lower().split()))
    start=time.perf_counter()
    results={}
    out=Path('v3_results',profile+'-bbh.json')
    with ThreadPoolExecutor(8) as pool:
        for task,_,examples in data:
            judgments=list(pool.map(grade,examples))
            results[task]=dict(correct=judgments.count(1),count=len(judgments),invalid=judgments.count(-1),scores=judgments)
            print(task,judgments.count(1),len(judgments),flush=True)
            tally=sum(v['correct'] for v in results.values())
            n=sum(v['count'] for v in results.values())
            avg=sum(v['correct']/v['count'] for v in results.values())/len(results)
            info=dict(model=profile,total=n,correct=tally,macro=avg,elapsed_seconds=time.perf_counter()-start)
            out.write_text(json.dumps(dict(summary=info,tasks=results))+'\n')
    print(info)
if __name__=='__main__': main(sys.argv[1])

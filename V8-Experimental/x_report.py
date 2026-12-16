"""Paired changes. Only this post hoc script loads archived score records."""
from pathlib import Path
import json, math
from collections import Counter
from x_lock import verify
P=Path('results')
old=Path('../V8/v8_results')
def load(f):return json.loads(f.read_bytes())
def evaluate(rows,prior):
    assert len(rows)==len(prior)>0
    assert all((b['category'],b['index'])==(a['category'],a['index']) for a,b in zip(rows,prior))
    gain=sum(a['ok'] and not b['ok'] for a,b in zip(rows,prior))
    loss=sum(b['ok'] and not a['ok'] for a,b in zip(rows,prior))
    n=len(rows)
    a=sum(r['ok'] for r in prior)
    b=sum(r['ok'] for r in rows)
    assert b-a==gain-loss
    return dict(n=n,v8=a,experiment=b,points=100*(b-a)/n,gain=gain,loss=loss,
        v8_strict=sum(r.get('exact',r['ok']) for r in prior),
        experiment_strict=sum(r['exact'] for r in rows))
def pair(a,b):
    x,y=a['cases'],b['cases']
    stats=evaluate(x,y)
    stats['details']={cat:evaluate([r for r in x if r['category']==cat],[r for r in y if r['category']==cat]) for cat in sorted(set(r['category'] for r in x))}
    return stats
if __name__=='__main__':
    verify()
    record={}
    docs=['# Results against V8','',
          'Keep V8 as the default. The packed variant improved both public math scores and the stress set. It lost ground on both independent sets and the easy and reasoning suites. It missed the 40% GSM8K target. The 35 newly solved GSM8K questions and 31 lost ones show that this was a tradeoff. The 299 development examples below were used to debug the expanded mechanisms and give a much more optimistic picture than unseen questions do.','',
          'Each change counts percentage points. Gains and losses count individual problems that switched correctness.','','| Suite | V8 | Experimental | Change | Gains | Losses | Median ms per turn |','|---|---:|---:|---:|---:|---:|---:|']
    for k,name in [('gsm','GSM8K test'),('svamp','SVAMP'),('easy','Easy'),('reasoning','Reasoning'),('stress','Stress'),('external','Earlier independent set'),('fresh','New independent set')]:
        trial=load(P/f'v8x-{k}.json')
        if k=='fresh':ref=load(P/'reference-fresh.json')
        elif k=='external':ref=load(old/'external.json')['v8-500m']
        else:ref=load(old/f'v8-500m-{k}.json')
        baseline=ref.get('model_sha256') or ref['summary']['model_sha256']
        assert baseline=='f3481c345368b1ba70f478ab11e995cc5216b34e3ebff97c121c9e3bae9cedf9'
        assert trial['summary']['model_sha256']==load(P/'locked.json')['sha256']['models/v8x.npz']
        assert not trial['summary']['errors']
        s=record[k]=pair(trial,ref)
        n=s['n']
        print(k,{i:v for i,v in s.items() if i!='details'})
        docs.append(f"| {name} | {s['v8']}/{n} ({100*s['v8']/n:.2f}%) | {s['experiment']}/{n} ({100*s['experiment']/n:.2f}%) | {s['points']:+.2f} | {s['gain']} | {s['loss']} | {trial['summary']['median_ms']:.1f} |")
    extra=pair(load(P/'v8x-fresh.json'),load(P/'control-fresh.json'))
    for row in [extra,*extra['details'].values()]:
        row['control']=row.pop('v8')
        row['control_strict']=row.pop('v8_strict')
    record['control_vs_final']=extra
    docs+=['','## Fresh cases by category','',
       '| Category | V8 | First experimental control | Packed and expanded |','|---|---:|---:|---:|']
    a=load(P/'reference-fresh.json')
    b=load(P/'control-fresh.json')
    c=load(P/'v8x-fresh.json')
    for key in sorted(a['categories']):
        cat=lambda z:z['categories'][key]
        docs.append(f"| {key} | {cat(a)['correct']}/{cat(a)['n']} | {cat(b)['correct']}/{cat(b)['n']} | {cat(c)['correct']}/{cat(c)['n']} |")
    docs += ['','The new set uses the earlier independent scorer. It accepts an expected word or phrase within a longer answer, or a leading yes, no or unknown. Math uses numeric equality throughout. Strict normalized exact matches on the new set were '+', '.join(f"{z['summary']['exact']}/120" for z in (a,b,c))+' in the same order. These are small authored sets. They do not establish open-domain chat quality.',
       '', 'GSM8K and SVAMP use the original numeric-only V8 grader. These are full public tests, which are also known benchmarks for earlier versions. Only the 120 newly authored cases are fresh to this experiment. Earlier V8 results except those on the fresh set come from its archived reports. No question text or answer key is a model input beyond the ordinary user prompt. A scorer compares a completed response against its reference.',
       '', 'Latency includes the encoding and reply loop on this computer under a two-logical-processor cap with concurrent work. The setup uses the R9700 for active graphs and sufficiently long memory. Results are not isolated speed comparisons against V8. Per-run cold load times, peak process bytes, GPU graph call counts and 95th-percentile latencies are recorded in results/v8x-*.json.']
    docs+=['','## Development checks','','These checks cover mechanisms the team used while writing the compiler. They share forms with the implementation. They provide a diagnostic of specific behavior and cannot estimate generalization. The same prompts and scorer are replayed on both models. Separate specialist abstention probes are excluded from this integrated comparison.','','| Mechanism | V8 | Experimental |','|---|---:|---:|']
    reference=load(P/'v8-500m-development.json')['groups']
    trial=load(P/'v8x-development.json')['groups']
    record['development']={}
    for k,label in [('search','Rates, averages and longer arithmetic'),('events','Event composition'),('fraction','Ratios and balances'),('other','Multiturn facts and implications'),('units','Unit conversion and prices'),('comparison','Simultaneous equations'),('order','Typed comparisons')]:
        a,b=reference[k],trial[k]
        assert [(c['turns'],c['expected']) for c in a['cases']]==[(c['turns'],c['expected']) for c in b['cases']]
        docs.append(f"| {label} | {a['correct']}/{a['n']} | {b['correct']}/{b['n']} |")
        record['development'][k]=dict(v8=a['correct'],experimental=b['correct'],n=a['n'])
    (P/'comparison.json').write_text(json.dumps(record,indent=2))
    Path('RESULTS.md').write_text('\n'.join(docs)+'\n',encoding='utf8')

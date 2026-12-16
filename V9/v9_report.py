"""Paired held-out scores and coverage of exposed quantity channels."""
from pathlib import Path
from collections import Counter
import json
from v9_lock import verify
P=Path('results')
prev=Path('../V8-Experimental/results')
if not (prev/'v8x-gsm.json').exists():prev=P/'baseline'
def load(path):return json.loads(path.read_bytes())
def compare(a,b):
    assert len(a)==len(b)
    assert [(x['category'],x['index']) for x in a]==[(x['category'],x['index']) for x in b]
    gains=sum(not x['ok'] and y['ok'] for x,y in zip(a,b))
    losses=sum(x['ok'] and not y['ok'] for x,y in zip(a,b))
    x=sum(r['ok'] for r in a);y=sum(r['ok'] for r in b)
    assert x+gains-losses==y
    return dict(n=len(a),prior=x,now=y,gains=gains,losses=losses,change=100*(y-x)/len(a),
        strict_prior=sum(r['exact'] for r in a),strict_now=sum(r['exact'] for r in b))
def analyze(rows):
    available=Counter()
    certified=Counter()
    winning=Counter()
    valid=Counter()
    for row in rows:
        available.update(row['proposed_by'])
        certified.update(row['candidate_hits'])
        if row['winning_channel']:
            winning[row['winning_channel']]+=1
            if row['ok']:valid[row['winning_channel']]+=1
    return dict(
        keys_found=sum(bool(row['candidate_hits']) for row in rows),
        correct_outside=sum(not row['candidate_hits'] and row['ok'] for row in rows),
        missed_with_candidate=sum(bool(row['candidate_hits']) and not row['ok'] for row in rows),
        missed_without_candidate=sum(not row['candidate_hits'] and not row['ok'] for row in rows),
        outputs_numeric=sum(row['numeric_reply'] is not None for row in rows),
        families={src:dict(eligible=available[src],included_reference=certified[src],selected=winning[src],correct_on_selected=valid[src]) for src in sorted(available)})
def run():
    sha=verify()['sha256']['models/v9.npz']
    transfer=Path('TRANSFER.md')
    if transfer.exists():
        transfer.write_text(transfer.read_text(encoding='utf8').replace("after the V9 freeze, given","after the preview freeze and before the revised model was sealed, given"),encoding='utf8')
    results={}
    body=['# V9 benchmark results','',
          'Gains and losses count problems that switched correctness on the same prompts. Changes are percentage points. All scored suites used the same reference scoring functions for both models. V8 Experimental scores are from its frozen results except for the newly authored set, which was run directly on its original weights.',
          '','| Test | V8 Experimental | V9 | Change | Gains | Losses | Median ms per turn |','|---|---:|---:|---:|---:|---:|---:|']
    for key,label in [('gsm','GSM8K'),('svamp','SVAMP'),('easy','Easy'),('stress','Stress'),('reasoning','Reasoning'),('external','Original independent'),('fresh','V8 Experimental independent'),('blind','V9 blind replay')]:
        a=load(P/'previous-blind.json' if key=='blind' else prev/f'v8x-{key}.json')
        b=load(P/f'v9-{key}.json')
        assert a['summary']['model_sha256']=='43a92535a56c8c32b5418291d2c7a3f6b193de498b7136467c04210fa2791ab8'
        assert b['summary']['model_sha256']==sha and not b['summary']['errors']
        x,y=a['cases'],b['cases']
        s=results[key]=compare(x,y)
        s['categories']={category:compare([r for r in x if r['category']==category],[r for r in y if r['category']==category]) for category in sorted({r['category'] for r in x})}
        if key in ('gsm','svamp'):s['coverage']=analyze(y)
        n=s['n']
        body.append(f"| {label} | {s['prior']}/{n} ({100*s['prior']/n:.2f}%) | {s['now']}/{n} ({100*s['now']/n:.2f}%) | {s['change']:+.2f} | {s['gains']} | {s['losses']} | {b['summary']['median_ms']:.1f} |")
    body+=['','## Blind comparison','',
          'The last suite was independently authored for the V9 preview. The revised build repeats it after corrections prompted by development tests. The new independent targeted comparison for the revision is in [TRANSFER.md](TRANSFER.md). Math requires a numeric answer. Other categories accept the requested term in a response, or a leading yes, no or unknown. Strict normalized exact matches are also shown. These scores do not measure broad conversational fluency.',
          '','| Category | V8 Experimental | V9 | Earlier exact | V9 exact |','|---|---:|---:|---:|---:|']
    for group,s in results['blind']['categories'].items():
        n=s['n']
        body.append(f"| {group} | {s['prior']}/{n} | {s['now']}/{n} | {s['strict_prior']}/{n} | {s['strict_now']}/{n} |")
    body+=['','## Arithmetic candidates','',
          'The evaluator captures active quantity proposals as a read-only projection. Only after the final reply does the scorer compare those numbers with the reference. It never selects from them. Candidate coverage excludes other generators and is an optimistic diagnostic. A matching number can arise from a misinterpretation. A downstream language decision can also suppress a correct quantity.',
          '','| Test | Any matching proposal | Incorrect with a match | Incorrect without a match | Correct without a match |','|---|---:|---:|---:|---:|']
    for k in ('gsm','svamp'):
        r=results[k]['coverage']
        body.append(f"| {k} | {r['keys_found']} | {r['missed_with_candidate']} | {r['missed_without_candidate']} | {r['correct_outside']} |")
    body+=['','The detailed family counts in results/comparison.json count eligibility and selection inside the quantity circuit. Correct on selected means that the final answer was correct on those prompts. It does not attribute the final answer to the selected module.','',
          'Timing includes tokenization, activation readout and diagnostics, under a two-logical-processor cap and concurrent work. Peak process bytes, graph calls, cold load time, per-case outcomes and the 95th percentile appear in results/v9-*.json. This is a quality comparison. The timing is not a speed comparison with V8.']
    Path('RESULTS.md').write_text('\n'.join(body)+'\n',encoding='utf8')
    if (P/'v9-v9dev.json').exists():
        a,b=[load(P/(x+'-v9dev.json'))['groups'] for x in ('previous','v9')]
        assert load(P/'v9-v9dev.json')['sha256']==sha
        pilot=load(P/'preview/v9-v9dev.json')['groups']
        body+=['','## Authored development probes','',
             'The developers used these forms to exercise specific mechanisms. Isolated abstention checks are excluded. These are not held-out scores.','','| Group | V8 Experimental | Preview | Revised V9 |','|---|---:|---:|---:|']
        for k in a:
            assert [(v['turns'],v['expected']) for v in a[k]['cases']]==[(v['turns'],v['expected']) for v in b[k]['cases']]
            body.append(f"| {k} | {a[k]['correct']}/{a[k]['n']} | {pilot[k]['correct']}/{pilot[k]['n']} | {b[k]['correct']}/{b[k]['n']} |")
        Path('RESULTS.md').write_text('\n'.join(body)+'\n',encoding='utf8')
    (P/'comparison.json').write_text(json.dumps(results,indent=2))
    print('\n'.join(body[5:13]))
if __name__=='__main__':run()


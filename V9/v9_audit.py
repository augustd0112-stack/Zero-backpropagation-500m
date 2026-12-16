"""Aggregate ledger, timing and repeated development samples from frozen data."""
import json
from pathlib import Path
import v9_lock
P=Path('results')
def data(k):return json.loads((P/(k+'.json')).read_bytes())
def pct(a,n):return f'{100*a/n:.2f}%'
def write():
    sha=v9_lock.verify()['sha256']['models/v9.npz']
    acc=data('accounting')
    net=acc['v9']
    assert net['sha256']==sha
    parity=data('parity-v9')
    assert parity['sha256']==sha
    assert data('v9-transfer')['summary']['sha256']==sha
    assert sha.lower() in (P/'rebuilt.txt').read_text().lower()
    n=net['parameters']
    assert n==sum(net[k] for k in ('weights','biases','registers','episodic_bank'))
    assert str(f'{n:,}') in data('window')['model']
    base=data('baseline/accounting')
    control=acc['share']
    new=net['compiler_additions']
    math=sum(new[k] for k in ('story9','batches9','proportion9','verify9','xsearch'))-control['compiler_additions']['xsearch']
    other=sum(new[k] for k in ('deduce9','strings9','discourse9'))
    delta=acc['net_additions']
    comp=data('comparison')
    controls=data('controls')
    a=['# V9 audit','',f'Sealed numerical archive SHA-256 is {sha}. Both the full compiler and a separate assembly from a regenerated graph prefix produced these bytes. The preserved preview has a different fingerprint. See results/preview_manifest.json and the five changed source files in results/preview/source.','',
       '## Accounting','',
       '| Item | Count |','|---|---:|']
    for desc,key in [('Sparse coefficients','weights'),('Biases and thresholds','biases'),('Recurrent links','registers'),('Episodic bank including codec','episodic_bank'),('Physical total','parameters'),('Masks charged separately','scheduling_masks'),('Total if each mask is charged','including_masks')]:
        a.append(f'| {desc} | {net[key]:,} |')
    a+=['',f"The sharing control saved {acc['savings']:,}. V9 reinvested {delta:,}. The net change relative to the previous 499,960,172-coefficient model was {n-499960172:+,}. It leaves {500000000-net['including_masks']:,} free after counting scheduling masks.",
        '',f"Direct math additions including new chart splits cost {math:,} ({pct(math,delta)} of the net change from the control). Relation, logic and sequence additions cost {other:,} ({pct(other,delta)}). The residual {delta-math-other:+,} comes from interactions with existing circuits. These figures follow compiler module boundaries. The requested 80/20 split was approximate. V9 allocates a larger fraction to general abilities than that target.",
        '',f"The earlier packed base used {base['base']['parameters']:,} coefficients. The unshared V8 Experimental compiler attributed {base['math']:,} to math and {base['other_gain']:,} to other extensions. Charging the sharing reduction against math gives an estimated cumulative math fraction of {pct(base['math']-acc['savings']+math,n-base['base']['parameters'])}. This attribution changes if shared components are assigned in a different order.",
        '','| Compiler component | Direct count |','|---|---:|']
    for k,v in new.items():a.append(f'| {k} | {v:,} |')
    a+=['','## Strengths and gaps','',
        '| Suite | V8 Experimental | Preview | Revised V9 |','|---|---:|---:|---:|']
    for name,r in comp.items():
        row=data('v9-'+name)['summary']
        assert row['model_sha256']==sha and row['correct']==r['now']
        prev=data('preview/comparison')[name]
        a.append(f"| {name} | {r['prior']}/{r['n']} | {prev['now']}/{r['n']} | {r['now']}/{r['n']} |")
    a+=['','For each math test, consider an oracle that preserves the current correct replies and salvages every other prompt where a recorded quantity equals the reference. It cannot invent a new value. This is a diagnostic ceiling for reranking this recorded set, with no oracle available to the actual model.','']
    for key in ('gsm','svamp'):
        r=comp[key]
        c=r['coverage']
        bound=r['now']+c['missed_with_candidate']
        a.append(f"- **{key}** has {r['now']} correct, {c['missed_with_candidate']} misses with a matching proposal, and {c['missed_without_candidate']} without one. The optimistic total is {bound}/{r['n']} ({pct(bound,r['n'])}). There were {r['n']-c['outputs_numeric']} replies without a bare number.")
    upper=comp['gsm']['now']+comp['gsm']['coverage']['missed_with_candidate']
    a+=['',f"The 40% GSM8K target requires at least 528 correct answers. Even after perfect recovery of all observed candidates, at least {max(0,528-upper)} more problems would need new answers. Missing candidates include failures to parse quantities, representation gaps, suppressed proposals and missing equation forms. This measurement does not identify a unique cause."]
    a+=['','Two external software controls use the same numerical scoring. The cue rule picks a percentage, product, difference or sum based on lexical cues. Each of 32 random-weight controls uses a six-input, four-output linear selector on those same choices. These are weak sanity checks with no comparable language capacity. They do not represent randomization of the 500M network.','',
        '| Test | Rule | Mean random correct ± sample SD | V9 |','|---|---:|---:|---:|']
    for key,c in controls.items():a.append(f"| {key} | {c['cue_rule']}/{c['n']} | {c['mean']:.2f} ± {c['std']:.2f} of {c['n']} | {comp[key]['now']}/{c['n']} |")
    a+=['','## Older development prompts','',
        'Developer probes only. The revision used these forms to diagnose structural errors. A reverse query can have more than one valid answer even when the scoring key accepts only one owner.','',
        '| Group | V8 Experimental | Preview | Revised V9 |','|---|---:|---:|---:|']
    refs=[data(path) for path in ('baseline/v8x-development','preview/v9-development','v9-development')]
    assert refs[-1]['model_sha256']==sha
    groups=[v['groups'] for v in refs]
    for k in groups[0]:
        assert all([r['turns'] for r in g[k]['cases']]==[r['turns'] for r in groups[0][k]['cases']] for g in groups)
        a.append('| '+k+' | '+' | '.join(str(g[k]['correct'])+'/'+str(g[k]['n']) for g in groups)+' |')
    a.append('| Total | '+' | '.join(str(sum(r['correct'] for r in g.values()))+'/299' for g in groups)+' |')
    stress=data('v9-stress')['cases']
    a+=['','## Controlled reasoning depth','',
        'Depth is defined by the test generator. It counts expression height, the length of a comparison path or the number of implication rules. The controlled vocabulary and repeated forms make these tests much easier than open-ended language.','',
        '| Task | '+' | '.join('Depth '+str(k) for k in sorted({row['depth'] for row in stress}))+' |',
        '|---|'+'---:|'*len({row['depth'] for row in stress})]
    for task in sorted({r['category'] for r in stress}):
        line=['',task]
        for depth in sorted({r['depth'] for r in stress}):
            subset=[r['ok'] for r in stress if r['depth']==depth and r['category']==task]
            line.append(f'{sum(subset)}/{len(subset)}')
        a.append(' | '.join(line)+' |')
    context=data('context')
    assert context['model_sha256']==sha
    a+=['','## Context and execution','',f"Native guarded execution and Radeon hybrid execution agreed with the unguarded path on {parity['matched']} turns. The replay used {parity['board']} with driver {parity['driver']}, {parity['graph_calls']} graph calls and {parity['attention_calls']} attention calls. See results/parity-v9.json for the individual observations. The 54 same-length bank comparisons, exhaustive ID round-trip and 81 CPU versus GPU memory tests check the storage path. They do not test semantic understanding.",
        '','The input tests place a two-hop comparison before repeated filler words. Each row is a single prompt. Passing this test alone cannot establish broad long-context reasoning.','',
        '| Tokens | Expected | Accepted | Output |','|---|---|---|---|']
    for r in context['rows']:
        a.append(f"| {r['tokens']} | {r['expected'] or 'reject'} | {r['accepted']} | {r['output'][:90]} |")
    a+=['',f"Weight archive {net['archive_bytes']:,} bytes. Unpacked sparse rows {net['rows_bytes']:,} bytes. Activation arena {net['activation_bytes']:,} bytes. The history bank and other runtime allocations are additional. Timings include concurrent activity and a two-logical-processor cap.",'',
       '| Suite | Graph calls | Median ms | p95 ms | Peak process bytes |','|---|---:|---:|---:|---:|']
    for name in comp:
        r=data('v9-'+name)['summary']
        a.append(f"| {name} | {r['graph_calls']} | {r['median_ms']:.2f} | {r['p95_ms']:.2f} | {r['peak_bytes']:,} |")
    a+=['','The sequential text scan and final math readout use native CPU execution. A GPU-backed client can have zero graph calls on a single-turn suite. OpenCL is used for active graphs, history search from 1,024 excerpts, and shifts from 8,192. The isolated storage test in results/memory.json is more representative of a single running client than results/memory_concurrent.json, where competing evaluations severely delayed the GPU queue.','',
        'The microbenchmarks below use resident device weights and the same initial states on both devices. Read is one token tick. Final bypass is one final tick with conditional blocks bypassed. The microbenchmarks exclude host transfers.','',
        '| Stage | GPU ms | CPU ms | Differing activations |','|---|---:|---:|---:|']
    for s in data('stages')['stages']:
        assert s['arena_bytes']==net['activation_bytes']
        a.append(f"| {s['stage']} | {s['gpu_ms']} | {s['cpu_ms']} | {s['mismatches']} |")
    Path('AUDIT.md').write_text('\n'.join(a)+'\n',encoding='utf8')
    print(*a[:4],sep='\n')
if __name__=='__main__':write()


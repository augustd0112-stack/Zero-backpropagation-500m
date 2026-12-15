"""Recreate the V5 evaluation report entirely offline."""
from pathlib import Path
import json,statistics
from v5_freeze import verify,OUT

def read(name,folder=OUT):
    return json.loads((folder/(name+'.json')).read_bytes())

def score(row):
    return f"{row['correct']:,}/{row['n']:,} ({row['correct']/row['n']:.2%})"

def shift(x,y):return f"{100*(y-x):+.2f}"
def accuracy(row):return row['correct']/row['n']
def delta(x,y):return shift(accuracy(x),accuracy(y))

def bbhgroups(data):
    alg=set("boolean_expressions dyck_languages geometric_shapes logical_deduction multistep_arithmetic_two navigate object_counting temporal_sequences tracking_shuffled_objects web_of_lies word_sorting".split())
    families={}
    for k,v in data['categories'].items():
        group=next((w for w in ['logical_deduction','tracking_shuffled_objects'] if k.startswith(w)),k)
        families.setdefault(group,[]).append(accuracy(v))
    assert len(families)==23 and alg<=set(families)
    def mean(keys):return statistics.mean(statistics.mean(families[k]) for k in keys)
    return mean(families),mean(alg),mean(set(families)-alg)

def main():
    frozen=verify()
    weights=frozen['sha256']['models/v5-500m.npz']
    params=frozen['models']['v5-500m']
    lines=[]
    add=lines.append
    def table(headers,rows):
        add('')
        add('| '+' | '.join(headers)+' |')
        add('|---'+'|---:'*(len(headers)-1)+'|')
        for row in rows:add('| '+' | '.join(map(str,row))+' |')
        add('')
    def load(m,k):
        recent=m==5 or k in ('easy','reasoning')
        suite=k if m==5 or k!='previous' else 'reasoning'
        profile=f'v{m}-500m'
        data=read(profile+'-'+suite, OUT if recent else Path('v4_results'))
        s=data['summary']
        assert s['model_sha256']==frozen['sha256']['models/'+profile+'.npz']
        assert s['n']==len(data['cases'])
        assert s['correct']==sum(r['ok'] for r in data['cases'])==sum(c['correct'] for c in data['categories'].values())
        return data
    labels={'easy':'Fresh easier English','reasoning':'Fresh harder English',
            'bbh':'[BIG-Bench Hard](https://github.com/suzgunmirac/BIG-Bench-Hard) by question',
            'gsm':'[GSM8K](https://github.com/openai/grade-school-math) test','svamp':'[SVAMP](https://github.com/arkilpatel/SVAMP)',
            'stress':'Formal depth regression','previous':'V4 English regression','regression':'V3 English regression','legacy':'Earlier suites'}
    before,after=[{k:load(m,k) for k in labels} for m in (4,5)]
    def parts(k):return before[k]['summary'],after[k]['summary']
    add('# Zero-backpropagation-500m V5 | Evaluation')
    add('')
    add('**V5 improved on specific operations. It remains unreliable on ordinary language.** The comparison uses the same full V4 and V5 weights for every row. See the [architecture and commands](V5.md), [test and weight hashes](v5_results/freeze.json) and [raw records](v5_results/).')
    add('')
    add('## Main results')
    add('')
    add('I treated the requested improvements as gains of 20–30 percentage points on easier questions and 3–5 points on harder ones. I used the two new English suites for that assessment. All changes in tables are percentage points. A positive change can still fall short of the target.')
    table(['Suite','V4','V5','Change'],[(label,score(x),score(y),delta(x,y)) for key,label in labels.items() for x,y in [parts(key)]])
    add('The public BBH gain came from navigation (+250 correct), calendar dates (+79), colored objects (+69) and table questions (+5). On navigation, the inherited V4 solver could already execute many walks. The new grammar allows bullet punctuation without mistaking it for a negative step count. This is a large practical formatting gain. Some of the arithmetic gains are still small. V5 solved just one more GSM8K problem.')
    add('')
    add('The primary targets were missed. V5 needed 80/200 correct to gain 20 points on the easier set and 17/180 to gain at least 3 points on the harder set. The two sets use different formats and cover different skills. Their difficulty labels reflect the author’s intent.')
    add('')
    add('### BIG-Bench Hard scoring')
    g4,g5=bbhgroups(before['bbh']),bbhgroups(after['bbh'])
    table(['Averaging method','V4','V5','Change'],[(label,f'{x:.2%}',f'{y:.2%}',shift(x,y)) for label,x,y in [
        ('27 files weighted equally',*[s['macro'] for s in parts('bbh')]),
        ('23 task families weighted equally',g4[0],g5[0]),('11 algorithmic families',g4[1],g5[1]),('12 language families',g4[2],g5[2])]])
    add('The main table counts every question once. The [original BBH study, Table 3](https://arxiv.org/pdf/2210.09261#page=8) groups the three sizes of logical deduction and the three sizes of tracking into two families. Averaging that way reduces the impact of these strong areas. All four aggregations use the same recorded replies.')
    add('')
    add('For reference, the [SmolLM2 model card](https://huggingface.co/HuggingFaceTB/SmolLM2-360M-Instruct#instruction-model) reports 27.3% and 30.7% on three-shot BBH, and 7.43% and 26.8% on five-shot GSM8K, for SmolLM2-360M-Instruct and Qwen2.5-0.5B-Instruct respectively. The protocols, prompting, answer extraction and parameter conventions differ. No trained competitor was run here. These numbers cannot establish a class ranking.')
    add('')
    add('## How the tests were run')
    add('')
    add('A separate agent authored the fresh sets without access to the model source or output, using a common evaluation interface and specified categories. The harder set contains 15 categories of 12 cases. The easier set contains 10 categories of 20. A session starts empty for each case. Only the raw turns enter inference, with no examples or keys. The top-level V4 baseline was available during development. V5 production code, both models, evaluation logic and prompts were pinned before V5 scoring. There was no fitting or post-test weight revision. Only evaluation and reporting code reads the tests.')
    add('')
    add('English scoring ignores capitalization, extra whitespace and final sentence punctuation. It can reject correct paraphrases, extra units or an otherwise correct long answer. The formal suite compares case-insensitively. BBH compares the complete answer after normalizing whitespace and case. GSM8K and SVAMP require an entirely numeric reply matching the gold value. Displayed steps are separate. The public and older tasks are familiar to the design team and are capability checks. Unseen questions from the new suites are stronger evidence about transfer. The V4 public and regression results came from its archived run. The new V4 English and chat results were measured here.')
    add('')
    def split(label,left,right,field='categories'):
        def order(k):return int(k) if k.isnumeric() else k
        table([label,'V4','V5','Change'],[(k.replace('_',' '),score(x),score(y),delta(x,y)) for k in sorted(right[field],key=order) for x,y in [(left[field][k],right[field][k])]])
    for k in ('easy','reasoning'):
        left,right=before[k],after[k]
        add('## '+labels[k])
        split('Category',left,right)
        split('Assigned depth',left,right,'depths')
        switches=[]
        for x,y in zip(left['cases'],right['cases'],strict=True):
            assert (x['input'],x['key'])==(y['input'],y['key'])
            switches.append((x['ok'],y['ok']))
        add(f"{switches.count((False,True))} previously incorrect problems became correct and {switches.count((True,False))} changed in the opposite direction. Depth labels measure problem construction. Repeated templates mean the individual scores are correlated.")
        add('')
    add('### Real failures from the frozen model')
    add('')
    add('On the easy set V5 returned 13 for the product of 9 and 4. The arithmetic circuit added two correctly identified quantities after an incorrect choice of operation. In a separate memory case V5 answered “Named Toby” when asked for the name of a puppy. The strict scorer counted that wording wrong. These two misses reflect different failure modes.')
    add('')
    add('### Controls on the fresh harder set')
    base=read('baselines')
    table(['Control','Exact','Invalid replies'],[(k,score(base[key]),base[key]['invalid']) for k,key in
          [('Calculator with simple retrieval','rules'),('V5 compact, dense','small'),('V5 compact, randomized','random_small')]])
    add('The rule baseline joins the input turns. The randomized control keeps compact topology and weight magnitudes, randomizes signs including attention coefficients and resamples gate thresholds. Undecodable outputs count as misses. These controls test the value of the construction and of the larger memory.')
    add('')
    add('## Targeted component checks')
    props=read('properties')['results']
    l,r=[props[key]['summary'] for key in ('v4-500m','v5-500m')]
    table(['Mechanism','V4','V5'],[(k,f'{l[k]}/40',f'{r[k]}/40') for k in l])
    add('The [probe generator](v5_properties.py) was written after the freeze to exercise specific new operations. Some use two or three turns. The shapes repeat with different names, amounts and dates. These diagnostics are excluded from the headline targets. In particular, the inventory results show that combining a per-box count with later gains and losses remains fragile.')
    add('')
    add('## Conversation quality')
    ratings=read('ratings')
    agg=ratings['aggregate']
    table(['Blind reviewer','V4 preferred','Tie','V5 preferred','V4 follow-up / 2','V5 follow-up / 2'],
          [(name,*[rec['preferences'].get(k,0) for k in ('before','tie','after')],*[f"{rec[k]['followup_mean']:.3f}" for k in ('before','after')]) for name,rec in ratings['details'].items()])
    table(['Version','Mean / 2','Both scored 2','Both scored 0'],[(name,f"{agg[k]['mean']:.3f}",f"{agg[k]['both_responsive']}/120",f"{agg[k]['both_missed']}/120") for k,name in [('before','V4'),('after','V5')]])
    add(f"Two AI reviewers of the same family separately read anonymous conversations with randomized A/B labels and agreed on {agg['same_pick']}/30 preferences. A score of 0 indicates a miss, 1 a plausible but weak reply and 2 a specifically responsive, natural and coherent reply. Follow-ups cover turns two through four. These are subjective judgments, with no human raters. See the [packet](v5_results/blind.json) and [decoded ratings](v5_results/ratings.json).")
    add('')
    add("## Reasoning display")
    add('')
    checks = read("checks")["summary"]
    trace = read("trace_audit")
    t,c = [trace[k]["summary"] for k in ("reasoning","chat")]
    add(f"On {checks['n']} arithmetic probes, {checks['correct']} answers were correct and {checks['supported']} met the trace check. There were {checks['equations']} displayed equations and {checks['invalid_chains']} chains with an invalid equation. This set has 240 generated expressions of a common form and five error cases. The test checks each recognized equation independently and compares the last result to the answer. It checks for a diagnostic on the error cases. This targeted test measures arithmetic.")
    add('')
    add(f"On replay, each of the {t['turns']+c['turns']} answers matched its original evaluation record. V5 displayed steps for {t['final_with_steps']}/{t['final_turns']} final English answers and {c['with_steps']}/{c['turns']} casual chat turns. Only {t['correct_with_steps']}/{t['final_with_steps']} traced English answers and {t['correct_without_steps']}/{t['final_turns']-t['final_with_steps']} untraced answers matched their keys. Of {t['equations']} arithmetic lines in that replay, {t['bad_equations']} failed independent numeric checks. A valid equation does not establish a valid interpretation.")
    add('')
    add("## Capacity and measured speed")
    add('')
    controls = [read("control_"+name)["summary"] for name in ("full","small","reset")]
    table(["CPU run","Load (s)","Median (ms)","p95 (ms)","Replies/s","Peak MiB","Same as full"],
        [(r["model"],f"{r['load_seconds']:.2f}",f"{r['median_ms']:.2f}",f"{r['p95_ms']:.2f}",f"{r['throughput']:.1f}",f"{r['peak_wset']/2**20:.1f}",f"{r['equal_to_full']}/120") for r in controls])
    add("Single-session inference on an AMD Ryzen 9 9950X, one process per run, using the same 120 short chat turns. Timing covers the reply call including readout. It excludes app extraction, GUI, resets and model load. Peak process working set includes load. Reset clears the full model before each turn. Changes in replies demonstrate state dependence, with no implication of correctness.")
    add('')
    add(f"The compact version uses {frozen['models']['v5-small']['parameters']:,} parameters, {params['parameters']/frozen['models']['v5-small']['parameters']:.1f} times fewer than the full network. It tied on the fresh harder English suite. The reply agreement column measures how many short turns were identical. The extra capacity primarily buys memory. After 110 filler messages, the full version said “{controls[0]['recall_110']}” The compact version said “{controls[1]['recall_110']}”")
    add('')
    contexts = read("context")["rows"]
    mem = read("retention")
    add(f"The same two-hop comparison and its reverse were correct on {sum(x['exact'] is True for x in contexts)}/8 probes padded with a repeated word to 64, 512, 1,536 and 3,072 input tokens. A 3,073-token message was rejected. The longest accepted messages took {contexts[-3]['seconds']:.2f} and {contexts[-2]['seconds']:.2f} seconds under concurrent load. This says little about comprehension of long documents.")
    add('')
    add(f"{sum(r['ok'] for r in mem['probes'][:-1])}/5 selected memory checks passed after {mem['real_filler_turns']} actual filler turns. A separate synthetic check placed one recorded excerpt at row {mem['injected_age_index']+1:,} and recovered it. No complete conversation of that length was tested. The appendix [retention.json](v5_results/retention.json) distinguishes the two.")
    add('')
    add("## Task breakdowns")
    for key in ('stress','svamp','bbh','legacy'):
        split(key.upper()+' category',before[key],after[key])
    split("Expression height or chain length",before["stress"],after["stress"],"depths")
    cats=after['bbh']['categories']
    add(f"BBH had {sum(v['correct']==0 for v in cats.values())} files with zero correct. The spelling variants in SVAMP division labels are preserved as supplied.")
    add('')
    add("## Integrity and implementation checks")
    add('')
    assert all(c["match"] for c in read("rebuild")["results"].values())
    assert read("app")["reasoning_toggle"]
    add(f"Both archives reproduced byte for byte in a temporary folder containing construction source only. Full weights SHA-256 `{weights}`. [Rebuild log](v5_results/rebuild.json). The hidden desktop test checked recall and reset and verified that hiding and reopening one reasoning panel preserved the answer and earlier sections.")
    add('')
    info = read("check")["summary"]
    add(f"In {info['dialogs']} development conversations, dense and conditionally scheduled inference differed on {info['mismatches']}/{info['turns']} turns for replies, two persistent state arrays, history and recall index. Median times were {info['median_dense_ms']:.2f} ms dense and {info['median_sparse_ms']:.2f} ms conditional. The compact schedule check also had {read('compact-check')['summary']['mismatches']} mismatches. This is sampled equivalence. The reference path does not render steps.")
    add('')
    gate = read("gates")
    gpu = read("gpu")
    assert gate["passed"] and gpu["passed"]
    add(f"The AMD Radeon AI PRO R9700 and RX 7900 XT each agreed with a CPU reference on {gate['checks_per_gpu']:,} isolated threshold outputs across {gate['patterns']} random binary inputs. Each also matched {gpu['checks_per_backend']['scores']:,} attention scores, {gpu['checks_per_backend']['winners']} winners, {gpu['checks_per_backend']['projected_bits']:,} readout bits and {gpu['checks_per_backend']['shifted_bits']:,} shift bits on synthetic histories. These are component checks. The shipping chat runs on CPU.")
    add('')
    add("The largest outstanding problems are interpretation across paraphrases, connecting quantities to events, tracking references, broad knowledge and producing useful original replies. A larger memory alone did not fix these failures.")
    Path("V5_RESULTS.md").write_bytes(("\n".join(lines)+"\n").encode("utf8"))
    print("Verified records and wrote V5_RESULTS.md")


if __name__ == "__main__":
    main()

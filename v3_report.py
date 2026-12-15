"""Regenerate the benchmark note entirely from saved runs."""
import json
from pathlib import Path
from v3_freeze import OUT, verify, digest
from v3_identity import NAME as model_name


def read(name, folder=OUT):
    return json.loads((Path(folder)/(name+'.json')).read_text(encoding='utf8'))


def ratio(c,n):
    return f'{c:,}/{n:,} ({100*c/n:.2f}%)'


def score(d):
    return ratio(d["correct"],d.get("n",d.get("total",d.get("count"))))


def main():
    lock=verify()
    lines=[]
    def para(s):
        lines.extend((s,""))
    def table(header,rows):
        def line(items):
            lines.append('| '+' | '.join(str(s).replace('|',r'\|') for s in items)+' |')
        line(header)
        line(['---']*len(header))
        for row in rows:
            line(row)
        lines.append('')
    a,b='listener','v3'
    reason=read('reasoning')['models']
    base=read('baselines')['models']
    old,new=read('regression','voice_results'),read('regression')
    ratings=read('ratings')
    agg=ratings['aggregate']
    controls={k:read('control_'+k)['summary'] for k in ('full','small','reset')}
    gsm=[read(k+'-500m-gsm')['summary'] for k in (a,b)]
    bbh=[read(k+'-500m-bbh') for k in (a,b)]
    assert all(v['total']==6511 and len(d['tasks'])==27 for d in bbh for v in [d['summary']])
    assert all(g['count']==1319 and g['weights_sha256']==lock['sha256']['models/'+g['profile']+'.npz'] for g in gsm)
    assert all(r['match'] for r in read('rebuild')['results'].values())
    assert all(read(k)['passed'] for k in ('gates','gpu'))
    assert all(read(k)['sha256']==digest(OUT/'blind.json') for k in ('rater1','rater2'))
    assert controls['full']['equal_to_full']==96
    para(f'# {model_name} • Evaluation')
    para('**V3 improved formal reasoning while casual conversation remained weak.** It can follow deep chains in restricted language but fails many ordinary rephrasings. There is no basis for calling it the best 500M model. [Run it locally or inspect the math](V3.md).')
    table(['Test','Listener 500M',model_name],[
        ('New reasoning cases',score(reason[a]),score(reason[b])),
        ('GSM8K test',*(score(g) for g in gsm)),
        ('BIG-Bench Hard, pooled',*(score(d['summary']) for d in bbh)),
        ('BIG-Bench Hard, unweighted mean across files',*(f"{d['summary']['macro']:.2%}" for d in bbh)),
        ('Mean chat rating out of 2',*(f"{agg[k]['mean']:.3f}" for k in (a,b))),
        ('Both judges gave full marks',*(ratio(agg[k]['both_responsive'],96) for k in (a,b))),
        ('Earlier primary regression',score(old['primary']),score(new['primary'])),
        ('Earlier supplementary regression',score(old['supplementary']),score(new['supplementary']))])
    para('## Independence and reproducibility')
    para('The new local prompts were authored separately from the model and hashed before scoring. [The manifest](v3_results/freeze.json) pins both versions, compiler and inference inputs, local held-out questions and public test runners. V3 was kept fixed through these evaluations. The earlier regression suites were already known. Public task types were known, and dedicated circuits target their underlying operations. Treat these results as engineering measurements, with no guarantee of prior task blindness.')
    para('No training, distillation, pretrained weights or benchmark-answer lookup was used. A separate source review found no benchmark reader or gold-answer path in inference. The compiler includes handcrafted rules, facts and reply fragments. [The independent rebuild](v3_results/rebuild.json) produced byte-identical small and full archives from 25 source files without the original weights or benchmark files in its working directory. Its Python audit hook blocked common data reads and network operations. These local checks are reproducible evidence, not a secure sandbox or third-party certification.')
    para('Full model SHA-256 is ~'+lock['sha256']['models/v3-500m.npz']+'~.')
    para('## Unfamiliar reasoning and language')
    para('The [120 problems](v3_results/reasoning.json) have 20 examples per category, including multi-turn sessions. Only the final answer counts. Case and trailing sentence punctuation are ignored. Additional explanations, incorrect units and missing answers fail. Depth is an annotation of the problem, independent of observed inference steps.')
    for key,label in [('categories','Category'),('depths','Intended depth')]:
        table([label,'Listener','V3'],[(str(k).replace('_',' '),*(score(reason[m][key][k]) for m in (a,b))) for k in sorted(reason[b][key])])
    para('### Baselines on these same 120 cases')
    table(['System','Final answers correct','Undefined final token IDs'],[(name,score(base[k]),base[k]['undefined_final_ids']) for k,name in [('rules','Rule calculator and one-hop retrieval'),('random_small','Randomized V3 small'),('small','Constructed V3 small')]]+[(model_name,score(reason[b]),0)])
    para('The [baseline script](v3_baselines.py) joins the earlier user messages for the simple rules. The random control scrambles signs of synapses and memory coefficients and resamples thresholds on the 9M circuit, preserving topology, registers and magnitudes of the connections. Invalid decoder IDs count as failures. This is a weak negative control. The previous 500M Listener is the more informative comparison.')
    eff=[1e6*r['correct']/lock['models'][k]['parameters'] for r,k in [(base['small'],'v3-small'),(reason[b],'v3-500m')]]
    para(f"On these 120 items, the small circuit achieved {eff[0]:.3f} correct answers per million counted parameters and the large one {eff[1]:.3f}. This efficiency measure depends on test size. More history slots did not help this short test.")
    para('## How far the circuits generalize')
    stress=read('stress')
    para('An independent [generator](v3_stress.py) created 160 post-freeze prompts, eight per depth and family, before loading the weights. Scores require the entire response to match after case folding and trimming. Expressions use tree height. Chains use the number of links. Deduction trials balance answer polarity and include a distractor. See [every trial](v3_results/stress.json).')
    table(['Family','2','4','8','16','All'],[(k.replace('_',' '),*(str(v['by_depth'][str(d)]['correct'])+'/8' for d in [2,4,8,16]),score(v)) for k,v in stress['tasks'].items()])
    para(f"Result across the selected families was **{score(stress['total'])}**. The age questions shared the same facts. Changing “Who is older, X or Y?” to “Which of X and Y is older?” changed the score from 32/32 to 0/32. An uncertain fallback repeated the names. Simply checking for the right name anywhere in the answer would be misleading.")
    para('A [separate paired test](v3_results/counter.json) changes one number or word, or inserts a negation. Both expected answers must differ. The test permits a specified plural unit in some numeric answers and one terminal period or exclamation mark.')
    table(['Family','Both variants correct','Individual correct','Reply changed'],[(k,ratio(v['both_correct'],v['pairs']),ratio(v['individual_correct'],v['individual_total']),v['changed_reply']) for k,v in read('counter')['summary'].items()])
    para('## Conversation')
    para('Two AI reviewers scored [24 anonymous four-turn conversations](v3_results/blind.json). The authors assigned A and B randomly per dialogue. Each reviewer used 0 for a miss, 1 for a generic or weak response and 2 for natural, meaningful engagement. The replies are fixed and the same user turns are replayed regardless of the response. These are subjective AI ratings on a small sample, with no human panel.')
    table(['Judge','Prefer Listener','Prefer V3','Tie','Listener follow-ups / 2','V3 follow-ups / 2'],[(k,v['preferences'].get(a,0),v['preferences'].get(b,0),v['preferences'].get('tie',0),*(f"{v[m]['followup_mean']:.3f}" for m in (a,b))) for k,v in ratings['details'].items()])
    para(f"Judges agreed on the preferred side or tie in {agg['same_pick']}/24 conversations. Both scored {agg[b]['both_missed']}/96 V3 replies as misses and {agg[a]['both_missed']}/96 for Listener. The small mean decline gives no evidence of better conversation. In D01 a user wanted a short message about a family truck. Both systems saw the word toast and switched to breakfast. [Rating details](v3_results/ratings.json) and [assignment key](v3_results/key.json) are included.")
    dev=read('development')
    para(f"Separate [development logs](v3_results/development.json) cover {len(dev)} scripted dialogues and {sum(map(len,dev))} messages. In one, the model compared a train and a bus, recommended the cheaper bus, explained why and switched to the train for speed. These scripts helped check mechanisms and are excluded from the blind score.")
    para('## Public tests')
    para(f"On the [GSM8K test split](https://github.com/openai/grade-school-math) only raw questions were submitted. A fresh session had to return a number equal to the reference with no prose. V3 gave {gsm[1]['numerical']} numeric replies and {gsm[1]['correct']} correct. Listener gave {gsm[0]['numerical']} numeric replies and {gsm[0]['correct']} correct. The [scoring record](v3_results/v3-500m-gsm.json) retains numeric answers and pass flags.")
    para('For [BIG-Bench Hard](https://github.com/suzgunmirac/BIG-Bench-Hard) every input was sent directly in a reset session with no examples. Only case and whitespace are normalized. There is no answer extraction, special multiple-choice formatting, retry or partial credit. Some failures may reflect the output format. [V3 scores by item](v3_results/v3-500m-bbh.json) use 1 for success, 0 for mismatch and −1 for invalid. The pooled result counts all questions equally.')
    table(['Task file','Listener','V3','Cases'],[(k.replace('_',' '),bbh[0]['tasks'][k]['correct'],v['correct'],v['count']) for k,v in bbh[1]['tasks'].items()])
    para('For context, [Hugging Face’s published instruction-model table](https://huggingface.co/HuggingFaceTB/SmolLM2-360M-Instruct#instruction-model) reports 7.43% and 26.8% on five-shot GSM8K, and 27.3% and 30.7% on three-shot BBH, for SmolLM2-360M-Instruct and Qwen2.5-0.5B-Instruct respectively. The prompts, scoring and parameter conventions differ from this run. Those models were not loaded or tested here. This is insufficient to rank the systems head to head.')
    para('## Earlier suites')
    table(['System','Primary regression'],[(k,score(read(k,'results')['all'])) for k in ['random','rules','core']]+[('Listener',score(old['primary'])),(model_name,score(new['primary']))])
    para('The older random baseline uses the Core graph. Core is the earlier 1,612,874-parameter single-turn model. Its higher score on the primary regression illustrates the cost of routing queries among conversational and formal modules. [All V3 regression cases](v3_results/regression.json) include the model responses and labels.')
    para('## Memory and performance')
    table(['V3 configuration','Load s','Median ms','p95 ms','Replies/s','Peak MiB','Matches full chat'],[(k,f"{v['load_seconds']:.2f}",f"{v['median_ms']:.2f}",f"{v['p95_ms']:.2f}",f"{v['throughput']:.2f}",f"{v['peak_wset']/2**20:.1f}",f"{v['equal_to_full']}/96") for k,v in controls.items()])
    para('Sequential runs on a Ryzen 9 9950X in separate Python processes. The 96 short turns exclude model loading, UI and the subsequent memory probe. The process peak includes loading. Reset mode clears the full model before every turn. Changed responses demonstrate state dependence, without establishing that the changes helped. Longer messages and longer histories cost more time.')
    para('After 110 intervening messages the [full version](v3_results/control_full.json) recalled the made-up definition of kervinox while [small](v3_results/control_small.json) had evicted it. After 128 intervening topic turns the full system passed five substring probes on its name memory, corrected preference, transitive order, nested location and a novel word. [Retention tests](v3_results/retention.json) also verify reset. The oldest-slot test moves a record there directly. A real 13,411-turn session was not tested.')
    limits=read('context')['rows']
    para('The [input boundary check](v3_results/context.json) pads a two-link comparison with one repeated word and reverses the question. Blank or invalid answers get no credit. This probes propagation across filler, with much lower semantic complexity than long prose.')
    table(['Input tokens','Expected','Observed','Seconds'],[(v['tokens'],v['expected'] or 'reject',v['output'],f"{v['seconds']:.3f}") for v in limits])
    g=read('gates')
    para(f"Each of the Radeon AI PRO R9700 and RX 7900 XT passed {g['checks_per_gpu']:,} [isolated threshold comparisons](v3_results/gates.json) over 24 synthetic inputs with zero mismatches. Both also matched [the attention reference](v3_results/gpu.json) for 134,110 scores, 10 winners, 7,680 projected bits and 30,898,944 shifted bits per device. These checks establish numerical agreement on the sampled data. All language inference used the CPU.")
    Path('V3_RESULTS.md').write_text('\n'.join(lines).replace('~',chr(96))+'\n',encoding='utf8')

if __name__=='__main__': main()

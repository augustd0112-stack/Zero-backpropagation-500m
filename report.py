"""Build human-readable tables from saved measurements without executing networks."""
from pathlib import Path
import json
from freeze import digest,NAMES
from evaluate import normalize
from development import cases
from dev_language import checks

def load(key):
    return json.loads(Path('results/'+key+'.json').read_text(encoding='utf8'))

def count(s): return f"{s['correct']}/{s['count']}"
manifest=load('freeze')
systems=list(NAMES)+['random','rules']
data={s:load(s) for s in systems}
extra={s:load('challenge-'+s) for s in ['core','atlas','random','rules']}
for name,run in data.items():
    assert run['lock_sha256']==digest('results/freeze.json')
    assert run['all']['correct']==sum(r['ok'] for r in run['records'])
for run in extra.values(): assert run['sha256']==digest('challenge.py')
dev={normalize(p) for _,p,_ in cases()}|{normalize(p) for _,p,_ in checks()}
seen=set()
for result in [data['core'],extra['core']]:
    questions={normalize(r['prompt']) for r in result['records']}
    assert not questions & (dev|seen) and len(questions)==len(result['records'])
    seen.update(questions)

report=[]
def add(*lines): report.extend(lines)
def table(columns,rows):
    add('','| '+' | '.join(columns)+' |','|'+'---|'*len(columns))
    for row in rows: add('| '+' | '.join(map(str,row))+' |')
    add('')

add('# Neural Lego · Experimental record','',
    '**Core and Atlas each answered 197 of 224 primary questions correctly (87.95%).** Both achieved 192/192 within the specified grammar and 5/32 on broader questions. More graph memory had a measurable effect on long contexts. It did not raise short-question accuracy. No evidence here establishes general conversation or open-domain competence.','',
    '## How the test was separated','',
    'A separate evaluation agent received the target task formats and answer conventions. It generated the primary set without inspecting the model or development cases. Its seed commitment and generator hash were returned before the combined model existed. The implementation and evaluation agents share the same underlying assistant, so this is an internal blind test. These are designed examples, with repeated families and small category sizes, and do not sample real user traffic.','',
    'The six weight archives, compiler, inference code, primary generator and baseline code were hashed before importing the primary cases for scoring. The supplementary set was written separately after implementation to cover additional abilities. Source and archive hashes remain unchanged. The two evaluation sets have no normalized prompt overlap with each other, the integrated development suite or the language checks. Individual vocabulary, operations, grammar families and factual associations are engineering inputs. Factual recall measures access to those associations.','',
    'Exact match ignores case, whitespace differences and trailing question marks, periods and exclamation marks. No semantic judge or partial credit was used. Every answer, including each unsupported response, is retained in [results](results). The primary generator is [holdout.py](holdout.py), and [challenge.py](challenge.py) generates the supplementary set.','',
    '## Primary evaluation','')
table(['System','Parameters','Public dev','In scope','Broader','Overall','Accuracy','Correct per M parameters'],[
    [s, f"{r['params']:,}" if r['params'] else '—',str(283-len(load('dev-'+s)['errors']))+'/283' if s in NAMES else '—',count(r['in_grammar_suite']),count(r['open']),count(r['all']),f"{100*r['all']['accuracy']:.2f}%", f"{r['per_million']:.2f}" if r['per_million'] is not None else '—']
    for s,r in data.items()])
add('The per-million column is the number of exact matches in this fixed set divided by millions of parameters. It favors small specialists, including those that guess “unknown” on unrecognized inputs. It should be read together with raw accuracy, supported tasks and context depth.','',
    'The random control retains Core topology, connection magnitudes and register copies. It independently randomizes synapse signs and draws integer thresholds from −1 through 2, using seed 619837. This demolishes most token codes and is a sanity check only. The rule baseline uses a restricted expression parser with precedence, first differences and direct one-hop text retrieval. It has no inflection engine, fact database or multi-hop search. It is intentionally modest. These results do not establish an advantage over an equivalently engineered software system.','',
    '### Performance by task','')
table(['Primary category','Core','Atlas','Rules','Random'],[[cat]+[count(data[s]['by_category'][cat]) for s in ('core','atlas','rules','random')] for cat in data['core']['by_category']])
add('**Language coherence.** Exact target sentences matched on all 16 language, 8 transformation-composition and 4 grammar-correction questions. The generated families reuse subjects and verbs. The network passed 2 of 6 broader language prompts. These scores measure agreement with short reference strings. No human fluency rating, sustained dialogue or long-form generation was demonstrated.','',
    '**Depth.** The evaluator annotated the number of required operations, links or transformations. A zero can mean no witness. The histogram below covers only the 192 in-scope questions. It does not measure neural layer count.')
depth=data['core']['by_depth']
table(['Depth']+list(depth),[['Correct']+[count(v) for v in depth.values()]])
add('## Supplementary evaluation','',
    'The extra set contains 102 targeted tasks and eight changed phrasings. Core and Atlas each scored 106/110 (96.36%), including 4/8 changed phrasings. The rule baseline got 4/110 and the randomized network 0/110. These probes emphasize implemented features and are reported separately.')
table(['Supplementary category','Core','Atlas','Rules','Random'],[[cat]+[count(extra[s]['by_category'][cat]) for s in ('core','atlas','rules','random')] for cat in extra['core']['by_category']])
add('## Where the network fails','',
    'Among the 27 primary misses, 23 outputs were “unknown”, one was “error” and three were other incorrect responses. The averaging request below activates the progression circuit. The transfer example with packs and losses is interpreted as one quantity event. An accepted prompt can be more misleading than a refusal to answer. There is no calibrated confidence estimate.','')
table(['Prompt','Reference','Actual'],[[r['prompt'],r['expected'],r['actual']] for r in data['core']['records'] if not r['ok'] and (r['actual']!='unknown' or r['category'] in ['open/memory','open/reasoning'])][:10])
add('Additional audit examples outside the score show why natural phrasing matters. A parent question can be parsed as a statement with “who” as its subject. Ownership is stored item first, so a subsequent “she” can bind to the item. The ledger returns 7 for “Ada has 5 books. Ada buys 2 apples. How many books does Ada have?” because it has no separate item dimension. The frozen weights retain these faults.','',
    '## Memory and reasoning scale','',
    'Each nonzero memory size adds physical binding slots, cross-slot equality tests and first-arrival links. The ordered location chain at capacity returned the correct final token in all four full profiles. One extra link evicted the first fact in all four. At the 3,072-token limit, all four kept a fact through empty delimiters and rejected token 3,073. That boundary probe measures input framing. The separate distractor tests carry meaningful clauses. The maximum primary test length was 193 tokens.','')
def capacity(name):
    m=manifest['models'][name]
    checks=load('dev-'+name)['capacity']
    full=next(r for r in checks if r['kind']=='chain' and r['depth']==m['edges'])
    plan=max(r['depth'] for r in checks if r['kind']=='plan' and r['ok'])
    def best(task,key):
        return max(x[key] for x in load('scale-'+name) if x['task']==task and x['correct'])
    return [name,m['edges'],full['tokens'],round(full['ms'],1),plan,best('shuffled proof','depth'),best('cyclic planning','depth'),best('two query turns','edges')]
table(['Model','Stored edges','Full chain tokens','Chain ms','Plain route hops','Shuffled proof hops','Cyclic route hops','Facts across two queries'],[capacity(s) for s in NAMES[2:]])
add('Values are the largest successful probes at the tested sizes. [scaling.py](scaling.py) shuffles implications with a cycle and 12 unrelated edges, adds two looping decoys per route edge and places a second query after intervening facts. Atlas followed 490 implications among 503 edges and planned 64 hops in a 192-edge graph. All models missed the 65-hop route, which exceeds the output bank. These are synthetic probes and reuse fixed patterns. Only the final query in a context is answered.','',
    '## Runtime on this machine','',
    'Windows 11 x64, Ryzen 9 9950X, Python 3.12.10 and NumPy 2.5.1. The single-thread C engine ran locally on the CPU. Each system was loaded in a fresh process, warmed once, then evaluated with batch size one on the primary set. Times include tokenization and decoding. Throughput divides prompts or input tokens by total prediction time. Load time excludes Python startup, weight hash verification and executable extraction. Peak process working set includes Python, evaluation data and loading overhead. Other project tasks ran during some measurements. Treat these as observed timings, not controlled hardware comparisons.','')
def timing(s,r):
    a=r['runtime']
    return [s,round(a['load_seconds']*1000,1),round(a['median_ms'],3),round(a['p95_ms'],3),round(a['prompts_per_second'],2),round(a['input_tokens_per_second']),round(a['process_peak_working_set_bytes']/2**20,1) if a['process_peak_working_set_bytes'] else '—']
table(['System','Load ms','Median ms','p95 ms','Prompts/s','Input tokens/s','Peak MiB'],[timing(s,r) for s,r in data.items()])
add('## Circuit verification','',
    'The native and independent reference interpreters agreed on 320 synthetic clock and latch tapes (83,520 final wire values) and all 400,792 final wires on each of three Core prompts. The reference executed every padding tick with unbounded Python integer sums and copied state. It shares the tokenizer and framing. See [kernel traces](results/kernel.jsonl).','',
    'The component suites passed 5,776 arithmetic checks, 1,320 list checks and 3,422 language checks. Of the latter, 3,265 are lexical self-consistency checks against compiler paradigms. These counts are public development evidence and overlap other checks. The public integrated set includes some of the same language examples.','',
    'Both discrete GPUs tested every threshold row with 24 independently generated binary activation patterns. The CPU reference used 64-bit NumPy segmented sums. A passing row audit checks signed arithmetic with the stored coefficients. It does not establish sequential inference speed, convergence or model quality on a GPU.')
table(['Archive','GPU','Rows','Checks','Mismatches'],[[s,d['board'],f"{g['rows']:,}",f"{g['checks_per_gpu']:,}",d['mismatches']] for s in ('core','atlas') for g in [load('gpu-'+s)] for d in g['devices']])
add('Weights and source hashes are in [freeze.json](results/freeze.json). Raw per-question evidence is in [Core](results/core.json), [Atlas](results/atlas.json), [rules](results/rules.json), [random](results/random.json) and [supplementary Atlas](results/challenge-atlas.json).')
Path('BENCHMARKS.md').write_text('\n'.join(report)+'\n',encoding='utf-8')

"""Regenerate V8_RESULTS.md from the pinned construction and archived metadata.

Reporting is offline. It does not call a model, generator or benchmark loader.
Individual prompts, answer keys and model predictions are never printed.
"""
import json
from pathlib import Path
from statistics import mean

from freeze import digest
from v8_freeze import OUT, verify


MODELS = ('v7-500m', 'v8-500m')
V7 = Path('v7_results')
SUITES = {
    'gsm': 'GSM8K test',
    'svamp': 'SVAMP',
    'bbh': 'BIG-Bench Hard by question',
    'easy': 'Easier English',
    'reasoning': 'Harder English',
    'previous': 'V4 English',
    'regression': 'V3 English',
    'legacy': 'Earlier suites',
    'stress': 'Formal depth checks',
}


def read(name, folder=OUT):
    return json.loads((folder / (name + '.json')).read_bytes())


def fraction(k, n):
    return f'{k:,}/{n:,} ({k / n:.2%})' if n else '—'


def score(row):
    return fraction(row['correct'], row['n'])


def target(k, n):
    assert n == 1319 and 0 <= k <= n
    low = (n * 35 + 99) // 100
    high = (n * 40 + 99) // 100
    assert (low, high) == (462, 528)
    def gap(t):
        return '1 correct answer' if t - k == 1 else f'{t - k} correct answers'
    if k < low:
        return (f'V8 fell short by {gap(low)} for 35% '
                f'and {high - k} for 40%.')
    if k < high:
        return (f'V8 landed in the requested range. Reaching 40% would take '
                f'{high - k} more correct answer' + ('.' if high - k == 1 else 's.'))
    return 'V8 exceeded the top of the requested range.'


def bbhgroups(data):
    # Same family averaging as the V7 report.
    alg = set(('boolean_expressions dyck_languages geometric_shapes logical_deduction '
               'multistep_arithmetic_two navigate object_counting temporal_sequences '
               'tracking_shuffled_objects web_of_lies word_sorting').split())
    families = {}
    for key, row in data['categories'].items():
        family = next((k for k in ('logical_deduction', 'tracking_shuffled_objects')
                       if key.startswith(k)), key)
        families.setdefault(family, []).append(row['correct'] / row['n'])
    assert len(families) == 23 and alg <= set(families)
    return [mean(mean(families[k]) for k in sorted(keys))
            for keys in (families, alg, set(families) - alg)]


def load_results(lock):
    data = {}
    for suite in (*SUITES, 'unseen', 'chat'):
        data[suite] = [read(model + '-' + suite, V7 if i == 0 and suite != 'unseen' else OUT)
                       for i, model in enumerate(MODELS)]
    for suite, pin in [('fresh', 'fresh-freeze'), ('finalblind', 'final-freeze'), ('blind','blind-freeze')]:
        for name, expected in read(pin).items():
            assert digest(name) == expected, name
        runs = read(suite)
        data[suite] = [runs[m] for m in MODELS]

    fixed_sizes = {'gsm': 1319, 'svamp': 1000, 'bbh': 6511, 'chat': 30,
                   'unseen': 196, 'fresh': 200, 'finalblind': 120, 'blind': 200}
    for suite, runs in data.items():
        for model, run in zip(MODELS, runs, strict=True):
            stats, rows = run['summary'], run['cases']
            assert stats['model_sha256'] == lock['sha256'][f'models/{model}.npz']
            assert stats['n'] == len(rows) > 0
            if suite in fixed_sizes:
                assert stats['n'] == fixed_sizes[suite]
            if suite in SUITES or suite in ('unseen', 'chat'):
                assert stats['parameters'] == 500_000_000
            if suite != 'chat':
                assert stats['correct'] == sum(row['ok'] for row in rows)
                if 'categories' in run:
                    for field in ('n', 'correct'):
                        assert stats[field] == sum(v[field] for v in run['categories'].values())
        for i, (left, right) in enumerate(zip(runs[0]['cases'], runs[1]['cases'], strict=True)):
            assert i == left['index'] == right['index']
            assert (left['category'], left['depth']) == (right['category'], right['depth'])
    return data


def main():
    lock = verify()
    baseline = read('freeze', V7)
    oldmodel = baseline['models'][MODELS[0]]
    assert baseline['sha256']['models/v7-500m.npz'] == lock['sha256']['models/v7-500m.npz']
    full, small = (lock['models'][k] for k in ('v8-500m', 'v8-small'))
    data = load_results(lock)
    lines = []

    def para(s):
        lines.extend([s, ''])

    def table(head, rows):
        lines.append('| ' + ' | '.join(head) + ' |')
        lines.append('|---' + '|---:' * (len(head) - 1) + '|')
        for row in rows:
            assert len(row) == len(head)
            lines.append('| ' + ' | '.join(map(str, row)) + ' |')
        lines.append('')

    def paired(suite, label, category=lambda s: True):
        before, after = [[r['ok'] for r in d['cases'] if category(r['category'])]
                         for d in data[suite]]
        pairs = list(zip(before, after, strict=True))
        n = len(pairs)
        assert n
        a, b = sum(before), sum(after)
        return [label, fraction(a, n), fraction(b, n), f'{100 * (b - a) / n:+.2f}',
                pairs.count((False, True)), pairs.count((True, False))]

    para('# Zero-backpropagation-500m V8 evaluation')
    old, new = [d['summary'] for d in data['gsm']]
    para(f"**GSM8K scored {score(old)} for V7 and {score(new)} for V8.** "
         f"{target(new['correct'], new['n'])} The first count at or above 35% is 462/1,319. "
         'The first count at or above 40% is 528/1,319.')
    para('[Architecture and commands](V8.md) · [Frozen inputs](v8_results/freeze.json) · '
         '[Evaluation logs](v8_results/)')
    para('## New independent evaluation')
    para('An independent author wrote [160 new tests](v8_sealed.py) without reading project files or prior evaluations. '
         'The [scoring code](v8_external.py) was fixed before these results were available. '
         'Each test starts a clean session. Only the final answer is scored. '
         'Math requires exact numeric equality. Yes/no and unknown labels must be the first word. '
         'Other expected phrases must occur with word boundaries. '
         'The strict columns require the entire normalized answer to match, with numeric equality for math. '
         'A phrase can also occur in an incorrect reply, so both measures are reported.')
    external=read('external')
    for name,expected in read('external-freeze').items():
        assert digest(name)==expected,name
    for model in MODELS:
        entry=external[model]
        assert entry['model_sha256']==lock['sha256']['models/'+model+'.npz']
        assert len(entry['cases'])==160
        for area,stats in entry['summary'].items():
            cases=[r for r in entry['cases'] if area=='all' or r['category']==area]
            assert stats==dict(correct=sum(c['ok'] for c in cases),exact=sum(c['exact'] for c in cases),n=len(cases))
    table(['Area','V7','V8','Strict V7','Strict V8'],
         [[name.title(), *(fraction(external[m]['summary'][name][k],external[m]['summary'][name]['n'])
                            for k in ('correct','exact') for m in MODELS)]
           for name in ('logic','language','memory','math','all')])
    para('Each area has 40 cases. These are small authored samples, and several problems share a structure. '
         'The [transcripts](v8_results/external.json) contain the unedited replies. No independent item was used to modify V8.')
    para('## Full models')
    headers = ['Suite', 'V7', 'V8', 'Change in points', 'Gained', 'Lost']
    table(headers, [paired(k, v) for k, v in SUITES.items()])
    para('The V7 column uses [archived results](v7_results/). These suites were evaluated previously. '
         'Gained counts V7 errors that V8 corrected. Lost counts V7 successes that V8 missed. '
         'Changes are percentage points computed before rounding.')
    para('The shared [scorer](v5_eval.py) requires a numeric reply of exactly the correct value '
         'for GSM8K and SVAMP. Units and extra text fail. English comparisons normalize case, '
         'whitespace and final punctuation. BBH normalizes case and whitespace. Formal checks ignore case.')
    averages = [bbhgroups(d) for d in data['bbh']]
    table(['BBH family average', 'V7', 'V8'],
          [[label, f'{x:.2%}', f'{y:.2%}'] for label, x, y in
           zip(['All 23', '11 algorithmic families', 'Other 12'], *averages, strict=True)])
    para('The family average first groups variants of logical deduction and tracking shuffled objects, '
         'then weights each family equally. The main table weights each question equally.')

    para('## Math diagnostics')
    wiring = read('paths')
    assert wiring['sha256'] == new['model_sha256']
    misses = []
    for suite in ('gsm', 'svamp'):
        report = wiring[suite]
        run = data[suite][1]
        rows = run['cases']
        for field in ('correct', 'n'):
            assert report[field] == run['summary'][field]
            assert report[field] == sum(v[field] for v in report['chosen'].values())
        split = [report[k] for k in ('miss_with_matching_candidate',
                                     'miss_with_only_wrong_candidates', 'miss_without_candidate')]
        wrong = sum(r['numeric'] and not r['ok'] for r in rows)
        other = sum(not r['numeric'] for r in rows)
        assert wrong + other == sum(split) == len(rows) - report['correct']
        misses.append([SUITES[suite], wrong, other, *split])
    table(['V8 errors', 'Wrong number', 'No numeric reply', 'Matching branch',
           'Only wrong branches', 'No enabled branch'], misses)
    para('The first two columns split misses by the final reply. The last three split the same '
         f"misses by enabled values across {wiring['integer_wires']:,} integer and "
         f"{wiring['hundredth_wires']:,} fixed-point branches. The [diagnostic](v8_paths.py) "
         'records branch addresses during recompilation, checks the archive hash and verifies '
         'every correctness flag against the original run. Only the evaluator compares values '
         'with the reference answer after inference.')
    p = wiring['gsm']
    ceiling = p['correct'] + p['miss_with_matching_candidate']
    para(f"Keeping every current success and crediting every miss with a matching enabled value gives "
         f"**{fraction(ceiling, p['n'])}** on GSM8K. This retrospective limit applies only to selecting "
         "among the measured branch values. It includes accidental matches and both signed and unsigned "
         "interpretations. It excludes other output modules and separate cents fields in two older percentage "
         "operations. It does not measure achievable accuracy or bound future designs.")
    if ceiling < 462:
        para(f'Even under that assumption, reaching 35% would require {462 - ceiling} additional '
             'correct answers beyond the measured alternatives.')

    labels = {'legacy': 'Inherited quantity selector', 'other': 'Outside quantity selector'}
    origins = sorted({k for name in ('gsm', 'svamp') for k in wiring[name]['chosen']})
    table(['V8 selected output', 'GSM8K correct / selected', 'SVAMP correct / selected'],
          [[labels.get(k, k), *(score(wiring[name]['chosen'][k])
                                if k in wiring[name]['chosen'] else '—'
                                for name in ('gsm', 'svamp'))] for k in origins])
    para('Each [selected output](v8_results/paths.json) row covers the questions routed there. '
         'The rows face different problems, so the rates cannot isolate the benefit of any single circuit.')

    para('## Prior independent stories and robustness')
    para('V7 used this same set. A separate agent originally wrote [50 story families](v8_blind.py) without access to the model or test data. '
         'The [evaluation script](v8_independent.py) checks for 200 distinct prompts and exactly four variants per family. '
         'Both models used the same strict numeric scorer. The families are distinct from the development generators by authorship, '
         'although individual arithmetic constructions may overlap. Related variants are correlated.')
    table(headers,[paired('blind', 'V7 comparison stories')])
    table(['Model', 'At least one right', 'All four right'],
        [[label, str(d['summary']['any_templates'])+'/50', str(d['summary']['perfect_templates'])+'/50']
         for label,d in zip(('V7','V8'),data['blind'])])
    for name, expected in read('stability-freeze').items():
        assert digest(name) == expected, name
    variations=read('stability')
    sensitivity=[]
    for label,m,original in zip(('V7','V8'),MODELS,data['blind']):
        run=variations[m]
        assert [v['correct']['plain'] for v in run['cases']] == [r['ok'] for r in original['cases']]
        for field,text in [('intro','Please solve this problem.'), ('irrelevant','This is exercise 731.')]:
            row=run['summary'][field]
            sensitivity.append([label,text,score(row),row['changed'],row['gained'],row['lost']])
    para('The [stability test](v8_stability.py) resets memory and prefixes the same 200 questions with a sentence. '
         'The correct answer stays the same. Changed counts any reply change, even if both replies are wrong. '
         'Gained and lost compare each model to its own unmodified answers. These variants add no new independent problems.')
    table(['Model', 'Prefix', 'Correct', 'Changed', 'Gained', 'Lost'],sensitivity)
    para('## Repeated transfer checks')
    para('All three generators were used in V7. Their related variants are correlated. '
         'These are repeat checks, with no claim of blind generalization. '
         'The [196-item set](v8_unseen.py) includes 176 math items and 20 other tasks. '
         'The [200-item set](v8_fresh.py) and [120-item set](v8_finalblind.py) each '
         'generate four variants per story structure.')
    for run in data['unseen']:
        assert sum(r['category'].startswith('math-') for r in run['cases']) == 176
    table(headers, [
        paired('unseen', '196 set · all'),
        paired('unseen', '196 set · math', lambda k: k.startswith('math-')),
        paired('unseen', '196 set · other', lambda k: not k.startswith('math-')),
        paired('fresh', '200 set · all'),
        paired('finalblind', '120 set · all'),
        *[paired('finalblind', '120 set · ' + k, lambda s: s.startswith(k + '-'))
          for k in ('inventory', 'units', 'mixed')]])
    table(['Story structures', 'V7 with ≥1 right', 'V8 with ≥1 right', 'V7 with all 4', 'V8 with all 4'],
          [[f'{n} structures', *(str(d['summary'][key]) + f'/{n}'
             for key in ('any_templates', 'perfect_templates') for d in data[series])]
           for n, series in [(50, 'fresh'), (30, 'finalblind')]])
    def depth_groups(run):
        groups = {}
        for row in run['cases']:
            if not row['category'].startswith('math-'):
                continue
            groups.setdefault(row['depth'], []).append(row['ok'])
        return groups
    depths = [depth_groups(run) for run in data['unseen']]
    table(['Assigned steps in 176 math items', 'V7', 'V8'],
          [[level, *(fraction(sum(g[level]), len(g[level])) for g in depths)]
           for level in sorted(depths[0], key=int)])
    para('The generator assigns the step count. A displayed equation can also be a unit conversion '
         'or a verification step, so the number of equation lines cannot establish reasoning depth.')
    controls = read('baselines')
    table(['Control on 196 items', 'Math', 'Other', 'Missing reply'],
          [[label, score(s['math']), score(s['other']), s['math']['invalid'] + s['other']['invalid']]
           for key, label in [('rules', 'Software rules'), ('compact', 'Compact V8'),
                              ('random_compact', 'Randomized compact V8')]
           for s in [controls[key]['summary']]])
    para(f"The [controls](v8_baselines.py) include a simple rule engine and dense execution of "
         f"the {small['parameters']:,}-coefficient compact version. The randomized control alters "
         'weights and thresholds while preserving topology. Missing replies count as failures.')

    para('## Development and targeted checks')
    para('These prompts were written while developing the circuits. They test supported constructions directly. '
         'The conversation, logic and language additions use a case-insensitive whole-phrase check for the final answer. '
         'Numeric replies are compared by value. Development pass rates can be much higher than independent scores.')
    dev = read('development')
    table(['Development group', 'V7', 'V8'], [[key, *(score(dev[m]['summary'][key]) for m in MODELS)]
          for key in sorted(dev[MODELS[1]]['summary'])])
    props = read('properties')['results']
    def probe_result(model, key):
        run = props[model]
        scores = [row['ok'] for row in run['cases'] if row['category'] == key]
        assert scores and sum(scores) == run['summary'][key]
        return fraction(sum(scores), len(scores))
    table(['Targeted probe', 'V7', 'V8'], [[key, *(probe_result(m, key) for m in MODELS)]
          for key in sorted(props[MODELS[1]]['summary'])])
    test = read('checks')['summary']
    para(f"These exercises test specific constructions. On the separate [arithmetic checks](v8_witness_check.py), "
         f"V8 scored {score(test)}. The checker supported {test['supported']}/{test['n']} replies including "
         f"error handling. It examined {test['equations']} equations and found {test['invalid_chains']} chains "
         "with invalid arithmetic. An exact calculation can still use the wrong equation.")

    para('## Dialogue and memory')
    topics = read('topics')['summary']
    identical = sum(a['replies'] == b['replies']
                    for a, b in zip(data['chat'][0]['cases'], data['chat'][1]['cases'], strict=True))
    para(f"V8 matched V7 on {topics['equal']}/{topics['turns']} replies and "
         f"{topics['identical_conversations']}/{topics['topics']} complete conversations in the "
         f"[topic catalog](v8_results/topics.json). It also matched {identical} of "
         f"{data['chat'][1]['summary']['n']} [unscored chat transcripts](v8_results/v8-500m-chat.json). "
         "Matching wording measures preservation. It cannot establish open-ended chat quality.")
    ctx = read('context')['rows']
    accepted = [r for r in ctx if r['accepted']]
    assert any(r['tokens'] == 8193 and not r['accepted'] for r in ctx)
    ret = read('retention')
    probes = ret['probes']
    para(f"The [context check](v8_results/context.json) passed {sum(r['exact'] for r in accepted)}/{len(accepted)} "
         f"accepted probes through {max(r['tokens'] for r in accepted):,} tokens in one message. "
         f"The engine rejected 8,193 tokens. Replies are limited to {full['output_slots']} tokens. "
         f"V8 passed {sum(r['ok'] for r in probes)}/{len(probes)} [retention checks](v8_results/retention.json), "
         f"including a run with {ret['real_filler_turns']} filler turns and an injected oldest-slot probe. "
         'Stored excerpts do not guarantee recall across conversations of that length.')

    para('## Resources and reproducibility')
    def breakdown(m):
        att = m['sections']['turn_attention_and_registers']
        parts = [m['synapses'], m['neurons'], m['registers'], att]
        assert sum(parts) == m['parameters'] == 500_000_000
        return parts + [m['parameters'], m['turns'], m['history_words']]
    table(['Physical count', 'V7', 'V8'],
          [[label, f'{a:,}', f'{b:,}'] for label, a, b in
           zip(['Synapses', 'Thresholds', 'Register links', 'Attention, copying and shifting',
                'Total coefficients', 'Excerpt slots', 'Excerpt word capacity'],
               breakdown(oldmodel), breakdown(full), strict=True)])
    para(f"The full V8 weights occupy {full['archive_bytes'] / 2**20:.1f} MiB. V8 scored "
         f"{new['correct'] * 1e8 / full['parameters']:.1f} correct GSM8K answers per 100 million physical "
         "coefficients. The count includes repeated memory wiring.")
    table(['V8 suite', 'Workers', 'Load (s)', 'Run (s)', 'Questions/s', 'Peak MiB'],
          [[SUITES[k], s['workers'], f"{s['load_seconds']:.2f}", f"{s['seconds']:.2f}",
            f"{s['n'] / s['seconds']:.1f}", f"{s['peak_bytes'] / 2**20:.1f}"]
           for k in ('gsm', 'svamp', 'bbh') for s in [data[k][1]['summary']]])
    table(['Executor check', 'Turns', 'Mismatches', 'Sparse median ms', 'Dense median ms'],
          [[label, s['turns'], s['mismatches'], f"{s['median_sparse_ms']:.1f}", f"{s['median_dense_ms']:.1f}"]
           for label, k in [('Full', 'check'), ('Compact', 'check-compact')] for s in [read(k)['summary']]])
    para('These evaluation jobs ran the frozen CPU reference. The [R9700 tests](v8_results/RADEON.md) '
         'compare the separate accelerated executor using identical V8 weights. The large suite runs overlapped, '
         'and a two-logical-processor affinity limit was applied partway through BBH. Worker count is the number '
         'of software threads. These timings cannot establish a speed difference between model versions.')
    para('Timings include concurrent CPU workloads. Peaks are process working-set high-water marks and may '
         'include previous suites. Throughput excludes loading. The executor check compares two ways of '
         'running the same weights. Run `py -3.12 -B v8_report.py` to regenerate this report offline.')
    for model in MODELS:
        para(f"`{model}.npz` SHA-256 is `{lock['sha256'][f'models/{model}.npz']}`.")
    Path('V8_RESULTS.md').write_bytes(('\n'.join(lines)).encode('utf8'))


if __name__ == '__main__':
    main()


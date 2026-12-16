"""Recreate the V6 evaluation report from archived logs without accessing any test set."""
import json
from pathlib import Path
from statistics import mean

from v6_freeze import OUT, verify


def read(name, folder=OUT):
    return json.loads((folder / (name + '.json')).read_bytes())


def score(s):
    return f"{s['correct']:,}/{s['n']:,} ({s['correct']/s['n']:.2%})"


def bbhgroups(data):
    # Same 23-family averaging and 11-family subset as V5.
    alg = set(('boolean_expressions dyck_languages geometric_shapes logical_deduction '
               'multistep_arithmetic_two navigate object_counting temporal_sequences '
               'tracking_shuffled_objects web_of_lies word_sorting').split())
    families = {}
    for key, s in data['categories'].items():
        family = next((k for k in ['logical_deduction', 'tracking_shuffled_objects']
                       if key.startswith(k)), key)
        families.setdefault(family, []).append(s['correct'] / s['n'])
    assert len(families) == 23 and alg <= set(families)
    return [mean(mean(families[k]) for k in sorted(keys))
            for keys in (families, alg, set(families) - alg)]


def main():
    lock = verify()
    full, small = (lock['models'][k] for k in ('v6-500m', 'v6-small'))
    names = {'gsm': 'GSM8K test', 'svamp': 'SVAMP', 'bbh': 'BIG-Bench Hard by question',
             'easy': 'V5 easier English', 'reasoning': 'V5 harder English',
             'previous': 'V4 English', 'regression': 'V3 English',
             'legacy': 'Earlier suites', 'stress': 'Formal depth checks'}
    models = ('v5-500m', 'v6-500m')

    def load(model, suite):
        folder = Path('v5_results') if model == models[0] and suite != 'unseen' else OUT
        d = read(model + '-' + suite, folder)
        s, cases = d['summary'], d['cases']
        assert s['model_sha256'] == lock['sha256'][f'models/{model}.npz']
        assert len(cases) == s['n'] and s['parameters'] == 500_000_000
        if suite != 'chat':
            assert s['correct'] == sum(r['ok'] for r in cases)
            assert s['correct'] == sum(c['correct'] for c in d['categories'].values())
        return d

    data = {}
    for suite in [*names, 'unseen', 'chat']:
        a, b = data[suite] = [load(m, suite) for m in models]
        for i, (x, y) in enumerate(zip(a['cases'], b['cases'], strict=True)):
            assert i == x['index'] == y['index']
            assert (x['category'], x['depth']) == (y['category'], y['depth'])

    def paired(suite, label, predicate=lambda r: True):
        before, after = [[r['ok'] for r in d['cases'] if predicate(r)] for d in data[suite]]
        pairs = list(zip(before, after, strict=True))
        n = len(pairs)
        left, right = [score(dict(n=n, correct=sum(row))) for row in (before, after)]
        return [label, left, right, f'{100*(sum(after)-sum(before))/n:+.2f}',
                pairs.count((False, True)), pairs.count((True, False))]

    lines = []

    def para(s):
        lines.extend([s, ''])

    def table(head, rows):
        lines.append('| ' + ' | '.join(head) + ' |')
        lines.append('|---' + '|---:'*(len(head)-1) + '|')
        for row in rows:
            lines.append('| ' + ' | '.join(map(str, row)) + ' |')
        lines.append('')

    para('# Zero-backpropagation-500m V6 evaluation')
    old, new = [d['summary'] for d in data['gsm']]
    assert old['n'] == new['n'] == 1319
    gap = 528 - new['correct']
    result = f'It fell {gap} correct answers short.' if gap > 0 else 'It met the target.'
    para(f"**GSM8K went from {score(old)} to {score(new)}.** The 40% target requires "
         f"528 correct answers. {result} See the [architecture and commands](V6.md), "
         "[frozen input hashes](v6_results/freeze.json) and [evaluation logs](v6_results/).")
    para('## Full models')
    earlier=read('experiments')
    table(['Architecture','GSM8K','SVAMP','BBH','Earlier suites'],[
          [name,*(score(result[k]) for k in ['gsm','svamp','bbh','legacy'])]
          for name,result in [
              ('V5', {k:p[0]['summary'] for k,p in data.items()}),
              ('V6 build 1',earlier[0]['scores']),
              ('V6 build 2',earlier[1]['scores']),
              ('V6 build 3',earlier[2]['scores']),
              ('V6 build 4',{k:p[1]['summary'] for k,p in data.items()})]])
    para('All five models use 500 million physical coefficients. The first V6 build expanded '
         'English arithmetic, share and rate calculations, and the concept hierarchy. The second '
         'added comparison graphs, financial and partition circuits, and unit tracking. The third '
         'added type matching for receipts, scheduling and fractional conversions. The fourth adds ordered transaction ledgers and dimensional conversion. The [earlier '
         'summaries](v6_results/experiments.json) identify the three previous V6 archives by digest. '
         'Repeated public scores informed the direction of work. They are unsuitable as blind estimates.')
    headers = ['Suite', 'V5', 'V6', 'Change in points', 'Gained', 'Lost']
    table(headers, [paired(k, v) for k, v in names.items()])
    para('Gained and lost count individual questions that changed from wrong to right or from right to wrong. '
         'The public and inherited suites are repeat evaluations. V5 comes from its archived run. '
         'Each row uses the same inputs and scoring convention for both models. '
         'A higher total can hide regressions. Scores across suites are kept separate.')
    para('The [V5 scorer](v5_eval.py) requires an entirely numeric reply with the exact value on GSM8K and SVAMP. '
         'Units and extra text fail. The English tests normalize capitalization, spacing and final punctuation. '
         'BBH normalizes case and whitespace. Formal checks ignore case. Calculation traces are scored separately.')
    metrics = []
    for k in ('gsm', 'svamp'):
        rows = data[k][1]['cases']
        wrong = sum(r['numeric'] and not r['ok'] for r in rows)
        other = sum(not r['numeric'] for r in rows)
        assert wrong + other + data[k][1]['summary']['correct'] == len(rows)
        multi = [r for r in rows if r['equations'] >= 2]
        metrics.append([names[k], wrong, other, len(multi), sum(r['ok'] for r in multi)])
    table(['V6', 'Wrong number', 'No numeric reply', '2+ equation lines', 'Correct among these'], metrics)
    para('A valid arithmetic step can follow an incorrect interpretation of the story. The number of displayed '
         'equations can include unit conversions and checks, so it cannot establish reasoning depth.')
    averages = [bbhgroups(d) for d in data['bbh']]
    table(['BBH family average', 'V5', 'V6'],
          [[label, f'{x:.2%}', f'{y:.2%}'] for label, x, y in
           zip(['All 23', '11 algorithmic families', 'Other 12'], *averages)])
    para('The BBH family score first averages the variants of logical deduction and tracking shuffled objects. '
         'It then gives each family equal weight. The main table gives each question equal weight.')
    para('## Transfer and controls')
    from freeze import digest
    blind=read('finalblind')
    for name,h in read('final-freeze').items():
        assert digest(name)==h
    data['finalblind']=[blind[m] for m in models]
    for model, d in zip(models,data['finalblind']):
        assert d['summary']['model_sha256']==lock['sha256'][f'models/{model}.npz']
        assert len(d['cases'])==d['summary']['n']==120
        assert d['summary']['correct']==sum(r['ok'] for r in d['cases'])
    para('The [fourth build test](v6_finalblind.py) was created by an agent with no access to the model, '
         'test prompts or scores after this model revision was fixed. It deliberately emphasizes '
         'inventory and units. Each family has four related variants. Labels and scores were kept '
         'out of model construction. This targeted test has a different distribution from GSM8K.')
    table(headers, [paired('finalblind', 'All 120')] +
          [paired('finalblind',k.title(),lambda row:row['category'].startswith(k+'-')) for k in ['inventory','units','mixed']])
    fresh=read('fresh')
    pins=read('fresh-freeze')
    for name,h in pins.items():
        assert digest(name)==h
    data['fresh']=[fresh[m] for m in models]
    for model, d in zip(models,data['fresh']):
        assert d['summary']['model_sha256']==lock['sha256'][f'models/{model}.npz']
        assert len(d['cases'])==d['summary']['n']==200
        assert d['summary']['correct']==sum(r['ok'] for r in d['cases'])
    para('A separate agent wrote a [second transfer suite](v6_fresh.py) after the third compiler revision was complete. '
         'It received no prior questions, model source or measurements. We pinned the generator and both '
         'model hashes before scoring. This fourth run reuses the suite. Each of 50 story structures has four numerical variants. '
         'The four variants are correlated. The set is small and its difficulty may differ from GSM8K.')
    table(headers,[paired('fresh','Second transfer set')])
    table(['Template coverage','V5','V6'],
          [[label,*(str(d['summary'][key])+'/50' for d in data['fresh'])]
           for key,label in [('any_templates','At least one variant right'),('perfect_templates','All four right')]])
    para('A separate author generated the transfer set. It was held out for the first V6 freeze only. '
         'Later builds reuse this set. The 176 math questions share 44 templates, each with four variants. '
         'The other 20 items cover knowledge, vocabulary, logic and memory. Treat these as correlated probes.')
    table(headers, [paired('unseen', k, lambda r: r['category'].startswith('math-') == math)
                    for k, math in [('Transfer math', True), ('Other transfer', False)]])
    table(['Assigned math depth', 'V5', 'V6'],
          [[depth, *(score(d['depths'][depth]) for d in data['unseen'])]
           for depth in sorted(data['unseen'][1]['depths'], key=int) if int(depth)])
    controls = read('baselines')
    table(['Transfer control', 'Math', 'Other', 'Missing or invalid'],
          [[label, score(s['math']), score(s['other']), s['math']['invalid'] + s['other']['invalid']]
           for key, label in [('rules', 'Simple software rules'), ('compact', 'Compact V6'),
                              ('random_compact', 'Randomized compact V6')]
           for s in [controls[key]['summary']]])
    para(f"The [controls](v6_baselines.py) include a single-operation heuristic with basic retrieval "
         f"and a dense execution of the {small['parameters']:,}-coefficient compact build. "
         "The randomized control changes signs and gate thresholds while preserving topology. Invalid outputs count as failures.")
    para('## Where the math fails')
    wiring=read('paths')
    assert wiring['sha256']==new['model_sha256']
    para(f"The [diagnostic](v6_paths.py) identified {wiring['integer_wires']:,} integer and "
         f"{wiring['hundredth_wires']:,} fixed-point input branches of the quantity selector. "
         "It recovered their addresses by observing a compilation that produced exactly the same archive hash. "
         "For each question, the network made its normal prediction first. Only the evaluator compared "
         "the enabled quantities in that pass against the label. The diagnostic stores counts only.")
    table(['V6 misses','Matching alternative','Only wrong alternatives','No active quantity'],
          [[label,*(wiring[key][col] for col in ['miss_with_matching_candidate',
           'miss_with_only_wrong_candidates','miss_without_candidate'])]
           for key,label in [('gsm','GSM8K'),('svamp','SVAMP')]])
    p=wiring['gsm']
    assert p['n']==new['n'] and p['correct']==new['correct']
    assert p['correct']+p['miss_with_matching_candidate']+p['miss_without_candidate']+p['miss_with_only_wrong_candidates']==p['n']
    ceiling=p['correct']+p['miss_with_matching_candidate']
    para(f"Even if all current successes were kept and every available matching quantity were selected, "
         f"the count would be at most {ceiling}/{p['n']} ({ceiling/p['n']:.2%}) on this run. "
         "This is a retrospective limit for choosing among those already enabled candidate values only. "
         "It excludes other modules and separate cent fields of two older percentage operations. It counts accidental matches, disregards output priority and allows either "
         "signed or unsigned interpretation of the same 32 bits. It is neither a measured model score "
         "nor a bound on different circuits or future designs. See the [aggregate counts](v6_results/paths.json).")
    if ceiling<528:
        para(f"Reaching 40% would still require {528-ceiling} additional correct answers beyond this "
             "limit. The missing capability is generating the right quantity relationships from new wording. "
             "For example, in the third build before the [current checks](v6_results/examples.json), distributing six items "
             "per neighbor from an initial stock of 97 produced 97 × 6 − 7 instead of 97 − 6 × 7.")
    para('## Development and targeted checks')
    dev = read('development')
    table(['Development group', 'V5', 'V6'], [[key, *(score(dev[m]['summary'][key]) for m in models)]
          for key in sorted(dev[models[1]]['summary'])])
    props = read('properties')['results']
    table(['Targeted probe', 'V5', 'V6'], [[key, *(str(props[m]['summary'][key]) + '/40' for m in models)]
          for key in sorted(props[models[1]]['summary'])])
    test = read('checks')['summary']
    para(f"These exercises target particular constructions. Their scores do not estimate open-ended accuracy. "
         f"On the separate [arithmetic checks](v6_witness_check.py), V6 scored {score(test)}. "
         f"The trace checker supported {test['supported']}/{test['n']} replies including error handling. "
         f"It examined {test['equations']} equations and found {test['invalid_chains']} chains with invalid arithmetic.")
    para('## Dialogue and memory')
    topics = read('topics')['summary']
    para(f"On the authored topic catalog, V6 matched V5 on {topics['equal']}/{topics['turns']} replies "
         f"and {topics['identical_conversations']}/{topics['topics']} whole conversations. "
         f"The [chat log](v6_results/v6-500m-chat.json) has {data['chat'][1]['summary']['n']} unscored sessions. "
         f"V6 matched the full V5 transcript on {sum(a['replies']==b['replies'] for a,b in zip(data['chat'][0]['cases'],data['chat'][1]['cases']))} of them. "
         "Matching wording measures preservation. Open-ended dialogue quality and broad factual accuracy remain unverified.")
    ctx = read('context')['rows']
    accepted = [r for r in ctx if r['accepted']]
    assert any(r['tokens'] == 3073 and not r['accepted'] for r in ctx)
    ret = read('retention')
    probes = ret['probes']
    para(f"The [context check](v6_results/context.json) passed {sum(r['exact'] for r in accepted)}/{len(accepted)} "
         f"accepted probes through {max(r['tokens'] for r in accepted):,} tokens in one message. "
         f"The engine rejected 3,073 tokens. The answer limit is {full['output_slots']} tokens. "
         f"V6 passed {sum(r['ok'] for r in probes)}/{len(probes)} [retention checks](v6_results/retention.json). "
         f"These include {ret['real_filler_turns']} filler turns and a separate injected oldest-slot probe. "
         f"The {full['turns']:,} excerpt slots do not establish reliable recall across that many real exchanges.")
    para('## Cost and reproducibility')
    att = full['sections']['turn_attention_and_registers']
    assert full['synapses'] + full['neurons'] + full['registers'] + att == full['parameters']
    para(f"The full model counts {full['synapses']:,} synapses, {full['neurons']:,} thresholds, "
         f"{full['registers']:,} register links and {att:,} attention, copying and shifting coefficients. "
         f"Total physical coefficients are **{full['parameters']:,}**. The archive is {full['archive_bytes']/2**20:.1f} MiB. "
         f"On GSM8K this gives {new['correct']*1e8/full['parameters']:.1f} correct answers per 100 million "
         "physical coefficients. This accounting includes repeated memory wiring.")
    table(['V6 suite', 'Workers', 'Load (s)', 'Run (s)', 'Questions/s', 'Peak MiB'],
          [[names[k], s['workers'], f"{s['load_seconds']:.2f}", f"{s['seconds']:.2f}",
            f"{s['n']/s['seconds']:.1f}", f"{s['peak_bytes']/2**20:.1f}"]
           for k in ('gsm', 'svamp', 'bbh') for s in [data[k][1]['summary']]])
    table(['Executor check', 'Turns', 'Mismatches', 'Sparse median ms', 'Dense median ms'],
          [[label, s['turns'], s['mismatches'], f"{s['median_sparse_ms']:.1f}", f"{s['median_dense_ms']:.1f}"]
           for label, k in [('Full', 'check'), ('Compact', 'check-compact')] for s in [read(k)['summary']]])
    para('These CPU timings include concurrent workloads. Peaks are process working-set high-water marks and '
         'may include previous suites. Throughput excludes model loading. The executor check compares two '
         'ways of running the same weights. Regenerate this report offline with `py -3.12 -B v6_report.py`.')
    para('Full V6 archive SHA-256 is `' + lock['sha256']['models/v6-500m.npz'] + '`.')
    Path('V6_RESULTS.md').write_bytes(('\n'.join(lines)).encode('utf8'))


if __name__ == '__main__':
    main()

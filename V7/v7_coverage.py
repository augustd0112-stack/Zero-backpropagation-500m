"""Post-freeze descriptive statistics only. No compiler, inference or scoring."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import re

from v5_eval import prepare


ROOT = Path(__file__).resolve().parent
DATASETS = {
    'gsm': ('GSM8K', 'gsm8k-public-test.jsonl'),
    'svamp': ('SVAMP', 'svamp-public.json'),
}

# Count signs and currency symbols as decoration, comma groups and decimals
# as one literal, and the two sides of a slash as independent numbers.
NUMBER = re.compile(r'(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?|\.\d+')
FEATURES = {
    'Percent': r'%|\bpercent(?:age)?s?\b',
    'Fraction': (r'\d\s*/\s*\d|\b(?:half|halves|quarters?|thirds?|fourths?|fifths?|'
                 r'sixths?|sevenths?|eighths?|ninths?|tenths?)\b'),
    'Money': r'[$£€¢]|\b(?:dollars?|cents?|euros?|penn(?:y|ies)|bucks?)\b',
    'Rate': (r'\b(?:each|every|per|apiece|daily|weekly|monthly|annually|hourly|'
             r'yearly|mph|kph|kmh|an hour|a (?:day|week|month|year|minute))\b'),
    'Multiples': r'\b(?:times|twice|double[ds]?|triple[ds]?|thrice)\b',
    'Comparison': r'\b(?:more|fewer|less|than|difference|longer|shorter|older|younger)\b',
    'Remainder': r'\b(?:left|leftovers?|remaining|remain(?:s|ed)?|rest|remainder|still)\b',
    'Decimal': r'(?:\d|\s|^)\.\d',
}
PATTERNS = [(name, re.compile(pattern, re.I)) for name, pattern in FEATURES.items()]


def archived(version, suite):
    folder = ROOT / f'{version}_results'
    lock = json.loads((folder/'freeze.json').read_bytes())
    report = json.loads((folder/f'{version}-500m-{suite}.json').read_bytes())
    cases = report['cases']
    info = report['summary']
    if info['model_sha256'] != lock['sha256'][f'models/{version}-500m.npz']:
        raise ValueError('Archived model digest differs from freeze')
    if (info['n'] != len(cases) or info['correct'] != sum(r['ok'] for r in cases)
            or any(r['index'] != i for i, r in enumerate(cases))):
        raise ValueError('Unexpected archive counts or row order')
    return cases


def percent(count, n):
    return f'{count/n:.2%}' if n else '—'


def table(rows, label, groups):
    rows += [
        f'| {label} | N | V6 correct | V7 correct | V7 accuracy | Gained | Lost | Misses | Wrong number | No number | 2+ lines | Correct with 2+ |',
        '|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|',
    ]
    for name, g in groups:
        row = [name, g['n'], g['v6'], g['v7'], percent(g['v7'],g['n']),
               g['gained'], g['lost'], g['n']-g['v7'], g['wrong'], g['absent'],
               g['multi'], g['multi_ok']]
        rows.append('| ' + ' | '.join(map(str,row)) + ' |')
    rows.append('')


def section(suite, lines):
    name, filename = DATASETS[suite]
    if not (ROOT/'build'/filename).is_file():
        raise FileNotFoundError(f'Missing verified evaluation cache build/{filename}')
    old, new = (archived(v, suite) for v in ('v6','v7'))
    totals = Counter()
    counts = defaultdict(Counter)
    buckets = {label:Counter() for label in FEATURES}
    buckets['No cue above'] = Counter()
    traces = [Counter() for _ in range(3)]
    for item, previous, current in zip(prepare(suite), old, new, strict=True):
        if item[0] != previous['category'] or item[0] != current['category'] or len(item[1]) != 1:
            raise ValueError('Suite and archived categories differ')
        if current['ok'] and not current['numeric']:
            raise ValueError('Scored correct without a numeric answer')
        text = item[1][0]
        literal_count = len(NUMBER.findall(text))
        features = [k for k,rx in PATTERNS if rx.search(text)]
        n = min(2, current['equations'])
        metrics = dict(n=1, v6=previous['ok'], v7=current['ok'],
                       gained=current['ok'] and not previous['ok'],
                       lost=previous['ok'] and not current['ok'],
                       wrong=current['numeric'] and not current['ok'],
                       absent=not current['numeric'], multi=n==2,
                       multi_ok=current['ok'] and n==2)
        metrics = {name:int(value) for name,value in metrics.items()}
        totals.update(metrics)
        counts[literal_count].update(metrics)
        traces[n].update(metrics)
        for label in features or ['No cue above']:
            buckets[label].update(metrics)
    g = totals
    errors = g['n']-g['v7']
    worst = max(sorted(counts), key=lambda k: counts[k]['n']-counts[k]['v7'])
    w = counts[worst]
    lines += [
        f'## {name}',
        '',
        f"V6 answered {g['v6']}/{g['n']} correctly ({percent(g['v6'],g['n'])}). "
        f"V7 answered {g['v7']}/{g['n']} correctly ({percent(g['v7'],g['n'])}). "
        f"V7 gained {g['gained']} answers and lost {g['lost']}. "
        f"Of {errors} misses, {g['wrong']} ({percent(g['wrong'],errors)}) were incorrect numeric answers "
        f"and {g['absent']} lacked a numeric answer. The largest number of misses occurred among "
        f"questions with {worst} numeric literals ({w['n']-w['v7']} misses in {w['n']} questions).",
        '',
        f"V7 emitted two or more equation lines on {g['multi']}/{g['n']} questions. "
        f"It got {g['multi_ok']} of these right ({percent(g['multi_ok'],g['multi'])}) "
        f"and {g['multi']-g['multi_ok']} wrong.",
        '',
        '### Explicit numbers',
        '',
    ]
    table(lines,'Literals',[*sorted(counts.items()),('All',g)])
    lines += ['### Overlapping language cues','']
    table(lines,'Cue',buckets.items())
    lines += ['### V7 equation display','',
              '| Lines | N | Correct | Accuracy | Wrong number | No number |',
              '|---|---:|---:|---:|---:|---:|']
    for label,t in zip(['0','1','2+'],traces):
        lines.append(f"| {label} | {t['n']} | {t['v7']} | {percent(t['v7'],t['n'])} | {t['wrong']} | {t['absent']} |")
    lines.append('')


def main():
    if Path.cwd().resolve() != ROOT:
        raise RuntimeError('Run the diagnostic from the project root')
    lines = [
        '# V7 word problem coverage',
        '',
        'This post-freeze analysis pairs the full V6 and V7 archives by question index. '
        'Gained means V7 alone got the question right. Lost means V6 alone got it right. '
        'Each V7 miss falls into one of two groups. Wrong number means the full reply '
        'was numeric. No number includes text, empty replies and errors.',
        '',
        'The count of numeric literals ignores spelled-out numbers. A grouped thousands value '
        'or decimal counts once. A written numeric fraction counts twice. The language cues '
        'overlap. They describe wording and can be ambiguous. For instance, an ordinal can '
        'trigger the fraction cue. Counts of literals and cues cannot establish which '
        'operations a problem requires or why an answer failed.',
        '',
        'The evaluator counts displayed V7 lines containing an equals sign surrounded by spaces. '
        'Several lines can come from scaling a currency amount or checking a result. '
        'A high count does not establish independent reasoning steps or a valid derivation. '
        'Only V7 counters are shown here. Treat small subgroups as descriptive only.',
        '',
    ]
    for suite in DATASETS:
        section(suite,lines)
    lines += ['## Reproduction','',
              'Run `py -3.12 -B v7_coverage.py` from the project root after both suites have been cached. '
              'The [diagnostic](../v7_coverage.py) uses [V5 loading and checksum checks](../v5_eval.py) '
              'and the stored correctness flags in [V6](../v6_results/) and [V7](./). '
              'The model hashes in the result files must match their respective freeze records. '
              'This analysis leaves the compiler, weights and scores unchanged.', '']
    (ROOT/'v7_results'/'COVERAGE.md').write_text('\n'.join(lines),encoding='utf8',newline='\n')


if __name__ == '__main__':
    main()

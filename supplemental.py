"""Supplementary probes authored after construction. No weight changes allowed."""
from collections import defaultdict
from pathlib import Path
import json
from freeze import digest
from engine import Network
from baselines import rules,random_network
from evaluate import stats,normalize

def main():
    src=digest('challenge.py')
    assert src=='b86b0975456283651ab085eb0c3420a272ca6e848d7eac6fe2a041336238821e'
    manifest=json.loads(Path('results/freeze.json').read_text())
    for file,h in manifest['sha256'].items(): assert digest(file)==h
    from challenge import cases
    from holdout import cases as old
    first=list(cases())
    assert not {p for _,p,*_ in first} & {p for _,p,*_ in old()}
    for name in ('rules','random','core','atlas'):
        if name=='rules': predict=rules
        else:
            profile='core' if name=='random' else name
            file=f'models/{profile}.npz'
            assert digest(file)==manifest['models'][profile]['sha256']
            net=Network(file)
            if name=='random': net=random_network(net)
            predict=net.predict
        results=[]
        cats=defaultdict(list)
        for category,prompt,expected,depth in first:
            actual=predict(prompt)
            record=dict(category=category,prompt=prompt,expected=expected,depth=depth,actual=actual,
                        ok=normalize(expected)==normalize(actual))
            results.append(record)
            cats[category].append(record)
        report=dict(system=name,sha256=src,all=stats(results),by_category={k:stats(v) for k,v in sorted(cats.items())},
                    open=stats([r for r in results if r['category'].startswith('open/')]),records=results)
        print(name,report['all'],report['open'],flush=True)
        Path(f'results/challenge-{name}.json').write_text(json.dumps(report,indent=2),encoding='utf-8')

if __name__=='__main__': main()


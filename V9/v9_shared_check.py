"""Whole-model control. No new task sources or model changes."""
from pathlib import Path
import json
def groups(path):return json.loads(Path(path).read_bytes())['groups']
a=groups('results/baseline/v8x-development.json')
b=groups('results/share-development.json')
assert a.keys()==b.keys()
records={}
for k in a:
    x,y=a[k]['cases'],b[k]['cases']
    assert len(x)==len(y)
    assert all(i['turns']==j['turns'] for i,j in zip(x,y))
    records[k]={'cases':len(x),'replies':sum(len(i['replies']) for i in x),
        'reply_differences':sum(i['replies']!=j['replies'] for i,j in zip(x,y)),
        'trace_differences':sum(i['trace']!=j['trace'] for i,j in zip(x,y))}
summary={k:sum(o[k] for o in records.values()) for k in next(iter(records.values()))}
print(summary)
Path('results/sharing.json').write_text(json.dumps(dict(summary=summary,groups=records),indent=2))
assert not summary['reply_differences'] and not summary['trace_differences']


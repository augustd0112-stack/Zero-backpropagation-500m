"""Regression on the previously published short-answer probes. These are public data now."""
from collections import Counter
from chat_engine import Dialogue
from voice_freeze import verify, OUT
import json
from holdout import cases
from evaluate import normalize
from challenge import cases as advanced
def main():
    verify()
    model=Dialogue('models/listener-500m.npz')
    results={}
    for label,source in [('primary',cases),('supplementary',advanced)]:
        by={}; records=[]
        for cat,p,answer,depth in source():
            model.reset()
            actual=model.reply(p)
            passed=normalize(answer)==normalize(actual)
            row=by.setdefault(cat,[0,0])
            row[0]+=passed
            row[1]+=1
            records.append([cat,p,answer,actual,passed])
        results[label]={'correct':sum(v[0] for v in by.values()),'n':len(records),'categories':by,'cases':records}
        print(label,results[label]['correct'],len(records),by,flush=True)
    (OUT/'regression.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf-8')
if __name__=='__main__': main()

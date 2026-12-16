"""Measure exact behavioral retention across the shared authored topic catalog."""
import copy
from concurrent.futures import ThreadPoolExecutor
from v8_eval import save
from v8_freeze import verify
from v5_engine import Dialogue
from dialogue_v8.conversation import domains

def main():
    verify()
    cases=[['Tell me about '+entry[1]+'.','Tell me more.'] for entry in domains()]
    rows=[{'prompts':p} for p in cases]
    for v in ('v7-500m','v8-500m'):
        model=Dialogue('models/'+v+'.npz')
        def run(prompts):
            d=copy.copy(model)
            d.reset()
            return [d.reply(q) for q in prompts]
        with ThreadPoolExecutor(5) as threads:
            for row,answer in zip(rows,threads.map(run,cases)):row[v]=answer
        del model
    n=sum(len(r['prompts']) for r in rows)
    equal=sum(a==b for r in rows for a,b in zip(r['v7-500m'],r['v8-500m']))
    both=sum(r['v7-500m']==r['v8-500m'] for r in rows)
    summary=dict(topics=len(rows),turns=n,equal=equal,identical_conversations=both)
    save('topics',dict(summary=summary,cases=rows))
    print(summary)
if __name__=='__main__':main()


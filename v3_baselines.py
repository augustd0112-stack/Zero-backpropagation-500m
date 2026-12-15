"""Evaluation-only baselines on the 120 held-out questions. No archives are changed."""
from baselines import rules, random_network
from v3_eval import exact, grouped, summary
from v3_freeze import OUT, verify
from chat_engine import Dialogue
import json
import numpy as np

def main():
    verify()
    from v3_blind import cases
    seed=231573
    prompts=list(cases())
    data={}
    net=Dialogue('models/v3-small.npz')
    for mode in ['rules','small','random_small']:
        if mode=='random_small':
            # Keep the same graph, integer magnitudes, unchanged copy paths and tokenizer.
            net.data['rows']=random_network(net,seed=seed).data['rows']
            w=net.data['attention']
            w*=np.random.default_rng(seed+1).integers(0,2,w.shape,dtype=np.int8)*2-1
        rows=[]
        for i,(category,turns,gold,depth) in enumerate(prompts):
            net.reset()
            if mode=='rules':
                answer=rules(' '.join(turns))
            else:
                for t in turns:
                    try: answer=net.reply(t)
                    except KeyError: answer=None  # A random readout can emit undefined IDs.
            rows.append(dict(id=i+1,category=category,depth=depth,actual=answer,
                             ok=answer is not None and exact(answer)==exact(gold)))
        data[mode]=dict(**summary(rows),undefined_final_ids=sum(t['actual'] is None for t in rows),
                        categories=grouped(rows,'category'),cases=rows)
        print(mode,summary(rows),data[mode]['undefined_final_ids'],flush=True)
    (OUT/'baselines.json').write_text(json.dumps(dict(seed=seed,models=data),indent=2)+'\n',encoding='utf8')

if __name__=='__main__': main()

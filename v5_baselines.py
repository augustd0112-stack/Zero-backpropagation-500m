"""Evaluation-only controls. No weight files are ever written."""
from v5_eval import prepare,score,save
from v5_freeze import verify
from baselines import rules,random_network
from v5_engine import Dialogue
import numpy as np

def main():
    verify()
    problems=prepare('reasoning')
    data={}
    net=Dialogue('models/v5-small.npz',dense=True)
    for mode in ('rules','small','random_small'):
        if mode=='random_small':
            net.data['rows']=random_network(net,seed=231573).data['rows']
            w=net.data['attention']
            w*=np.random.default_rng(231574).integers(0,2,w.shape,dtype=np.int8)*2-1
        rows=[]
        for j,(category,turns,gold,depth) in enumerate(problems):
            net.reset()
            if mode=='rules':result=rules(' '.join(turns))
            else:
                for p in turns:
                    try:result=net.reply(p)
                    except KeyError:result=None
            rows.append(dict(index=j,category=category,actual=result,ok=score(result,gold,'reasoning')))
        data[mode]=dict(correct=sum(row['ok'] for row in rows),n=len(rows),invalid=sum(row['actual'] is None for row in rows),cases=rows)
        print(mode,data[mode]['correct'],data[mode]['invalid'])
    save('baselines',data)
if __name__=='__main__':main()

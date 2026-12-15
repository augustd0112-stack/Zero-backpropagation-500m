"""Post-freeze diagnostic probes. These are separate from the blind scores."""
from pathlib import Path
from random import Random
from time import perf_counter
import json
from engine import Network,tokenize
from freeze import digest

def probes():
    r=Random(144523)
    def name(j): return 'item'+chr(97+j//26)+chr(97+j%26)
    for depth in [16,48,100,250,490]:
        ids=r.sample(range(600),depth+1)
        nodes=[name(i) for i in ids]
        edges=[u+' implies '+v+'.' for u,v in zip(nodes,nodes[1:])]
        # Shuffle and inject a cycle plus unrelated edges.
        edges.extend([nodes[-2]+' implies '+nodes[2]+'.']+['noise'+name(i)+' implies noise'+name(i+1)+'.' for i in range(12)])
        r.shuffle(edges)
        yield 'shuffled proof',depth,len(edges),' '.join(edges)+f' Is {nodes[0]} {nodes[-1]}?','yes'
    for depth in [8,24,48,64,65]:
        nodes=[name(i) for i in r.sample(range(600),depth+1)]
        edges=[u+' -> '+v+'.' for u,v in zip(nodes,nodes[1:])]
        for j in range(depth):
            edges.extend([nodes[j]+' -> noise'+name(j)+'.','noise'+name(j)+' -> '+nodes[j]+'.'])
        r.shuffle(edges)
        yield 'cyclic planning',depth,len(edges),' '.join(edges)+f' Path from {nodes[0]} to {nodes[-1]}?',' '.join(nodes)
    for size in [48,160,384,576]:
        facts=['The token is emerald.']+[name(i)+' is blue.' for i in range(size-1)]
        # Use the enumerated color feature and two query turns.
        facts[0]='The token is purple.'
        facts.insert(1,'What color is the token?')
        yield 'two query turns',1,size,' '.join(facts)+' What color is the token?','purple'

def main():
    manifest=json.loads(Path('results/freeze.json').read_text())
    for name in ['core','wide','long','atlas']:
        path='models/'+name+'.npz'
        assert digest(path)==manifest['models'][name]['sha256']
        f=Network(path)
        records=[]
        for task,depth,n,p,a in probes():
            t=perf_counter()
            out=f.predict(p)
            records.append(dict(task=task,depth=depth,edges=n,tokens=len(tokenize(p)),expected=a,answer=out,correct=a==out,seconds=perf_counter()-t))
        print(name,[(r['task'],r['depth'],r['edges'],r['correct']) for r in records],flush=True)
        Path('results/scale-'+name+'.json').write_text(json.dumps(records,indent=2))
if __name__=='__main__': main()

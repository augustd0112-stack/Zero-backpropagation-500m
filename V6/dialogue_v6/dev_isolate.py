"""Small development wrapper. Compile selected modules with the production tokenizer."""
from pathlib import Path
import sys, io, json
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(1,str(ROOT))
from chat_compile import TurnCircuit,TurnToken,bank
from conversation import Grammar,scan
from v5_engine import Dialogue

def build(*modules):
    c=TurnCircuit()
    t=TurnToken(c)
    g=Grammar(c,t)
    with c.phase('read'):
        s=scan(c,t)
    recall=c.alloc(768)
    with c.phase('last'):
        for mod in modules:
            with c.section(mod.__name__):
                mod.add(c,t,s,g)
        out=g.compile()
    d=c.pack(t,dict(enumerate(out)),ticks=3)
    m=json.loads(d['meta'].tobytes())
    m.update(display_name='unit',characters=24,turns=1,recall=recall[0],threshold_parameters=c.params())
    m.pop('display_name')
    lengths=np.asarray([48],np.uint8)
    d.update(ages=lengths,attention=bank(lengths),persist=np.asarray(c.keep,np.int32),
             boundary=np.asarray(c.boundary,np.int32).reshape(-1,2),queries=np.asarray(s.cues,np.int32),
             present=np.zeros(8,np.int32),episode=np.asarray(s.words,np.int32))
    m['parameters']+=d['attention'].size
    d['meta']=np.frombuffer(json.dumps(m).encode(),np.uint8)
    path=io.BytesIO()
    np.savez(path,**d)
    path.seek(0)
    print(c.sections)
    return Dialogue(path)

if __name__=='__main__':
    import importlib
    d=build(*(importlib.import_module(x) for x in sys.argv[1:]))
    for group in sys.stdin:
        d.reset()
        for p in group.strip().split('|'):
            if p:print(p, '=>', d.reply(p),flush=True)

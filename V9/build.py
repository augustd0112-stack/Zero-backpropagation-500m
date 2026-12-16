"""Compile deterministic threshold networks. No text examples enter a build."""
import argparse
import hashlib
import json
from pathlib import Path
import time
import numpy as np
import arithmetic, graph, language, order
from circuits import Circuit, Token

ROOT=Path(__file__).resolve().parent
MODELS=ROOT/'models'
CAP=500_000_000
PROFILES={'seed':0,'syntax':0,'core':48,'wide':160,'long':384,'atlas':576}
BLANK=[0]*16

def decimal(c,t,value,negative):
    # Each step realizes one radix change by a layer of threshold neurons.
    # Carry test 2d+b>=10, new digit (2d+b) modulo 10.
    digits=[[0]*4 for i in range(10)]
    for bit in reversed(value):
        carry=bit
        for j,old in enumerate(digits):
            signals=[carry]+old
            ge=[c.threshold([(w,1<<i) for i,w in enumerate(signals)],k) for k in range(1,20)]
            def output(b):
                terms=[(wire,((k%10>>b)&1)-(((k-1)%10>>b)&1)) for k,wire in enumerate(ge,1)]
                return c.threshold(terms,1)
            digits[j]=[output(i) for i in range(4)]
            carry=ge[9]
    out=[c.pick(negative,t.code('-'),BLANK)]
    printing=0
    for pos,d in reversed(list(enumerate(digits))):
        emit=c.any(printing,*d,int(pos==0))
        token=c.select([(c.match(d,i),c.pick(c.any(printing,negative),t.code('##'+str(i)),t.code(str(i)))) for i in range(10)])
        out.append(c.pick(emit,token,BLANK))
        printing=emit
    return out

def combine(c,t,math,lang,reason,lists,slots):
    with c.phase('last'),c.section('decoder'):
        number=decimal(c,t,math['value'],math['negative'])
        result=c.pick(math['verified'],t.code('yes'),t.code('no'))
        prefix=c.pick(math['error'],t.code('error'),result)
        scalar=c.any(math['error'],math['check'])
        number=[c.pick(scalar,prefix if j==0 else BLANK,v) for j,v in enumerate(number)]
        outputs={}
        for j in range(slots):
            def at(arr): return arr[j] if j<len(arr) else BLANK
            head=c.pick(reason[0],at(reason[1]),t.code('unknown') if j==0 else BLANK)
            head=c.pick(c.any(math['valid'],math['error']),at(number),head)
            head=c.pick(lists[0],at(lists[1]),head)
            outputs[str(j)]=c.pick(lang[0],at(lang[1]),head)
        return outputs

def construct(profile,edges=None):
    c=Circuit()
    t=Token(c)
    n=PROFILES[profile] if edges is None else edges
    if not (n==0 or 2<=n<=700): raise ValueError('Unsupported number of edges')
    lang=reason=lists=(0,[])
    with c.section('arithmetic'):
        a=arithmetic.build_small(c,t) if profile in ['seed','syntax'] else arithmetic.build(c,t)
    if profile!='seed':
        with c.section('language'): lang=language.build(c,t)
    if n:
        with c.section("list_processing"): lists=order.build(c,t,decimal)
        reason=graph.build(c,t,n,min(64,n))
    outputs=combine(c,t,a,lang,reason,lists,max(11,len(lang[1]),len(reason[1]),len(lists[1])))
    data=c.pack(t,outputs,ticks=2*n+5 if n else 2)
    m=json.loads(data['meta'].tobytes())
    m.update(profile=profile,edges=n)
    assert sum(m['sections'].values())==m['parameters']<=CAP
    data['meta']=np.frombuffer(json.dumps(m,separators=(',',':')).encode(),np.uint8)
    return data,m

def save(profile,edges=None,dest=None):
    start=time.perf_counter()
    p=Path(dest) if dest else MODELS/(profile+'.npz')
    p.parent.mkdir(exist_ok=True,parents=True)
    data,m=construct(profile,edges)
    np.savez(p,**data)
    print(p.name,m['parameters'],'parameters',m['neurons'],'neurons',m['registers'],'latches',len(m['lex']),'lexemes',p.stat().st_size,'bytes',round(time.perf_counter()-start,2),'s',flush=True)
    print(m['sections'])
    return p

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('profile',nargs='?',choices=PROFILES,default='core')
    ap.add_argument('--edges',type=int)
    ap.add_argument('--out')
    args=ap.parse_args()
    save(args.profile,args.edges,args.out)

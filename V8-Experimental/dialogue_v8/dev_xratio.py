"""Fresh authored development exercises and an isolated circuit probe."""
from random import Random


def examples(n=2):
    rng=Random(9051)
    for _ in range(n):
        x=rng.randint(4,14)*1200
        a,b,d,g=rng.sample(['Yuki','Sora','Elara','Nico','Evan','Nina','Kira','Mika','Omar'],4)
        k=rng.randrange(5,31)
        pct=rng.choice([10,20,25,30])
        token=rng.choice(['stones','tins','tickets','coins','buttons','pins'])
        base=x
        val=x+x*pct//100
        leaf=val*2
        last=leaf-k
        root=(f'{d} owns twice as many {token} as {b}. {b} owns {pct}% more {token} than {a}. '
              f'{g} owns {k} fewer {token} than {d}. ')
        for p,num in zip([a,b,d,g],[base,val,leaf,last]):
            yield 'aggregate inverse',root+f'Together they own {base+val+leaf+last} {token}. How many {token} does {p} own?',str(num)
        yield 'observed leaf',root+f'{g} owns {last} {token}. How many {token} does {a} own?',str(base)
        yield 'sum subset',root+f'{g} owns {last} {token}. How many {token} do {a} and {b} own together?',str(base+val)
        yield 'difference pair',root+f'{g} owns {last} {token}. How many more {token} does {d} own than {a}?',str(leaf-base)
        yield 'deferred fraction',f'{a} has 10 {token}. {b} has one third as many {token} as {a}. {d} has triple what {b} has. How many {token} does {d} have?', '10'
        spent=x//3
        more=(x-spent)//4
        rem=x-spent-more-k
        yield 'reverse chain', (f'{a} donated one third of her {token}, then gave away a quarter of the rest, '
                                f'then lost {k}. She has {rem} left. How many did she start with?'),str(x)
        yield 'reverse independent', (f'{a} spends 20% of her savings on rent and 35% of her original savings on supplies. '
                                     f'She has ${45*x//100} left. How much did she have at first?'),str(x)
        yield 'nested shares', (f'A farm has {x} trees. 25% of them are pears. 20% of those are mature. '
                                f'Half of those have fruit. How many trees have fruit?'),str(x//40)
        yield 'successive discounts', (f'A bicycle costs ${x}. Its price drops by 20%, then rises by 25%, '
                                       f'then drops by 10%. What is its final price?'),str(x*9//10)
        yield 'cohort', (f'A group has {x} members. 20% are adults. 25% of the remaining members are teens. '
                         f'The rest are children. How many children are there?'),str(x*6//10)
        yield 'cohort difference', (f'A group has {x} members. 20% are adults. 50% of the remaining members are teens. '
                                    f'How many more teens than adults are there?'),str(x//5)
        yield 'repeated growth', (f'A tank starts with {x} cells and the population doubles each day. '
                                  f'How many cells will there be after 5 days?'),str(x*32)
        yield 'inverse growth', (f'A plant grows by 50% each week. After 4 weeks it is {x*81//16} cm tall. '
                                 f'How tall was it originally?'),str(x)
        yield 'repeated loss', (f'A stock of {x} labels decreases by 50% every day. '
                                f'How many labels remain after 3 days?'),str(x//8)
        yield 'split sale', (f'{a} has {x} {token}. She sold one quarter of them for ${k} each '
                             f'and sold the rest for ${k+3} each. How much revenue did she earn?'),str(x*k+3*x*3//4)
        yield 'tiered sale', (f'{a} had {x} {token}. She sold 20% for ${k} each and 25% of the remaining stock for ${k+1} '
                             f'each and sold the rest for ${k+4} each. What was her total revenue?'),str(x*k+x//5+4*x*3//5)
        yield 'compound rates', (f'The population begins at {x} and rises by 50% each month. '
                                 f'How large is the population after 3 months?'),str(x*27//8)
        yield 'proportional component', (f'The ratio of gold to blue to silver is 3:5:7. There are {3*x} gold beads. '
                                         f'How many beads are silver?'),str(x*7)
        yield 'mixed ratio', (f'The ratio of red to green to blue is 3:5:7. A bin contains {x} counters in total. '
                              f'How many are green?'),str(x//3)


def probe(width=None):
    import json,sys,time
    from pathlib import Path
    import numpy as np
    sys.path.insert(1,str(Path(__file__).resolve().parents[1]))
    import chat_compile,conversation,quantities,story6,witness,chat_engine,xratio
    from v5_engine import Dialogue
    if width:xratio.WIDTH=width
    c=chat_compile.TurnCircuit()
    t=chat_compile.TurnToken(c)
    t.root=c.alloc(16)
    with c.phase('read'):
        s=conversation.scan(c,t)
        lex=witness._Lex(c,t)
        story6.numerals(c,t,lex)
    Q=lambda v:quantities._Amount(c,v)
    opts=[]
    def offer(gate,amount,level=2,cents=False,proof=None):
        opts.append((level,c.all(gate,c.inv(amount.bad)),amount.bits))
    start=c.params()
    c.cache.clear()
    startt=time.perf_counter()
    with c.phase('last'):
        xratio.extend(dict(c=c,s=s,t=t,lex=lex,Q=Q,offer=offer,expr=0,bad=0,query=1))
    print('Size',c.params()-start,'width',xratio.WIDTH,'elapsed',time.perf_counter()-startt,flush=True)
    data=c.pack(t,{},ticks=3)
    meta=json.loads(data['meta'].tobytes())
    meta.update(characters=24,morphology=16)
    model=Dialogue.__new__(Dialogue)
    model.meta=meta
    lib=chat_engine._native()
    b,l,r=data['blocks'],data['links'],data['rows']
    def reply(q):
        model.ids=t.lex.copy()
        model.base=t.lex
        model.display={}
        model.top=65535
        tape=model.encode(q)
        x=np.zeros(c.size,np.uint8)
        tmp=np.empty(len(l),np.uint8)
        lib.runphase(x.ctypes.data,tape.ctypes.data,len(tape),tape.shape[1],r.ctypes.data,b.ctypes.data,len(b),l.ctypes.data,len(l),3,tmp.ctypes.data,0,len(tape))
        for j,(level,k,bits) in sorted(enumerate(opts),key=lambda e:-e[1][0]):
            if x[k]:
                v=int(x[bits]@(1<<np.arange(32)))
                return (str(v//100) if v%100==0 else str(v/100)),j
        return '',None
    return reply

if __name__=='__main__':
    import sys
    reply=probe(int(sys.argv[1]) if len(sys.argv)>1 else None)
    good=0
    for k,q,key in examples(1):
        v,j=reply(q)
        print('ok' if key==v else 'miss',j,k,q,key,v,flush=True)
        good+=key==v
    print('Correct:',good)

"""Synthetic development cases for inventory accounting, no benchmark data."""
from random import Random

def examples(repetitions=1):
    rng=Random(84072)
    for _ in range(repetitions):
        a,b,d,e,f=[rng.randrange(2,9) for _ in range(5)]
        x=5*a+b+d
        yield 'debit',f'Mina has {x} pears. She gives {b} pears to Nate. How many pears does Mina have left?',x-b
        yield 'credit',f'Mina has {x} pears. Nate has {a} pears. Mina gives {b} pears to Nate. How many pears does Nate have now?',a+b
        yield 'dative',f'Mina has {x} pears. Nate has {a} pears. Mina gives Nate {b} pears. How many pears does Nate have now?',a+b
        yield 'dative inverse',f'Mina has {x} pears. Nate has {a} pears. Nate receives {b} pears from Mina. How many pears does Mina have now?',x-b
        yield 'pass',f'Ari had {a} coins. Dan gave Ari {b} coins, then Ari received {d} coins from Sue. How many coins does Ari have now?',a+b+d
        yield 'conservation',f'Mina has {x} pears. Nate has {a} pears. Mina gives Nate {b} pears. How many pears do they have together?',x+a
        yield 'comparison',f'Mina has {x} pears. Nate has {a} pears. Mina gives Nate {b} pears. How many more pears does Mina have than Nate?',abs(x-a-2*b)
        yield 'item',f'Jo had {x} books and {b} pencils. Jo donated {d} books. How many books does Jo have left?',x-d
        yield 'actor',f'Vic has {x} lemons. Cam has {b} lemons. Vic ate {d} lemons and Cam ate {a} lemons. How many lemons does Vic have left?',x-d
        yield 'color',f'Nico holds {x} blue marbles and {b} red marbles. Nico gives {a} blue marbles away. How many blue marbles are left?',x-a
        yield 'noun omission',f'Pia had {x} cards. She lost {a} and found {e} more. How many cards does she have?',x-a+e
        yield 'inverse',f'Ria gave away {a} pens. She now has {x} pens. How many pens did Ria have at the start?',x+a
        yield 'inverse',f'Ria received {a} pens and lost {b} pens. She now has {x} pens. How many pens did Ria have originally?',x-a+b
        yield 'inverse',f'Ria gave {b} pens to Rosa, then lost {d} pens. She has {x} pens left. How many pens did Ria have initially?',x+b+d
        yield 'residual',f'Pax had {x} seeds. He gave some away. Now he has {a} seeds. How many seeds did Pax give away?',x-a
        yield 'residual',f'June had {x} pens. She received {a} pens then gave some away. Now she has {b} pens. How many pens did June give away?',x+a-b
        yield 'residual',f'Pete began with {a} shells. He found some more, then lost {b}. Now he has {x} shells. How many did Pete find?',x+b-a
        yield 'transactions',f'Zoe had ${x}. She bought {a} pencils for $2 each. How much money does Zoe have left?',x-2*a
        yield 'transactions',f'Kai has ${x}. He sold {a} notebooks for ${b} each and paid ${e} in fees. How much money does Kai have now?',x+a*b-e
        yield 'transactions',f'Zoe has ${x}. She buys {a} pens at $2 each and {b} erasers for $1 each. How much money does she have left?',x-a*2-b
        yield 'transactions',f'Zoe has ${x}. She buys {a} pens at $2 each and {b} erasers for $1 each. How much did she spend?',a*2+b
        yield 'quote',f'Pens cost $2 each. Zoe has ${x}. She buys {a} pens. How much money does Zoe have left?',x-a*2
        yield 'inventory',f'Toby starts with {x} pencils and sells {a} pencils at ${b} each. How many pencils does Toby have left?',x-a
        yield 'bundle',f'Kaya had {a} boxes of {b} buttons each. She found {d} more buttons. How many buttons does Kaya have now?',a*b+d
        yield 'rate',f'Kaya had {x} buttons. She found {a} buttons each day for {b} days. How many buttons does Kaya have now?',x+a*b
        yield 'deadline',f'Ivy needs {x} stamps. She has {a} stamps and gets {b} more. How many more stamps does Ivy need?',x-a-b
        yield 'combined',f'Pam has {a} stickers and {b} books. She collects {d} more books. How many items does Pam have in total?',a+b+d
        yield 'novel',f'Zylo had {x} lumens and Bo had {a} cards. Zylo sent Bo {b} lumens. How many lumens does Zylo have now?',x-b
        yield 'long',f'Ona has {x} pins. She gave Tom {a} pins. Tom gave {b} cards to Evan. Ona collected {d} pins and sold {b} pins. She then lost {e} pins and got {f} pins. How many pins does Ona have left?',x-a+d-b-e+f
        yield 'abstain',f'Ona has {x} pins and Tom has {b} pens. How many pears does Jack have?',None
        yield 'abstain',f'Zara has {x} pins and gives away half. How many pins remain after {b} are lost?',None
        yield 'abstain',f'What is {a} plus {b}?',None

        yield 'counterparty',f'Lea had {x} pens. Kim had {a} pens. Lea gave some pens to Kim. Kim now has {x} pens. How many pens did Lea give to Kim?',x-a
        yield 'counterparty',f'Lea had {x} pens. She gave Kim {a} pens and gave Max {b} pens. How many pens did Lea give to Kim?',a
        yield 'counterparty',f'Lea had {x} pens. She gave Kim {a} pens and gave Max {b} pens. How many pens did Max receive from Lea?',b
        yield 'cash recipient',f'May has ${x}. Rob has ${b}. May gave Rob ${d}. How much money does Rob have now?',b+d
        yield 'cash reverse',f'Owen paid ${b} for supplies. He earned ${d}. He now has ${x}. How much money did he have at first?',x+b-d
        yield 'cash residual',f'Bea has ${x}. She bought {a} pens at $2 each and spent some money on paper. Now she has ${b} left. How much did she spend on paper?',x-2*a-b
        yield 'multiitem',f'Lea had {x} pens. Kim had {b} coins. Lea gave {a} to Amy. How many pens does Lea have?',x-a
        yield 'combined owners',f'Ada has {x} pins and Jim has {a} pins. Jim collects {b} pins, then Ada donates {e} pins. How many pins do they have combined?',x+a+b-e
        yield 'repeated purchase',f'Mary had ${x}. She spent $2 each day for {a} days and then received ${b}. How much cash does she have left?',x-2*a+b
        yield 'multiple sales',f'Jules sells {a} shirts at ${b} each and {d} hats at ${e} each. How much money did Jules earn?',a*b+d*e
        yield 'revenue',f'Ada has {x} apples. She sold {b} apples for ${a} each. How much money did Ada earn?',a*b
        yield 'bundles',f'Luna has {a} cases of {b} boxes of {d} pins each. Luna donated {b} pins. How many pins remain?',a*b*d-b
        yield 'debit sums',f'Rose had {x} books. She gave {b} books to Luke and {a} books to Lila. How many books did she give away?',a+b
        yield 'breakage',f'Felix had {x} bowls. Then {b} bowls were broken. How many bowls does Felix have left?',x-b
        yield 'time inverse',f'Ravi sold {b} cards each day for {a} days. He has {x} cards left. How many cards did he have to begin with?',x+a*b
        yield 'unknown sale',f'Mia started with {x} cakes. She gave away {b} cakes and sold some. There are {d} cakes remaining. How many did she sell?',x-b-d
        yield 'crossed owners',f'Ky has {x} pens and Leo has {a} pens. Ky gave Leo {d} pens. Leo then gave Ky {b} pens. How many pens does Ky have?',x-d+b
        yield 'action ask',f'Lia had {x} bags. She sold {a} bags, bought {b} bags, then sold {e} bags. How many bags did Lia sell?',a+e
        yield 'other owner',f'Lia had {x} bags. She sold {a} bags, bought {b} bags, then sold {e} bags. How many bags does Ned have?',None
        yield 'all items',f'Lea has {x} pencils and {a} pens. Max has {b} erasers. Lea gives Max {d} pencils. How many items do they have in total?',x+a+b
        yield 'two variants',f'Pablo has {x} blue pins and {a} red pins. He gave {b} blue pins away. How many pins does Pablo have?',x+a-b
        yield 'named pair',f'Eli has {x} cups. Zora has {a} cups. Len has {b} cups. How many cups do Eli and Len have together?',x+b
        yield 'nonlinear',f'Maia has {x} apples and gives {b} percent to Jo. How many are left?',None
        yield 'out-of-scope',f'There are {x} miles left and {a} workers. How much is each worker paid?',None

def longer(limit):
    # Distinct names and invented count nouns make accidental vocabulary
    # lookup or a fixed two-person register insufficient.
    moves=('collected','donated','sold','received','found','lost','bought','used')
    for length in sorted({7,min(12,limit),limit-1,limit,limit+1}):
        events=['Zera has 117 narps.']
        total=117
        for i in range(length-1):
            owner='Vik' if i%5==3 else 'Zera'
            obj='loops' if i%4==2 else 'narps'
            amount=2+(5*i+1)%7
            index=(3*i+2)%len(moves)
            verb=moves[index]
            events.append(f'{owner} {verb} {amount} {obj}.')
            if owner=='Zera' and obj=='narps':
                total+=amount*(-1 if index in (1,2,5,7) else 1)
        events.append('How many narps does Zera have left?')
        yield 'long stream',' '.join(events),total if length<=limit else None
    names='Jem Ada Toby Tara Max Ben Piper May Jan Vera Cai Owen Yuli Nora Atlas Zac'.split()
    for count in (2,4,6):
        if count*2>limit:continue
        events=[]
        for i,owner in enumerate(names[:count]):
            events.append(f'{owner} has {20+i} disks.')
        for i,owner in enumerate(names[:count]):
            events.append(f'{owner} gives {names[(i+1)%count]} {i+2} disks.')
        yield 'ring transfer',' '.join(events)+' How many disks do they have together?',sum(range(20,20+count))
        yield 'ring endpoint',' '.join(events)+' How many disks does Jem have left?',20+count-1

def isolated():
    import sys,inspect,time,numpy as np
    from pathlib import Path
    sys.path.insert(1,str(Path(__file__).resolve().parents[1]))
    from chat_compile import TurnCircuit,TurnToken
    import conversation,quantities,story9,chart7,os
    story9.LIMIT=int(os.environ.get('LIMIT',story9.LIMIT))
    from chat_engine import _native
    from v5_engine import Dialogue
    c=TurnCircuit()
    t=TurnToken(c)
    t.root=c.alloc(16)
    with c.phase('read'):s=conversation.scan(c,t)
    # Reuse the production quantity encoder, stopping at the first candidate
    # registry to avoid constructing unrelated experts. Only checked-in local
    # compiler source enters this test fixture. No prompt is interpolated.
    ns=vars(quantities).copy()
    prefix,found,_=inspect.getsource(quantities.add).partition("    selections = []")
    assert found,"Encoder boundary changed"
    exec(prefix+'    return locals()\n',ns)
    with c.phase('last'):
        E=ns['add'](c,t,s,None)
        E['chart_roles7']=chart7.roles(E)
        offers=[]
        def offer(gate,amount,level,proof):offers.append((gate,amount.bits,level,proof))
        E['offer']=offer
        before=c.params()
        t0=time.perf_counter()
        story9.extend(E)
        print('cost',c.params()-before,'compile',time.perf_counter()-t0,flush=True)
        free=1
        for g,val,level,proof in offers:
            proof(c.all(free,g))
            free=c.all(free,c.inv(g))
        print('with proof',c.params()-before,'readouts',len(c.explanations),flush=True)
    lib=_native()
    print('guarded blocks',len(c.guarded),'size',c.size,flush=True)
    b=np.asarray(c.blocks,np.int32);l=np.asarray(c.links,np.int32);r=np.asarray(c.rows,np.int32)
    for idx,gate in c.guarded:b[idx,0]|=gate<<5
    assert lib.validate(r.ctypes.data,len(r),b.ctypes.data,len(b),l.ctypes.data,len(l)//3,c.size)
    dense=b.copy()
    dense[:,0]&=31
    checked=[]
    x=np.zeros(c.size,np.uint8)
    tmp=np.empty(len(l),np.uint8)
    d=Dialogue.__new__(Dialogue);d.base=t.lex;d.ids=d.base.copy();d.top=65535;d.display={};d.meta=dict(ticks=3,morphology=16,characters=24)
    def run(msg,blocks=b):
        tape=d.encode(msg)
        x.fill(0)
        lib.runphase(x.ctypes.data,tape.ctypes.data,len(tape),tape.shape[1],r.ctypes.data,blocks.ctypes.data,len(blocks),l.ctypes.data,len(l)//3,3,tmp.ctypes.data,0,len(tape))
        for g,bits,level,proof in sorted(offers,key=lambda i:-i[2]):
            if not x[g]:continue
            for gate,line in c.explanations:
                if x[gate]:
                    a,op,y,_,z=line
                    val=lambda p:int(x[p]@(1<<np.arange(len(p))))-((1<<32) if len(p)==32 and x[p[-1]] else 0)
                    m,n,res=(val(i['integer']) for i in (a,y,z))
                    calc=(m+n,m-n,m*n,m//n if n else None)[val(op['symbols'])]
                    assert calc==res,(m,n,res,calc)
                    if blocks is b:checked.append(calc)

            return int(x[bits]@(1<<np.arange(32)))
        return None
    n=abstain=parity=0
    for cat,msg,key in [*examples(3),*longer(story9.LIMIT)]:
        n+=1
        answer=run(msg)
        assert answer==key,(cat,key,answer,msg)
        assert bool(x[E['evidence9'][0]])==(answer is not None),(cat,'unexpected confidence',msg)
        # Compare raw dense and guarded execution on diverse lengths and
        # inactive scenarios as well as a sample of successful derivations.
        if n%7==0 or key is None or cat.startswith('long') or cat.startswith('ring'):
            mask=[g for g,line in c.explanations]+[g for g,_,_,_ in offers]
            observed=x[mask].copy()
            assert run(msg,dense)==answer and np.array_equal(x[mask],observed),(cat,'guard mismatch',msg)
            parity+=1
        abstain+=key is None
    print('Isolated development probes passed',n,'including',abstain,'abstentions and',len(checked),'checked equations,',parity,'dense/guard parity checks')

if __name__=='__main__':
    isolated()

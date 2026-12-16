"""Authored dimension and rate development probes. No test datasets."""
from random import Random

def examples(repetitions=1):
    rng=Random(14159)
    for _ in range(repetitions):
        a,b,d,e,f,g=(rng.randrange(2,9) for _ in range(6))
        yield 'conversion',f'How many ounces are in {a} pounds?',a*16
        yield 'conversion',f'Convert {a} kilometers into meters.',a*1000
        yield 'conversion',f'How many feet are there in {a} miles?',a*5280
        yield 'conversion',f'Convert {a*1000} grams to kg.',a
        yield 'conversion',f'How many cups are in {a} gallons?',a*16
        yield 'conversion',f'How many hours are in {a} weeks?',a*168
        yield 'conversion',f'How many years are in {a*12} months?',a
        yield 'conversion',f'How many cents are in ${a}?',a*100
        yield 'conversion',f'How many milliliters are in {a} liters?',a*1000
        yield 'sum',f'A beam is {a} feet and {b} inches long. How many inches is it?',a*12+b
        yield 'sum',f'The barrel has {a} gallons and {b} quarts. How many cups is that?',a*16+4*b
        yield 'sum',f'Mia had {a} meters of rope and used {b} centimeters. How many centimeters are left?',a*100-b
        yield 'rate',f'Fruit costs ${a*2} per pound. How much does {b*8} ounces cost?',a*b
        yield 'rate',f'The store charges {a*25} cents per pencil. How many dollars for {b*4} pencils?',a*b
        yield 'rate',f'A press makes {a} sheets per minute. How many sheets can it make in {b} hours?',a*b*60
        yield 'inverse',f'It takes {a} cups per pie. How many pies can I make with {a*b} cups?',b
        yield 'inverse',f'A drone travels {a} km per hour. How many minutes will it take to travel {a*b} km?',b*60
        yield 'inverse',f'Each parcel weighs {a} pounds. How many parcels weigh {a*b*16} ounces?',b
        yield 'rate pair',f'A copier prints {a} pages per {b} minutes. How many pages in {b*d} minutes?',a*d
        yield 'chained',f'A recipe uses {a*8} ounces per loaf. Butter costs ${b*2} per pound. How much does butter cost for {d} loaves?',a*b*d
        yield 'chained',f'A recipe uses {a} ounces per cake. Flour costs ${b*16} per pound. How many dollars will {d} cakes require?',a*b*d
        yield 'chained',f'A toy uses {a} gears per unit. The gears cost ${b} per gear. How many dollars for {d} units?',a*b*d
        yield 'chained',f'Each crate contains {a} boxes. Each box holds {b} pears. How many pears are there in {d} crates?',a*b*d
        yield 'chained',f'There are {a} cups per jar, {b} jars per box and {d} boxes per pallet. How many cups are in {e} pallets?',a*b*d*e
        yield 'chained',f'It takes {a} bolts per robot, {b} robots per crate and {d} crates per truck. How many trucks are needed for {a*b*d*e} bolts?',e
        yield 'depth',f'There are {a} pins per bag, {b} bags per box, {d} boxes per crate, {e} crates per pallet and {f} pallets per truck. How many pins in {g} trucks?',a*b*d*e*f*g
        yield 'speed',f'How many feet per minute is {a} miles per hour?',a*88
        yield 'speed',f'How many meters per second is {a*18} kph?',a*5
        yield 'abstain',f'How many cups do {a} kilometers make?',None
        yield 'abstain',f'How many meters are in {a} centimeters?',None
        yield 'abstain',f'There are {a} jars per box. How many apples in {b} boxes?',None
        yield 'abstain',f'How many meters are in {a} months?',None

        yield 'subtotal',f'A machine makes {a} sheets per hour for {b} hours and {d} sheets per hour for {e} hours. How many sheets did it make?',a*b+d*e
        yield 'subtotal',f'Ryan earns ${a*2} per hour for {b*30} minutes and ${d} per hour for {e} hours. How much did he earn?',a*b+d*e
        yield 'subtotal',f'Rice costs ${a*2} per pound and oats cost ${d} per cup. How many dollars for {b*8} ounces of rice and {e} cups of oats?',a*b+d*e
        yield 'comparison',f'A tank holds {a} gallons. Another holds {b} quarts. How many more cups does the first hold?',abs(a*16-b*4)
        yield 'comparison',f'Lane earns ${a} per hour for {b} hours. Lynn earns ${d} per hour for {e} hours. What is the difference in dollars?',abs(a*b-d*e)
        yield 'last rate',f'There are {a} pears per bag and {b} pears per crate. If pears cost ${d} per pear, how many dollars for {e} bags and {f} crates?',(a*e+b*f)*d
        yield 'fractional sums',f'A vendor sells {a*2+1} ounces of raisins at $8 per pound and {b*2+1} cups of milk at $2 per quart. How many dollars is the total?',a+b+1


def isolated():
    import sys,inspect,time,numpy as np
    from pathlib import Path
    sys.path.insert(1,str(Path(__file__).resolve().parents[1]))
    from chat_compile import TurnCircuit,TurnToken
    import conversation,quantities,xunits,chart7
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
        xunits.extend(E)
        print('cost',c.params()-before,'compile',time.perf_counter()-t0,flush=True)
        free=1
        for g,val,level,proof in offers:
            proof(c.all(free,g))
            free=c.all(free,c.inv(g))
        print('with proof',c.params()-before,'readouts',len(c.explanations),flush=True)
    lib=_native()
    print('guarded blocks',len(c.guarded),flush=True)
    b=np.asarray(c.blocks,np.int32);l=np.asarray(c.links,np.int32);r=np.asarray(c.rows,np.int32)
    for idx,gate in c.guarded:b[idx,0]|=gate<<5
    assert lib.validate(r.ctypes.data,len(r),b.ctypes.data,len(b),l.ctypes.data,len(l)//3,c.size)
    checked=[]
    x=np.zeros(c.size,np.uint8)
    tmp=np.empty(len(l),np.uint8)
    d=Dialogue.__new__(Dialogue);d.base=t.lex;d.ids=d.base.copy();d.top=65535;d.display={};d.meta=dict(ticks=3,morphology=16,characters=24)
    def run(msg):
        tape=d.encode(msg)
        x.fill(0)
        lib.runphase(x.ctypes.data,tape.ctypes.data,len(tape),tape.shape[1],r.ctypes.data,b.ctypes.data,len(b),l.ctypes.data,len(l)//3,3,tmp.ctypes.data,0,len(tape))
        for g,bits,level,proof in sorted(offers,key=lambda i:-i[2]):
            if not x[g]:continue
            for gate,line in c.explanations:
                if x[gate]:
                    a,op,y,_,z=line
                    val=lambda p:int(x[p]@(1<<np.arange(len(p))))
                    m,n,res=(val(i['integer']) for i in (a,y,z))
                    calc=(m+n,m-n,m*n,m//n if n else None)[val(op['symbols'])]
                    assert calc==res,(m,n,res,calc)
                    checked.append(calc)

            return int(x[bits]@(1<<np.arange(32)))
        return None
    n=abstain=0
    for cat,msg,key in examples(3):
        n+=1
        answer=run(msg)
        assert answer==key,(cat,key,answer,msg)
        abstain+=key is None
    print('Isolated development probes passed',n,'including',abstain,'abstentions and',len(checked),'checked equations')

if __name__=='__main__':
    isolated()

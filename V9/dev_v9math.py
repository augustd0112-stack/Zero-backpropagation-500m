"""Recombine exchange shapes, directions and productive capacity."""
def cases():
    for a,b in ((4,3),(6,5),(8,7)):
        c=3*b
        d=a*c
        yield 'output',f'{a} printers produce {d} sheets in {b} hours. How many sheets will {a*2} printers produce in {b*3} hours at the same rate?',d*6
        yield 'swapped',f'In {b} hours, {a} workers make {d} parts. At this same rate how many parts will {2*a} workers make in {b*2} hours?',d*4
        yield 'time',f'{a} workers make {d} toys in {b} hours. How many hours will {a*2} workers need for {d*4} toys?',b*2
        yield 'direct',f'A driver travels {d} miles in {a} hours. At the same speed how far does she go in {2*a} hours?',d*2
        yield 'reverse',f'{a} painters take {b*2} hours to paint a house. How many hours will {a*2} painters need to paint the same house?',b
        yield 'division',f'A gardener has {d+1} seeds. Each pot holds {c} seeds. How many pots are needed to hold them all?',a+1
        yield 'remaining',f'A shop has {d+1} pears and packs them into groups of {a}. How many pears are left over?',1
        yield 'containers',f'Rae has {a} crates of {c} oranges. She eats 1 orange. She packs the rest into bags of {a} oranges. How many full bags can she make?',c-1
        yield 'packs',f'There are {a} crates of {b} melons and {b} boxes of {c} peaches. How many pieces of fruit are there altogether?',a*b+b*c
        yield 'independent orders',f'I buy {a} pens for ${b} each and {b} pads for ${c} each. What is the total cost?',a*b+b*c
        yield 'spend the rest',f'Sam bought {a} boxes of {c} cakes. Sam gave away {b} cakes. How many cakes does Sam have left?',d-b
        yield 'price',f'Ada has {a} bags of {c} marbles. She gives away {b} marbles and sells the rest at ${a} each. How much money does she earn?',(d-b)*a
if __name__=='__main__':
    import sys,numpy as np,inspect
    sys.path.insert(0,'dialogue_v8')
    from chat_compile import TurnCircuit,TurnToken
    import quantities,chart7,conversation,batches9,proportion9
    from chat_engine import _native
    from v5_engine import Dialogue
    c=TurnCircuit()
    t=TurnToken(c);t.root=c.alloc(16)
    with c.phase('read'):s=conversation.scan(c,t)
    ns=vars(quantities).copy()
    prefix=inspect.getsource(quantities.add).partition('    selections = []')[0]
    exec(prefix+'    return locals()\n',ns)
    with c.phase('last'):
        E=ns['add'](c,t,s,None)
        E['chart_roles7']=chart7.roles(E)
        answers=[]
        def emit(g,v,level,proof):
            answers.append((c.all(g,c.inv(v.bad)),v.bits,level))
        E['offer']=emit
        if len(sys.argv)>1:batches9.WIDTH=int(sys.argv[1])
        for mod in [proportion9,batches9]:
            before=c.params();mod.extend(E);print(mod.__name__,c.params()-before,flush=True)
    lib=_native()
    b=np.asarray(c.blocks,np.int32);l=np.asarray(c.links,np.int32);r=np.asarray(c.rows,np.int32)
    for idx,gate in c.guarded:b[idx,0]|=gate<<5
    assert lib.validate(r.ctypes.data,len(r),b.ctypes.data,len(b),l.ctypes.data,len(l)//3,c.size)
    x=np.zeros(c.size,np.uint8);tmp=np.empty(len(l),np.uint8)
    d=Dialogue.__new__(Dialogue);d.base=t.lex;d.ids=d.base.copy();d.top=65535;d.display={};d.meta=dict(ticks=3,morphology=16,characters=24)
    ok=0
    for i,(category,q,target) in enumerate(cases()):
        tape=d.encode(q);x.fill(0)
        lib.runphase(x.ctypes.data,tape.ctypes.data,len(tape),tape.shape[1],r.ctypes.data,b.ctypes.data,len(b),l.ctypes.data,len(l)//3,3,tmp.ctypes.data,0,len(tape))
        proposed=[int(x[bits]@(1<<np.arange(32))) for gate,bits,k in sorted(answers,key=lambda e:-e[-1]) if x[gate]]
        if proposed and proposed[0]==target:ok+=1
        elif i<12:print(category,target,proposed)
    print('matched',ok,i+1)

"""Typed rational paths, compiled into sparse threshold and ReLU layers.

A directed rate has two unit keys. Traversing it either way consumes the
matching key of the running balance. Integer scale factors are exact within
each family. Counts of unfamiliar nouns use their morphological keys.
All searches, range checks and choices are part of the serialized network.
"""
from itertools import permutations
from collections import namedtuple
import numpy as np
from circuits import Circuit
from quantities import _Amount
import arithmetic as ar
import witness

MAX_ITEMS=6
# Canonical units: cent, second, month, gram, ounce, milliliter, US fluid
# ounce, millimeter and inch. Calendar months have no fixed day conversion.
FAMILIES=(
 ((1,'cent cents pennies penny'),(100,'dollar dollars usd money cash')),
 ((1,'second seconds sec secs'),(60,'minute minutes min mins'),(3600,'hour hours hr hrs'),(86400,'day days'),(604800,'week weeks')),
 ((1,'month months'),(12,'year years')),
 ((1,'gram grams g'),(1000,'kilogram kilograms kilo kilos kg'),(1000000,'tonne tonnes')),
 ((1,'ounce ounces oz'),(16,'pound pounds lb lbs')),
 ((1,'milliliter milliliters millilitre millilitres ml'),(1000,'liter liters litre litres l')),
 ((1,'floz'),(8,'cup cups'),(16,'pint pints'),(32,'quart quarts'),(128,'gallon gallons')),
 ((1,'millimeter millimeters millimetre millimetres mm'),(10,'centimeter centimeters centimetre centimetres cm'),
  (1000,'meter meters metre metres m'),(1000000,'kilometer kilometers kilometre kilometres km kph')),
 ((1,'inch inches'),(12,'foot feet ft'),(36,'yard yards yd yds'),(63360,'mile miles mi mph')),
 # Frequent irregular plurals the default -s and -ies rule cannot join.
 *(( (1,words), ) for words in ('loaf loaves','leaf leaves','knife knives','shelf shelves',
    'pie pies','cookie cookies','brownie brownies','die dice','mouse mice','person people',
    'child children','woman women','man men','goose geese','potato potatoes','tomato tomatoes',
    'calf calves','wolf wolves','scarf scarves','life lives','half halves','wife wives')),
)
KEY=17
SCALE=20
Path=namedtuple('Path','num den key valid')
Edge=namedtuple('Edge','x y unit per debit valid')
def _cell(join=False):
    """Assemble one path extension. Reuse its static wiring layout only."""
    c=Circuit()
    c.packed=True
    A,O,N=c.all,c.any,c.inv
    a,b,k,u,v,p,q,g,scale=map(c.alloc,(32,32,KEY,32,32,KEY,KEY,KEY,32))
    ok,minus,usable=c.alloc(3)
    base=c.size
    if join:
        # A/B +/- U/V = (AV +/- BU) / BV. Compare cross-products
        # before taking an absolute difference. Disallow overflow even
        # when the final reduction would fit the requested unit.
        match=c.same(k,p)
        key=k
        av,oa=ar._product(c,a,v)
        bu,ob=ar._product(c,b,u)
        den,oc=ar._product(c,b,v)
        swap=A(minus,c.threshold([(z,1<<i) for i,z in enumerate(bu[:31])]+
                                 [(z,-(1<<i)) for i,z in enumerate(av[:31])],1))
        x,y=c.pick(swap,bu,av),c.pick(swap,av,bu)
        num,ot=ar._sum(c,x,y,minus)
        bc=bu
        error=O(oa,ob,oc,ot)
    else:
        rate=O(*q)
        forward=c.same(k,q)
        inverse=c.same(k,p)
        match=c.mux(rate,c.xor(forward,inverse),O(inverse,N(O(*k))))
        key=c.pick(A(rate,inverse),q,p)
        # Use the reciprocal exactly when the balance has numerator units.
        x=c.pick(forward,u,v)
        y=c.pick(forward,v,u)
        ac,oa=ar._product(c,a,x)
        bd,ob=ar._product(c,b,y)
        bc,oc=ar._product(c,b,u)
        total,ot=ar._sum(c,a,bc,minus)
        num=c.pick(rate,ac,total)
        den=c.pick(rate,bd,b)
        error=c.mux(rate,O(oa,ob),O(oc,ot))
    valid=A(ok,usable,match,O(*den),N(O(num[-1],den[-1],error)))
    # Conversion into requested units is a terminal projection. Never
    # reject a prefix solely because it has a fractional value.
    div,od=ar._product(c,den,scale)
    out,remainder,zero,bad=ar._divide(c,num,div)
    exact=A(valid,c.same(key,g),N(O(od,div[-1],zero,bad,*remainder)))
    outputs=np.asarray(num+den+key+[valid]+out+[exact]+x+y+bc+div,np.int32)
    raw=np.asarray(c.rows,np.int32)
    pos=[]
    i=0
    while i<len(raw):
        k=int(raw[i+2])
        end=i+3+2*(k if k>=0 else (-k-1)//4)
        pos.append(i)
        pos.extend(range(i+3,end,2))
        i=end
    pos=np.asarray(pos,np.int32)
    src=np.abs(raw[pos])
    sign=np.where(raw[pos]<0,-1,1).astype(np.int32)
    def apply(net,path,edge,goal,target):
        assert net.mask==8
        lut=np.arange(c.size,dtype=np.int32)
        lut[2:base]=path.num+path.den+path.key+edge.x+edge.y+edge.unit+edge.per+goal+target+[path.valid,edge.debit,edge.valid]
        lut[base:]+=net.size-base
        copy=raw.copy()
        copy[pos]=sign*lut[src]
        if not net.blocks or net.blocks[-1][0]!=net.mask:
            net.blocks.append([net.mask,len(net.rows),0])
        net.rows.frombytes(copy.tobytes())
        net.blocks[-1][2]=len(net.rows)
        net.nsyn+=c.nsyn
        net.nneur+=c.nneur
        net.size+=c.size-base
        z=lut[outputs].tolist()
        i=64+KEY
        return Path(z[:32],z[32:64],z[64:i],z[i]),z[i+1:i+33],z[i+33],z[i+34:i+66],z[i+66:i+98],z[i+98:i+130],z[i+130:]
    return apply

def extend(E):
    c,s,t,L,M,C,R,offer=[E[k] for k in ('c','s','t','lex','magnitudes','count','chart_roles7','offer')]
    A,O,N,h=c.all,c.any,c.inv,s.has
    n=MAX_ITEMS
    slots=range(n)
    keep=c.computations
    del c.computations
    def const(v):return c.const(v,32)
    def key(j):return c.const(j,16)+[1]
    def unit(j,scale):return key(j)+c.const(scale,SCALE)
    with c.phase('read'):
        W=R['W']
        lag=lambda x:ar._delay(c,x)
        q=R['q']
        nominal=R['nominal']
        at=R['at']
        hits=[(W(form),unit(j,mult)) for j,f in enumerate(FAMILIES,1) for mult,form in f]
        known=O(*(x for x,_ in hits))
        token=c.select(hits+[(N(known),R['key']+[0]+c.const(1,SCALE))],KEY+SCALE)
        def register(gate,value=token):
            dest=c.reg(len(value))
            ar._write(c,dest,gate,value)
            return dest
        stop=R['stop']
        before=R['before']
        nominal=A(O(known,nominal),N(W('and then also some total altogether other more less additional extra same different')))
        head=[register(A(before,at[i+1],nominal)) for i in slots]
        cash=R['mark'](A(L.number,lag(W('$'))))[:n]
        speed=R['item']('mph kph')
        denom=W('per each every a an')
        # A bare rate noun after a quantity, or a sentence-initial
        # distributive subject such as "Each crate holds ...".
        question_rate=A(q,N(R['qnum']),lag(W('per every')))
        tail=[register(A(nominal,at[i+1],lag(denom),N(question_rate),N(lag(lag(stop))),
                         O(N(q),lag(W('per every'))))) for i in slots]
        pre=[register(A(nominal,at[i],lag(W('each every')),O(lag(lag(stop)),int(i==0)),N(q))) for i in slots]
        pair=R['mark'](A(L.number,lag(W('per every'))))[:n]
        quantifier=W('many much')
        target=register(A(nominal,O(lag(quantifier),A(lag(W('more fewer less additional total')),lag(lag(quantifier)))),q))
        convert=register(A(known,lag(W('into in to')),N(before),N(lag(lag(W('for'))))))
        denominator=register(A(nominal,question_rate))
        debit=R['gap']('lost used spent removed gave donated ate consumed subtract minus wasted sold cut')
        request=R['asked']('cost costs price costed pay paid spend spent earn earned money dollars charged charge worth')
        connection=R['gap']('and plus minus also then together another extra additional combined')
    money=unit(1,100)
    base=[c.pick(cash[i],money,head[i]) for i in slots]
    target=c.pick(O(*target),target,c.pick(O(*convert),convert,c.pick(request,money,[0]*(KEY+SCALE))))
    goal=target[:KEY]
    card=[A(C[i],N(pair[i])) for i in slots]
    per_unit=[]
    counts=[]
    for i in slots:
        u=base[i]
        p=c.pick(speed[i],unit(2,3600),c.pick(O(*tail[i]),tail[i],pre[i]))
        if i+1<n:
            p=c.pick(pair[i+1],base[i+1],p)
            count=c.pick(pair[i+1],M[i+1].bits,const(1))
        else:count=const(1)
        per_unit.append(p)
        counts.append(count)
    # Normalize all occurrences in a family to the smallest unit actually
    # used in this problem, not necessarily the finest known unit. This
    # cancels common factors before products can exceed the integer range.
    labels=base+per_unit+[target,denominator]
    reduced=[[] for _ in labels]
    for j,f in enumerate(FAMILIES,1):
        if len(f)<2:continue
        smaller=0
        choices=[]
        for factor,_ in f:
            matches=[A(c.same(label[:KEY],key(j)),c.match(label[KEY:],factor)) for label in labels]
            found=O(*matches)
            choices.append((A(found,N(smaller)),factor))
            smaller=O(smaller,found)
            for idx,match in enumerate(matches):
                reduced[idx].extend((A(match,test),const(factor//v)) for test,v in choices if factor%v==0)
    scales={tuple(label):c.select(options+[(N(O(*(gate for gate,_ in options))),label[KEY:]+[0]*(32-SCALE))],32)
            for label,options in zip(labels,reduced)}
    def scale(m):return scales[tuple(m)]
    edges=[]
    normalized=[]
    for i,(u,p,count) in enumerate(zip(base,per_unit,counts)):
        x,ox=ar._product(c,M[i].bits,scale(u))
        y,oy=ar._product(c,count,scale(p))
        usable=A(card[i],O(*u[:KEY]),N(O(ox,oy,x[-1],y[-1])))
        edges.append(Edge(x,y,u[:KEY],p[:KEY],debit[i],usable))
        normalized.append((M[i].bits,scale(u),x,count,scale(p),y))
    query=O(E['query'],h('convert','equivalent to','expressed in'))
    caution=h('difference','than','half','double','triple','times','percent','%','ratio','twice','discount','profit','average','remaining balance','total time','faster','slower','/','-')
    compare=O(h('difference','how many more','how much more','how many fewer','how much less'),R['diff_ask'])
    blocker=h('half','double','triple','times','percent','%','ratio','twice','discount','profit','average','remaining balance','faster','slower','/','-','per cent')
    scoped=A(query,E['ordinary'],C[0],N(C[n]),O(*goal),N(blocker),N(pair[0]))
    by_rate=O(*denominator)
    atleast=O(*(A(e.valid,O(*e.per)) for e in edges))
    additive=O(*connection,*debit)
    changed=O(*(A(card[i],N(c.same(base[i][KEY:],target[KEY:]))) for i in slots))
    active=A(scoped,O(atleast,A(O(additive,compare),C[1]),A(changed,N(C[1]))))
    # Skip dormant final-phase cells when the question has no typed target.
    start=Path(c.pick(by_rate,scale(denominator),const(0)),const(1),denominator[:KEY],1)
    paths={():start}
    options={}
    apply=_cell()
    order=range(1,n+1)
    for length in order:
        with c.when(A(active,C[length-1])):
            for route in permutations(slots,length):
                prev=paths[route[:-1]]
                item=edges[route[-1]]
                cur,out,ok,x,y,bc,divisor=apply(c,prev,item,goal,scale(target))
                paths[route]=cur
                complete=A(*(N(card[i]) for i in slots if i not in route))
                options[route]=(A(ok,complete),out,x,y,bc,divisor)
    with c.when(active):
        # Shorter paths take precedence only if they consume all operands
        # (including explicit rate denominators). The first feasible order
        # is deterministic. Disagreeing feasible totals force abstention.
        picked={}
        free=1
        for route,(ok,*_) in options.items():
            picked[route]=A(free,ok)
            free=A(free,N(ok))
        value=c.select(((sel,options[route][1]) for route,sel in picked.items()),32)
        clash=O(*(A(ok,N(c.same(value,out))) for ok,out,*_ in options.values()))
        valid=A(N(free),N(clash),N(caution),N(compare))
    def initial(fire):
        for i,(a,b,x,d,e,y) in enumerate(normalized):
            witness.equation(c,A(fire,card[i],N(c.match(b,1))),a,witness.op(c,2),b,x)
            witness.equation(c,A(fire,card[i],O(*edges[i].per),N(c.match(e,1))),d,witness.op(c,2),e,y)
    def explain(fire):
        initial(fire)
        # Reverse reachability of the winning prefix, then forward readout.
        visit=picked.copy()
        for route in reversed(options):
            if len(route)>1:
                parent=route[:-1]
                visit[parent]=O(visit[parent],visit[route])
        # A single reader walks the chosen edge sequence. Projection size is
        # linear in depth, independent of how many paths were considered.
        old=start
        for depth in order:
            takes=[O(*(g for path,g in visit.items() if len(path)==depth and path[-1]==i)) for i in slots]
            def read(field,width):
                return c.select(((gate,getattr(e,field)) for gate,e in zip(takes,edges)),width)
            edge=Edge(read('x',32),read('y',32),read('unit',KEY),read('per',KEY),
                      O(*(A(t,e.debit) for t,e in zip(takes,edges))),1)
            cur,out,ok,x,y,bc,divisor=apply(c,old,edge,goal,scale(target))
            live=A(fire,O(*takes))
            rate=O(*edge.per)
            witness.equation(c,A(live,rate),old.num,witness.op(c,2),x,cur.num)
            witness.equation(c,A(live,rate,N(c.match(y,1))),old.den,witness.op(c,2),y,cur.den)
            if depth>1:
                witness.equation(c,A(live,N(rate),N(c.match(old.den,1))),old.den,witness.op(c,2),edge.x,bc)
                witness.equation(c,A(live,N(rate)),old.num,[edge.debit,0,0],bc,cur.num)
            terminal=A(fire,O(*(g for path,g in picked.items() if len(path)==depth)))
            witness.equation(c,A(terminal,N(c.match(scale(target),1))),cur.den,witness.op(c,2),scale(target),divisor)
            witness.equation(c,A(terminal,N(c.match(divisor,1))),cur.num,witness.op(c,3),divisor,out)
            old=cur
    def proof(fire):
        with c.when(fire):
            explain(fire)
    offer(A(active,valid),_Amount(c,value),level=4,proof=proof)


    # The simple chain above cannot add two separately converted balances.
    # Compute one typed ratio for each set of leaves, preserving fractional
    # subtotals until both sides are in a common dimension. A remaining
    # rate, e.g. the price of the combined mass, can be applied afterwards.
    join=_cell(True)
    def mask(route):return sum(1<<i for i in route)
    def rows(m):return [i for i in slots if m>>i&1]
    def choose(entries):
        free=1
        selected=[]
        for valid,p in entries:
            selected.append((A(free,valid),p))
            free=A(free,N(valid))
        return selected,N(free)
    def read(choices,live):
        return Path(c.select(((g,p.num) for g,p in choices),32),
                    c.select(((g,p.den) for g,p in choices),32),
                    c.select(((g,p.key) for g,p in choices),KEY),live)
    def as_edge(p,minus):return Edge(p.num,p.den,p.key,[0]*KEY,minus,p.valid)
    join_active=A(active,N(by_rate),C[1],O(compare,A(atleast,additive,C[3])))
    groups={}
    cases=[]
    full=1<<n
    bymask={m:[] for m in range(1,full)}
    for route,p in paths.items():
        if route:bymask[mask(route)].append((p.valid,p))
    with c.when(join_active):
        for m,items in bymask.items():
            if m==full-1:continue
            groups[m]=read(*choose(items))
        def complete(m):return A(*(N(card[i]) for i in slots if not m>>i&1))
        for i,left in groups.items():
            for j,right in groups.items():
                if j<=i or i&j:continue
                union=i|j
                both=as_edge(right,compare)
                total,out,ok,*_=join(c,left,both,goal,scale(target))
                # Adjacent spans beat interleaved pairings. This preserves
                # the scope of rates in "X for A hours and Y for B hours".
                spread=sum(max(rows(m))-min(rows(m))+1-m.bit_count() for m in (i,j))
                cases.append((spread,i,j,None,A(ok,complete(union)),out))
                for k in slots:
                    if union>>k&1:continue
                    more=edges[k]
                    _,result,passable,*_=apply(c,total,more,goal,scale(target))
                    good=A(passable,complete(union|1<<k),O(*more.per),N(compare))
                    cases.append((spread,i,j,k,good,result))
        cases.sort(key=lambda item:item[0])
        choices,available=choose((test,(i,j,k,out)) for _,i,j,k,test,out in cases)
        merged=c.select(((choose_it,out) for choose_it,(_,_,_,out) in choices),32)
        # Two equally local assignments with incompatible totals are
        # ambiguous. Decline instead of choosing by enumeration order.
        conflict=[]
        other=1
        for distance in sorted({z[0] for z in cases}):
            band=[(test,out) for d,_,_,_,test,out in cases if d==distance]
            conflict.append(A(other,O(*(A(test,N(c.same(merged,out))) for test,out in band))))
            other=A(other,N(O(*(test for test,_ in band))))
        consistent=A(available,N(O(*conflict)))
    def sum_proof(fire):
        with c.when(fire):
            initial(fire)
            def part(side):
                return read([(O(*(f for f,p in choices if p[side]==m)),path) for m,path in groups.items()],1)
            left,right=part(0),part(1)
            both=as_edge(right,compare)
            total,out,_,x,y,bu,divisor=join(c,left,both,goal,scale(target))
            sym=witness.op(c,2)
            av,_=ar._product(c,left.num,right.den)
            witness.equation(c,A(fire,N(c.match(right.den,1))),left.num,sym,right.den,av)
            witness.equation(c,A(fire,N(c.match(left.den,1))),left.den,sym,right.num,bu)
            witness.equation(c,fire,x,[compare,0,0],y,total.num)
            witness.equation(c,A(fire,N(c.match(total.den,1))),left.den,sym,right.den,total.den)
            gates=[O(*(f for f,p in choices if p[2]==k)) for k in slots]
            final=O(*gates)
            def fetch(field,w):return c.select(((f,getattr(p,field)) for f,p in zip(gates,edges)),w)
            extra=Edge(fetch('x',32),fetch('y',32),fetch('unit',KEY),fetch('per',KEY),0,1)
            ext,result,_,x,y,_,div=apply(c,total,extra,goal,scale(target))
            witness.equation(c,A(fire,final),total.num,sym,x,ext.num)
            witness.equation(c,A(fire,final,N(c.match(y,1))),total.den,sym,y,ext.den)
            for active_end,cur,dest,d in ((N(final),total,out,divisor),(final,ext,result,div)):
                witness.equation(c,A(fire,active_end,N(c.match(scale(target),1))),cur.den,sym,scale(target),d)
                witness.equation(c,A(fire,active_end,N(c.match(d,1))),cur.num,witness.op(c,3),d,dest)
    c.computations=keep
    offer(A(join_active,consistent),_Amount(c,merged),level=4,proof=sum_proof)


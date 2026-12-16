"""Set chart for event arithmetic. Used during weight construction only.

Two states per nonempty subset distinguish a subtotal from an application of
a price, capacity or rate. Non-neighboring operands may combine by a shared
noun or denominator. Every derivation consumes each operand exactly once.
"""
from collections import namedtuple
import numpy as np
import arithmetic
from circuits import Circuit
import witness
from quantities import _Amount

MAX_ITEMS = 6
WIDTH = 11
Node = namedtuple("Node","val cost live debit money clock pack rate multiplies divides weak")
def _template(inverse=False):
    # One copy of the arithmetic macro is constructed in local addresses.
    # Its internal wires are positive offsets following the input terminals.
    c=Circuit()
    c.packed=True
    x,y=[_Amount(c,c.alloc(32)) for _ in range(2)]
    base=c.size
    # Do not include the external validity flags. The caller gates these.
    product,overflow=([0]*32,0) if inverse else arithmetic._product(c,x.bits,y.bits)
    q,r,zero,error=arithmetic._divide(c,x.bits,y.bits)
    divbad=c.any(zero,error)
    raw=np.asarray(c.rows,np.int32)
    addresses=[]
    i=0
    while i<len(raw):
        addresses.append(i)
        k=int(raw[i+2])
        end=i+3+2*(k if k>=0 else (-k-1)//4)
        addresses.extend(range(i+3,end,2))
        i=end
    index=np.asarray(addresses,np.int32)
    original=np.abs(raw[index])
    signs=np.where(raw[index]<0,-1,1).astype(np.int32)
    outputs=np.array(product+[overflow]+q+[divbad]+r,dtype=np.int32)
    def apply(net,left,right):
        assert net.mask==8 and net.rows.itemsize==4
        mapping=np.arange(c.size,dtype=np.int32)
        mapping[2:base]=left+right
        mapping[base:]+=net.size-base
        clone=raw.copy()
        clone[index]=signs*mapping[original]
        if not net.blocks or net.blocks[-1][0]!=net.mask:
            net.blocks.append([net.mask,len(net.rows),0])
        net.rows.frombytes(clone.tobytes())
        net.blocks[-1][2]=len(net.rows)
        net.nsyn+=c.nsyn
        net.nneur+=c.nneur
        net.size+=c.size-base
        v=mapping[outputs].tolist()
        return _Amount(net,v[:32],v[32]),_Amount(net,v[33:65],v[65]),v[66:]
    return apply

def extend(E):
    import chart7
    c,s,t,L,M,C,offer=[E[k] for k in ('c','s','t','lex','magnitudes','count','offer')]
    A,O,N,X=c.all,c.any,c.inv,c.xor
    R=E.get('chart_roles7') or chart7.roles(E)
    h=s.has
    n=MAX_ITEMS
    assert 3<=n<=6
    slots=range(n)
    def same(u,v):return A(O(*u),c.same(u,v))
    def noun(i,j):return O(*(same(R[x][i],R[y][j]) for x in ('fst','snd') for y in ('fst','snd')))
    def bound(i,j):return O(*(same(R[x][i],R[y][j]) for x in ('fst','snd') for y in ('tail','types')))
    with c.phase('read'):
        w=R['W']
        gap=R['gap']
        ask=R['asked']
        mark=R['mark']
        lag=lambda bit:arithmetic._delay(c,bit)
        a=R['before']
        near=O(a,lag(a),lag(lag(a)),lag(lag(lag(a))))
        def post(words):
            return mark(A(near,w(words),N(R['q'])))[1:]
        def prefix(words):
            return mark(A(L.number,lag(w(words))))[:6]
        per=post('per each apiece every daily weekly yearly monthly annually hourly')
        freq=R['item']('times sessions rounds shifts trips stops rides lessons classes jobs laps batches')
        denom=gap('per apiece each every daily weekly monthly yearly annually hourly')
        package=gap('contains contain holding holds hold filled packed carrying carries carry containing storing making makes packs fill with of')
        buying=gap('bought buy buys shopping purchased purchases paid pays spends spent ordered orders chose selected costs costing spends uses used sold gives gave ate eats distributed sent sold selling donates donated')
        selling=gap('earns earned sells sell sold income generates makes profits received paid collects collected')
        minus=gap('removed lost spent spends pays paid gave gives gifted gave donated discarded spoiled ate eaten eats used uses takes took gives sent consumed distributed cost costs expenses bought buys purchased sold sells')
        budget=gap('had has have started saved budget wallet purse available brought brings earned balance deposited owns left cash total')
        label=gap('cost costs costed priced price charge charges worth priced sells selling earns earned makes made costing pays paid earn receive receives get gets')
        forlink=prefix('for at in over during by after throughout within')
        part=gap('evenly equally divided distributed among split dividing grouped packages shared shares')
        unit=gap('for at')
        sequence=gap('and but next then second another also plus more additional likewise besides further too')
        capacity=gap('fits hold holds seats capacity contains carry carries fit seat')
        daily=gap('daily weekly yearly monthly annually hourly')
        divide_ask=ask('each per apiece equally evenly share split')
        cost_ask=ask('paid pay spends spend cost costs price charge earn earned earns income revenue profit dollars money cash change expenditure receive worth')
        rate_ask=ask('long days hours minutes weeks months years trips lessons shifts')
        loss_ask=ask('left remains remaining remain unused still away balance change unspent saved leftover keeps keep')
        total_ask=ask('altogether total together combined both overall all')
        diff_ask=ask('difference more fewer less greater longer shorter')
        profit_ask=ask('profit profits gain gains')
        pred=lag(w('a an per each every'))
        kinds=('second seconds','minute minutes','hour hours','day days night nights','week weeks','month months','year years')
        adj=('','','hourly','daily','weekly','monthly','annually yearly')
        time_units=[R['item'](k) for k in kinds]
        time_denoms=[mark(O(A(pred,w(k)),w(ad) if ad else 0))[1:] for k,ad in zip(kinds,adj)]
    cash=[O(E['money'][i],R['cash'][i]) for i in slots]
    anycash=O(*cash)
    clock=R['clock']
    group=R['group']
    value=O(cost_ask,A(anycash,h('how much','total price','total value','total cost')))
    profit=O(profit_ask,h('net profit','profit made','made a profit'))
    remaining=O(loss_ask,h('left over','left after','remaining','balance','change back'))
    difference=O(diff_ask,h('how much more','how many more','how much less','how many fewer','how much longer'))
    total=O(total_ask,E['total'])
    floor=h('how many full','how many complete','how many whole','how many groups of','how many can','how many bags can')
    ceiling=h('at least','how many more trips','how many trips are needed','how many boxes are needed','minimum number','fewest','will be needed','would be needed')
    residue=h('left over after','leftover after','remainder','left unpacked','left ungrouped')
    partition=[O(cut,A(O(floor,ceiling,residue),cap)) for cut,cap in zip(part,capacity)]
    division=O(floor,ceiling,residue,*part,divide_ask,h('equally among','average per','how many can','how many could','how long will','how long would','how long does','how many hours','how many days','how many weeks','how many trips','how many groups','how many bags','how many boxes'))
    rescale=h('at this rate','at that rate','same rate','same speed','same price','same unit price','same cost','same pace','at this price','at that price','for the same','same number of','same amount','per unit','same distance')
    every=O(*denom,*freq,h('each','per','every','at a rate','at the rate','a day','an hour','a week','a month','a year','each day'))
    # Rate denominators are event-local. A rate in one sentence cannot
    # turn the next independent amount into a rate.
    duration=[O(*(d[i] for d in time_denoms)) for i in slots]
    stock=[A(cash[i],budget[i],N(label[i]),N(per[i])) for i in slots]
    price=[A(cash[i],N(stock[i]),O(per[i],label[i],N(budget[i]),forlink[i])) for i in slots]
    charged=[A(O(price[i],buying[i],minus[i]),N(stock[i])) for i in slots]
    requested=O(E['query'],h('how much','how many','how long','how far','what is','what amount','what was','what will','calculate the','what would','find the total'))
    unsafe=h('ratio','average','mean','median','age','old','older','younger','years ago','of the following','which of','letters','objects','characters','different ways','combination','probability','equation','percent','percentage','discount','times as','times more','times less','as many','as much as','twice','double','triple','thrice','half','quarter','thirds','speed limit','rectangle','square','square feet','cents','cent','overtime','how many different','how many ways','how many more than','how many times as','how many times does','how many digits','how many words','multiples of','what time','in alphabetical order','sequence','whole number','round up','rounded','mixes','originally','start with','what did','rest of','how much per','time did','enough money','change in','<','>','^','+','-','*','/','=','%')
    clean=A(requested,E['ordinary'],C[2],N(C[n]),N(unsafe),N(E['percentage']),N(E['fraction_word']),
            N(A(E['expr'],N(E['bad']))),s.count[9])
    # Only hard-wired coefficients and register addresses survive compilation.
    # Descriptions of all intermediate calculations remain local to this builder.
    saved=c.computations
    del c.computations
    macro=_template()
    reciprocal=_template(True)
    def integer(k):return c.const(k,WIDTH)
    def sum_scores(x,y):return arithmetic._addc(c,x,y)[0]
    def points(base,pairs):
        xs=[integer(base)]+[[f if b else 0 for b in integer(k)] for k,f in pairs]
        while len(xs)>1:
            xs=[sum_scores(x,y) for x,y in zip(xs[::2],xs[1::2])]+([xs[-1]] if len(xs)%2 else [])
        return xs[0]
    def ge(x,y,k=0):
        return c.threshold([(z,1<<i) for i,z in enumerate(x)]+[(z,-1<<i) for i,z in enumerate(y)],k)
    def members(mask):return [i for i in slots if mask>>i&1]
    def bitset(mask,col):return O(*(col[i] for i in members(mask)))
    # If a quoted subtotal covers several containers or several periods,
    # first infer the unit rate over either composite block. A later event
    # may consume that rate elsewhere in the chart. Both children must be
    # dimensionally distinct and the rate must be explicitly requested.
    rate_link=[O(forlink[i],unit[i],part[i],R['during'][i]) for i in slots]
    def rel(i,j):
        assert i<j
        adjacent=j==i+1
        equal=noun(i,j)
        related=O(bound(i,j),bound(j,i))
        timer=O(*(O(A(u[i],d[j]),A(u[j],d[i])) for u,d in zip(time_units,time_denoms)))
        purchase=O(A(price[j],N(cash[i])),A(price[i],N(cash[j])))
        clocked=O(A(clock[i],O(per[j],duration[j],freq[j],price[j],daily[j])),A(clock[j],O(per[i],duration[i],freq[i],price[i],daily[i])))
        contain=A(group[i],package[j],N(equal),N(minus[j]),N(sequence[j]))
        shared=A(adjacent,O(denom[j],per[j],denom[j+1]),N(equal),N(A(cash[i],cash[j])))
        parallel=A(sequence[j],N(A(denom[j],N(per[i]))))
        associates=A(adjacent,O(shared,contain,A(purchase,O(unit[j],label[j],forlink[j],per[j],per[i])),A(clock[j],forlink[j]),A(clocked,N(equal))),N(A(parallel,N(related),N(contain))))
        divide=A(adjacent,O(part[j],A(division,O(capacity[j],denom[j+1],R['scale_ask'])),A(per[i],rate_ask,N(total))))
        return (related,timer,A(equal,N(X(cash[i],cash[j]))),associates,A(adjacent,parallel),A(adjacent,contain),A(adjacent,divide),A(related,purchase),A(adjacent,O(minus[j],R['plus'][j],R['period'][j])),A(adjacent,purchase),A(adjacent,clocked))
    edges={(i,j):rel(i,j) for i in slots for j in range(i+1,n)}
    def relation(l,r):
        li,ri=members(l),members(r)
        links=[edges[min(i,j),max(i,j)] for i in li for j in ri]
        return tuple(O(*term) for term in zip(*links))
    # Every occupied subgraph can be either a signed subtotal or a scaled
    # event. Keep the better derivation of each type. Data-dependent ties
    # prefer the earliest compact split in surface order.
    nodes={}
    routes={}
    for i in slots:
        active=C[i]
        negate=A(O(A(remaining,minus[i]),A(profit,buying[i],N(selling[i]))),N(A(i==0,N(profit))))
        if i:
            negate=O(negate,A(remaining,anycash,stock[0],O(charged[i],cash[i])))
        nodes[1<<i,0]=Node(M[i],integer(0),A(active,N(M[i].bad)),negate,cash[i],
                         clock[i],O(group[i],freq[i]),O(per[i],duration[i]),0,0,0)
    def choose(options):
        # Carry backpointers through a balanced tournament over valid parses.
        def tree(lo,hi):
            if hi-lo==1:
                v=options[lo][0]
                return v.live,v.cost,lambda f:[f]
            mid=(lo+hi)//2
            a,x,left=tree(lo,mid)
            b,y,right=tree(mid,hi)
            win=A(a,O(N(b),ge(x,y)))
            return O(a,b),c.pick(win,x,y),lambda f:left(A(f,win))+right(A(f,N(win)))
        live,score,propagate=tree(0,len(options))
        picks=propagate(live)
        data=c.select([(p,opt[0].val.bits+list(opt[0][3:])) for p,opt in zip(picks,options)],40)
        return Node(_Amount(c,data[:32]),score,live,*data[32:]),[(p,*opt[1:]) for p,opt in zip(picks,options)]
    def evaluate(mask):
        candidates=[[],[]]
        parts=[]
        l=(mask-1)&mask
        while l:
            r=mask^l
            if (l&-l)<(r&-r):parts.append((l,r))
            l=(l-1)&mask
        for l,r in sorted(parts,key=lambda lr:(max(members(lr[0]))>min(members(lr[1])), -lr[0].bit_count())):
            crossing=max(members(l))>min(members(r))
            near=any(abs(i-j)==1 for i in members(l) for j in members(r))
            named,timed,samekind,paired,joined,packaged,divide,priced,changed,dealt,clocked=relation(l,r)
            strong=O(named,timed)
            if crossing:
                paired=A(paired,strong)
                dealt=A(dealt,strong)
            single=l.bit_count()==r.bit_count()==1
            forward=A(bitset(r,partition),N(bitset(l,partition)))
            backward=A(bitset(l,partition),N(bitset(r,partition)))
            divisor=O(A(forward,r.bit_count()==1),A(backward,l.bit_count()==1))
            for a in range(1+(l.bit_count()>1)):
                for b in range(1+(r.bit_count()>1)):
                    id1,id2=(l,a),(r,b)
                    u,v=nodes[id1],nodes[id2]
                    valid=A(u.live,v.live)
                    subtotal=sum_scores(u.cost,v.cost)
                    diff=X(u.debit,v.debit)
                    root=A(C[mask.bit_length()-1],N(C[mask.bit_length()])) if mask==(1<<mask.bit_length())-1 else 0
                    diffop=A(root,difference)
                    subtract=O(diff,diffop)
                    flip=A(subtract,ge32(v.val.bits,u.val.bits))
                    left=v.val.pick(flip,u.val)
                    right=u.val.pick(flip,v.val)
                    out=left.plus(right,subtract)
                    negative=A(N(diffop),c.mux(flip,v.debit,u.debit))
                    matching=A(c.eq(u.money,v.money),c.eq(u.clock,v.clock))
                    separate=A(near,O(joined,changed,samekind,diffop,diff))
                    concrete=A(matching,O(separate,A(u.money,v.money),A(u.multiplies,v.multiplies)))
                    added=points(6 if near else 0,[(13,matching),(12,separate),(6,samekind),
                         (5,joined),(6,diff),(8,diffop),(7,A(u.money,v.money)),(6,A(u.multiplies,v.multiplies)),(4,A(u.rate,v.rate))])
                    distinct_prices=A(single,u.money,v.money,O(u.rate,v.rate),N(remaining),N(profit),N(diffop))
                    # Durations cannot be added to item counts. Unapplied
                    # prices must first bind to an item or duration before
                    # their subtotals can be combined with a settled charge.
                    unsettled=A(u.money,v.money,X(u.rate,v.rate),N(remaining),N(profit),N(diffop))
                    ok=A(valid,N(out.bad),N(distinct_prices),N(unsettled),matching)
                    plus=Node(out,sum_scores(subtotal,added),ok,negative,u.money,O(u.clock,v.clock),
                              A(u.pack,v.pack),A(u.rate,v.rate),O(u.multiplies,v.multiplies),O(u.divides,v.divides),O(u.weak,v.weak,N(concrete)))
                    candidates[0].append((plus,id1,id2,left.bits,[subtract,0,0],right.bits,out.bits))
                    money=X(u.money,v.money)
                    dual=A(u.money,v.money)
                    scale=O(X(u.clock,v.clock),X(u.pack,v.pack))
                    rate=O(u.rate,v.rate)
                    # The smaller lexical role provides the denominator when
                    # a question asks for the number of groups or periods.
                    norm=A(single,near,O(A(u.money,N(v.money),unit[min(members(r))],N(rate),N(division)),
                                         A(v.money,N(u.money),unit[min(members(r))],N(rate),N(division))))
                    batch=A(rescale,N(root),N(rate),O(money,X(u.clock,v.clock)),N(dual),
                            O(bitset(r,rate_link),bitset(l,rate_link)),N(O(u.divides,v.divides)))
                    asdiv=O(batch,A(root,division,N(A(value,N(divide_ask),N(rate_ask))),N(A(remaining,N(divide_ask),N(rate_ask),N(residue)))),
                            norm,A(dual,division,root))
                    reverse=O(A(norm,v.money),A(N(norm),u.rate,N(v.rate)),A(N(norm),u.pack,N(v.pack),N(u.money),N(v.rate)))
                    reverse=c.mux(batch,O(v.money,A(N(money),u.clock)),reverse)
                    reverse=c.mux(divisor,backward,reverse)
                    top=v.val.pick(reverse,u.val)
                    bottom=u.val.pick(reverse,v.val)
                    mul,div,rem=macro(c,top.bits,bottom.bits)
                    # For composite groups there can be two coherent ways
                    # to cancel an unknown denominator. Evaluate the inverse
                    # independently and demand exact divisibility. Explicit
                    # roles always take precedence over numeric feasibility.
                    if l.bit_count()>1 and r.bit_count()>1:
                        _,inv,invrem=reciprocal(c,bottom.bits,top.bits)
                        use_inv=A(asdiv,N(O(norm,forward,backward,rate,ceiling,floor,residue)),
                                  O(div.bad,*rem),N(O(inv.bad,*invrem)),O(*top.bits),O(*bottom.bits))
                        top,bottom=bottom.pick(use_inv,top),top.pick(use_inv,bottom)
                        div=inv.pick(use_inv,div)
                        rem=c.pick(use_inv,invrem,rem)
                    base_q=div
                    rounded=A(root,O(floor,ceiling,residue),N(norm))
                    div=_Amount(c,div.bits,O(div.bad,A(O(*rem),N(rounded))))
                    plusone=A(rounded,ceiling,O(*rem))
                    plusq=div+_Amount(c,[plusone]+[0]*31)
                    mod=A(rounded,residue)
                    div=_Amount(c,rem,div.bad).pick(mod,plusq)
                    product=div.pick(asdiv,mul)
                    align=A(near,N(crossing),O(paired,packaged,clocked,A(dealt,rate),A(rate,scale,N(joined))))
                    coarse=O(strong,align,norm,batch,A(asdiv,divide),A(dealt,N(joined)))
                    # Avoid rewarding an unconsumed price or duration a second
                    # time after its matching factor has already applied.
                    field=A(single,strong)
                    gain=points(6 if near else 0,[(15,named),(17,timed),(14,align),(8,field),(7,packaged),
                          (7,priced),(8,A(money,rate)),(6,A(scale,rate)),(7,A(dealt,rate)),(12,asdiv),
                          (5,A(single,paired)),(6,A(near,scale,N(joined))), (7,norm),(20,A(asdiv,divisor)),(11,batch)])
                    # A matching name inside an already settled event is
                    # not an invitation to multiply it by a second amount.
                    settled=A(N(single),N(asdiv),N(rate),N(packaged),
                              O(u.multiplies,v.multiplies),N(O(u.pack,v.pack)),
                              N(O(A(u.money,N(v.money),v.clock),A(v.money,N(u.money),u.clock))))
                    acceptable=A(valid,N(settled),N(product.bad),O(N(dual),asdiv),O(N(crossing),strong),O(coarse,A(near,O(rate,money,scale,every))))
                    scaled=Node(product,sum_scores(subtotal,gain),acceptable,O(u.debit,v.debit),money,
                              A(N(money),c.mux(asdiv,c.mux(reverse,v.clock,u.clock),A(u.clock,v.clock))),
                              A(u.pack,v.pack),O(batch,norm,A(u.rate,v.rate)),O(u.multiplies,v.multiplies,N(asdiv)),O(u.divides,v.divides,asdiv),O(u.weak,v.weak,N(coarse)))
                    candidates[1].append((scaled,id1,id2,top.bits,[A(asdiv,N(mod)),N(A(asdiv,mod)),A(asdiv,mod)],bottom.bits,product.bits,base_q.bits,A(plusone,asdiv,N(mod))))
        for kind in (0,1):nodes[mask,kind],routes[mask,kind]=choose(candidates[kind])
    def ge32(x,y):
        # Amounts are nonnegative. Ignore the sign bit to keep the signed
        # 32-bit accumulation in range even on a rejected hypothesis.
        return ge(x[:31],y[:31],1)
    for length in range(2,n+1):
        for mask in range(1,1<<n):
            if mask.bit_count()==length:
                with c.when(C[mask.bit_length()-1]):evaluate(mask)
    c.computations=saved
    def proof(node):
        # Follow only the selected derivation back to the input leaves.
        def show(fire):
            active={node:fire}
            lines=[]
            for target in reversed(list(routes)):
                if target not in active:continue
                for sel,u,v,x,op,y,z,*extra in routes[target]:
                    gate=A(active[target],sel)
                    for parent in (u,v):active[parent]=O(active.get(parent,0),gate)
                    if extra and extra[1]:
                        baseq,rounded=extra
                        lines.append((A(gate,rounded),baseq,[0]*3,c.const(1,32),z))
                        z=c.pick(rounded,baseq,z)
                    lines.append((gate,x,op,y,z))
            for args in reversed(lines):witness.equation(c,*args)
        return show
    for k in range(3,n+1):
        mask=(1<<k)-1
        card=A(C[k-1],N(C[k]))
        for kind in (0,1):
            key=mask,kind
            value_at=nodes[key]
            other=nodes[mask,1-kind]
            win=O(N(other.live),ge(value_at.cost,other.cost,kind))
            scope=O(every,O(*clock[:k]),O(*group[:k]),anycash)
            direct=A(clean,card,scope,win,value_at.live,N(value_at.debit),value_at.multiplies,
                      c.eq(value_at.money,A(value,anycash)),N(A(division,N(value_at.divides),N(total),N(value))),
                      N(A(remaining,h('need more','needs more','needed','needs to','still need','still needs','how much more'))))
            score=value_at.cost
            relevant=O(value,total,difference,remaining,h('how far','how long','how many','how much','in all'))
            strong=A(direct,relevant,N(value_at.weak),ge(score,integer(32*(k-1))),
                     O(A(anycash,value),A(every,N(anycash)),A(N(anycash),O(*group[:k]))),
                     N(h('another','less than','more than','fewer than','in a year','in a week','in a month','in an hour','every other','per week for','average','halfway')))
            offer(strong,value_at.val,level=4,proof=proof(key))
            offer(A(direct,ge(score,integer(22*(k-1)))),value_at.val,level=2,proof=proof(key))
            offer(A(direct,ge(score,integer(15*(k-1)))),value_at.val,level=1,proof=proof(key))

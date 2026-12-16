"""Grouped transactions, residuals and integer allocation.
Two multiplicative terms can be netted and then converted by a third
group. All observations are used exactly once. Compiled circuits only.
"""
import numpy as np
import arithmetic as ar
from circuits import Circuit
from netstory import UNITS
import witness

WIDTH=11

def template():
    # Share the arithmetic of full batches, remainders and ceilings.
    c=Circuit()
    c.packed=True
    a,b,d=[c.alloc(32) for _ in range(3)]
    subtract,ceiling,residue,division,negative=c.alloc(5)
    base=c.size
    x,error=ar._sum(c,a,b,subtract)
    y,ye=ar._product(c,x,d)
    q,r,zero,diverr=ar._divide(c,x,d)
    up=c.all(ceiling,c.any(*r))
    raised,e=ar._sum(c,q,[up]+[0]*31)
    answer=c.pick(division,c.pick(residue,r,raised),y)
    bad=c.any(error,x[-1],answer[-1],negative,c.mux(division,c.any(zero,diverr,e),ye))
    out=np.asarray(answer+[bad]+x+q+r,np.int32)
    raw=np.asarray(c.rows,np.int32)
    pos=[]
    i=0
    while i<len(raw):
        h=int(raw[i+2])
        end=i+3+2*(h if h>=0 else (-h-1)//4)
        pos.append(i)
        pos.extend(range(i+3,end,2))
        i=end
    idx=np.asarray(pos,np.int32)
    signs=np.where(raw[idx]<0,-1,1).astype(np.int32)
    src=np.abs(raw[idx])
    def apply(net,a,b,d,sub,ceil,rem,div,neg):
        remap=np.arange(c.size,dtype=np.int32)
        remap[2:base]=a+b+d+[sub,ceil,rem,div,neg]
        remap[base:]+=net.size-base
        data=raw.copy()
        data[idx]=signs*remap[src]
        assert net.blocks[-1][0]==net.mask==8
        net.rows.frombytes(data.tobytes())
        net.blocks[-1][2]=len(net.rows)
        net.nsyn+=c.nsyn
        net.nneur+=c.nneur
        net.size+=c.size-base
        v=remap[out].tolist()
        return v[:32],v[32],v[33:65],v[65:97],v[97:]
    return apply

def extend(E):
    c,t,L,s,Q,R,offer=(E[k] for k in ('c','t','lex','s','Q','chart_roles7','offer'))
    A,O,N,h=c.all,c.any,c.inv,s.has
    old=c.computations
    del c.computations
    n=WIDTH
    values=list(E['magnitudes'])
    with c.phase('read'):
        W=R['W']
        lag=lambda v:ar._delay(c,v)
        C=E['count'][:]
        extra=c.reg(n+1-len(C))
        ar._write(c,extra,L.number,[C[-1]]+extra[:-1])
        C+=extra
        slots=[A(N(x),C[i-1] if i else 1) for i,x in enumerate(C)]
        for j in range(len(values),n):
            x=c.reg(32)
            ar._write(c,x,A(slots[j],L.number),L.value)
            values.append(Q(x))
        prev=lag(L.number)
        def mark(f):return [ar._sticky(c,A(j,f)) for j in slots]
        def word(forms):return mark(A(prev,W(forms)))[1:]
        def gap(forms):return mark(W(forms))
        group=word(UNITS['group']+' containers vehicles teams vans buses plates rolls shelves rows rooms classrooms students people friends workers bags bins baskets packages crates packs cases layers cartons')
        time=word('days day weeks week month months hours hour years year trips nights')
        dollars=word('dollars dollar coins euros')
        money=[O(x,y) for x,y in zip(mark(A(L.number,lag(W('$ € £')))),dollars)]
        connect=gap('and plus also another more bought buys receives added additional collected again then but gains got found made earned grew')
        boundary=gap('. ; ? !')
        decrease=gap('lose loses lost gave gives give donated donates donate sold sells used uses broke broken ate eats consumed reserved removed wasted discarded spends spent keeps saved set damaged spoiled rotten throws threw leaves leaves paid pays takes took apart')
        placed=gap('each per every into at among between holding hold holds contain containing contains with capacity fits fit seat seats carry carries cost costs costs requires takes priced rate apiece evenly divided split grouping equally groups')
        denominator=gap('split divides divided shared share distributes distributed packs packed divides among evenly equally seats fit fits holds hold puts put groups grouped requires needs need into')
        unit=gap('each every per apiece')
        reference=gap('of containing contains with in holds hold filled having packed carrying contains consisting')
        rate_after=mark(A(O(prev,lag(prev),lag(lag(prev))),W('each apiece per every')))[1:]
        keys=[]
        root=lag(t.root)
        key=c.pick(O(*root),root,L.id)
        for j in range(n):
            r=c.reg(16)
            ar._write(c,r,A(slots[j+1],prev,L.word,N(L.numeral)),key)
            keys.append(r)
    net=h('remaining','the rest','unsold','left','leftover','left over','after selling','after giving','after using','now has','now have','still have','still has')
    amount=O(R['value_ask'],R['asked']('money dollars earned earn earnings price revenue cost pay spent charge profit cash'),h('how much money','how much did','how much will','what is the cost','how much can','how much would'))
    total=O(R['total_ask'],h('combined','altogether','in all','a total','the total','total cost'))
    purchase=h('sell','sold','sells','selling','buys','bought','priced','cost','costs','price','earns','earned','charge','charged','pay','paid','spend','spends')
    compare=h('how many more','how much more','how many fewer','how much less','difference between','more than','less than')
    distribution=h('divided','divides','divide','share','shared','splits','split','equally','evenly','distributed','distribute','among','between','per person','each person','each child','per group','per student')
    packing=h('in each','into groups','fit','fits','can hold','can carry','holds','seats','per container','each holds','holds up to','seats','per box','per row','per bag','per bus','per car','per pack','each can','packs of','batches of','packed into','requires','capacity','full','complete','groups of','at most')
    capacity=h('need','needs','needed','necessary','required','at least','minimum','all of','to hold','to carry','to transport','to fit','to seat','enough')
    full=h('full','whole','complete','completely filled','maximum','can make','can buy','can fill','can pack','can form','can afford','can assemble','can sell','can get','at most')
    residue=A(net,O(distribution,h('full','remainder','left over','groups of','in each','after packing','leftover','leftovers')),N(amount),N(capacity))
    ceiling=A(capacity,N(full),N(residue))
    partition=A(O(distribution,A(packing,O(full,capacity,residue))),N(A(amount,purchase)))
    loss=O(*decrease)
    mult=O(h('each','every','per','apiece','contains','in each','holding','with','of'),O(*group))
    priced=A(O(*money),purchase,amount)
    clean=A(E['query'],E['ordinary'],C[1],N(C[n]),N(E['percentage']),N(E['fraction_word']),
        N(h('discount','interest','tax','twice','double','thrice','tripled','half','one third','percent','cents','dozen','two thirds','average','times as','for every','for each of the','ratio','years ago','years old','times more','at the same rate','twice as','each other','per hour for','originally','before','initially','remaining money','profit','decrease by','increase by','/','%','-','+','=')),
        N(compare),N(A(capacity,R['shortage_ask'],N(packing),N(distribution))))
    # Currency is a separate dimension. Exclude unit prices when the
    # query asks how many physical items remain. A stock ledger tracks
    # inventory independently of the cash flow.
    clean=A(clean,N(A(O(*money),N(amount),N(partition))))
    E['container_chain9']=A(mult,N(priced),N(partition),N(loss),
        O(*(A(group[j-1],reference[j],O(group[j],unit[j+1],rate_after[j])) for j in range(1,n))),
        O(*(A(boundary[j],unit[j]) for j in range(1,n))))
    active=A(clean,O(partition,A(priced,mult),A(C[2],mult,O(total,net,loss))))
    # Nodes form products. Their links provide evidence for contiguous
    # grouping, coordination, repeated noun units or explicit rate syntax.
    edges={}
    for j in range(1,n):
        pause=O(connect[j],boundary[j])
        same=A(O(*keys[j-1]),c.same(keys[j],keys[j-1]))
        container=A(group[j-1],reference[j],N(same))
        rate=O(placed[j],rate_after[j],time[j],A(money[j],purchase))
        attach=A(N(pause),N(decrease[j]),N(same),O(rate,container))
        edges[j]=attach,O(pause,decrease[j],same),container
    marked=[]
    for j in range(n):
        by_after=A(N(boundary[j+1]),O(unit[j+1],rate_after[j]))
        divisor=A(O(A(group[j],distribution),A(denominator[j],N(money[j])),A(by_after,N(group[j])),A(unit[j],N(group[j]))),
                N(A(decrease[j],N(denominator[j]))))
        marked.append(divisor)
    terms={0:Q(1)}
    cell=template()
    gates=[A(active,C[j-1],N(C[j])) for j in range(2,n+1)]
    classes=[]
    def indices(mask):return [j for j in range(n) if mask>>j&1]
    def anyof(mask,bits):return O(*(bits[i] for i in indices(mask)))
    def contiguous(mask):
        if not mask:return True
        seq=indices(mask)
        return len(seq)==seq[-1]-seq[0]+1
    # For each observation count, enumerate disjoint partitions. Each
    # clause retains its own multiplier. Parentheses can extend over a gap
    # only when another independent group fills that gap.
    for k in range(1,n+1):
        with c.when(A(active,C[k-1])):
            for m in range(1<<(k-1),1<<k):
                low=m&-m
                terms[m]=values[k-1] if m==low else terms[m^low]*values[low.bit_length()-1]
    for k,gate in enumerate(gates,2):
        with c.when(gate):
            allmask=(1<<k)-1
            # Candidate roles are assigned by a maximum-evidence tournament.
            props=[]
            for factor in range(allmask):
                if factor and not contiguous(factor):continue
                remaining=allmask^factor
                left=remaining
                while left:
                    right=remaining^left
                    if right and (left&-left)>(right&-right):
                        left=(left-1)&remaining
                        continue
                    if not (contiguous(left) or contiguous(right)):
                        left=(left-1)&remaining
                        continue
                    if not right and not factor and k==2:
                        left=(left-1)&remaining
                        continue
                    l,r,f=terms[left],terms[right] if right else Q(0),terms[factor]
                    side=[0 if left>>j&1 else 1 if right>>j&1 else 2 for j in range(k)]
                    breaks=[j for j in range(1,k) if side[j]!=side[j-1]]
                    glued=[j for j in range(1,k) if side[j]==side[j-1]]
                    separation=A(*(edges[j][1] for j in breaks if 2 not in (side[j-1],side[j])))
                    joins=A(*(edges[j][0] for j in glued))
                    prices=O(anyof(left,money),anyof(right,money))
                    bill=A(priced,anyof(factor,money),N(prices))
                    denominator_ok=A(int(bool(factor)),anyof(factor,marked),N(anyof(factor,money)))
                    diff=anyof(right,decrease)
                    negative=anyof(left,decrease) if left&1==0 else 0
                    # An additive join can contain two prices only if they
                    # were each applied to their own quantity.
                    conform=O(N(priced),bill,A(prices,N(anyof(factor,money)),
                            int(bool(right)),anyof(left,money),anyof(right,money)))
                    eligible=A(conform,N(O(l.bad,r.bad,f.bad,negative)),N(c.ge(2,*(money[j] for j in indices(left)))),
                          N(c.ge(2,*(money[j] for j in indices(right)))),N(c.ge(2,*(money[j] for j in indices(factor)))),
                          O(A(partition,denominator_ok),A(N(partition),bill,int(bool(right))),A(N(partition),int(factor==0),N(priced)),A(N(partition),priced,prices,int(factor==0))),
                          O(int(bool(glued)),partition,bill),O(N(loss),diff,partition),O(N(diff),net,loss),
                          N(A(int(bool(right)),N(separation),N(diff),N(partition))))
                    result,bad,acc,quo,rem=cell(c,l.bits,r.bits,f.bits,diff,ceiling,residue,partition,0)
                    # Check floor vs remainder policy. Exact division is
                    # mandatory without an explicit integer grouping cue.
                    divclear=O(N(partition),residue,full,ceiling,N(O(*rem)))
                    viable=A(eligible,N(bad),divclear)
                    perfect=A(joins,separation,O(N(partition),denominator_ok))
                    valid=A(viable,perfect)
                    props.append((valid,result,acc,f.bits,quo,rem))
                    left=(left-1)&remaining
            flags=[p[0] for p in props]
            free=1
            first=[]
            for ok in flags:
                first.append(A(free,ok))
                free=A(free,N(ok))
            def choose(j):return c.select(((pick,r[j]) for pick,r in zip(first,props)),32)
            value,acc,den,quo,rem=[choose(j) for j in range(1,6)]
            def same(x,y):return A(c.same(x[:16],y[:16]),c.same(x[16:],y[16:]))
            conflict=O(*(A(ok,N(same(value,row[1]))) for ok,row in zip(flags,props)))
            reliable=A(N(free),N(conflict))
            classes.append((A(gate,reliable),value,acc,den,quo,rem))
    def read(j):return c.select(((z[0],z[j]) for z in classes),32)
    val,acc,den,quo,rem=[read(j) for j in range(1,6)]
    possible=A(active,O(*(z[0] for z in classes)))
    divcase=A(partition,O(residue,full,ceiling,distribution))
    joined_groups=A(c.ge(2,*group),O(*connect),N(loss))
    certified=A(possible,O(divcase,A(priced,O(total,net)),A(net,loss,N(priced)),A(total,N(priced),O(*group)),joined_groups))
    mul=Q(acc)*Q(den)
    rebuilt=Q(quo)*Q(den)+Q(rem)
    equal=A(N(rebuilt.bad),c.same(rebuilt.bits,acc))
    cert=A(certified,c.mux(partition,equal,A(N(mul.bad),c.same(mul.bits,val))))
    E.setdefault('constraints9',[]).append((cert,val,c.const(1,32)))
    def proof(fire):
        witness.line(c,fire,'Grouped amount',acc)
        witness.equation(c,A(fire,partition),acc,witness.op(c,3),den,quo)
        witness.equation(c,A(fire,partition,O(*rem)),acc,witness.op(c,4),den,rem)
        witness.equation(c,A(fire,N(partition)),acc,witness.op(c,2),den,val)
        witness.line(c,A(fire,ceiling,partition,O(*rem)),'Round up to',val)
    offer(cert,Q(val),level=4,proof=proof)
    offer(possible,Q(val),level=2,proof=proof)
    c.computations=old


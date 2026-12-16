"""A bounded rational expression chart and inverse arithmetic circuits.
Everything in this file is used solely to construct threshold rows.
"""
import numpy as np
from collections import namedtuple
from circuits import Circuit
import arithmetic as ar
import witness
from quantities import _Amount
from netstory import UNITS

MAX_TERMS=34
# Spread the last column's split budget over all suffixes. Every suffix
# includes the shortest left extension and can reach the root.
LAST_CUTS=393
Node=namedtuple('Node','num den neg valid score cash period count rate compound exact')

def macro(shared=False):
    """Relocate a four-product rational cell instead of synthesizing it
    hundreds of times. Internal activation addresses are always disjoint."""
    c=Circuit()
    c.packed=True
    # Four distinct magnitudes and wires selecting the root operation.
    a,b,d,e=[c.alloc(32) for _ in range(4)]
    if shared:sub,reverse=c.alloc(2)
    else:sub,mul,div,reverse=c.alloc(4)
    base=c.size
    ac,oa=ar._product(c,a,d)
    bd,ob=ar._product(c,b,e)
    ad,oc=ar._product(c,a,e)
    bc,od=ar._product(c,b,d)
    small=c.threshold([(x,1<<i) for i,x in enumerate(bc[:31])]+
                      [(x,-(1<<i)) for i,x in enumerate(ad[:31])],1)
    lhs=c.pick(small,bc,ad)
    rhs=c.pick(small,ad,bc)
    total,ot=ar._sum(c,lhs,rhs,sub)
    if shared:
        # All operator channels have identical inputs and scheduling.
        # Preserve signed range, zero and inversion checks independently.
        def emit(u,v,*flags):
            return u+v+[c.any(u[-1],v[-1],c.inv(c.any(*v)),*flags),small]
        wires_out=emit(total,bd,ob,ot,oc,od)+emit(ac,bd,ob,oa)+emit(
            c.pick(reverse,bc,ad),c.pick(reverse,ad,bc),oc,od)
    else:
        u=c.pick(div,c.pick(reverse,bc,ad),c.pick(mul,ac,total))
        v=c.pick(div,c.pick(reverse,ad,bc),bd)
        bad=c.any(u[-1],v[-1],c.inv(c.any(*v)),c.mux(div,c.any(oc,od),
                  c.any(ob,c.mux(mul,oa,c.any(ot,oc,od)))))
        wires_out=u+v+[bad,small]
    out=np.asarray(wires_out,np.int32)
    matrix=np.asarray(c.rows,np.int32)
    aidx=[]
    at=0
    while at<len(matrix):
        k=int(matrix[at+2])
        end=at+3+2*(k if k>=0 else (-k-1)//4)
        aidx.append(at)
        aidx.extend(range(at+3,end,2))
        at=end
    aidx=np.asarray(aidx,np.int32)
    wires=np.abs(matrix[aidx])
    signs=np.where(matrix[aidx]<0,-1,1).astype(np.int32)
    def apply(net,L,R,*args):
        assert net.mask==8
        lut=np.arange(c.size,dtype=np.int32)
        lut[2:base]=L.num+L.den+R.num+R.den+list(args)
        lut[base:]+=net.size-base
        z=matrix.copy()
        z[aidx]=signs*lut[wires]
        if net.blocks[-1][0]!=net.mask:
            net.blocks.append([net.mask,len(net.rows),0])
        net.rows.frombytes(z.tobytes())
        net.blocks[-1][2]=len(net.rows)
        net.nsyn+=c.nsyn
        net.nneur+=c.nneur
        net.size+=c.size-base
        values=lut[out].tolist()
        if shared:
            return tuple((values[i:i+32],values[i+32:i+64],values[i+64],values[i+65]) for i in (0,66,132))
        return values[:32],values[32:64],values[64],values[65]
    return apply,c.params()

def extend(E):
    c,t,s,L,M,C,Q,R,offer=[E[k] for k in ('c','t','s','lex','magnitudes','count','Q','chart_roles7','offer')]
    A,O,N,h,X=c.all,c.any,c.inv,s.has,c.xor
    n=MAX_TERMS
    assert n>=7 and 0<=LAST_CUTS<=n*(n-1)//2
    keep=c.computations
    del c.computations
    with c.phase('read'):
        W=R['W']
        lag=lambda x:ar._delay(c,x)
        q=R['q']
        count=c.reg(n+1)
        ar._write(c,count,L.number,[1]+count[:-1])
        slots=[A(N(count[i]),count[i-1] if i else 1) for i in range(n+1)]
        def flag(test):
            return [ar._sticky(c,A(test,k)) for k in slots]
        def gap(words):return flag(A(W(words),N(q)))
        def initial(words):return flag(A(lag(W(words)),L.number))[:n]
        prev=lag(L.number)
        near=O(prev,lag(prev),lag(lag(prev)))
        def suffix(words):return flag(A(prev,W(words)))[1:]
        vals=[m.bits for m in M]
        for i in range(6,n):
            v=c.reg(32)
            ar._write(c,v,A(slots[i],L.number),L.value)
            vals.append(v)
        names=[]
        stem=lag(t.root)
        key=c.pick(O(*stem),stem,L.id)
        for f in slots[1:]:
            d=c.reg(16)
            ar._write(c,d,A(f,prev,L.word,N(L.numeral)),key)
            names.append(d)
        money=[O(a,b) for a,b in zip(initial('$ £ €'),suffix('dollars dollar euros euro pounds pound'))]
        time=suffix('day days week weeks hour hours minute minutes months month years year seconds second nights night')
        pack=suffix(UNITS['group']+' '+UNITS['actor']+' trips flights classes trips sets machines buildings pages schools')
        rate=flag(A(near,W('per each apiece every daily weekly hourly monthly annually mph kph yearly')))[1:]
        loss=gap('lost used ate spent paid gave gives give sold donated removed burned consumed lost wasted broke discarded lent cost spends pays donates uses eats sells loses away withdrew withdrawn threw drops spent deducted sends returned minus subtract excluding')
        gain=gap('got bought collected received earned won added made gained earned earns saves buys grew gets plus another extra more makes brings brought picked finds found')
        conn=gap('and also but then another again more extra plus minus next after later while along besides additional too')
        times=gap('each per every apiece times multiply multiplied at contains containing holds hold holding fits carries costs cost costing priced charges with earns earning paid earns produces containing filled makes filled needs takes for lasting')
        distribute=gap('split divided equally evenly among shared distributes distributed dividing separate partitioned apiece')
        per=gap('per each every apiece individually hourly daily weekly monthly')
        pause=gap('. ; ? !')
        during=initial('for over after in during throughout at')
        before=initial('among by between into')
        deny=O(h('twice','triple','double','times as','fewer than','less than','more than','percent','average speed','median','decimal','hour and','how old','ratio','/','%','age','half','quarter','quarters','halfway','twice as','third','interest','how many words','million','billion','one more','weeks in','days in','dozen','each other','since','greater than','<','>','=','*'))
        asked=R['asked']
        sale=asked('cost costs spend spent much money price earned earn earnings income revenue paid pay altogether total sales worth charge dollars')
        clockquery=asked('minutes hours days months weeks long')
        askshare=asked('each evenly equally apiece per')
    deny=O(deny,E['percentage'],E['fraction_word'],E['numeric_separator'])
    cash=O(*money)
    total=O(R['total_ask'],h('altogether','in all','total number','combined','together'))
    diff=O(R['diff_ask'],h('difference','how many more','how much more','how many fewer'))
    left=O(R['remain_ask'],R['shortage_ask'],h('left over','the rest','still needed'))
    query=O(E['query'],h('what score','what grade','what must','what result','how many','how much','how long','how far','find the total'))
    clean=A(query,s.count[9],count[1],N(count[n]),N(deny),N(E['overflow']),N(A(E['expr'],N(E['bad']))))
    def card(k):return A(count[k-1],N(count[k]))
    def absdiff(a,b):
        z=a-b
        return (b-a).pick(z.bad,z)
    from functools import lru_cache
    @lru_cache(None)
    def same(i,j):
        return A(O(*names[i]),c.same(names[i],names[j]))
    def report(text,*fields):
        def show(fire):
            for k,f in enumerate(fields):witness.line(c,fire,text[k],f.bits)
        return show
    averages=h('average','mean','on average')
    dataq=A(query,N(E['overflow']),N(E['numeric_separator']),N(h('percentage','percent','%','million','billion','age','half','/','median','average speed','weighted average')))
    # Inverse mean, progressive totals and arithmetic differences.
    means=h('must','needs','need','wants','want','have to','required','in order','bring','reach','raise','missing','should','would have')
    entry=h('scores','score','grades','grade','tests','test','games','game','quiz','exams','exam','matches','match')
    with c.phase('read'):first_count=suffix('games tests exams days matches scores classes weeks quizzes numbers')
    sumv=Q(0)
    for i,val in enumerate(vals):
        sumv=sumv+Q(val)
        k=i+1
        if k<2:continue
        simple=A(dataq,card(k),averages,N(means),N(O(*times[1:k])),N(O(*first_count[:k])),N(askshare))
        avg=sumv/Q(k)
        offer(simple,avg,level=4,proof=report(['Sum','Mean'],sumv,avg))
        if k>=3:
            target=Q(val)
            achieved=Q(vals[1]) if k==3 else sum((Q(x) for x in vals[1:i]),Q(0))
            subtotal=sumv-target
            # Counted prefix is metadata in 'first N tests'; otherwise
            # each explicitly given result is a separate observation.
            known=A(first_count[0],c.match(vals[0],k-2))
            subtotal=achieved.pick(known,subtotal)
            required=target*Q(k-1).pick(known,Q(k))
            missing=required-subtotal
            gate=A(dataq,averages,card(k),means,entry,N(first_count[i]),N(cash),N(askshare))
            offer(gate,missing,level=4,proof=report(['Required sum','Previous sum','Missing score'],required,subtotal,missing))
    x,y,z,w,u,v=M
    every=h('each day','every day','each week','every week','each year','every year','each month','each time','each row','per day','per week','daily','weekly','every month','every hour','each hour')
    step=h('increases by','increased by','decreases by','decreased by','more each','more every','more than the previous','more than the day before','more than the week before','more than the last','fewer each','less each','fewer than the previous','additional each','adds another','additional per','more per','additional every')
    seq=A(dataq,card(3),step,O(every,h('previous','day before','row before','each successive','each subsequent')),N(averages))
    decay=h('decreases','decreased','less','fewer','drops','falls','reduced')
    order=O(time[0],first_count[0],A(pack[0],N(pack[2])))
    duration=x.pick(order,z)
    start=y.pick(order,x)
    increment=z.pick(order,y)
    end=start.plus((duration-Q(1))*increment,decay)
    progression=((start+end)*duration)/Q(2)
    selected=progression.pick(O(total,h('over the','during the','after','throughout')),end)
    offer(seq,selected,level=5,proof=report(['Starting amount','Periods','Last amount','Selected result'],start,duration,end,selected))
    # Independent workers, opposing flows, and missing completion times.
    team=h('together','at the same time','working together','simultaneously','both','combined')
    job=h('alone','on its own','by herself','by himself','by itself','job','task','fill','empty','pool','tank','pipes','project','working alone','work together','complete','finish','paint','faucets')
    drain=h('drain','drains','empty','empties','leak','leaks','leaking','flows out')
    shared=A(dataq,team,job,clockquery,N(cash),N(averages),time[0],time[1],same(0,1))
    rate_sum=x+y
    delta=absdiff(x,y)
    elapsed=(x*y)/(delta.pick(drain,rate_sum))
    offer(A(shared,card(2)),elapsed,level=4,proof=report(['Combined time'],elapsed))
    parallel=(x*y*z)/(x*y+x*z+y*z)
    offer(A(shared,card(3),time[2],same(1,2),N(drain)),parallel,level=4,proof=report(['Combined time'],parallel))
    # A counted collection after a list repeats the list length.
    for i in range(2,n-1):
        subtotal=sum((Q(bits) for bits in vals[:i]),Q(0))
        goal=Q(vals[i+1])*Q(i+1)
        missing=goal-subtotal
        gate=A(dataq,averages,card(i+2),means,entry,first_count[i],c.match(vals[i],i),
               N(first_count[i+1]),N(cash),N(askshare))
        offer(gate,missing,level=5,proof=report(['Target total','Existing scores','Missing score'],goal,subtotal,missing))
    # A numerical article before a worker, machine or pipe labels a unit.
    elapsed2=(y*z)/(absdiff(y,z).pick(drain,y+z))
    offer(A(dataq,card(3),team,job,clockquery,N(cash),N(averages),N(time[0]),time[1],time[2],
            c.match(x.bits,1),same(1,2)),elapsed2,level=4,proof=report(['Combined time'],elapsed2))
    # Constant-price margin with separate fixed overhead and count.
    profit=h('profit','profitability','net income','net earnings','net gain','net profit')
    unit_sale=h('sold','sell','sells','selling','resell','selling price')
    costs=h('pays','paid','spends','spent','cost','costs','bought','buys','purchased','purchase','purchases','buy')
    retail=A(dataq,unit_sale,costs,cash,profit,N(averages),O(*per,*rate))
    for k in (3,4):
        for i in range(k):
            price=[M[j] for j in range(k) if i!=j]
            gate=A(retail,card(k),N(money[i]),*(money[j] for j in range(k) if i!=j))
            qty=M[i]
            if k==3:
                margin=absdiff(price[0],price[1])
                value=qty*margin
            else:
                margin=absdiff(price[0],price[1])
                value=qty*margin-price[2]
                gate=A(gate,h('fixed','fee','shipping','rent','overhead','delivery','expenses','supplies','transportation','advertising','extra'))
            offer(gate,value,level=4,proof=report(['Quantity','Unit margin','Net result'],qty,margin,value))
    print('Search reader and inverses',c.params(),flush=True)

    # Each interval is a candidate rational quantity. Inverse scaling is
    # allowed at either end, so ratios can cancel only in the final step.
    # All data entering a transition is a wire, including its relation cue.
    mulcell,cost=macro()
    WIDTH=13
    def integer(k):return c.const(k,WIDTH)
    def sum2(a,b):return ar._addc(c,a,b)[0]
    def more(a,b):
        return c.threshold([(x,1<<i) for i,x in enumerate(a)]+[(x,-(1<<i)) for i,x in enumerate(b)],1)
    def decide(test,u,v):
        return Node(*(c.pick(test,a,b) if isinstance(a,list) else c.mux(test,a,b) for a,b in zip(u,v)))
    def quality(a,b,signals):
        return sum2(sum2(a,b),[0]+signals+[0]*(WIDTH-1-len(signals)))
    extra=h('combined','together','total','altogether','overall','in all','and','plus','including')
    rate_query=O(h('for each','per person','per day','per hour','per week','a day','each day','equally','evenly'),askshare)
    scale=O(h('at that rate','at this rate','same price','same rate','same speed','same pace','same cost','at the same','would it','would she','would he','would they','can buy','can make','can afford'),R['asknum'])
    solvable=A(clean,N(averages),N(step),N(profit),N(shared),N(h('difference between','what time','how many times','area','perimeter','speed limit','year old','pattern','each way','discount','tax','tip','dozen','halfway','more or less')))
    # A price paired with an item is a conversion. Repeated equal units
    # and connected clauses encourage signed addition instead.
    chart={}
    for i,val in enumerate(vals):
        chart[i,i+1]=Node(val,c.const(1,32),A(loss[i],N(gain[i]),N(money[i]),int(i>0)),
            A(count[i],N(val[-1])),integer(0),money[i],time[i],pack[i],rate[i],0,1)
    def cell(i,k,j,Lt,Rt):
        a,b=k-1,k
        edge=O(per[k],per[k+1],Rt.rate,Lt.rate)
        aligned=O(same(a,b),A(Lt.cash,Rt.cash),A(Lt.period,Rt.period),A(Lt.count,Rt.count))
        joined=O(conn[k],pause[k])
        per_money=A(X(Lt.cash,Rt.cash),O(edge,times[k],money[b],A(money[a],during[b])))
        per_time=A(X(Lt.period,Rt.period),O(edge,during[b],times[k],per[k],per[k+1]))
        per_pack=A(X(Lt.count,Rt.count),O(times[k],edge))
        div0=A(O(distribute[k],before[b]),N(A(Rt.cash,Lt.cash)))
        part=O(left,diff,R['shortage_ask'])
        # If a second occurrence of a source unit is the target quantity
        # of a rate question, preserve a rational price per unit.
        repeat=O(*(same(a,d) for d in range(j,n))) if j<n else 0
        mirror=O(*(same(b,d) for d in range(j,n))) if j<n else 0
        norm=A(scale,int(k-i==1 and j-k==1),X(repeat,mirror),N(joined),N(aligned),N(rate[b]),N(rate[a]),N(left))
        apply=A(scale,O(Lt.rate,Rt.rate),N(joined),N(aligned))
        root=A(card(j),int(i==0))
        division=A(root,N(total),N(left),N(diff),O(A(rate_query,N(X(Lt.cash,Rt.cash)),N(averages)),
                       A(clockquery,X(Lt.period,Rt.period),N(joined),O(Lt.rate,Rt.rate)),
                       A(cash,Lt.cash,Rt.cash,N(sale),scale)))
        div=O(div0,norm,division)
        reverse=O(A(norm,repeat),A(division,N(norm),N(div0),Rt.cash,N(Lt.cash)))
        bound=O(A(per_money,N(joined)),A(per_time,N(joined)),A(per_pack,N(joined)),
                A(times[k],N(aligned),N(joined)),apply)
        mul=A(N(div),bound,N(aligned))
        product=O(mul,div)
        minus=O(A(root,diff),A(root,left,Lt.cash,Rt.cash,N(Rt.neg)),X(Lt.neg,Rt.neg))
        sub=A(N(product),minus)
        num,den,bad,small=mulcell(c,Lt,Rt,sub,mul,div,reverse)
        neg=c.mux(product,X(Lt.neg,Rt.neg),c.mux(sub,c.mux(small,Rt.neg,Lt.neg),Lt.neg))
        clear=A(N(product),O(aligned,joined,minus))
        inferred=O(A(product,O(bound,norm,div0,division)),clear)
        singleton=int(j-i==2)
        # Keep the adjacent factors together unless a clause boundary
        # or a repeated unit supplies stronger grouping evidence.
        paired=A(product,singleton,N(joined))
        complete=A(N(product),joined,O(Lt.compound,Rt.compound))
        points=quality(Lt.score,Rt.score,[aligned,N(pause[k]),O(paired,complete),
                O(A(mul,X(Lt.cash,Rt.cash)),A(product,edge),A(sub,diff),A(division,rate_query)),
                O(A(mul,N(joined)),A(div,N(joined)),A(clear,joined)),inferred])
        money_out=c.mux(div,X(Lt.cash,Rt.cash),O(Lt.cash,Rt.cash))
        result=Node(num,den,neg,A(Lt.valid,Rt.valid,N(bad)),points,money_out,
                c.mux(product,A(Lt.period,Rt.period),O(Lt.period,Rt.period)),
                c.mux(product,A(Lt.count,Rt.count),O(Lt.count,Rt.count)),O(norm,A(N(product),Lt.rate,Rt.rate)),
                O(product,Lt.compound,Rt.compound),A(inferred,Lt.exact,Rt.exact))
        return result
    # Every interval ending at j requires that at least j input values exist.
    # Guard only the late chart, never the scanner or earlier activation rows.
    # Cache shared noun comparisons before conditional execution.
    for i in range(n):
        for j in range(i+1,n):same(i,j)
    count_cells=0
    needs=[A(solvable,b) for b in count]
    import xbeam
    xbeam.compile_beam(locals())
    def compute(j,cuts):
        nonlocal count_cells
        signal=needs[j-1]
        c.blocks.append([8,len(c.rows),len(c.rows)])
        index=len(c.blocks)-1
        for i in reversed(range(j-1)):
            best=None
            for k in cuts[i]:
                value=cell(i,k,j,chart[i,k],chart[k,j])
                count_cells+=1
                if best is None:best=value
                else:best=decide(A(value.valid,O(N(best.valid),more(value.score,best.score))),value,best)
            chart[i,j]=best
        if hasattr(c,'guarded'):c.guarded.append((index,signal))
        c.blocks.append([8,len(c.rows),len(c.rows)])
    for j in range(2,n+1):
        cuts={i:[i+1] for i in range(j-1)}
        limit=j*(j-1)//2 if j!=n else LAST_CUTS
        assert limit>=j-1
        # Further alternatives use successively larger left spans.
        alternatives=[(i,i+d) for d in range(2,j) for i in range(j-d)]
        for i,k in alternatives[:limit-(j-1)]:cuts[i].append(k)
        compute(j,cuts)
    full=[card(i) for i in range(2,n+1)]
    roots=[chart[0,i] for i in range(2,n+1)]
    value=c.select([(f,node.num) for f,node in zip(full,roots)],32)
    divisor=c.select([(f,node.den) for f,node in zip(full,roots)],32)
    def field(key):return O(*(A(f,getattr(node,key)) for f,node in zip(full,roots)))
    take=A(solvable,field('valid'),N(field('neg')),N(O(E['fraction_word'],averages)),
           N(h('years ago','older','younger','originally','initially','how many more than','before','times more','remaining after','between them')))
    result=Q(value)/Q(divisor)
    def show(trigger):
        witness.line(c,trigger,'Grouped numerator',value)
        witness.line(c,trigger,'Combined denominator',divisor)
        witness.equation(c,trigger,value,witness.op(c,3),divisor,result.bits)
    precise=A(take,field('exact'),O(total,left,diff,sale,rate_query,clockquery,scale))
    offer(A(precise,count[6]),result,level=4,proof=show)
    offer(A(take,count[6]),result,level=3,proof=show)
    offer(A(precise,count[2],scale,field('compound'),N(left),N(total),N(diff),N(O(*loss))),result,level=3,proof=show)
    offer(A(precise,count[2]),result,level=2,proof=show)
    offer(A(take,count[2],O(total,diff,left,field('compound'))),result,level=1,proof=show)
    c.computations=keep
    print('Interval chart',n,count_cells,cost,c.params(),flush=True)


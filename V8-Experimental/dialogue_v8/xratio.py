"""V8 Experimental: common-denominator affine circuits.

Compile only. A single operand tape drives a graph of comparative statements,
a chronological balance ledger and a multi-period growth schedule. Each stores
exact residues until the output query. No learned weights or external runtime.
"""
import arithmetic
import rational7
import witness
from types import SimpleNamespace

# Six percentage denominators of up to 10000 can multiply to 10**24.
# A wider setting allows larger unreduced denominators and balances.
WIDTH=108
PERIODS=10


def extend(E):
    c,s,Q=E['c'],E['s'],E['Q']
    A,O,N,h=c.all,c.any,c.inv,s.has
    e=rational7.scan(E)
    seen=e['seen']
    rows=e['rows']
    M=WIDTH

    class U:
        """Fixed-width unsigned word with a sticky exactness check."""
        __slots__=('b','bad')
        def __init__(self,x,bad=0):
            self.b=c.const(x,M) if isinstance(x,int) else x+[0]*(M-len(x))
            self.bad=bad
        def where(self,test,other):
            return U(c.pick(test,self.b,other.b),c.mux(test,self.bad,other.bad))
        def mask(self,b):
            return U([A(x,b) for x in self.b],A(b,self.bad))
        def __add__(self,v):
            b,carry=arithmetic._addc(c,self.b,v.b)
            return U(b,O(carry,self.bad,v.bad))
        def __sub__(self,v):
            b,carry=arithmetic._addc(c,self.b,[N(x) for x in v.b],1)
            return U(b,O(N(carry),self.bad,v.bad))
        def __mul__(self,v):
            # Shift-add with a full high-word overflow detector. Skip all
            # structurally absent high bits, never data-dependent terms.
            def span(bits):
                return next((i+1 for i in range(M-1,-1,-1) if bits[i]),0)
            n,k=span(self.b),span(v.b)
            out=[0]*M
            bad=[self.bad,v.bad]
            for j,bit in enumerate(v.b[:k]):
                if not bit:continue
                end=min(M,j+n)
                addend=[A(x,bit) for x in self.b[:end-j]]
                out[j:end],carry=arithmetic._addc(c,out[j:end],addend)
                if end<M:
                    # All previous partial products occupy at most j+n bits.
                    out[end]=carry
                else:
                    bad.extend([carry,A(bit,O(*self.b[M-j:]))])
            return U(out,O(*bad))
        def __truediv__(self,v):
            inv=[N(x) for x in v.b]
            rem=[0]*M
            result=[0]*M
            top=next((i for i in range(M-1,-1,-1) if self.b[i]),-1)
            for i in range(top,-1,-1):
                a=[self.b[i]]+rem[:-1]
                b,ok=arithmetic._addc(c,a,inv,1)
                rem=c.pick(ok,b,a)
                result[i]=ok
            return U(result,O(self.bad,v.bad,N(O(*v.b)),*rem))
        def narrow(self):
            return type(Q(0))(c,self.b[:32],O(self.bad,*self.b[31:]))

    z,one,hundred=U(0),U(1),U(100)
    def anyrow(f):return O(*(A(r.present,f(r)) for r in rows))
    def mask(f,v):return O(*(A(a,b) for a,b in zip(f,v)))
    def first(v):return [A(x,N(O(*v[:i]))) for i,x in enumerate(v)]
    def last(v):return first(v[::-1])[::-1]
    def select(f,nums):
        return U(c.select([(a,n.b) for a,n in zip(f,nums)],M),mask(f,[n.bad for n in nums]))
    def total(f,nums):return sum((n.mask(a) for a,n in zip(f,nums)),z)
    def gap(a,b):
        d=a-b
        return (b-a).where(d.bad,d)
    def same(a,b):return A(N(O(a.bad,b.bad)),c.same(a.b,b.b))
    def matches(a,b):return A(O(*a),c.same(a,b))
    def only(f):return A(O(*f),N(c.ge(2,*f)))
    def scope(i):return A(seen[i],N(seen[i+1]))
    def active(f):return [A(r.present,f(r)) for r in rows]
    def add(gate,result,log,level=4):
        # Every visible number is taken from the chosen physical branch.
        def report(fire):
            for cond,label,word in log:
                small=word.narrow()
                witness.line(c,A(fire,cond,N(small.bad)),label,small.bits)
        E['offer'](A(allowed,gate),result.narrow(),level=level,cents=True,proof=report)

    for r in rows:
        r.num=U(r.n.bits,r.n.bad)
        r.den=U(r.d.bits,r.d.bad)
        r.cents=r.num*hundred/r.den
    # Lift all fractions into a common lattice. If a branch follows an
    # acyclic path each denominator is consumed at most once on that path.
    D=one
    for r in rows:D=D*r.den.where(A(r.present,r.rel),one)

    forbidden=h('=','+','*','^','<','>','negative','square root','perimeter','area','volume','probability','odds',
                'how many times','what percent/percentage/fraction','what is the percentage','how many percent',
                'what time','first half','second half','half past','half an hour','quarter past','quarter to',
                'inches','what year','million/billion','and a half','half a day','times per','twice per','twice a')
    rel=active(lambda r:r.rel)
    plain=active(lambda r:N(r.rel))
    fractional=anyrow(lambda r:r.frac)
    repeated=O(e['with_rate'],h('per','each','apiece','hourly','daily','weekly','monthly','annually'))
    compare=O(e['compare'],h('as many','as much','times as','more than','fewer than','less than','as old',
                             'times the number','twice the','half the number','as tall','as heavy'))
    together=O(e['qtotal'],h('in all','altogether','combined','together','throughout','between them'))
    diff=O(e['qdiff'],h('difference between','how many more','how much more','how many fewer','how much less'))
    before=O(e['qinverse'],h('begin with','start with','at first','initially','to start','to begin','at the beginning'))
    left=O(e['qremaining'],h('how many remain','how many are left','how much remains','how many still','how many other','how many were not'))
    allowed=A(seen[1],N(seen[7]),O(O(*rel),h('ratio')),O(*plain),O(e['go'],E['query']),N(O(e['negative'],e['over'],forbidden)),
              N(A(E['expr'],N(E['bad']))),N(anyrow(lambda r:O(r.num.bad,r.den.bad,N(O(*r.den.b))))))

    guard_start=len(c.blocks)
    c.blocks.append([8,len(c.rows),len(c.rows)])
    class Affine:
        """Represent (slope * X + plus - minus)/D for X in hundredths."""
        __slots__=('a','p','m')
        def __init__(self,a,p=z,m=z):self.a,self.p,self.m=a,p,m
        def fields(self):return self.a,self.p,self.m
        def where(self,test,b):
            return Affine(*(x.where(test,y) for x,y in zip(self.fields(),b.fields())))
        def mask(self,test):return Affine(*(x.mask(test) for x in self.fields()))
        def __add__(self,b):return Affine(self.a+b.a,self.p+b.p,self.m+b.m)
        def __sub__(self,b):return Affine(self.a-b.a,self.p+b.m,self.m+b.p)
        def scale(self,n,d):return Affine(*(x/d*n for x in self.fields()))
        def eval(self,x):return (self.a*x+self.p-self.m)/D
        def solve(self,b):return (b*D+self.m-self.p)/self.a
    zero=Affine(z)
    root=Affine(D)
    def literal(v):return Affine(z,v*D,z)
    def merge(f,vals):return Affine(*(select(f,col) for col in zip(*(v.fields() for v in vals))))
    def blend(f,vals):return sum((x.mask(bit) for x,bit in zip(vals,f)),zero)

    # Query-bound proportional tree. Resolve the dependency DAG by
    # addresses, even if children precede a parent in the text. A supplied
    # observation may be a leaf, an internal node, or a total over nodes.
    edge=active(lambda r:O(r.rel,r.link))
    anchors=active(lambda r:N(O(r.rel,r.link)))
    sources=[r.target for r in rows]
    subjects=[r.name for r in rows]
    seeds=[A(b,O(*ref),N(O(*(A(k,matches(ref,name)) for k,name in zip(edge,subjects)))))
           for ref,b in zip(sources,edge)]
    seed=first(seeds)
    labels=[c.select(zip(seed,sources))]
    query=[mask(seed,[r.owner for r in rows])]
    nodes=[root]
    occupied=[1]
    pending=edge
    nums=[r.num for r in rows]
    dens=[r.den for r in rows]
    money=[r.cents for r in rows]
    for _ in range(6):
        ready=[A(bit,O(*name),O(*(matches(ref,prev) for prev in labels)),
                 N(O(*(matches(name,prev) for prev in labels)))) for bit,ref,name in zip(pending,sources,subjects)]
        take=first(ready)
        live=O(*take)
        attr=lambda key:mask(take,[getattr(r,key) for r in rows])
        ref=c.select(zip(take,sources))
        parent=merge([matches(ref,label) for label in labels],nodes)
        is_scale=attr('rel')
        sub=O(attr('less'),attr('down'))
        change=A(attr('pct'),O(sub,attr('up'),attr('more')))
        num=select(take,nums)
        den=select(take,dens)
        factor=(den-num).where(sub,den+num).where(change,num)
        offset=literal(select(take,money))
        child=parent.scale(factor,den).where(is_scale,(parent-offset).where(sub,parent+offset))
        nodes.append(child.mask(live))
        labels.append(c.select(zip(take,subjects)))
        query.append(attr('who'))
        occupied.append(live)
        pending=[A(b,N(t)) for b,t in zip(pending,take)]
    anchor=select(anchors,money)
    anchor_key=c.select(zip(anchors,subjects))
    fixed=[matches(k,anchor_key) for k in labels]
    anchor_total=O(mask(anchors,[r.combined for r in rows]),e['given_total'],h('in all they','together they','between them they'))
    aggregate=sum(nodes,zero)
    eq=aggregate.where(anchor_total,merge(fixed,nodes))
    unit=eq.solve(anchor)
    values=[f.eval(unit) for f in nodes]
    eq_ok=same(eq.eval(unit),anchor)
    all_ok=A(*(O(N(b),N((f.a*unit+f.p-f.m).bad)) for b,f in zip(occupied,nodes)))
    requested=total(query,values)
    whole=aggregate.eval(unit)
    pair=gap(select(first(query),values),select(last(query),values))
    pair_ok=A(c.ge(2,*query),N(c.ge(3,*query)))
    answer=pair.where(diff,requested.where(O(only(query),pair_ok),whole))
    cue=O(A(diff,pair_ok),A(N(diff),O(only(query),together)))
    usable=A(compare,O(*seed),N(O(*pending)),only(anchors),O(anchor_total,only(fixed)),
             N(repeated),N(e['given_diff']),N(h('ago','from now','in addition to','each','per','price','average','mean')),
             cue,eq_ok,all_ok)
    trace=[(1,'Observed amount in hundredths',anchor),(1,'Solved base in hundredths',unit)]
    trace.extend((active,'Related amount in hundredths',amount) for active,amount in zip(occupied[1:],values[1:]))
    add(A(usable,c.ge(2,*edge)),answer,trace)
    add(A(usable,only(edge),fractional),answer,trace,2)


    # Attach observation tags to the number that owns them. An explicit
    # residual reference selects the running balance. A partitive pronoun
    # takes the latest child while another category uses the opening stock.
    with c.phase('read'):
        L=E['lex']
        W=e['W']
        sticky=lambda v:witness._sticky(c,v)
        delay=lambda v:witness._delay(c,v)
        prior_of=delay(W('of from among'))
        object_ref=A(prior_of,W('these those whom which them this that'))
        residual=W('remaining remainder leftover rest balance unspent unsold survivors others unused')
        omit=O(L.numeral,W('a the an his her their its our your my this these those that which were was are is am of on in to if have has had for them whom with from and then by more much many half another next'),
               e['damage'],e['receive'],e['subset'],e['prior'],e['currency'],e['calendar'])
        subject=O(W('are were was is into as'),e['immediate'])
        lag=delay(subject)
        for i,r in enumerate(rows):
            belongs=A(seen[i],N(seen[i+1]),e['body'],N(e['amount']),e['live'])
            position=A(N(seen[i]),seen[i-1] if i else 1,e['amount'])
            r.duration=sticky(A(position,e['T']('years weeks days hours months seconds minutes year week day hour month second minute')))
            r.child=sticky(A(belongs,object_ref))
            r.residual=sticky(A(belongs,residual))
            named=c.reg(16)
            witness._write(c,named,A(belongs,N(O(*named)),L.word,N(omit),O(lag,e['immediate'])),L.id)
            r.named=sticky(A(e['q'],L.word,O(*named),c.same(named,L.id)))
            r.moreup=sticky(A(belongs,W('appreciation markup tax rise gain increase higher surcharge tip')))
            r.moredown=sticky(A(belongs,W('decline deduction discount lower markdown off loss decrease reduction')))
        next_step=sticky(W('then afterwards subsequently next later again'))
        qchange=sticky(A(e['q'],W('change increase decrease save saved discount difference lost gained growth')))
        qremainder=sticky(A(e['q'],W('unsold unspent remaining remainder stay remain remains unused survivors untouched other rest')))
        qend=sticky(A(e['q'],W('now final after finally remaining left end total worth')))
        def question_topic(forms):return sticky(A(e['q'],W(forms)))
        qtotal=question_topic('all sum total altogether combined both together')
        qoriginal=question_topic('initial original initially originally start beginning began')
        qloss=question_topic('gave spent donated give spend donated lose lost sold sell ate removed used')

    dividend=O(e['qremaining'],e['qhave'],left,h('the rest are','the rest were','the remainder are','the rest is','the others are'))
    reverse=O(qoriginal,before)
    final=last(plain)
    opening=first(plain)
    selected=[c.mux(reverse,x,y) for x,y in zip(final,opening)]
    known=select(selected,money)
    stock=original=root
    lastpart=spent=zero
    active_event=0
    finance=h('discount','off','tax','markup','drops','rises','increases','decreases','discounted','increased','decreased','price','tip','rate of interest','reduction','reduced','growth')
    neg=h('discount','discounted','decreased','reduction','reduced','decreases','off','depreciates','drops')
    loss=h('gives/gave/give','uses/used','spend/spent/spends','donated/donates','sold/sells','lost/loses','removed','ate/eats','distributed','read','throws/threw','drops/dropped')
    nesting=h('of those','of these','of which','of whom','of that','of this amount','of this group')
    remainder=h('of the rest','of the remaining','of what remains','what was left','of the remainder','of the balance','of the leftovers','remaining amount')
    ownership=h('every','each','for every','apiece','per','a week','a day','a month','an hour','times a')
    clipped=h('percentage point','same number','plus or minus','difference between the two numbers','interest rate','area','first day','last day','original and final')
    stock_path=A(N(compare),N(ownership),N(e['qtime']),N(clipped),N(h('ratio','times as','share equally','evenly','equally','average','half as','divided','rate per')),
                 N(anyrow(lambda r:A(r.present,r.question))),N(anyrow(lambda r:r.time)))
    history=[]
    classes=[]
    changes=[]
    allocations=[]
    receipts=[]
    for i,r in enumerate(rows):
        live=A(r.present,N(selected[i]))
        up=O(r.up,r.moreup)
        down=O(r.down,r.moredown)
        rising=O(A(up,N(down)),A(N(O(up,down)),finance,N(neg)))
        adjustment=A(r.pct,O(up,down,A(finance,N(loss))))
        current=O(r.residual,r.rest,r.multi,adjustment,A(next_step,loss,N(r.orig)))
        nested=A(active_event,r.frac,N(current),N(r.orig),O(r.child,A(nesting,N(loss),N(remainder))))
        basis=lastpart.where(nested,stock.where(current,original))
        # An amount can be a change of stock, a quotient of a subgroup
        # or a direct assignment. A multiplier replaces the stock value.
        delta=basis.scale(r.num,r.den).where(r.rel,literal(r.cents))
        plus=O(A(adjustment,rising),A(N(r.rel),r.gain,N(r.use)),A(r.rel,r.more,N(loss)))
        debit=(stock-delta).where(N(plus),stock+delta)
        updated=delta.where(r.multi,debit)
        # A nested population forms its own universe for its complement.
        updated=(basis-delta).where(nested,updated)
        stock=updated.where(live,stock)
        lastpart=delta.where(live,lastpart)
        spent=spent+delta.mask(A(live,N(plus),N(r.multi)))
        history.append((live,stock))
        changes.append(live)
        allocations.append(delta.mask(live))
        receipts.append(A(live,plus))
        classes.append(A(live,O(r.named,r.asked)))
        active_event=O(active_event,live)

    # An inverse solution is accepted only if lifting the reconstructed
    # opening stock and reapplying the final affine constraint agrees.
    start=stock.solve(known).where(reverse,known)
    answer_stock=stock.eval(start)
    actual=[v.eval(start) for v in allocations]
    verified=O(N(reverse),same(answer_stock,known))
    event_value=lastpart.eval(start)
    consumed=spent.eval(start)
    by_name=select(first(classes),actual)
    named_gap=gap(by_name,select(last(classes),actual))
    named_sum=total(classes,actual)
    net_change=gap(answer_stock,start)
    request_delta=A(O(e['qtake'],qloss),N(left),N(e['qhave']),N(finance))
    amount=net_change.where(A(qchange,finance,N(qend)),answer_stock)
    amount=consumed.where(A(request_delta,qtotal),event_value.where(request_delta,amount))
    fraction_goal=A(N(dividend),N(qloss),N(finance),N(loss))
    amount=event_value.where(fraction_goal,amount)
    # For explicitly named subgroups, ignore incidental words appearing
    # as both their generic noun and the stock's type.
    two_named=A(c.ge(2,*classes),N(c.ge(3,*classes)))
    amount=named_gap.where(A(two_named,diff),amount)
    amount=named_sum.where(A(two_named,qtotal),amount)
    amount=by_name.where(A(only(classes),N(qremainder),N(diff),N(qtotal),N(finance),N(qloss)),amount)
    amount=start.where(reverse,amount)
    well_bound=O(A(reverse,scope(1)),A(reverse,mask(final,[scope(i) for i in range(7)])),
                 A(N(reverse),O(opening[0],A(opening[1],rows[0].frac))))
    clear=A(stock_path,well_bound,verified,N(D.bad),N(answer_stock.bad),
            O(N(diff),two_named),N(h('how much more','will need','needs to','needed','short of','ratio','commission','profit')),
            N(O(*(A(flag,word.bad) for flag,word in zip(changes,actual)))))
    # Intermediate stock reports are optional when the precision of a
    # single intermediate term would exceed hundredths.
    display=[(1,'Starting balance in hundredths',start)]
    for (live,value),part in zip(history,actual):
        display.extend([(live,'Change or subgroup in hundredths',part),(live,'Remaining in hundredths',value.eval(start))])
    strong=A(clear,c.ge(2,*rel),O(A(finance,N(h('sell','sold','sells','spent','gave'))),A(loss,O(remainder,reverse,left)),
                                A(N(loss),only(plain),O(remainder,nesting,two_named))),
             N(h('tax on the original','tax on the full','deposit','hours','twice as','as many','two times as')))
    add(strong,amount,display)
    add(A(clear,O(left,dividend,reverse,request_delta,only(classes)),O(only(plain),loss)),amount,display,2)

    # Repeated growth or shrinkage: power of an exact fraction with no
    # interim cent rounding. The exponent and base have different units.
    timeline=active(lambda r:A(O(r.time,r.duration),N(r.rel)))
    price=[A(fl,N(b)) for fl,b in zip(plain,timeline)]
    exponent=select(timeline,nums)
    moneys=select(price,money)
    coeff,base=select(rel,nums),select(rel,dens)
    discount=O(neg,h('loses','lost','depreciates','less','decrease','drop','decay','shrinks','down','halves','falls','reduced','lower','declines'))
    growth=O(h('increased','increases','rises','grows','growing','rise','up','increase','growth','appreciates','gains','higher','compound','interest'),discount)
    pct=mask(rel,[r.pct for r in rows])
    fold=mask(rel,[r.multi for r in rows])
    ratio=(base-coeff).where(discount,base+coeff).where(A(growth,pct),coeff)
    qstep=O(h('every','each','per','annually','weekly','monthly','daily','yearly','an hour','a month','a year','a week','a day','each year'))
    valid_time=A(N(h('after the first','how many times','how much each','how many each')),only(price),only(timeline),only(rel),O(fold,A(pct,growth)),
                 qstep,N(h('how long','how many years','how many hours','how many days','how many weeks')),N(compare),N(h('simple interest','per week for','total interest paid each','how many years','how many days','how many weeks','how many months','times a')))
    ticks=[c.match(exponent.b,i+1) for i in range(PERIODS)]
    ascending=ratio.where(N(reverse),base)
    denominator=base.where(N(reverse),ratio)
    cumulative=z
    top=moneys
    bot=one
    for k in range(PERIODS):
        enabled=O(*ticks[k:])
        top=(top*ascending).where(enabled,top)
        bot=(bot*denominator).where(enabled,bot)
        cumulative=cumulative*denominator.where(enabled,one)+top.mask(enabled)
    projected=top/bot
    repeated_sum=cumulative/bot
    accumulation=h('all the days','during these','over the entire','over all','altogether','in those','in the first','during the first','over the first')
    total_needed=A(accumulation,qtotal,N(reverse))
    # Sum from the starting period rather than the following period when
    # the quantity given in the passage is explicitly the first value.
    first_period=h('first day','first week','first year','first month','first hour')
    series=(repeated_sum+moneys-projected).where(first_period,repeated_sum)
    answer=gap(projected,moneys).where(A(qchange,N(qend)),projected)
    answer=series.where(total_needed,answer)
    add(A(valid_time,O(*ticks),N(exponent.bad),O(fold,growth)),answer,
        [(1,'Period count',exponent),(1,'Opening or final hundredths',moneys),
         (1,'Factor numerator',ratio),(1,'Factor denominator',base),(1,'Computed endpoint in hundredths',projected)])


    # Proportional allocation with a vector of up to six explicitly named
    # components. One sum, one component, or an absolute difference fixes
    # their common scale. Keep numerators until the selected subset has
    # been summed, since the unit of a ratio need not be an integer.
    with c.phase('read'):
        signal=sticky(W('ratio ratios proportions proportion'))
        divide=W(': to')
        divider=O(delay(divide),e['T'](': to'))
        use=[]
        for i in range(7):
            step=A(e['amount'],N(seen[i]),seen[i-1] if i else 1)
            use.append(sticky(A(step,signal,divider)))
        follows=delay(W('of to and between'))
        first_name=A(follows,L.word,N(O(L.numeral,W('a the of by them all be'))))
        category=A(first_name,signal,N(e['q']),N(delay(L.number)))
        terms=[]
        slots=c.reg(6)
        witness._write(c,slots,category,[1]+slots[:-1])
        named=[]
        ordinals=[]
        for j,term in enumerate(('first','second','third','fourth','fifth','sixth')):
            label=c.reg(16)
            witness._write(c,label,A(category,N(slots[j]),slots[j-1] if j else 1),L.id)
            terms.append(label)
            named.append(sticky(A(e['q'],L.word,matches(label,L.id))))
            ordinals.append(sticky(A(e['q'],W(term))))
    # Ratios such as 5:8 are distinct from time-of-day tokens. A ratio
    # keyword and one independent measurement are mandatory.
    scalar=[A(r.present,N(flag)) for r,flag in zip(rows,use)]
    base_quantity=select(scalar,money)
    parts=[]
    pending=use
    for j in range(6):
        take=first(pending)
        parts.append(select(take,nums))
        pending=[A(x,N(y)) for x,y in zip(pending,take)]
    observed=[A(bit,O(*(A(flag,O(matches(term,r.adj),matches(term,r.category),matches(term,r.name))) for flag,r in zip(scalar,rows))))
              for bit,term in zip(slots,terms)]
    named=[O(x,y) for x,y in zip(named,ordinals)]
    combined=sum(parts,z)
    sum_measure=O(e['given_total'],h('total of','in all','altogether','in total','together','divided','divides','split','distributed','contains'))
    gap_measure=O(e['given_diff'],A(h('more than','fewer than','more red','fewer'),N(diff)))
    delta=gap(parts[0],parts[1])
    gap2=A(gap_measure,N(c.ge(3,*use)))
    scale=delta.where(gap2,combined.where(sum_measure,select(observed,parts)))
    components=[p*base_quantity/scale for p in parts]
    combined_request=total(named,parts)
    paired=gap(select(first(named),parts),select(last(named),parts))
    proportions=paired.where(diff,combined.where(A(N(O(*named)),qtotal),combined_request))
    portion=proportions*base_quantity/scale
    possible=A(signal,only(scalar),c.ge(2,*use),N(O(*pending)),N(O(*rel)),N(h('time','hours','minutes','probability')),
               O(sum_measure,gap2,only(observed)),O(O(*named),qtotal),O(N(diff),A(c.ge(2,*named),N(c.ge(3,*named)))),
               N(O(*(A(b,N(O(*p.b))) for b,p in zip(named,parts)))))
    log=[(1,'Ratio denominator',scale),(1,'Known amount in hundredths',base_quantity)]
    log.extend((O(*part.b),'Allocation in hundredths',value) for part,value in zip(parts,components))
    add(A(possible,c.ge(3,*use)),portion,log)
    add(possible,portion,log,2)

    # Two to six consecutive batches drawn from one stock. A ratio
    # specifies the size of a batch, a monetary operand its price, and
    # a quote after "the rest" consumes exactly the unallocated part.
    # The ledger carries counts and money on distinct scales.
    with c.phase('read'):
        quote=[]
        rest_flags=[]
        immediate_cash=O(delay(W('$ € £')),e['T']('dollar dollars euro euros'))
        for j in range(7):
            cursor=A(e['amount'],N(seen[j]),seen[j-1] if j else 1)
            quote.append(sticky(A(cursor,immediate_cash)))
            rest_flags.append(sticky(A(N(seen[j]),seen[j-1] if j else 1,residual)))
    count=[A(p,N(q)) for p,q in zip(plain,quote)]
    price_mask=[A(p,q) for p,q in zip(plain,quote)]
    sumstock=select(count,money)*D
    remain=sumstock
    awaiting=0
    size=z
    gross=z
    histories=[]
    invalid=[]
    for j,r in enumerate(rows):
        take=rel[j]
        sell=price_mask[j]
        from_current=O(r.rest,r.residual,rest_flags[j])
        basis=remain.where(from_current,sumstock)
        piece=basis/r.den*r.num
        size=piece.where(take,size)
        invalid.append(A(take,awaiting))
        # A non-fractional last price can only consume the complement.
        extra=A(sell,N(awaiting))
        invalid.append(A(extra,N(O(rest_flags[j],r.rest))))
        size=remain.where(extra,size)
        charge=size*r.cents
        gross=gross+charge.mask(sell)
        remain=remain-size.mask(sell)
        awaiting=O(take,A(awaiting,N(sell)))
        histories.extend([(sell,'Sale count in hundredths',size/D),
                          (sell,'Revenue in hundredths',charge/(D*hundred))])
    revenue=gross/(D*hundred)
    price_path=A(only(count),c.ge(2,*price_mask),N(O(*invalid)),N(awaiting),N(remain.bad),
                 h('sold/sells/selling/sell','charges','cost','costs','price','earn','earned','made','priced'),
                 O(e['qmoney'],h('revenue','earnings','income')),N(diff),N(e['qrate']),
                 N(h('profit','loss','average','interest','change','split equally','discount','tax','per month','per day','week','days','tip')),
                 N(anyrow(lambda r:r.multi)))
    add(A(price_path,O(qtotal,e['qmoney'])),revenue,histories)


    if c.packed and hasattr(c,'guarded'):
        for i in range(guard_start,len(c.blocks)):
            mask,lo,hi=c.blocks[i]
            if mask==8 and lo<hi:c.guarded.append((i,allowed))
        c.blocks.append([8,len(c.rows),len(c.rows)])
        c.words.clear()

"""Bind implicit multiplicities and solve for missing factors.

Only the compiler calls these methods. The scorer and inference scheduler
never construct formulas or inspect candidate answers.
"""
import witness as ar

def extend(E):
    c,s,Q,L,t= [E[k] for k in ('c','s','Q','lex','t')]
    A,O,N=c.all,c.any,c.inv
    h=s.has
    one,two,three,four,five,six=[E[k] for k in ('one','two','three','four','five','six')]
    x,y,z,w,u,v=E['magnitudes']
    cash=E['cash']
    fee=O(*cash)
    C=E['count']
    with c.phase('read'):
        body=N(E['seen_question'])
        prev=ar._delay(c,L.number)
        def near(words,where=1):
            mark=A(L.is_(*words.split()),where)
            return [ar._sticky(c,A(mark,N(C[i]),C[i-1] if i else 1)) for i in range(7)]
        times=near('times',prev)
        spent=near('sold gave gives give spent lost removed donate donated donates throws discarded pays paid consumes consumed used uses takes took eats ate sent hands handed away',body)
        increases=near('receives received buys bought earn earns got gets adds added makes made produces grows found another raised collected',body)
        period=near('second seconds minute minutes hours hour days day weeks week months month years year',prev)
        per=near('per each every apiece',body)
        relation=near('than fewer less greater more as',body)
        groups=near('sets boxes groups bundles rows shelves packets packs pairs baskets bags batches stacks cases bags trays crates',prev)
        sold=near('sold sells selling sell',body)
        divide=near('among equally evenly distributed split divides divided',body)
        asked=A(E['seen_question'],N(L.is_('if','when','given')))
        def q(words):return ar._sticky(c,A(asked,L.is_(*words.split())))
        howlong=q('long years months days hours seconds minutes weeks')
        change=q('difference additional more fewer shorter longer less extra')
        total=q('all total altogether together combined both overall sum')
        rest=q('remaining remain remains still rest left unspent leftover unsold leftovers change')
        earnings=q('money revenue earn make profit collect earned sale sold receive paid cost pay spend spent costs price income dollars')
        paired=q('pairs groups sets boxes bottles cartons bags rows')
        word=ar._delay(c,L.is_('a','an','one','each','per','every'))
        shift=ar._delay(c,L.is_('in','after','for','over','during','within'))
        period_start=ar._delay(c,shift)
        def per_interval(words):
            return ar._sticky(c,A(body,word,L.is_(*words.split())))
        def requested(words):
            return ar._sticky(c,A(asked,word,period_start,L.is_(*words.split())))
        daily=O(per_interval('day night morning evening afternoon'),ar._sticky(c,A(body,L.is_('daily','nightly'))))
        hourly=O(per_interval('hour'),ar._sticky(c,A(body,L.is_('hourly'))))
        monthly=O(per_interval('month'),ar._sticky(c,A(body,L.is_('monthly'))))
        minute=per_interval('minute')
        week,year,day,hour=[requested(w) for w in ('week','year','day','hour')]
    general=A(E['ordinary'],E['query'],N(E['percentage']),N(E['fraction_word']),
              N(O(*E['twice'],*E['triple'])),N(A(E['expr'],N(E['bad']))),
              N(h('ratio/mean/average/median','how many letters','in the word','area/perimeter/volume','calendar','years old','how old','what date','probability')))
    def accept(m,amt):E['answer'](A(general,m),amt)
    def reserve(m,amt):E['rescue'](A(general,m),amt)
    def gap(a,b):
        d=a-b
        return (b-a).pick(d.bad,d)
    # Exact scale of a singular implicit question interval. Products with
    # nested grouping have no explicit duration numeral to fill this slot.
    duration=A(N(howlong),N(change),N(O(*divide)),N(O(*period)),N(rest),N(h('than','how many more')))
    scopes=[A(week,daily),A(year,monthly),A(day,hourly),A(hour,minute)]
    span=Q(c.select([(b,c.const(n,32)) for b,n in zip(scopes,[7,12,24,60])],32))
    periodic=A(duration,O(*scopes))
    xy=x*y
    yz=y*z
    zw=z*w
    has_unit=O(*per,h('per','apiece','a piece','times a','at a rate','each of'))
    compound=O(*groups,*times,c.ge(2,*per),h('each of','in each','from each','apiece','for each','every single'))
    monetize=O(earnings,h('how much','what is the price','revenue'))
    combined=O(total,h('together','in all','combined','in total','altogether','sum of'))
    finance=A(fee,N(c.ge(2,*cash)),monetize)
    accept(A(periodic,one),x*span)
    accept(A(periodic,two,O(finance,compound),N(h('and another'))),xy*span)
    accept(A(periodic,two,combined,N(compound),N(finance)),(x+y)*span)
    accept(A(periodic,three,finance,compound,N(O(spent[1],spent[2]))),xy*z*span)
    accept(A(periodic,three,finance,cash[2],spent[1],sold[2]),(x-y)*z*span)
    accept(A(periodic,three,finance,cash[2],combined,N(compound)),(x+y)*z*span)
    # Cancellation of an implicit dimension on both sides of a sale.
    # Two monetary amounts, a frequency, and a count. A recurring margin
    # is different from an extra charge incurred just once.
    expense=h('profit','profits','per sale','net','earn after')
    sale=A(monetize,fee,N(howlong),N(change),N(O(*divide)),N(h('than','as many')))
    cost=A(sale,expense,four,cash[0],cash[1],N(cash[2]),N(cash[3]),has_unit)
    accept(cost,gap(x,y)*zw)
    accept(A(sale,four,expense,N(cash[0]),cash[1],cash[2],N(cash[3]),has_unit),x*gap(y,z)*w)
    # Cash generated by repeatedly selling the balance after fixed
    # deductions. First reduce each period's stock, then repeat it.
    in_order=A(sale,four,cash[3],N(c.ge(2,*cash)),per[4],period[3],N(period[2]))
    accept(A(in_order,spent[1],sold[3]),(x-y)*z*w)
    accept(A(sale,four,cash[2],N(c.ge(2,*cash)),spent[1],sold[2],period[4]),(x-y)*z*w)
    accept(A(sale,five,cash[4],N(c.ge(2,*cash)),period[4],spent[1],spent[2]),(x-y-z)*w*u)
    accept(A(sale,five,cash[3],N(c.ge(2,*cash)),period[5],spent[1],spent[2]),(x-y-z)*w*u)
    # Uniform distribution followed by a change to each share or a
    # deduction applied to the collection before it is distributed.
    allocated=A(N(fee),N(change),N(howlong),N(h('than','times','as many','originally','at first')))
    accept(A(allocated,three,divide[1],spent[2],N(O(*period)),rest,N(total)),x/y-z)
    accept(A(allocated,three,divide[1],increases[2],N(O(*period)),h('each get','each have','each receive')),x/y+z)
    accept(A(allocated,four,divide[1],spent[2],spent[3],rest,N(total)),x/y-z-w)
    # Multiple periods, base rate followed by a changed rate and the
    # duration of the second interval, in either duration-rate order.
    changed=A(four,relation[3],period[4],N(howlong),combined,h('more than','less than','fewer than','more per','less per','more each','fewer each'))
    loss=O(E['fewer'][3],h('less per','fewer per','lower than'))
    accept(A(changed,period[2],N(period[1])),xy+x.plus(z,loss)*w)
    accept(A(changed,period[1],N(period[2])),xy+y.plus(z,loss)*w)
    # Pair or dozen units are counts in their own right. Avoid folding a
    # second multiplier into values already expanded by the dozen gate.
    pair=A(h('pairs of'),N(paired),N(fee),N(change),N(howlong),N(O(*divide)))
    accept(A(pair,one,N(rest)),x*Q(2))
    accept(A(pair,two,O(per[1],per[2]),N(rest)),xy*Q(2))
    accept(A(pair,two,spent[1],rest),x*Q(2)-y)
    # Consolidate the same-day rates before applying the elapsed duration.
    same_unit=lambda a,b:A(O(*a),c.same(a,b))
    unit=E['relations']['first']
    matching=same_unit(unit[0],unit[1])
    accept(A(three,allocated,period[3],matching,N(period[1]),N(period[2]),O(daily,hourly,monthly),combined,
             N(rest),N(spent[1])),(x+y)*z)
    # Determine how much more is needed to meet a target after two
    # different bundles. Missing groups are exact inverse products.
    inverse=A(paired,has_unit,N(fee),N(change),N(howlong),N(h('than')),N(O(*divide)))
    accept(A(inverse,three,spent[1],per[3],N(period[3]),N(groups[1])),(x-y)/z)
    accept(A(inverse,four,spent[2],groups[1],N(groups[2]),per[4]),(xy-z)/w)
    reserve(A(four,period[2],period[4],change,N(fee),N(howlong)),gap(xy,zw))
    reserve(A(allocated,four,period[2],period[4],combined),xy+zw)
    reserve(A(allocated,three,has_unit,compound,N(combined),rest,spent[2]),xy-z)


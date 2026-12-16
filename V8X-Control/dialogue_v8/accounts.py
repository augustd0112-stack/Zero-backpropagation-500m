"""Build financial quantity circuits. All classification, routing, fixed point
arithmetic and validity checks below are threshold gates. No prompt text enters
this compiler. A purchase has two opposite effects on stock and money.
"""
import witness as ar


def extend(E):
    c, s, t, L, Q = (E[k] for k in ('c','s','t','lex','Q'))
    A, O, N, h = c.all, c.any, c.inv, s.has
    width = 8
    with c.phase('read'):
        # Allocate a register to each logical quantity. A cents suffix and its
        # whole part occupy one slot even when there are multiple line items.
        ask = c.bit()
        c.set(ask, O(L.is_('how','what'), A(ask,N(L.is_('if','when','given','assuming','?')))))
        body = N(ask)
        prev = ar._delay(c,L.number)
        decimal = A(prev,L.is_('.'),t.number)
        suffix = ar._delay(c,decimal)
        tens = L.is_(*(str(i) for i in range(10)))
        hundredths = L.is_(*(str(i).zfill(2) for i in range(100)))
        ignore = A(L.is_('one'), O(ask,t.is_('each','per')))
        push = A(L.number,N(suffix),N(ignore))
        invalid = ar._sticky(c,O(A(suffix,N(O(tens,hundredths))),A(push,L.value[-1])))
        seen = c.reg(width+1)
        ar._write(c,seen,push,[1]+seen[:-1])
        at = [A(N(bit),seen[i-1] if i else 1) for i,bit in enumerate(seen)]
        integers, parts = [], []
        for i in range(width):
            whole, part = c.reg(32),c.reg(7)
            ar._write(c,whole,A(at[i],push),L.value)
            ar._write(c,part,A(at[i+1],suffix),L.value[:7])
            integers.append(Q(whole))
            parts.append(Q(part+[0]*25))
        def flags(forms, where=1):
            hit=A(where,L.is_(*forms.split()))
            return [ar._sticky(c,A(loc,hit)) for loc in at]
        def q(forms):
            return ar._sticky(c,A(ask,L.is_(*forms.split())))
        def given(forms):
            return ar._sticky(c,A(body,L.is_(*forms.split())))
        monetary=flags('$ £ €')
        dollars=flags('dollar dollars buck bucks euros euro pounds pound',prev)
        cents=flags('cent cents',prev)
        tenths=flags(' '.join(str(i) for i in range(10)),suffix)
        point=[ar._sticky(c,A(loc,decimal)) for loc in at]
        perc=flags('% percent percentage',prev)
        group=flags('dozen dozens hundred thousand',prev)
        dozen=flags('dozen dozens',prev)
        thousand=flags('thousand',prev)
        period=flags('days day hours hour weeks week months month years year nights night minutes minute shifts shift mornings evenings weekends sessions',prev)
        minutes=flags('minute minutes',prev)
        hours=flags('hour hours',prev)
        days=flags('day days',prev)
        weeks=flags('week weeks',prev)
        months=flags('month months',prev)
        years=flags('year years',prev)
        each=flags('each per every apiece daily hourly weekly monthly annually yearly',body)
        stockout=flags('gave gives give uses use used eats ate takes took removes removed keeps kept discarded discards donated donates lost loses broke broken spends spent puts set sets away spoiled',body)
        sale=flags('sell sells sold selling resells resold charges earn earns earned receive receives received revenue',body)
        credit=flags('get gets got added add adds win wins won gave returned deposited made earned earns receive received',body)
        expense=flags('pay paid pays paying spends spend spent cost costs costing buys buy bought orders purchased charges',body)
        pool=flags('has had have started starts saved saves balance budget brought brings carries',body)
        subtraction=flags('cheaper less lower fewer discount discounts reduced off down markdown discounted',body)
        leftover=flags('rest remaining others remainder leftover other balance',body)
        limit=flags('first after over beyond exceeding above',body)
        packed=flags('boxes bags packages packs baskets crates cartons bundles sets bunches rows groups trays cases batches',prev)
        fee=flags('fee fees shipping delivery tip tax toll rent rental flat fixed base initial deposit bonus cost expenses surcharge',body)
        price=flags('at for worth priced',body)
        cut=flags('discount coupon rebate off reduction deducted',body)
        income=given('wage wages paid earn earns earned earning income salary worked works working job makes made saved saves savings')
        wages=given('hourly salary wage wages job works worked working labor pays paid earns earned')
        hourly=given('hour hourly')
        per_arg=ar._delay(c,L.is_('per','each','every','a','an'))
        per_d=flags('day night morning evening',A(body,per_arg))
        per_w=flags('week',A(body,per_arg))
        per_w=[O(f,w) for f,w in zip(per_w,flags('weekly',body))]
        per_d=[O(f,d) for f,d in zip(per_d,flags('daily nightly',body))]
        per_m=flags('month',A(body,per_arg))
        per_h=flags('hour',A(body,per_arg))
        daily=given('day daily night nightly')
        weekly=given('week weekly')
        monthly=given('month monthly')
        sold=given('sell sells selling sold resells resell resold sales')
        bought=given('buy bought buys purchase purchased paid spends spent costs cost paying')
        split=given('split divide divides divided shared equally evenly among')
        qdenom=q('dollars cents')
        qcash=q('money dollars cents much cost price spend spent pay paid earn earned income earnings sales revenue profit profits fee cash charge balance change budget save saved savings value')
        qcents=q('cents')
        qtotal=q('total altogether together combined all overall both')
        qnet=q('profit profits profited net loss lose lost')
        qleft=q('left leftover remain remaining remains still change back balance unspent keep')
        qearn=q('earn earns earned make makes made receive receives received income pay paid revenue collect collected')
        qextra=q('more less difference extra additional short')
        qneed=q('need needed needs afford save owe owes reach')
        qmany=q('many long')
        qrate=q('per each apiece hourly')
        qpay=q('spend spent cost costs buy pay charge paid')
        qsale=q('sell sold selling sales revenue')
        qtime=q('days hours weeks months years shifts long minutes')
        qweek=q('week weekly')
        qyear=q('year annually')
        qitem=q('one single')
        qpart=q('tax commission discount tip save saved interest')
        qorig=q('original originally before first')
        qend=q('after including final altogether total')
    # C[i], D[i] and P[i] denote exactly i currency, count and percent
    # slots respectively. a,b,d... are ordered currency values in cents.
    # x,y,z... are counts, and r,j are percentages in percentage points.
    # Stable rank across independent streams. Compact values with a one-hot
    # selector so swapping unit and quantity leaves the same operands.
    def partition(tags, n):
        rank=[1]+[0]*n
        routes=[[] for _ in range(n)]
        for tag in tags:
            for j in range(n):
                routes[j].append(A(tag,rank[j]))
            rank=[O(A(N(tag),r),A(tag,rank[j-1]) if j else 0) for j,r in enumerate(rank)]
        return rank,routes
    def bind(row,feature):
        return O(*(A(b,f) for b,f in zip(row,feature)))
    def select(row,values):
        return type(values[0])(c,c.select([(b,val.bits) for b,val in zip(row,values)],32),
                               bind(row,[v.bad for v in values]))
    prices,counts,rates,amounts,numbers=[],[],[],[],[]
    hundred=Q(100)
    zero=Q(0)
    one=Q(1)
    for i,x in enumerate(integers):
        p=i+1
        currency=O(monetary[i],dollars[p],cents[p])
        prices.append(A(seen[i],currency))
        counts.append(A(seen[i],N(currency),N(perc[p])))
        rates.append(A(seen[i],perc[p]))
        scale=Q(12).pick(dozen[p],Q(1000).pick(thousand[p],hundred))
        number=(x*scale).pick(group[p],x)
        numbers.append(number)
        tail=(parts[i]*Q(10)).pick(tenths[p],parts[i])
        amounts.append(number.pick(cents[p],number*hundred+tail))
    C,cs=partition(prices,6)
    D,ds=partition(counts,5)
    P,ps=partition(rates,2)
    a,b,d,e,f,g=[select(row,amounts) for row in cs]
    x,y,z,w,u=[select(row,numbers) for row in ds]
    r,j=[select(row,numbers) for row in ps]
    def post(rows,feature):
        return [bind(row,feature[1:]) for row in rows]
    def before(rows,feature):
        return [bind(row,feature) for row in rows]
    time=post(ds,period)
    unit=post(cs,[O(*flags) for flags in zip(each,per_h,per_d,per_w,per_m)])
    timed=O(*time)
    divided=O(split,h('split equally','share equally','divided by','split between','split among'))
    digits=O(*(A(counts[i],point[i+1]) for i in range(width)))
    special=O(*E['halve'],*E['thirds'],*E['quarters'],*E['twice'],*E['triple'])
    common=A(E['query'],N(invalid),N(seen[-1]),O(*prices),N(A(E['expr'],N(E['bad']))),
             N(h('negative/million/billion/ratio/average/mean/median/probability','how many times',
                 'what time','what date','list of','ideas/suggestions/examples','=', '*','+','<','>','/')),
             N(O(*(A(rates[i],point[i+1]) for i in range(width)))))
    normal=A(common,N(digits),N(special))
    plain=A(normal,P[0])
    money=A(qcash,O(N(qmany),qdenom))
    balance=O(qleft,h('have now','has now','now have','left over','change back','take home'))
    profit=O(qnet,h('profit/profits','net earnings','after expenses','after costs','after paying'))
    target=A(qextra,O(qneed,h('to afford','to buy','to reach','still needed')))
    unitask=A(O(qrate,qitem),N(qtotal),N(qend))
    cashask=A(money,N(unitask),N(qorig))
    ordinary=A(plain,cashask,N(divided))
    def cash(test,value):
        E['answer'](A(test,qcents),value)
        E['monetary'](A(test,N(qcents)),value)
    def gap(left,right):
        sub=left-right
        return (right-left).pick(sub.bad,sub)
    def ceil(value,den):
        whole,rest,empty,err=ar._divide(c,value.bits,den.bits)
        return type(value)(c,whole,O(value.bad,den.bad,empty,err))+Q([O(*rest)]+[0]*31)

    costcue=O(*expense,*price,bought)
    rate=O(*each,h('a day/week/month/year/night','an hour','a piece','a minute','each','per','apiece','every'))
    slashprice=O(*unit,h('a piece','for each','a pair','per item'))
    paid=before(cs,expense)
    owned=before(cs,pool)
    debit=before(ds,stockout)
    sale_count=before(ds,sale)
    is_pack=post(ds,packed)
    rest=O(*leftover)
    per_day=O(*per_d,h('daily'),A(daily,N(O(*post(ds,days)))))
    per_week=O(*per_w,h('weekly'),A(weekly,N(O(*post(ds,weeks)))))
    per_month=O(*per_m,h('monthly'),A(monthly,N(O(*post(ds,months)))))
    per_hour=O(*per_h,h('hourly'),A(hourly,N(O(*post(ds,hours)))))
    # Durations are attached to the rate first. Only expand an implicit
    # calendar interval when its length was not already given explicitly.
    hr,day,wk,mo,yr,mins=[post(ds,f) for f in (hours,days,weeks,months,years,minutes)]
    weekly_span=A(per_day,N(O(*day)),O(*wk,qweek),N(per_week))
    annual_span=A(qyear,N(O(*yr)))
    month_span=A(per_month,O(*yr,annual_span),N(O(*mo)))
    weeks_span=A(per_week,O(*yr,annual_span),N(O(*wk)))
    seven=Q(7)
    expand=seven.pick(weekly_span,Q(12).pick(month_span,Q(52).pick(weeks_span,one)))
    span=O(weekly_span,month_span,weeks_span)
    ax=a*x
    by=b*y
    dz=d*z
    xy=x*y
    xyz=xy*z
    axby=ax+by
    second=b*x
    first_y=a*y
    duty=A(common,P[0],cashask,per_hour,N(divided),C[1],O(*hr,*mins))
    overtime=h('overtime','time and a half','time and half','extra hours','time and one half')
    # Work beyond a threshold is charged at the overtime rate, not at
    # the gross wage plus a second full hourly payment.
    low=x.pick((x-y).bad,y)
    high=y.pick((x-y).bad,x)
    extra_hours=high-low
    regular=low*a
    explicit_ot=A(h('hours of overtime','overtime hours','extra hours','additional hours'),
                  N(h('more than','over','after the first')))
    first_limit=before(ds,limit)[0]
    below=A(N(explicit_ot),c.mux(first_limit,(y-x).bad,(x-y).bad))
    excess=y.pick(explicit_ot,zero.pick(below,extra_hours))
    regular=ax.pick(explicit_ot,regular)
    overtime_pay=a*excess
    cash(A(duty,overtime,D[2],N(digits),O(h('time and a half','time and half','one and a half'),*E['halve'])),
         regular+overtime_pay*Q(3)/Q(2))
    cash(A(duty,overtime,D[2],N(digits),O(*E['twice'])),regular+overtime_pay*Q(2))
    # A decimal multiplier or an explicit rate can occur anywhere among
    # the two durations. Rank the hours independently from that multiplier.
    hr_n,hr_slots=partition([A(counts[i],hours[i+1]) for i in range(width)],2)
    h1,h2=[select(row,numbers) for row in hr_slots]
    small=h1.pick((h1-h2).bad,h2)
    large=h2.pick((h1-h2).bad,h1)
    ot_base=h1.pick(explicit_ot,small)
    short_shift=c.mux(before(hr_slots,limit)[0],(h2-h1).bad,(h1-h2).bad)
    ot_count=h2.pick(explicit_ot,zero.pick(short_shift,large-small))
    factor=select([A(counts[i],N(hours[i+1])) for i in range(width)],amounts)
    cash(A(duty,D[3],hr_n[2],overtime),a*ot_base+a*ot_count*factor/hundred)
    cash(A(ordinary,C[2],D[2],overtime),axby.pick(explicit_ot,a*ot_base+b*ot_count))
    # Combine a full interval and a fractional interval in minutes
    # before dividing, so intermediate fractional cents are preserved.
    hour_minute=A(D[2],O(A(hr[0],mins[1]),A(hr[1],mins[0])))
    pause=h('break/breaks/lunch','time off','unpaid')
    total_minutes=(x.pick(hr[0],y)*Q(60)).plus(y.pick(hr[0],x),pause)
    cash(A(duty,hour_minute,N(digits),N(special)),total_minutes*a/Q(60))
    cash(A(duty,D[1],mins[0],N(digits),N(special)),ax/Q(60))
    first_frac=post(ds,point)
    scaled_x=select(ds[0],amounts)
    scaled_y=select(ds[1],amounts)
    scaled_z=select(ds[2],amounts)
    fraction=select([first_frac[0],first_frac[1],first_frac[2]],[scaled_x,scaled_y,scaled_z])
    # Exactly one non-money fractional term. Retain its full precision
    # through multiplication by all of the remaining dimensions.
    partial=A(common,P[0],digits,N(c.ge(2,*first_frac)),C[1],cashask,
              N(special),N(divided),N(overtime),N(balance),N(qextra),O(rate,wages,sold))
    other=y.pick(first_frac[0],x)
    last=y.pick(first_frac[2],z)
    cash(A(partial,D[1]),fraction*a/hundred)
    cash(A(partial,D[2],N(hour_minute)),fraction*a*other/hundred)
    cash(A(partial,D[3],timed),fraction*a*other*last/hundred)
    # Monetary target, time required, and reverse unit rates.
    required=A(plain,qmany,N(qdenom),N(divided))
    timeask=qtime
    known_rate=O(h('per/each/every day/week/month/hour','a day/week/month','an hour','hourly/daily/weekly/monthly'),*unit)
    unit_first=O(unit[0],A(N(unit[1]),(a-b).bad))
    first_rate=a.pick(unit_first,b)
    goal=b.pick(unit_first,a)
    E['answer'](A(required,timeask,C[2],D[0],known_rate,qneed),ceil(goal,first_rate))
    E['answer'](A(required,timeask,C[2],D[1],known_rate,timed,N(qextra)),ceil(goal,first_rate*x))
    # A goal can appear before or after a starting balance. The unit rate
    # is distinguished by frequency, not by whether its amount is smaller.
    middle=unit[1]
    daily_rate=a.pick(unit[0],b.pick(middle,d))
    start=b.pick(unit[0],a)
    finish=b.pick(A(N(unit[0]),N(middle)),d)
    E['answer'](A(required,timeask,C[3],D[0],known_rate,O(qneed,qextra,h('afford','enough','must'))),
                ceil(gap(start,finish),daily_rate))
    cash(A(plain,C[1],D[2],unitask,money,timed,N(divided),N(qextra),N(rate)),a/xy)
    case=A(ordinary,C[1],D[1],N(balance),N(qextra),N(profit),N(overtime))
    cash(A(case,span,rate),ax*expand)
    cash(A(case,N(span),O(rate,A(sold,price[1]),A(wages,timed)),
           N(h('for all','for the whole','together cost','originally','at first'))),ax)
    cash(A(ordinary,C[1],D[0],span,N(balance),N(qextra)),a*expand)
    # Multiple durations can be independent shifts (sum) or nested
    # frequencies (product), distinguished by their units and clauses.
    same_time=O(*(A(columns[0],columns[1]) for columns in [hr,day,wk,mo,yr,mins]))
    shifts=O(h('monday/tuesday/wednesday/thursday/friday/saturday/sunday','and another',
               'another','also','then','more hours','extra hours'),same_time)
    compound=A(ordinary,C[1],timed,N(qextra),N(balance),N(profit),N(overtime),
               O(wages,rate,income,sold,costcue),N(O(*debit)),N(rest))
    cash(A(compound,D[2],per_hour,O(mins[0],mins[1]),N(same_time)),(a*xy)/Q(60))
    cash(A(compound,D[2],same_time,shifts),a*(x+y))
    cash(A(compound,D[2],N(same_time),N(mins[0]),N(mins[1])),(a*xy)*expand)
    cash(A(compound,D[3],same_time,shifts,time[2]),a*(x+y)*z)
    cash(A(compound,D[3],N(same_time),c.ge(2,*time)),(a*xyz)*expand)
    cash(A(compound,D[4],c.ge(2,*time),N(same_time)),a*xyz*w)
    # A recurring cost may be quoted per working day, per hour, or once
    # for the entire period. Reuse the duration indices to bind each one.
    add_on=O(h('plus','bonus/bonuses/tip/tips','additional','extra','including','allowance','commission'),
             A(owned[0],income,N(bought)))
    deduct=O(balance,profit,h('deducted/deducts','minus','after expenses','takes out','after spending'),
             A(income,paid[1],N(add_on)))
    first_fixed=O(A(owned[0],N(unit[0]),N(paid[0])),
                  A(unit[1],N(unit[0])),h('flat fee of','base fee of','initial fee of','starting fee of'))
    rate_value=b.pick(first_fixed,a)
    flat=a.pick(first_fixed,b)
    # Markers after each price only bind up to the next numeric slot.
    # Later periods multiply the applicable recurring expense only.
    fee_day=[post(cs,per_d)[k] for k in range(2)]
    fee_week=[post(cs,per_w)[k] for k in range(2)]
    day_count=select(day,[x,y,z,w,u])
    week_count=select(wk,[x,y,z,w,u])
    repeated_fee=b*day_count.pick(O(*day),one)*week_count.pick(O(*wk),one)
    paid_time=A(ordinary,C[2],N(qextra),timed,N(overtime),N(sold),
                O(wages,income,add_on,rate),N(rest),N(h('than')))
    wages_net=A(paid_time,unit[0],unit[1],O(deduct,add_on))
    second_total=repeated_fee.pick(fee_day[1],(b*week_count).pick(fee_week[1],b*xy))
    cash(A(wages_net,D[2],N(same_time)),(a*xy).plus(second_total,deduct))
    cash(A(wages_net,D[3],N(same_time)),(a*xyz).plus(second_total,deduct))
    cash(A(paid_time,D[1],unit[0],unit[1],N(add_on)),a.plus(b,deduct)*x)
    cash(A(paid_time,D[1],N(A(unit[0],unit[1])),O(add_on,deduct,owned[0])),
         (flat-rate_value*x).pick(A(owned[0],paid[1]),(rate_value*x).plus(flat,A(deduct,N(A(owned[0],income,N(bought)))))))
    cash(A(paid_time,D[2],N(same_time),N(A(unit[0],unit[1])),O(add_on,deduct,owned[0])),
         (rate_value*xy).plus(flat,deduct))
    cash(A(paid_time,D[3],N(same_time),N(A(unit[0],unit[1])),O(add_on,deduct,owned[0])),
         (rate_value*xyz).plus(flat,deduct))

    # Sale of a depleted inventory. A counted release before the sale
    # reduces the stock. A working period repeats the whole operation.
    sold_last=before(cs,sale)
    bought_first=A(bought,O(paid[0],expense[0],expense[1]))
    revenue=A(ordinary,sold,N(profit),N(qextra),N(qpay))
    inventory=A(revenue,C[1],N(time[0]))
    removed=O(debit[1],rest)
    residue=x-y
    cash(A(inventory,D[2],removed,N(timed)),a*residue*expand)
    cash(A(inventory,D[3],removed,time[2]),a*residue*z)
    cash(A(inventory,D[3],time[1],debit[2]),a*(xy-z))
    cash(A(inventory,D[3],N(timed),removed,O(is_pack[0],post(ds,each)[1]),N(debit[1])),
         a*(xy-z))
    cash(A(inventory,D[3],N(timed),debit[1],O(debit[2],rest)),a*(residue-z)*expand)
    cash(A(inventory,D[4],time[3],debit[1],O(debit[2],rest)),a*(residue-z)*w)
    cash(A(inventory,D[4],N(timed),is_pack[0],debit[2],O(debit[3],rest)),a*(xy-z-w))
    cash(A(inventory,D[4],time[3],is_pack[0],debit[2]),a*(xy-z)*w)
    cash(A(inventory,D[4],N(timed),debit[1],debit[2],rest),a*(residue-z-w))
    returned=h('refund/refunded/return/returns/returned')
    bundle=O(*is_pack,h('groups of','sets of','boxes of','bags of','each containing','packed with'))
    cash(A(ordinary,C[1],D[2],N(timed),N(qextra),N(balance),bundle,N(removed),slashprice),a*xy)
    cash(A(ordinary,C[1],D[2],N(timed),returned,O(balance,qpay)),a*residue)
    cash(A(ordinary,C[1],D[3],N(timed),N(qextra),N(balance),bundle,c.ge(2,*each),N(removed)),a*xyz)
    # Sales at different prices on two subsets. In one order the size
    # of the first sale is given before its price, in the other after it.
    two_prices=A(ordinary,C[2],sold,rest,N(profit),N(qextra))
    cash(A(two_prices,D[2],N(timed)),first_y+b*residue)
    cash(A(two_prices,D[3],debit[1],N(timed)),a*z+b*(residue-z))
    cash(A(two_prices,D[3],time[2]),(first_y+b*residue)*z)
    cash(A(two_prices,D[3],is_pack[0],N(timed)),a*z+b*(xy-z))
    # When purchases and sales have their own counts and prices, a
    # question about gross spending or revenue selects just that flow.
    separate=A(ordinary,C[2],D[2],sold,bought,N(profit),N(timed),N(rest),
               N(qextra),N(balance),N(bundle),c.xor(*sale_count[:2]))
    cash(A(separate,qpay,N(qsale)),by.pick(sale_count[0],ax))
    cash(A(separate,O(qsale,qearn),N(qpay)),ax.pick(sale_count[0],by))
    # Margin equals gross receipts less acquisition and incidental costs.
    # Flat acquisition cost and per-unit price must stay distinct.
    resale=A(ordinary,sold,O(profit,A(bought_first,qearn,N(qsale),N(qtotal))))
    per_buy=O(unit[0],h('each cost','for each','each at','a piece','apiece','per item'),
              A(counts[0],price[1],h('at'),N(h('in total','altogether','for all'))))
    per_sell=O(unit[1],sold_last[1],h('each sold','apiece'))
    bought_qty=ax.pick(per_buy,a)
    sold_qty=second.pick(per_sell,b)
    flat_sale=h('for a total','for all','for the whole','together for')
    margin=gap(b,a)
    cash(A(resale,C[2],D[0]),margin)
    cash(A(resale,C[2],D[1],N(timed)),gap(b.pick(A(flat_sale,N(unit[1])),sold_qty),bought_qty))
    cash(A(resale,C[2],D[1],timed,rate),margin*x)
    cash(A(resale,C[2],D[2],timed,rate),margin*xy)
    cash(A(resale,C[2],D[2],N(timed),O(debit[1],rest)),gap(b*residue,bought_qty))
    cash(A(resale,C[2],D[2],N(timed),sale_count[1],N(rest),N(bundle)),gap(by,bought_qty))
    cash(A(resale,C[2],D[2],N(timed),bundle),gap(b*xy,bought_qty))
    cash(A(resale,C[2],D[3],timed,debit[1]),gap(b*residue,bought_qty)*z)
    cash(A(resale,C[2],D[3],N(timed),debit[1],debit[2]),gap(b*(residue-z),bought_qty))
    cash(A(resale,C[2],D[3],N(timed),bundle,debit[2]),gap(b*(xy-z),bought_qty))
    cash(A(resale,C[3],D[2],rest,N(timed)),gap(by+d*residue,bought_qty))
    # Transport, improvements, packaging or fixed production costs are
    # debits whether mentioned before or after the sale price.
    final_sale=O(sold_last[2],A(N(sold_last[1]),N(paid[2])))
    gross=d.pick(final_sale,b)
    overhead=b.pick(final_sale,d)
    variable_fee=O(A(final_sale,unit[1]),A(N(final_sale),unit[2]))
    gross_sales=gross*x
    costs=bought_qty+(overhead*x).pick(variable_fee,overhead)
    cash(A(resale,C[3],D[1],N(timed)),gap(gross_sales,costs))
    cash(A(resale,C[3],D[2],timed),gap((gross-a)*xy,overhead))
    cash(A(resale,C[3],D[2],debit[1],N(timed)),gap(gross*residue,costs))
    cash(A(resale,C[3],D[0]),gap(gross,a+overhead))
    cash(A(resale,C[4],D[0],sold_last[3]),gap(e,a+b+d))
    cash(A(resale,C[4],D[1],sold_last[3]),gap(e*x,bought_qty+b+d))
    cash(A(resale,C[4],D[2],N(timed),sold_last[1],sold_last[3]),gap(b*x+e*y,ax+d*y))
    # Two quoted prices can be independent or related by an offset.
    # Compare the line totals when the question asks about the difference.
    different=O(qextra,h('difference between','how much more','how much less'))
    comparative=h('more than','less than','cheaper than','more per','less per','more each','less each',
                  'more for each','less for each','more expensive','more an hour','less an hour')
    lower=O(*subtraction,h('cheaper','lower','less'))
    second_rate=a.plus(b,lower)
    other_line=second_rate*y
    pair=A(ordinary,C[2],D[2],N(balance),N(profit),N(rest),N(overtime),N(target))
    cash(A(pair,comparative),gap(ax,other_line).pick(different,ax+other_line))
    # A known total and the expense of the other line leave an exact
    # numerator for a missing per-unit price.
    known_total=O(h('a total','total of','spent/paid altogether','paid/spent in total',
                      'total cost','total bill','bill was','spent/paid exactly'),qleft)
    total_first=A(O(prices[0],owned[0]),N(unit[0]))
    total_price=a.pick(total_first,b)
    known_price=b.pick(total_first,a)
    missing=A(plain,money,unitask,N(qextra),N(divided),N(profit))
    cash(A(missing,C[2],D[2],known_total), (total_price-known_price*x)/y)
    cash(A(missing,C[2],D[1],known_total,N(timed)),gap(a,b)/x)
    cash(A(missing,C[3],D[2],known_total,N(timed)),(a-b*x-d)/y)
    # Parallel line items share their pricing order even if all the prices
    # are listed first. Refunds and comparison questions subtract a line.
    pair_signal=O(rate,sold,bought,wages,h('at','for','each','cost/costs/price','priced at'))
    cash(A(pair,pair_signal,N(comparative),N(A(unit[0],unit[1],timed,deduct))),gap(ax,by).pick(O(different,returned),axby))
    cash(A(ordinary,C[2],D[3],time[2],N(balance),N(profit),N(qextra),N(rest),N(income)),axby*z)
    cash(A(ordinary,C[2],D[3],time[0],N(time[2]),N(balance),N(profit),N(qextra)),(a*y+b*z)*x)
    cash(A(ordinary,C[2],D[4],time[1],time[3],N(profit),N(balance)),a*xy+b*z*w)
    cash(A(ordinary,C[2],D[4],time[2],time[3],N(profit),N(balance)),axby*z*w)
    cash(A(ordinary,C[3],D[3],N(profit),N(balance),N(qextra),N(rest),pair_signal),axby+dz)
    cash(A(ordinary,C[4],D[4],N(profit),N(balance),N(qextra),N(rest),pair_signal),axby+dz+e*w)
    # Select the starting balance, tender, or coupon independently from
    # the priced lines. Positional cues disambiguate tender at the end.
    coupon=O(*cut,h('cash back','gift card','voucher'))
    invoice=O(*fee,h('including','extra','additional','plus','added','also','another','delivery','shipping'))
    tender=O(h('change','gives the cashier','paid with','pays with','hands the cashier','paid using'),qleft)
    first_balance=A(prices[0],O(owned[0],A(N(unit[0]),N(h('paid with','pays with','gave the cashier')))))
    single=A(ordinary,D[1],C[2],N(timed),N(profit),N(comparative))
    first_flat=O(A(first_balance,N(unit[0])),A(unit[1],N(unit[0])),A(prices[0],fee[0],N(unit[0])))
    charge=second.pick(first_flat,ax)
    fixed=a.pick(first_flat,b)
    cash(A(single,O(balance,target,tender),N(coupon)),gap(fixed,charge))
    cash(A(single,coupon),charge-fixed)
    cash(A(single,N(balance),N(qextra),N(coupon),N(sold),O(invoice,rate),N(A(unit[0],unit[1]))),charge+fixed)
    cash(A(single,unit[0],unit[1],N(balance),N(qextra),N(rest)),(a+b)*x)
    cash(A(single,N(tender),qextra,N(qneed),N(sold)),gap(charge,fixed))
    pair_extra=A(ordinary,D[2],C[3],N(profit),N(rest),N(comparative),pair_signal)
    mid_fee=A(unit[0],unit[2],N(unit[1]))
    bills=(b*x+d*y).pick(first_balance,(ax+d*y).pick(mid_fee,axby))
    third_charge=a.pick(first_balance,b.pick(mid_fee,d))
    cash(A(pair_extra,O(balance,target)),gap(third_charge,bills))
    cash(A(pair_extra,N(balance),N(qextra),N(target)),bills.plus(third_charge,coupon))
    cash(A(ordinary,C[4],D[3],O(balance,target)),gap(a.pick(first_balance,e),
         (b*x+d*y+e*z).pick(first_balance,axby+dz)))
    cash(A(ordinary,C[4],D[2],O(balance,target),N(profit)),gap(a,b*x+d*y+e))
    cash(A(ordinary,C[4],D[2],N(balance),N(profit),invoice),axby+d+e)
    cash(A(ordinary,C[3],D[1],O(balance,target),N(profit),N(timed)),
         (a-second.plus(d,coupon)).pick(first_balance,d-ax.plus(b,coupon)))
    cash(A(ordinary,C[3],D[1],N(balance),N(qextra),invoice,N(profit),N(timed)),
         (second+a).plus(d,coupon).pick(first_flat,(ax+b).plus(d,coupon)))
    # Rate with one or more known quantities. The same ratio works with
    # price-first, price-last, and dollars/cents mixed in the prompt.
    same_rate=O(h('same rate','same price','same cost','how much would','how much will',
                  'how much do','what would','what will','how much for','how much does'),qpay)
    asking_first=A(E['question'][0],prices[2],h('if/when/given'))
    cash(A(ordinary,C[1],D[2],N(timed),N(rate),N(bundle),N(balance),N(sold),same_rate),
         (ax/y).pick(asking_first,first_y/x))
    cash(A(plain,C[1],D[1],unitask,money,N(qextra),N(balance),N(divided)),a/x)
    # Equal shares of a tab, including a flat service fee.
    sharing=A(plain,money,divided,O(qrate,h('per person','each pay','everyone','each owe')))
    cash(A(sharing,C[2],D[1]),(a+b)/x)
    cash(A(sharing,C[3],D[1]),(a+b+d)/x)
    cash(A(sharing,C[1],D[2]),ax/y)
    cash(A(sharing,C[2],D[3]),axby/z)
    # Percentage changes are functions of a basis. Use the unscaled whole
    # price when possible so that large purchases do not overflow while
    # converting back to cents. Decimal prices use checked exact division.
    money_whole=N(O(*point,*cents))
    principal,other_cash=[select(row,numbers) for row in cs[:2]]
    def percent(base,raw,pct):
        return (raw*pct).pick(money_whole,base*pct/hundred)
    percent_ask=A(normal,money,P[1],N(qorig),N(qrate))
    down=O(*cut,h('off/discounted/discount/markdown/reduction/reduced/decreased/lower/lost/depreciated',
                   'marked down','price cut'))
    up=h('tax/taxes/tip/markup/increase/increased/raise/raised/higher','marked up')
    commission=h('commission/commissions','sales bonus')
    salary=h('salary/wage/wages/base','flat fee','plus','in addition','guaranteed')
    discount=hundred-r
    net=hundred.plus(r,down)
    pct_paid=net.pick(O(down,up),r)
    # Commission is based on sales volume. A separately quoted salary
    # contributes only to total compensation.
    sales_word=O(h('in sales','sales of','worth of','commission on','sold','sells'))
    comm=A(percent_ask,commission,sales_word,N(divided),N(h('commission rate','total cost','what percent')))
    cash(A(comm,C[1],D[0]),percent(a,principal,r))
    cash(A(comm,C[1],D[1]),percent(ax,principal*x,r))
    large_first=(b-a).bad
    volume=a.pick(large_first,b)
    principal_large=principal.pick(large_first,other_cash)
    base_salary=b.pick(large_first,a)
    commission_amt=percent(volume,principal_large,r)
    cash(A(comm,C[2],D[0],salary),commission_amt.pick(A(qpart,N(qtotal),N(qend)),base_salary+commission_amt))
    cash(A(comm,C[2],D[1],salary,timed),base_salary*x+commission_amt)
    cash(A(comm,C[2],D[1],salary,N(timed)),base_salary+commission_amt*x)
    # Resale and appreciation. An increase on the original value is
    # distinct from an increase on the entire acquisition and repair bill.
    appreciation=h('value','increase/increased','worth','appreciated','more than','markup','marked up')
    pct_profit=A(percent_ask,profit,appreciation,C[2],D[0],N(commission))
    cash(A(pct_profit,h('total investment','total cost','including repairs')),percent(a+b,principal+other_cash,r))
    cash(pct_profit,percent(a,principal,r)-b)
    cash(A(percent_ask,C[1],D[1],profit,appreciation),percent(ax,principal*x,r))
    # Payroll deductions and fractions of repeated earnings.
    tax_paid=O(h('tax/taxes','deducted/withheld','saves/save/saved/spends/donates','goes to'),
               A(income,qleft))
    payroll=A(percent_ask,C[1],income,timed,tax_paid,N(commission))
    keep=O(balance,qnet,qend,h('take home','after tax/taxes','bring home'))
    pay_factor=discount.pick(keep,r)
    cash(A(payroll,D[1]),percent(ax,principal*x,pay_factor))
    cash(A(payroll,D[2]),percent(a*xy,principal*xy,pay_factor))
    cash(A(payroll,D[3]),percent(a*xyz,principal*xyz,pay_factor))
    # Discount on a selected subset and full price for the rest.
    initial=O(h('first','full price','regular price','normal price'))
    reduction_first=O(h('rest at full','remaining at full','rest for full','others at full'),
                      A(N(rest),h('discounted','on sale')))
    selected_qty=y.pick(reduction_first,residue)
    cash(A(percent_ask,C[1],D[2],N(timed),down,rest,initial,N(sold)),
         ax-percent(a*selected_qty,principal*selected_qty,r))
    partial_sale=A(percent_ask,C[1],D[1],sold,N(down),N(up),N(commission),N(profit))
    cash(partial_sale,percent(ax,principal*x,discount.pick(rest,r)))
    sale_tax=A(percent_ask,N(divided),N(commission),N(profit),O(down,up),N(qextra))
    final_factor=r.pick(A(qpart,N(qend),N(qpay),N(balance)),pct_paid)
    cash(A(sale_tax,C[1],D[1],N(timed)),percent(ax,principal*x,final_factor))
    cash(A(sale_tax,C[2],D[2],N(timed),N(balance)),percent(axby,principal*x+other_cash*y,final_factor))
    # Tender minus a discounted/taxed purchase, or a supplemental fee.
    adjusted=percent(charge,other_cash.pick(first_flat,principal)*x,pct_paid)
    cash(A(sale_tax,C[2],D[1],balance),fixed-adjusted)
    cash(A(sale_tax,C[2],D[1],N(balance),invoice,N(timed)),adjusted+fixed)
    debit_pct=percent(a,principal,pct_paid)
    cash(A(sale_tax,C[2],D[0],invoice,N(balance),N(sold)),debit_pct+b)
    cash(A(sale_tax,C[2],D[0],balance),gap(fixed,percent(b.pick(first_flat,a),other_cash.pick(first_flat,principal),pct_paid)))
    cash(A(sale_tax,C[2],D[0],N(sold),N(balance),N(invoice),h('both','combined','together')),
         percent(a+b,principal+other_cash,final_factor))
    # Splitting a total after including a tip, service fee or tax.
    split_pct=A(normal,P[1],money,divided,O(down,up))
    cash(A(split_pct,C[1],D[1]),debit_pct/x)
    cash(A(split_pct,C[2],D[1]),percent(a+b,principal+other_cash,pct_paid)/x)
    cash(A(split_pct,C[1],D[2]),percent(ax,principal*x,pct_paid)/y)
    # Sequential changes on the updated price vs parallel charges
    # (e.g. two charges explicitly quoted on the original amount).
    seq=A(normal,money,P[2],N(qorig),N(qextra),N(unitask),O(up,down))
    twice_down=A(down,N(up))
    both_up=A(up,N(down))
    parallel=O(h('original amount','original price','before tax','before taxes','pre tax','subtotal'),
               A(both_up,h('tax'),h('tip'),N(h('after','then'))))
    fees=(hundred+r+j)
    comp=(hundred.plus(r,down))*(hundred.plus(j,twice_down))
    combined=(fees*hundred).pick(A(parallel,both_up),comp)
    def percentage_pair(base,raw):
        return (raw*combined/hundred).pick(money_whole,base*combined/Q(10000))
    cash(A(seq,C[1],D[0],O(qend,N(qpart))),percentage_pair(a,principal))
    cash(A(seq,C[1],D[1],N(divided)),percentage_pair(ax,principal*x))
    cash(A(seq,C[1],D[1],divided),percentage_pair(a,principal)/x)
    # Accounting for the remaining balance after saving or spending a
    # fraction of the earnings and incurring other known expenses.
    left_pct=A(percent_ask,balance,N(up),N(down),N(commission),N(divided))
    cash(A(left_pct,C[2],D[0],paid[1]),percent(a,principal,discount)-b)
    cash(A(left_pct,C[2],D[0],income,N(paid[1])),percent(a,principal,discount)+b)
    cash(A(left_pct,C[2],D[1],timed,income),percent(ax,principal*x,discount)-b)
    cash(A(left_pct,C[3],D[0],paid[1]),percent(a,principal,discount)-b-d)
    # An integral number of discounted articles can be bought from
    # a budget. A floor is appropriate only for a maximum count.
    count_query=A(qmany,N(qdenom),N(qtime),N(divided),N(sold))
    can_buy=O(qneed,h('can/could','at most','maximum','as many'))
    def floor(value,price):
        amount,_,empty,err=ar._divide(c,value.bits,price.bits)
        return type(value)(c,amount,O(value.bad,price.bad,empty,err))
    E['answer'](A(normal,P[1],C[2],D[0],down,count_query,can_buy),
                floor(volume,percent(base_salary,other_cash.pick(large_first,principal),discount)))
    # Solve for quantity from a budget, previous payment and unit price.
    # Use all three price positions; prices of the specified item usually
    # carry the unit marker. A balance after a known sale can be exact.
    inverse=A(plain,count_query,O(can_buy,qpay,bought),N(comparative))
    available=gap(start,finish)
    rate_after_budget=A(owned[0],unit[0],paid[1],N(O(unit[1],unit[2])))
    E['answer'](A(inverse,C[3],D[0],O(*unit)),
                floor((a-d).pick(rate_after_budget,available),b.pick(rate_after_budget,daily_rate)))
    E['answer'](A(inverse,C[2],D[1],O(*unit),N(bundle),N(qextra),can_buy),floor(goal,first_rate)-x)
    E['answer'](A(inverse,C[3],D[1],first_balance),floor(a-b*x,d))
    E['answer'](A(inverse,C[3],D[1],N(first_balance),prices[0],unit[0]),floor(d-ax,b))
    E['answer'](A(inverse,C[3],D[1],N(first_balance),N(prices[0])),floor(d-ax,b))
    E['answer'](A(inverse,C[2],D[1],bundle),floor(goal,first_rate)*x)
    E['answer'](A(inverse,C[3],D[2],N(first_balance),known_total),floor(d-ax,b))
    E['answer'](A(required,C[2],D[0],profit,sold,rate),ceil(goal,first_rate))
    E['answer'](A(required,C[3],D[0],profit,sold,rate),ceil(d,margin))
    # Budget deficit, combining wages or gift amounts from multiple sources.
    # Relative size only selects the goal when the question explicitly
    # asks for the amount still missing and no position is marked.
    savings=A(ordinary,C[3],D[0],target,N(profit))
    highest_a=A((b-a).bad,(d-a).bad)
    highest_b=A((a-b).bad,(d-b).bad)
    cash(savings,(a-b-d).pick(highest_a,(b-a-d).pick(highest_b,d-a-b)))
    cash(A(ordinary,C[3],D[1],target,timed),gap(finish,start+daily_rate*x))
    cash(A(ordinary,C[2],D[1],target,timed),gap(goal,first_rate*x))
    # Distinguish earned money from a purchase. Coordination inherits
    # the sign of a previous charge until a new credit or stock verb.
    account=A(ordinary,D[0],N(profit),N(sold),N(comparative),N(target),N(qextra),
              N(h('each','per','twice','half','times','than','originally','in the beginning')))
    debit_cash=before(cs,stockout)
    credit_cash=before(cs,[O(x,y) for x,y in zip(sale,credit)])
    running=a
    last_debit=0
    for k,value in enumerate([b,d,e,f,g],1):
        charge=O(paid[k],debit_cash[k],A(last_debit,N(credit_cash[k]),N(owned[k])))
        last_debit=charge
        running=running.plus(value,charge)
        if k>=2:
            cash(A(account,C[k+1],balance,O(*paid[1:],*debit_cash[1:])),running)
    summed=a+b
    for k,value in enumerate([d,e,f,g],2):
        summed=summed+value
        cash(A(account,C[k+1],N(balance),O(qtotal,qpay),N(qneed)),summed)

    E['c'].account7=locals()

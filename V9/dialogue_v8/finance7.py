"""Compiler for typed quantity-to-price matching, balances and inverses.

A count proposes one rate. A shared rate can receive many counts. A price
without counts can be a standalone charge or an unknown coefficient. Signed
ledger channels remain separate until the question determines the readout.
Every predicate, including the assignment competition, is compiled to gates.
"""
import witness as ar


def extend(E):
    c,L,t,Q,s=[E[k] for k in ('c','lex','t','Q','s')]
    R=c.account7
    del c.account7
    A,O,N,h=c.all,c.any,c.inv,s.has
    take=E['offer']
    bind,post,pre,partition,sel=[R[k] for k in ('bind','post','before','partition','select')]
    W=R['width']
    U=range(W)
    flags,q,body,at,prev,push=[R[k] for k in ('flags','q','body','at','prev','push')]
    cs=R['cs']
    zero,one=Q(0),Q(1)
    def exact(k,reasons):
        return A(c.ge(k,*reasons),N(c.ge(k+1,*reasons)))
    def plus(items):
        result=zero
        for u in items:result=result+u
        return result
    def subtotal(mask,values):
        return plus(v.pick(m,zero) for m,v in zip(mask,values))
    def gap(x,y):
        d=x-y
        return (y-x).pick(d.bad,d)
    def quotient(a,b,up=0):
        w,r,div0,overflow=ar._divide(c,a.bits,b.bits)
        base=type(a)(c,w,O(a.bad,b.bad,div0,overflow))
        if not up:return base
        return base+Q([A(up,O(*r))]+[0]*31)
    def match(x,y):
        return A(O(*x),c.same(x,y))
    def disjunction(*rows):
        return [O(*bits) for bits in zip(*rows)]

    with c.phase('read'):
        def word(text):return L.is_(*dict.fromkeys(text.split()))
        def record(bit):return [ar._sticky(c,A(p,bit)) for p in at]
        def before(text):return flags(text,body)
        def local(text):return flags(text,prev)
        def anyq(text):return ar._sticky(c,A(body,word(text)))
        # Preserve the nearest verb across an intervening numeral, e.g.
        # "sold three bulbs at $1". End a predicate at a clause break.
        stop=word('. ! ? ;')
        kind=[
            'budget budgeted brought held has have had owns owned saved carrying carries available puts put deposits deposited deposit starts started began balance wallet account savings',
            'spends spends spent spends buy buys bought purchased pay paid pays paying outlay invests invested costs costing loses donates donated pays ordered orders rented owes owe borrowed charge',
            'sell sells sold selling resale resell resells resold earn earns earned earning makes win wins won gain gains gained earns profits pays receives received charges produces collects collected raise raises raised gave gets got makes made income grants earned receives deposited paid',
            'need needs needed wants want goal target reach afford require requires cost price priced bill total totaling amounted amount worth valued',
            'tendered gives gave hands handed cash paid pays using returned returns handed gives offered received brings brought',
            'credit coupon rebate deduction deducted voucher refund refunds discount discounted reduced off cheaper cut lowered',
            'extra fee fees flat charge deposit bonus bonuses toll delivery shipping parking entrance service supplies fuel repairs rent rental tax taxes tip tips fixed surcharge salary insurance addition membership registration supplies expenses expense overhead transportation',
        ]
        role=[word(text) for text in kind]
        memory=c.reg(len(role))
        ar._write(c,memory,O(stop,*role),[A(body,v) for v in role])
        pool,debit,credit,goal,tender,refund,overhead=[record(A(push,b)) for b in memory]
        tendered=before('tendered handed hands cashier using')
        fixed=before('bonus fees delivery parking fixed flat rent repairs tip extra additional shipping entrance admission surcharge base month insurance taxes service registration')
        pack=local('cartons carton packs pack packages bags boxes boxes box bags bag sets trays cases groups bunches bundles cans crates baskets batches packets pairs')
        groups=local('people children players friends participants members girls boys parents students customers kids workers employees adults visitors diners households persons guests attendees tickets teams families volunteers passengers')
        # Ignore an ordinal, date, house number, age or identifying label
        # when it has an explicit marker. Keep actual periods as scalars.
        ordinal=local('st nd rd th')
        descriptor=record(A(prev,L.is_('year','years'),t.is_('old','older','younger','ago')))
        id_before=record(A(push,ar._delay(c,word('room route age aged grade page highway number apartment size number address'))))
        month=record(A(push,ar._delay(c,word('january february march april may june july august september october november december'))))
        broken=record(A(O(prev,ar._delay(c,word('were are became was'))),word('broken missing defective absent spoiled lost rotten wasted stolen damaged')))
        unitflag=before('every each apiece per individually individually piece')
        gathering=before('earned paid receives received gets has saved saved collects deposits earns makes made tips tips added gave allowance gift income')
        gift=before('gives gave give donates donated discarded threw made keeps kept set sets allocated took takes eats eaten ate removed used uses consumed away broke spoiled lost distributed')
        gone=before('gave gives give pays spends spent donated bought purchased owes owe fee paid rented cost costs charged deduct deducted less minus lost')
        purchase=before('buys bought buy spends spent purchased paid orders ordered pays costs purchase charge cost charges')
        resell=before('resell resells sells sold selling resold sell revenue earned earn earns collects charges making selling charge sell sold')
        source=before('saves saved save puts deposits receive received family parents salary balance cash budget money has have had amount wallet available possessed owns')
        enough=before('wants needs must afford cost costs worth worth priced price valued target goal worth reach requires plan plans total')
        totalword=before('total overall altogether combined entire everything together all')
        mark=before('at worth priced costing costs cost price charges')
        freq=before('daily weekly monthly annually yearly hourly nightly')
        restword=before('rest remaining remainder others leftover balance unsold left')
        bonus=before('bonus earn extra earned income salary pay commission plus allowance tips income gift receive granted given adds')
        an=ar._delay(c,word('per a an each every'))
        stamp=word('day night morning hour month year week')
        perarg=record(A(body,stamp,an))
        every=record(A(body,word('daily weekly monthly hourly yearly apiece')))
        rates=disjunction(unitflag,perarg,every)
        clean=record(A(body,stop))
        # First nominal after the amount, additional modifier, and
        # preposed unit in an assertion such as "lilies cost $2 each".
        skip=word('a an the this these those more one per each every it him her his hers of than to at in of and but or for instead as all are was is were now then next sold sell costs cost bought buys buy orders ordered by paid pays with do did given gave make made earned earns worth from will can she he we our my their they that plus them its has have had')
        eligible=A(L.word,N(L.numeral),N(skip))
        root=ar._delay(c,t.root) if hasattr(t,'root') else [0]*16
        key=c.pick(O(*root),root,L.id)
        def keyslot(gate,pos):
            out=[]
            for i in U:
                reg=c.reg(16)
                ar._write(c,reg,A(at[i+pos],gate),key)
                out.append(reg)
            return out
        nouns=keyslot(A(prev,eligible),1)
        adjectives=keyslot(A(ar._delay(c,A(prev,eligible)),eligible),1)
        subjects=keyslot(A(eligible,O(t.is_('are','were','cost','costs','sell','sells','is','worth','priced','can','at','for','charges','costing','earns','earned'),ar._delay(c,word('each every per')))),0)
        perunit=keyslot(A(eligible,an),1)
        question=q('pay paid cost costs charge charged revenue received receive income total salary gets get sell spend spent profit amount worth cash money value price price much savings save saved savings earning earns earned make makes made lose lost gain gains take kept owe owes worth price total left back need')
        askcount=q('many long number')
        qcent=q('cents cent pennies')
        qdollars=q('dollars bucks')
        qnet=q('net profit profits loss profits lose lost gain gains difference')
        qearn=q('earn earned earns earning earnings make made makes revenue receive receives received get gets got collect collects collected charge charged worth sold sales income')
        qpay=q('spent spends spend paid pays pay purchase cost costs need needs afford buy buys bought purchasing charge bill owe owes')
        qmore=q('more extra still additional short require needed need needs left remaining missing')
        qtotal=q('all total combined together altogether overall both sum entire')
        qone=q('one single each individual per apiece')
        qorig=q('before originally initial original started start initially beginning')
        qrate=q('each per apiece')
        qtime=q('days months weeks years hours long nights shifts')
        qtarget=q('goal needs need required must afford short reach enough purchase extra additional')
        qdiff=q('more less difference cheaper higher lower fewer extra')
        qbuy=q('buy bought afford purchase pay purchases rents rent made sell sold fit get can receive take make produce')
        qduration=q('day week year month hour')
        qkeep=q('left change back keep unspent remaining balance remain remains')
        past=anyq('monthly salary yearly income earned invested saved pays receives received salary deposits wages worked working works hourly allowance wages job earns earn saving given makes made')
        sold=anyq('sold sells sell selling resell resells resold sold earning revenue proceeds sales resale')
        buy=anyq('orders ordered owns cost costs pay paid pays spend spent spends buys bought purchased purchase ordered rents pays')
        wages=anyq('wage wages income hourly pay works worked working hours service charges trip regular salary hour tasks')
        produce=anyq('produces produce produced yields yield produces makes made gathers gathers grows grow growing creates bakes baked lays lay cuts catches builds picks collects makes')
        waste=anyq('gave give gives donated kept waste wasted uses used ate eats consumes consumed takes set sets keeps kept away discarded donated lost broken threw remaining remainder rest others leftover damaged spoiled rotten removes')
        split=anyq('split shared shared divided divides evenly equally among between')
        packword=anyq('box bag packs packet pack tray trays package packages cartons carton boxes baskets containers crate crates batches sets bags')
        saving=anyq('save saved gains received deposited saved earns works allowance saves savings job collected money')
    a,b,d,e,f,g=[sel(row,R['amounts']) for row in cs]
    ps=[a,b,d,e,f,g]
    C=R['C']
    # Recompute stable count ranks omitting explicit distractors. Dollars
    # retain their own independent ordering irrespective of intervening dates.
    ignore=[A(R['counts'][i],O(descriptor[i+1],ordinal[i+1],id_before[i],month[i])) for i in U]
    valid_cnt=[A(N(exc),cnt) for exc,cnt in zip(ignore,R['counts'])]
    D,ds=partition(valid_cnt,5)
    ns=[sel(row,R['numbers']) for row in ds]
    x,y=ns[:2]
    P=R['P']
    standard=A(N(R['invalid']),N(R['seen'][-1]),O(*R['prices']),s.count[8],
               N(A(E['expr'],N(E['bad']))),O(E['query'],A(E['seen_question'],O(question,askcount))),
               N(h('negative/million/billion','equation','probability','average/mean','ratio','how many times','sequence','interest','exactly one','which of','age difference','clockwise','list of','different ways','how old','age of','worth more than','options','=', '*','+', '<','>','/','overtime')),
               N(R['special']),N(R['digits']),N(h('triple','half','twice','double','times as','times more')))
    base=A(standard,P[0],N(R['comparative']))
    asks=A(question,O(N(askcount),qcent,qdollars,h('how much','price of','cost of')))
    whole=A(askcount,N(asks))
    difference=O(h('how much more','how much less','how much cheaper','difference between','difference in'),A(qdiff,N(qtarget)))
    target=O(qtarget,h('still need','to reach','in order to buy','short of','in order to afford','enough money'))
    net=O(qnet,h('profit','net income','after expenses','after costs','after paying','income after','net gain'))
    balance=O(qkeep,h('how much does he/she still have','money does he/she have now','have left','change back','left to spend','money remains','remaining money','how much money does he/she have','money did he/she save','how much will be left'))
    together=O(qtotal,h('in all','added together','in total'))
    single=A(qone,N(qtotal),N(h('in total','altogether','both','every day','per day','per week','in a week')))
    times=post(ds,R['period'])
    packs=post(ds,pack)
    time=O(*times)
    include=O(A(qduration,h('in a week','over a week','in one week','in a month','in a year','every year','in one year')),time)
    per=post(cs,rates)
    not_fixed=O(*per,h('apiece','sold each','each cost','each costs','per item','price of each','each for','per person','each is','each at','a piece','cost each'))
    cents=A(qcent,N(qdollars))
    def cash(mask,val,tier=3,proof=None):
        take(A(mask,N(cents)),val,level=tier,cents=True,proof=proof)
        take(A(mask,cents),val,level=tier,proof=proof)
    # Clock- and unit-insensitive scalar ledger. A total paid in tender is
    # distinct from a total that still has to be spent.
    pc=pre(cs,credit)
    pe=pre(cs,debit)
    psale=pre(cs,resell)
    ptotal=pre(cs,totalword)
    psource=pre(cs,source)
    punit=post(cs,rates)
    pfixed=pre(cs,overhead)
    pgiven=pre(cs,tender)
    chg=h('cashier','change','money back','handed over','pays with','paid with','gives the clerk','gave the clerk','paid using')
    known=O(*pre(cs,totalword),h('spent in total','in all he/she paid','total bill','total was','paid exactly','budget of','total cost is','total cost was','spent exactly','bill came to','total amount','paid a total'))
    # Mark the first qualifying tender. An amount announced as the
    # budget or total may be stated at the end of the question.
    ptender=[]
    for i in range(5):
        prior=O(*ptender)
        found=A(O(pre(cs,tendered)[i],pgiven[i],pre(cs,pool)[i],ptotal[i],psource[i]),N(punit[i]))
        placed=O(A(int(i==0),O(psource[i],pre(cs,pool)[i],ptotal[i],A(N(chg),R['prices'][0],N(punit[i])))),
                 A(C[i+1],h('change','paid with','pays with','gives the cashier','cashier','bill','in total','spent in all','paid a total'),N(punit[i])))
        ptender.append(A(N(prior),N(punit[i]),O(placed,found),O(*cs[i])))
    funds=sel(ptender,ps[:5])
    hasfunds=O(*ptender)
    inverse=O(whole,A(single,known,N(balance)))
    usefunds=A(hasfunds,O(balance,target,chg,inverse),N(net))
    # Gate one column per available price. Contributions and rebates
    # carry a negative sign once, even when the bill contains many products.
    rebate=pre(cs,refund)
    fee_only=[]
    products=[]
    for j,row in enumerate(cs[:5]):
        lump=A(N(punit[j]),O(pfixed[j],rebate[j],pre(cs,fixed)[j]))
        fee_only.append(lump)
        products.append(A(O(*row),N(A(usefunds,ptender[j])),N(lump)))
    # Each physical count proposes a price. A public noun match is a
    # stronger condition than proximity. The stable pairing fallback
    # uses ranks of non-flat prices and non-distractor item counts.
    def owns(i,j,terms):
        return O(match(terms[i],nouns[j]),match(terms[i],adjectives[j]))
    agreement=[]
    for i in U:
        agreement.append([O(owns(i,j,subjects),owns(i,j,perunit)) if i!=j else 0 for j in U])
    def cross(x,y,table):
        return O(*(A(b,bind(y,row)) for b,row in zip(x,table)))
    LINES=range(5)
    pcs=[exact(k,products) for k in range(6)]
    parallel=O(*(A(pcs[k],D[k]) for k in range(1,6)))
    def best(options):
        result=[0]*len(options[0])
        done=0
        for row in options:
            for i,v in enumerate(row):
                choose=A(v,N(done))
                result[i]=O(result[i],choose)
                done=O(done,v)
        return result
    selected=[]
    matched=[]
    adjacent=[]
    qty_available=[]
    for j in LINES:
        qrow=ds[j]
        have=O(*qrow)
        typed=[A(have,products[i],cross(cs[i],qrow,agreement)) for i in LINES]
        beforep=[O(*(A(qrow[k],cs[i][k+1],N(clean[k+1])) for k in range(W-1))) for i in LINES]
        afterp=[O(*(A(cs[i][k],qrow[k+1],N(clean[k+1])) for k in range(W-1))) for i in LINES]
        earlier=[A(products[i],orank) for i,orank in enumerate(beforep)]
        later=[A(products[i],orank) for i,orank in enumerate(afterp)]
        ranking=[A(have,products[i],exact(j,products[:i])) for i in LINES]
        attached=[A(v,pre(cs,mark)[i]) for i,v in enumerate(earlier)]
        # A named noun must not leak to another noun merely because
        # both belong to the same order.
        selected.append(best([typed,attached,[A(v,parallel) for v in ranking],earlier,later,
                              ranking,[A(v,pcs[1],have) for v in products]]))
        matched.append(O(*typed))
        adjacent.append(O(*earlier,*later))
        qty_available.append(have)
    complete=A(*(O(N(have),O(*picked)) for have,picked in zip(qty_available,selected)))
    counts=[subtotal([selected[j][i] for j in LINES],ns) for i in LINES]
    attached=[O(*(picked[i] for picked in selected)) for i in LINES]
    unbound=[A(products[i],N(attached[i])) for i in LINES]
    lined=[value*count.pick(has,one) for value,count,has in zip(ps,counts,attached)]
    include_line=[A(O(*cs[i]),N(A(usefunds,ptender[i]))) for i in LINES]
    charges=[A(ok,N(v)) for ok,v in zip(include_line,rebate)]
    coupons=[A(ok,v) for ok,v in zip(include_line,rebate)]
    sales=subtotal(charges,lined)
    reduction=subtotal(coupons,lined)
    bill=sales-reduction
    def ledger_proof(fire):
        # Keep a compact projection of every active line item. Values
        # and active membership are outputs of this same circuit.
        for i in LINES:
            gate=A(fire,include_line[i])
            ar.equation(c,A(gate,attached[i]),ps[i].bits,ar.op(c,2),counts[i].bits,lined[i].bits)
            ar.line(c,A(gate,N(attached[i])),'Flat amount in cents',ps[i].bits)
        ar.line(c,fire,'Charges in cents',sales.bits)
        ar.line(c,A(fire,O(*coupons)),'Credits in cents',reduction.bits)
        ar.line(c,A(fire,usefunds),'Available in cents',funds.bits)
    # The closed ledger can answer forward, balance, change, difference
    # and missing-line questions without assuming adjacency of line items.
    noextra=N(O(split,waste,packword,net,A(sold,buy),R['comparative'],R['overtime'],
                h('per day','per week','every week','per year','per month','an hour','a month','tax','interest','refund','higher','bonus')))
    bounded=O(*C[1:6])
    goods=A(base,noextra,bounded,N(time),N(qorig),N(include),complete,N(D[0]),O(not_fixed,O(*matched),A(parallel,buy)))
    confident=A(not_fixed,O(A(parallel,c.ge(2,*matched)),A(c.ge(3,*attached),parallel),A(complete,parallel,O(*ignore))))
    straightforward=A(goods,asks,N(single),N(difference),N(net),N(usefunds),N(balance),N(target),N(O(*unbound)),O(together,qpay,qearn))
    cash(A(straightforward,confident),bill,4,ledger_proof)
    cash(A(straightforward,O(parallel,c.ge(2,*matched)),not_fixed),bill,3,ledger_proof)
    cash(A(straightforward,not_fixed),bill,2,ledger_proof)
    cash(A(goods,usefunds,asks,O(chg,balance),N(single),N(O(*unbound)),parallel,not_fixed),funds-bill,3,ledger_proof)
    cash(A(goods,usefunds,asks,target,N(single),N(O(*unbound))),gap(funds,bill),2,ledger_proof)
    cash(A(goods,asks,difference,parallel,pcs[2],N(usefunds)),gap(lined[0],lined[1]),2)
    # Unknown count is constrained by the unpaired price. Reconstruct
    # the bill in hundredths and require it to conserve the tender.
    unknown=sel(unbound,ps[:5])
    restmass=subtotal([A(a,N(b)) for a,b in zip(charges,unbound)],lined)-reduction
    free=funds-restmass
    can_buy=A(base,whole,N(qtime),N(time),N(split),N(packword),N(net),N(sold),bounded,usefunds,exact(1,unbound),N(D[0]),O(qbuy,known))
    take(A(can_buy,N(qdiff),N(h('can afford','at most','maximum'))),free/unknown,level=3)
    take(A(can_buy,h('afford','maximum','at most','can buy')),quotient(free,unknown),level=3)
    # A known bill with one missing price leaves one quantity unpriced.
    last_known=[A(D[i+1],pcs[i]) for i in range(1,5)]
    missing=A(base,asks,single,known,N(time),usefunds,N(split),N(packword),N(waste),N(sold))
    for i,good in enumerate(last_known,1):
        # First i products paired by independent stable rank. A repeated
        # label at the end may instead be the known line and is excluded.
        _,sequence=partition(products,i)
        existing=plus(sel(row,ps[:5])*v for row,v in zip(sequence,ns))
        cash(A(missing,good,N(matched[i]),N(O(*fee_only))), (funds-existing)/ns[i],4)


    # Demand / savings inverses. Currency lines split into stock,
    # recurring rate, goal, or expense. A rate × duration is conditional
    # on matching the quoted period or a direct numerical duration.
    hr,day,wk,mo,yr,mins=[post(ds,R[k]) for k in ('hours','days','weeks','months','years','minutes')]
    annual_ask=O(h('yearly','annually','each year','every year','in one year','in a year','per year','one full year','entire year','end of the year'),*yr)
    week_ask=O(h('in one week','in a week','for a week','over a week','entire week','in the week','weekly','per week','every week','each week','end of the week'),*wk)
    by_hour,by_day,by_week,by_month=[post(cs,R[k]) for k in ('per_h','per_d','per_w','per_m')]
    abs_day=O(*day)
    abs_week=O(*wk)
    abs_month=O(*mo)
    reps=[O(by_hour[i],by_day[i],by_week[i],by_month[i]) for i in LINES]
    dup=O(*(c.ge(2,*bits) for bits in (hr,day,wk,mo,yr,mins)))
    # For an event indexed by u, multiply through all explicit larger
    # durations. A missing conversion is valid only for a fixed calendar
    # ratio. Month-to-day is deliberately excluded.
    def periods(tags,implicit=one):
        return sel(tags,ns).pick(O(*tags),implicit)
    years=periods(yr)
    months=periods(mo,Q(12).pick(annual_ask,one))*years
    weeks=periods(wk,Q(52).pick(annual_ask,one))*years
    days=periods(day,Q(7).pick(week_ask,one))*weeks
    hours=periods(hr)*days
    calendar=A(N(dup),N(O(*mins)),N(A(O(*mo),O(*wk,*day,*hr))),N(A(O(*day),annual_ask,N(abs_week))),
               N(h('overtime','holidays','weekends','excluding','only works','every other','every second','other day','before','last','next','days off')))
    noitems=A(*(O(N(valid),tm) for valid,tm in zip(qty_available,times)))
    recurring=[ps[i]*hours.pick(by_hour[i],days.pick(by_day[i],weeks.pick(by_week[i],months.pick(by_month[i],one)))) for i in LINES]
    spent=pre(cs,gone)
    credit_mark=pre(cs,gathering)
    dec=pre(cs,refund)
    earns=[O(credit_mark[i],pc[i],pre(cs,bonus)[i],psale[i]) for i in LINES]
    # A bank deposit has opposite polarity to an expenditure. "Paid"
    # is ambiguous unless an hourly wage or income is present.
    expense=[O(dec[i],A(O(spent[i],pe[i]),N(psale[i]),N(A(earns[i],O(by_hour[i],credit_mark[i]),N(pe[i]))))) for i in LINES]
    financing=A(base,N(qorig),N(split),N(sold),noitems,calendar,N(R['overtime']),N(h('more than','less than','times')),bounded)
    deposits=subtotal([N(n) for n in expense],recurring)
    costs=subtotal(expense,recurring)
    period_pay=A(financing,asks,N(single),N(difference),O(*reps),O(time,week_ask,annual_ask),
                 O(saving,wages,past,h('per day','per hour','per week','each day','each hour','each week','recurring','every','per month','each month','weekly','monthly','daily')))
    correct_unit=A(*(O(N(by_hour[i]),O(*hr)) for i in LINES))
    # Rate sums with only expenses, or only income, commute with
    # time expansion. Require a common scale and a total-value query.
    pure=A(financing,c.ge(2,*reps),time,correct_unit,N(balance),N(net),N(difference),
           O(together,qpay,qearn),N(whole),O(N(O(*expense)),N(O(*earns)),h('costs','expenses','is spent','spent in total')),
           O(c.ge(2,*by_day),c.ge(2,*by_hour),c.ge(2,*by_week),c.ge(2,*by_month)),
           *(O(N(O(*cs[i])),reps[i]) for i in LINES))
    cash(pure,deposits+costs,4)
    cash(A(period_pay,correct_unit,O(c.ge(3,*reps),A(c.ge(2,*reps),O(C[3],C[4],C[5]))),balance,O(*expense),O(*earns)),deposits-costs,3)
    cash(A(period_pay,correct_unit,C[1],N(balance),O(annual_ask,week_ask),N(O(*expense))),recurring[0],2)
    cash(A(period_pay,correct_unit,C[1],N(balance),N(net),O(*expense),qpay),recurring[0],2)
    cash(A(period_pay,correct_unit,O(*expense),balance,O(*earns)),deposits-costs,2)
    cash(A(period_pay,correct_unit,N(balance),N(net),O(together,qpay,qearn),N(O(*earns)),c.ge(2,*by_day)),deposits+costs,3)
    cash(A(period_pay,correct_unit,N(balance),N(net),O(together,qpay,qearn)),deposits+costs,2)
    # A funding objective with multiple contributions uses exactly
    # one target. Without a clear goal, a "still needed" question can
    # select the largest amount, only when that exceeds the remainder.
    wanted=pre(cs,enough)
    goals=[A(O(*cs[i]),N(reps[i]),wanted[i],N(credit_mark[i])) for i in LINES]
    marked=exact(1,goals)
    best=ps[0]
    for value in ps[1:5]:
        best=value.pick((best-value).bad,best)
    explicit=sel(goals,ps[:5])
    limit=explicit.pick(marked,best)
    eqgoal=[A(O(*cs[i]),c.same(limit.bits,ps[i].bits),N(reps[i])) for i in LINES]
    event=[A(O(*cs[i]),N(eqgoal[i])) for i in LINES]
    debit_cash=pre(cs,R['expense'])
    gift_in=pre(cs,R['credit'])
    withdrawals=[A(event[i],N(reps[i]),N(credit_mark[i]),N(gift_in[i]),O(dec[i],pe[i],debit_cash[i])) for i in LINES]
    inflow=[A(event[i],N(withdrawals[i])) for i in LINES]
    funds_have=subtotal(inflow,recurring)-subtotal(withdrawals,recurring)
    objective=A(financing,O(target,h('to save','to buy','to purchase','can afford','to afford','enough for','saving for','save up')),
                O(saving,past,h('afford','reach','towards','saving','needs','costs','worth','price','goal','to save')),
                exact(1,eqgoal),N(h('paid with','change','price for each','discount','after buying')))
    # Forward check for a target in exact periods uses integer ceiling.
    # Repeated deposits and repeated expenses use the same period.
    inrate=subtotal([A(evt,rate,N(neg)) for evt,rate,neg in zip(event,reps,expense)],ps)
    outrate=subtotal([A(evt,rate,neg) for evt,rate,neg in zip(event,reps,expense)],ps)
    start=subtotal([A(evt,N(rate)) for evt,rate in zip(inflow,reps)],ps)
    flatfees=subtotal(withdrawals,ps)
    single_rate=O(*(A(O(*row),N(O(*(v for r in (by_hour,by_day,by_week,by_month) if r is not row for v in r)))) for row in (by_hour,by_day,by_week,by_month)))
    take(A(objective,whole,qtime,D[0],single_rate,O(*reps)),quotient(limit+flatfees-start,inrate-outrate,1),level=3)
    cash(A(objective,asks,N(single),N(qtime),qmore,N(net),N(O(*reps)),N(O(*withdrawals))),limit-funds_have,3)
    cash(A(objective,asks,N(single),N(qtime),qmore,N(net)),limit-funds_have,2)
    cash(A(financing,asks,D[0],N(O(*reps)),balance,N(target),N(qorig),N(single),N(net),N(chg),N(difference),O(*expense),N(expense[0]),N(C[1]),O(*credit_mark[1:5])),deposits-costs,3)
    cash(A(financing,asks,D[0],N(O(*reps)),N(target),N(balance),N(chg),N(difference),N(net),together),plus(ps[:5]),2)

    # Production ledger: derive output per period by subtracting a
    # variable number of consumptions. Durations repeat the entire lot.
    qtytags=[A(v,N(tm)) for v,tm in zip(qty_available,times)]
    qtynum,qtyrows=partition(qtytags,5)
    counts2=[sel(r,ns) for r in qtyrows]
    ix,iy=counts2[:2]
    out_before=pre(ds,gift)
    failed=post(ds,broken)
    given=[bind(r,disjunction(out_before,failed)) for r in qtyrows]
    box=[bind(r,packs) for r in qtyrows]
    sellcnt=[bind(r,pre(ds,resell)) for r in qtyrows]
    rest=O(*restword,h('whats left','what is left','remaining','the other','everything else','left over','the rest','the remainder'))
    depleted=O(waste,*given[1:])
    has_stock=O(produce,sold,h('owns','owns a','has','had','bought','purchased','collected','contains','buys','receives','picked','makes','produces','orders','received'))
    called_count=A(standard,whole,N(qtime),N(qorig),N(net),N(h('money','cents','dollars')),N(chg))
    # An explicit per-unit selling price must not answer a quantity
    # question about the stock. The receipt is downstream of that stock.
    output=ix*iy.pick(box[0],one)
    used=plus([qty.pick(mask,zero) for qty,mask in zip(counts2[1:],given[1:])])
    inventory=output-used
    ordinary=A(base,N(split),N(qorig),N(difference),N(R['overtime']),N(qtime),
               N(h('every other','increased','decreased','times','instead','each one costs','per person')))
    produce_mask=A(ordinary,has_stock,calendar,N(qtynum[0]),N(given[0]),N(single))
    form=A(produce_mask,O(sold,h('to sell','to market','each item','per unit','sell','revenue')),O(rest,produce,not_fixed))
    less=A(depleted,O(rest,N(c.ge(2,*sellcnt))),O(*given[1:]))
    valid_stock=A(*(O(N(O(*qtyrows[i])),given[i],A(int(i==1),box[0])) for i in range(1,5)))
    daily=O(*R['per_d'],h('each morning','every morning','each night','every evening','per day','daily','every day','each day','a day'))
    weekly=O(*R['per_w'],h('weekly','per week','every week','each week','a week'))
    per_month=O(*R['per_m'],h('monthly','per month','a month','each month'))
    span=days.pick(O(daily,abs_day),weeks.pick(O(weekly,abs_week),months.pick(O(per_month,abs_month),years)))
    net_items=inventory*span
    take(A(form,called_count,O(rest,qkeep,h('how many does','how many can','how many are','left to sell')),less,valid_stock,N(qtarget),N(qdiff)),net_items,level=3)
    cash(A(form,C[1],asks,N(net),less,valid_stock,O(rest,A(sold,N(qpay))),N(h('for all','all for','for the lot'))),net_items*a,4)
    cash(A(form,C[1],asks,N(net),qtynum[1],N(given[0]),N(qkeep),N(qpay),O(time,week_ask,annual_ask),O(daily,weekly,per_month)),ix*span*a,3)
    cash(A(form,C[1],asks,N(net),valid_stock,N(qkeep),N(qpay)),net_items*a,2)
    # Purchase and resale in either chronological order. Fixed overhead
    # and variable charges are accounted for separately from income.
    saleprice=[A(O(*cs[i]),psale[i],N(pe[i])) for i in LINES]
    # "Each" before a sale can modify the following unit price.
    # Remove freight and other fixed charges *before* pairing rates.
    # The two unmarked rates are interchangeable under an absolute
    # difference, but a positive net margin must pay overhead once.
    charge=[A(O(*cs[i]),O(pfixed[i],pre(cs,fixed)[i])) for i in LINES]
    quotes=[A(O(*cs[i]),N(charge[i])) for i in LINES]
    gross_rates=subtotal(quotes,ps)
    first_quote=sel([A(flag,N(O(*quotes[:j]))) for j,flag in enumerate(quotes)],ps[:5])
    margin=gap(first_quote,gross_rates-first_quote)
    fixed_charges=subtotal(charge,ps)
    resale=A(base,net,D[1],sold,N(time),N(waste),N(split),N(packword),exact(2,quotes),bounded,
             N(qtime),N(qdiff),N(qorig),O(*charge),h('profit','net earnings','net income'),
             h('bought','purchased','purchases','paid','buys'),h('each','per','apiece'),
             N(h('percent','loss','profit per','profit on each','in total for','entire lot','for all')))
    cash(resale,margin*x-fixed_charges,4)
    saleone=exact(1,saleprice)
    buyline=[A(O(*cs[i]),N(saleprice[i]),punit[i],N(pfixed[i])) for i in LINES]
    fixedline=[A(O(*cs[i]),N(saleprice[i]),N(buyline[i])) for i in LINES]
    fixedcost=subtotal(fixedline,ps)
    ratecost=subtotal(buyline,ps)
    saleunit=sel(saleprice,ps[:5])
    saleoften=bind(saleprice,punit)
    allcost=output*span*ratecost+fixedcost
    gross=saleunit*net_items
    joint=A(form,asks,buy,sold,net,saleone,valid_stock,bounded,N(C[1]),N(box[0]),N(h('for all','total of','all for','for everything','for the entire')))
    cash(A(joint,O(saleoften,h('each','per','apiece')),less,N(time)),gap(gross,allcost),3)
    cash(A(joint,saleoften,N(time)),gap(gross,allcost),2)
    cash(A(joint,saleoften,time),gap(gross,allcost),2)
    # Selling two portions at different prices. A retained amount
    # reduces sellable stock before either sales group is allocated.
    sold_part=subtotal(sellcnt[1:],counts2[1:])
    eachpart=A(form,sold,rest,asks,N(net),C[2],exact(1,sellcnt[1:]),not_fixed,N(qpay),N(time))
    cash(A(eachpart,N(given[1])),a*sold_part+b*(inventory-sold_part),3)
    # Break-even and target margin: solve n*(sell - buy) - flat >= goal.
    # Costs, quantities and prices need not use the same surface order.
    required=A(base,whole,N(qtime),qbuy,N(time),N(split),N(depleted),N(qdiff),O(net,h('goal','profit','break even','earn at least','at least','in order to earn')))
    diff=gap(a,b)
    take(A(required,C[3],D[0],sold),quotient(d,diff,1),level=2)
    take(A(required,C[4],D[0],sold),quotient(d+e,diff,1),level=2)
    # Question can also ask for the missing total rather than a count.
    cash(A(ordinary,asks,net,sold,buy,D[0],saleone,bounded,N(C[1]),N(O(*per)),N(split)),
         gap(saleunit,plus(ps[:5])-saleunit),3)
    rent=h('fixed cost','fixed rent','overhead','pays rent','fixed fee')
    take(A(required,C[4],D[0],sold,rent,psale[2],pfixed[1]),quotient(e+b,gap(a,d),1),level=4)
    take(A(required,C[3],D[0],sold,N(rent),psale[1],punit[0],punit[1]),quotient(d,diff,1),level=3)
    ship=h('delivery','shipping','transportation','service fee')
    take(A(base,whole,C[3],D[0],N(time),N(sold),qbuy,ship,psource[0],h('afford')),quotient(a-b,d),level=3)
    cash(A(ordinary,net,C[3],D[1],ship,sold,punit[0],punit[2],N(time),N(waste)),gap(d*x,a*x+b),3)
    # A quoted price per lot is a ratio between units and money. Price
    # comparison may have a second lot size; cross multiply before
    # dividing so fractional unit costs need no intermediate rounding.
    proportional=A(ordinary,C[1],D[2],N(time),N(waste),N(net),N(packword),N(split),N(difference),asks,N(balance),N(single),
                   N(h('each','apiece','per item','each one','each cost','total number','combined')))
    alternate=O(R['asking_first'],A(E['question'][0],R['prices'][2]))
    cash(A(proportional,h('at the same','same price','same rate','how much would','what would','if','same cost','for every')),a*y.pick(N(alternate),x)/x.pick(N(alternate),y),3)
    cash(proportional,a*y/x,1)
    totalcost=A(ordinary,C[1],D[1],N(time),asks,N(qkeep),N(net),N(single),N(difference),N(qrate),N(split),N(waste))
    cash(A(totalcost,not_fixed,N(target),N(qorig)),a*x,2)
    # A fixed payment for a lot can be divided among equal recipients.
    even=A(standard,asks,P[0],split,qrate,N(net),N(balance),N(qtarget),N(time),bounded,N(packword),O(*post(ds,groups)))
    heads=post(ds,groups)
    headcount=sel(heads,ns)
    people=exact(1,heads)
    sharing_bill=plus(ps[:5])
    cash(A(even,D[1],people,N(not_fixed),N(C[1])),sharing_bill/headcount,3)
    cash(A(even,D[1],people,N(not_fixed),C[1]),a/headcount,2)




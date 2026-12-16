"""V7 arithmetic with a typed event tape.

The compiler creates registers during the input phase, then unrolls a bounded
transition system over the captured rational numbers. Quantities in the
transition system are in hundredths. A division must be exact or the entire
path is disqualified. No scorer, corpus or online interpreter is needed.
"""
from types import SimpleNamespace
import witness as ar
from shares6 import slots


def scan(E):
    c,L,t,s,Q=[E[k] for k in 'c lex t s Q'.split()]
    A,O,N=c.all,c.any,c.inv
    prev=lambda v:ar._delay(c,v)
    latch=lambda v:ar._sticky(c,v)
    W=lambda z:L.is_(*dict.fromkeys(z.split()))
    T=lambda z:t.is_(*dict.fromkeys(z.split()))
    # Fuse a decimal point with one or two decimal digits first. At the
    # following percent sign this fixed-point numeral is a single token.
    with c.phase('read'):
        dot=A(prev(L.number),W('.'),t.number)
        lead=A(L.number,T('.'),O(*(c.match(t.nextid,t.lex[k]) for k in t.lex if k.isdigit() and len(k)<=2)))
        trail=A(prev(dot),L.number)
        ten=W('0 1 2 3 4 5 6 7 8 9')
        digit2=W(' '.join(str(i).zfill(2) for i in range(100)))
        over=latch(O(A(trail,N(O(ten,digit2))),A(L.number,L.value[-1])))
        saved=c.reg(32)
        ar._write(c,saved,lead,L.value)
        def times10(v):
            return ar._addc(c,[0]+v[:-1],[0]*3+v[:-3])[0]
        dec=times10(saved)
        merged,carry=ar._addc(c,c.pick(ten,dec,times10(dec)),L.value)
        raw=c.pick(trail,merged,L.value)
        over=O(over,latch(A(trail,O(*saved[24:],merged[-1],carry))))
        frac_names=['half halves','third thirds','quarter quarters fourth fourths','fifth fifths',
                    'sixth sixths','seventh sevenths','eighth eighths','ninth ninths','tenth tenths']
        after_number=prev(L.numeral)
        dash=A(W('-'),after_number)
        denword=O(*(W(w) for w in frac_names))
        denvalid=O(after_number,prev(dash),W('half'),T('of as the what'),A(prev(W('a an')),T('of as the what')))
        spoken=A(denword,denvalid)
        denom=c.select([(W(w),c.const(i,5)) for i,w in enumerate(frac_names,2)],5)
        tw=W('twice double doubles doubled doubling twofold')
        th=W('triple triples tripled thrice tripling threefold')
        fo=W('quadruple quadrupled quadruples fourfold')
        scale=O(tw,th,fo)
        factor=c.select([(f,c.const(i,4)) for i,f in enumerate((tw,th,fo),2)],4)
        share=A(W('percent % percentage'),after_number)
        slash=A(after_number,W('/'),t.number)
        verbal=A(spoken,O(after_number,prev(dash)))
        number=c.reg(32)
        ar._write(c,number,L.number,raw)
        payload=O(share,verbal,slash)
        absorb=O(T('percent percentage % /'),T(' '.join(frac_names)),
                 A(T('-'),O(*(c.match(t.nextid,t.lex[k]) for k in ' '.join(frac_names).split()))))
        date=A(prev(W('week month year day stage round')),W('one two three four five'))
        redundant=A(W('one'),O(T('of another has had have time morning evening night day afternoon'),
                     prev(W('each every other remaining'))))
        single=A(L.number,N(O(absorb,lead,prev(slash),date,redundant)))
        amount=O(single,spoken,share,slash,scale)
        times=A(single,T('times fold'))
        pct100=O(A(share,prev(trail),prev(digit2)))
        pct10=A(share,prev(trail),prev(ten))
        num=c.pick(payload,number,c.pick(scale,factor+[0]*28,c.pick(spoken,c.const(1,32),raw)))
        divisor=c.pick(share,c.pick(pct100,c.const(10000,32),c.pick(pct10,c.const(1000,32),c.const(100,32))),
                   c.pick(slash,t.value,c.pick(spoken,denom+[0]*27,
                   c.pick(trail,c.pick(ten,c.const(10,32),c.const(100,32)),c.const(1,32)))))
        # Local scope of an action closes at a coordinator or value. For
        # passive clauses, a short suffix can provide the action instead.
        end=W('. ; ! ?')
        barrier=O(A(end,N(dot)),W(', and but then while so however whereas'))
        q=c.bit()
        ask=O(W('how'),A(W('what'),N(prev(W('of as than twice double triple times')))))
        c.set(q,O(ask,A(q,N(O(W('if given suppose assuming when ?'),A(end,N(dot)))))))
        body=A(N(ask),N(q))
        def query(z):return latch(A(q,W(z)))
        def fact(z):return latch(A(body,W(z)))
        more=W('more greater bigger larger higher longer older additional extra taller')
        less=W('less fewer smaller lower cheaper shorter younger')
        damage=W('lost lose losing loses spent spend spending spends ate eats consumed consume used using uses removed sold sell selling sells paid pays gave gives give donated donates donate handed sends sent took takes died wasted missed left broken damaged destroyed broke discarded failed threw gave read cut distributed received')
        to_target=A(prev(W('gave gives give paid pays sent brought bought returned handed lent')),W('her him them us me'),t.number)
        receive=W('received receives receive gains gained gain got gets get earned earns earns brings buys bought bought added adds purchased found collected collected inherited more additional another extra acquired made makes produced raised')
        up=W('grew grow grows growth rose rise rises increases increase increasing increased raised raise raises tax taxes tip markup surcharge commission appreciation appreciated added benefited larger bonus profit')
        down=W('declined declined decreases decreasing reduction falling shrink loss lower marked lowered markdown fell drop drops dropped decreased decrease reduces reduced discounted discount discounts depreciated cheaper off deducted deduct')
        subset=W('remaining rest balance remainder leftover leftovers left unspent remaining others unsold unused')
        prior=W('original originally initial entire whole starting principal original')
        combine=W('altogether combined total sum together both collectively overall entirely')
        calendar=W('minutes seconds days hours day minute second night nights hour weekends weeks months years week month year')
        currency=W('$ dollars dollar cents cent euros euro £ bucks')
        rate=W('per each every apiece daily hourly weekly monthly annually yearly')
        put=W('has have had includes was is are were owns owned starts started contains began keeps saved holding holds wants needs held began there already')
        end_action=O(amount,barrier,ask)
        state=[A(damage,N(receive)),receive,down,up,subset,prior,combine,currency,rate,put]
        pending=c.reg(len(state))
        c.set(pending,[A(N(end_action),N(to_target) if idx==0 else 1,O(a,b)) for idx,(a,b) in enumerate(zip(pending,state))])
        # An indirect object (gave her ten) marks a receipt.
        state[0]=A(state[0],N(to_target))
        state[1]=O(state[1],to_target)
        # A direct price may have an intervening decimal. The currency
        # mark survives that punctuation because a decimal is not an end.
        predicate=('has had have own owns owned holds is are was were makes made bought buys '
          'finds collected picked received received earned earns sold sells grows saves saved paid '
          'gets runs scored reads read walked bought purchases gathered found finished got took gave writes '
          'wrote sold ate baked donated costs charges painted catches collected performed produces grew ')
        skip=('a the an very they i he she you we this that those some of what to as for by how does do did '
          'than with if per at each every his her him it their its he she herself himself themselves themselves '
          'them us another from in those these all together and but then before after other times only also '
          'there here at next now number amount total equally many much few long length age tall old well fast '
          'half third quarter one left in on more fewer less worth would will can when whom three same new ')
        content=A(L.word,N(O(L.numeral,scale,spoken,more,less,currency,damage,receive,up,down,
                          W(skip+predicate),W('afterwards last least most however altogether because plus twice double triple remaining'))))
        actor=c.reg(16)
        actor_fire=A(body,content,O(T(predicate),prev(t.capital)))
        c.set(actor,c.pick(actor_fire,L.id,c.pick(O(amount,barrier),[0]*16,actor)))
        mentioned=A(W('than that what of'),N(T('the his her their my its an a')))
        marker=c.bit()
        c.set(marker,A(N(end_action),O(marker,mentioned,A(W('as'),N(T('many much tall old big far fast high long'))))))
        live=c.bit()
        c.set(live,O(amount,A(live,N(O(barrier,ask)))))
        immediate=prev(amount)
        short=O(immediate,A(prev(immediate),prev(W('were is are was had been has have gets got sales price of in new additional'))))
        seen=c.reg(8)
        ar._write(c,seen,amount,[1]+seen[:-1])
        labels=('more less drop rise debit gain subset original sum cost rate time relation giving '
                'gt from next passive bought dollar date income exchange payout').split()
        tail=[more,less,down,up,damage,receive,subset,prior,combine,currency,rate,calendar,
              W('than as'),W('gave gives give sell sells sold donated spent lost loses uses'),W('than'),
              W('from'),W('then another additional more'),O(damage,down),W('bought buy buys purchased'),W('$'),
              W('today yesterday'),W('income earned earns revenue profit'),W('exchange converted'),W('paid pay pays spend spends')]
        notes=[1,1,short,short,short,short,1,1,1,short,1,immediate,1,1,
               1,1,1,short,1,1,1,1,1,1]
        qremaining=query('left remaining remain remains still rest remainder change leftover balance unused unsold not other others neither remaining keep keeps unspent available spare unfilled')
        qtotal=query('total altogether combined entirely overall all both together collectively')
        qdiff=query('more fewer less difference additional extra further greater cheaper larger older younger longer higher')
        qinverse=query('original originally start started before initially initial beginning begin first formerly')
        qtake=query('take took use used spend spent gave give paid sell sold ate eat donated donate lost lose removed distribute read used give away')
        qhave=query('has have owns own left keeps now remaining available still final end after')
        qrate=query('each per apiece every single')
        qmoney=query('price money cost earn earned received receive paid pay spend spent worth make made dollars savings save saved income profit revenue fees cash value sale sold')
        qfinal=query('final now after end new total altogether overall')
        qsave=query('saved save savings discount gain loss increase change decrease fell dropped tax tip commission profit')
        qtime=query('days weeks hours minutes years seconds months long')
        qwhich=query('first original second third last other another additional')
        qpresent=query('do does did is are will were would has had')
        sequence=fact('then subsequently next afterwards later finally further followed another additionally changed')
        given_total=latch(A(body,combine))
        given_diff=fact('difference apart gap')
        change=latch(A(body,O(up,down)))
        go=latch(ask)
        compare=fact('than compared')
        nesting=fact('remaining rest remainder unsold balance')
        with_rate=latch(A(body,rate))
        negative=latch(A(W('-'),t.number,N(after_number)))
        tape=[]
        for i in range(7):
            write=A(amount,N(seen[i]),seen[i-1] if i else 1)
            current=A(seen[i],N(seen[i+1]),N(amount),body)
            def slot(v):
                bits=c.reg(len(v))
                ar._write(c,bits,write,v)
                return bits
            def key(test):
                k=c.reg(16)
                ar._write(c,k,A(current,test,N(O(*k))),L.id)
                return k
            def match(k):return latch(A(q,L.word,O(*k),c.same(k,L.id)))
            def note(bit):return latch(A(current,bit))
            n=slot(num)
            d=slot(divisor)
            role=slot(pending)
            bits=slot([O(spoken,slash,share),share,O(times,scale),trail,slash,spoken,q])
            who=slot(actor)
            owner=key(A(live,marker,content))
            adj=key(A(live,content,N(marker)))
            cop=key(A(content,O(prev(W('were was is are on for by in to remaining others')),A(live,immediate))))
            keyhit=O(match(adj),match(cop))
            props={name:note(A(mask,test,live)) for name,mask,test in zip(labels,notes,tail)}
            tape.append((n,d,role,bits,who,owner,adj,cop,keyhit,match(who),match(owner),props))
    rows=[]
    for i,(n,d,role,bits,who,owner,adj,cop,keyhit,actorhit,ownerhit,props) in enumerate(tape):
        sub,add,fall,rise,rest,base,tot,price,scope,init=role
        frac,percent,multi,dec,slash,word,inquery=bits
        p=SimpleNamespace(**props)
        valid=seen[i]
        r=SimpleNamespace(n=Q(n),d=Q(d),present=valid,frac=frac,pct=percent,multi=multi,dec=dec,word=word,question=inquery,
            rel=O(frac,multi),name=who,target=owner,adj=adj,category=cop,asked=keyhit,who=actorhit,owner=ownerhit,
            use=O(sub,p.debit),gain=O(add,p.gain),down=O(fall,p.drop),up=O(rise,p.rise),
            rest=O(rest,p.subset),orig=O(base,p.original),combined=O(tot,p.sum),
            cash=O(price,p.cost),rate=O(scope,p.rate),time=p.time,initial=init,
            less=p.less,more=p.more,than=p.gt,after=O(p.relation,p.gt),link=A(O(p.less,p.more),p.gt))
        rows.append(r)
    return locals()


def extend(E):
    c,L,t,s,Q,offer=[E[k] for k in 'c lex t s Q offer'.split()]
    A,O,N,h=c.all,c.any,c.inv,s.has
    e=scan(E)
    rows=e['rows']
    r0,r1,r2,r3,r4,r5,r6=rows
    seen=e['seen']
    zero,one,hundred=Q(0),Q(1),Q(100)
    def count(k):return A(seen[k-1],N(seen[k]))
    def equal(x,y):return A(O(*x),c.same(x,y))
    def active(seq):return O(*(A(r.present,key) for r,key in zip(rows,seq)))
    def exactly(k,bits):
        return A(c.ge(k,*bits),N(c.ge(k+1,*bits)))
    def gap(x,y):
        delta=x-y
        return (y-x).pick(delta.bad,delta)
    def sumall(items):
        a=zero
        for b in items:a=a+b
        return a
    def choose(flags,items):
        return type(zero)(c,c.select([(f,v.bits) for f,v in zip(flags,items)],32),
                          O(*(A(v.bad,f) for f,v in zip(flags,items))))
    def last(seq):
        return [A(b,N(O(*seq[i+1:]))) for i,b in enumerate(seq)]
    def first(seq):return last(seq[::-1])[::-1]
    def mask(flags,items):return O(*(A(f,v) for f,v in zip(flags,items)))
    def pick(test,a,b):return a.pick(test,b)
    def aggregate(hits,items):
        return sumall(v.pick(hit,zero) for v,hit in zip(items,hits))
    # Scaling by small integer ratios never truncates to whole units.
    # Extra exact path cancels a whole part of a large product up front.
    def ratio(x,num,den):
        direct=x*num/den
        return (x/den*num).pick(direct.bad,direct)
    def candidate(mask,value,level=2,log=(),raw=False):
        def proof(fire):
            for row in log:
                gate,label,num,*z=row
                if len(z)==3:
                    op,y,out=z
                    ar.equation(c,A(fire,gate),num.bits,ar.op(c,op),y.bits,out.bits)
                else:ar.line(c,A(fire,gate),label,num.bits)
            if raw:ar.line(c,fire,'Resolved count',value.bits)
        offer(A(allowed,mask),value,level=level,cents=not raw,proof=proof)
    def sequenceproof(values,heading,selection=None):
        return [(A(seen[k],selection[k] if selection else 1),heading,val) for k,val in enumerate(values)]
    in_scope=O(E['query'],e['go'],h('find the number','calculate the total','find the sum','determine the number','by how'))
    prohibited=h('=','+','*','^','<','>','million/billion/negative','square root','square feet','perimeter','circumference',
            'different ways','how many times as','what fraction','numbers in','number line','prime','integer','letters','characters','syllables','items in','objects','spelling','how many times does','quarter past','half past','most likely','area','volume','turn left','turns right','which of','what color','what day','what time','what date','quarter to','first half','second half','quarter of an hour','first quarter','second quarter','third quarter','third year','third day','third week','third month','fourth day','overtime','time and a half','half an hour','half a day','and a half','and one half','times each','twice per','times per')
    mixed=h('times as','twice as','thrice as','as many','as much','more than','less than','fewer than','half the number','times more','greater than','smaller than','cheaper than','the amount of','the number of','twice what','times what')
    rational=[r.rel for r in rows]
    fractions=[r.frac for r in rows]
    multi=[r.multi for r in rows]
    fraction=O(*fractions)
    multiple=O(*multi)
    period=O(*(r.time for r in rows))
    price=O(*(r.cash for r in rows))
    forbidden_dates=h('birthday','born in','last decade','between the years')
    allowed=A(in_scope,seen[1],N(seen[7]),N(e['negative']),N(e['over']),N(prohibited),N(forbidden_dates),
              N(A(E['expr'],N(E['bad']))),N(O(*(A(r.present,O(r.n.bad,r.d.bad,N(O(*r.d.bits)))) for r in rows))),
              O(fraction,multiple))
    want_pct=h('what percent/percentage','what is/was the percent/percentage','by what percent/percentage','how many percent','what overall percentage','what fraction')
    want_total=O(e['qtotal'],h('in total','in all','between them','together','collectively','combined','the total number','all together'))
    want_diff=O(e['qdiff'],h('how many more/fewer','how much more/less','difference between'))
    want_old=O(e['qinverse'],h('did they/he/she/i start','to begin with','at first','original price','what was the initial','before the increase','before the decrease'))
    want_left=O(e['qremaining'],h('the rest','the remainder','the remaining','the others','not','how many still','did not','do not','does not','how many more are needed','how many more does','how many more will','the balance','left over','left after'))
    need=O(h('need to','needs to','needed','must','to complete','still need','still needs','to finish','short of','reach','goal'))
    split=O(h('split','evenly','equally','divided among','distributed among','shared among','share among','per person','each receive','each get','divides','distributes evenly'))
    freq=h('a day','an hour','a week','a month','per week','per day','per month','every week','every day','every year','every month','each day','each week','each month','each year','daily','weekly','annually')
    sold=h('sell sells','sell/sells/sold/selling','charged','retail','price','bought/purchased/paid/spend/spent','cost/costs','worth')
    profit=h('profit','net','income','loss')
    priceask=O(e['qmoney'],h('how much money','how much did','how much will','how much would','what is the price','cost in all','value','income','salary','commission','revenue'))
    sources=h('of the rest','what was left','what remains','of what','of the remaining','of this remainder','of those remaining','of the leftover','of the balance','remaining money','of the total left','that is left','of the unsold')
    nested=h('of those','of them','of which','of whom','these are','of these','of that','of those who','of this amount','of this money','of this sum','of its','who are','of the ones','of that amount','of those that')
    cumulative=h('went up','went down','appreciated','increased','decreased','rose','fell','reduced','price dropped','marked down','discount','discounted','off','raised','growth','increases','decreases','markup','depreciates','tax','tip','added','higher','lower','additional discount')
    high=h('increase','increased','raises','rose','markup','appreciates','increases','more expensive','greater than','tax','tip','additional charge','fees','larger','higher','gain','interest')
    low=h('lower','decreased','decrease','decreases','dropped','fell','reduced','depreciation','off','discount','discounted','less expensive','cheaper','loss','smaller')
    transfer=h('give/gave/gives/used/uses/ate/eat/eats/donated/donates/donate/lost/loses/sold/sells/spends/spent/removed','threw away','handed out','read','finished','missed','spoil','gone','wasted','damaged')
    gain=h('earns/earned','receives/received','gained','found','gets','bought','inherited','gets','collected')
    implied=O(want_left,A(e['qhave'],transfer,N(e['qtake'])))
    amount_only=A(e['qsave'],N(e['qfinal']),N(e['qremaining']))
    # Partition the tape by role rather than by surface order. A fraction
    # followed by its base and one preceded by it give the same vectors.
    relation,rs=slots(c,rational,4)
    plain,ps=slots(c,[A(r.present,N(r.rel)) for r in rows],5)
    def rcount(k):return A(rs[k-1],N(rs[k]))
    def pcount(k):return A(ps[k-1],N(ps[k]))
    def combine(select):
        out={}
        for key in vars(rows[0]):
            values=[getattr(r,key) for r in rows]
            if key in ('name','target','category','adj'):out[key]=c.select(zip(select,values))
            elif key in ('n','d'):out[key]=choose(select,values)
            else:out[key]=mask(select,values)
        return SimpleNamespace(**out)
    a,b,d,f=[combine(col) for col in relation]
    i,j,k,l,m=[combine(col) for col in plain]
    # Multiplicative constants can be decimals or spoken fractions.
    # A conditionally selected path carries its own exactness signal.
    scaled=[r.n*hundred/r.d for r in rows]
    x,y,z,w,u=[choose(col,scaled) for col in plain]
    xraw,yraw,zraw,wraw,uraw=[r.n/r.d for r in (i,j,k,l,m)]
    def precedes(left,right):
        return O(*(A(en,O(*right[n+1:])) for n,en in enumerate(left)))
    ax=precedes(relation[0],plain[0])
    ay=precedes(relation[0],plain[1])
    by=precedes(relation[1],plain[1])
    az=precedes(relation[0],plain[2])
    bx=precedes(relation[1],plain[0])
    # Compose name-directed dependencies using address comparisons. A
    # reference to an earlier actor or category overrides recency.
    independent=A(N(want_pct),N(e['qtime']),N(h('average/mean','ratio','what is the speed')))
    comparative=O(e['compare'],mixed,h('twice','triple','double','as old','as tall','half what','half that','times the number','as much','as many'))
    def equal_key(r0,r1):
        return O(equal(r0,r1.name),equal(r0,r1.category),equal(r0,r1.adj))
    def factor(r):
        compared=O(r.link,A(r.pct,O(r.up,r.down,r.less,r.more)))
        decreasing=O(r.less,r.down)
        return r.d.plus(r.n,decreasing).pick(compared,r.n)
    # The recurrence expands affine changes one branch at a time. It can
    # resolve up to six simultaneous entity descriptions, including sums
    # in which two later entities refer back to the same ancestor.
    answers=[scaled[0]]
    series=[(1,'Initial value in hundredths',answers[0])]
    resolved=[]
    named=[]
    for idx,r in enumerate(rows[1:6],1):
        earlier=rows[:idx]
        keys=last([equal_key(r.target,other) for other in earlier])
        ready=O(*keys)
        named.append(A(r.present,ready))
        base=choose(keys,answers).pick(ready,answers[-1])
        linked=O(r.rel,r.link)
        sub=O(r.less,r.down)
        offset=base.plus(scaled[idx],sub)
        fac=factor(r)
        scaleval=ratio(base,fac,r.d)
        estimate=scaleval.pick(r.rel,offset.pick(r.link,scaled[idx]))
        answers.append(estimate)
        resolved.append(A(linked,r.present))
        series.extend([(A(r.present,r.rel),'Comparison base in hundredths',base),
                       (A(r.present,r.rel),'Multiplier numerator',fac),
                       (A(r.present,r.rel),'Multiplier denominator',r.d),
                       (r.present,'Resolved value in hundredths',estimate)])
    sum_values=sumall([val.pick(r.present,zero) for val,r in zip(answers,rows)])
    actors=[A(r.present,r.who) for r in rows[:6]]
    labels=[A(r.present,r.asked) for r in rows[:6]]
    chosen=last(actors)
    requested=choose(chosen,answers)
    specific=choose(last(labels),answers)
    lastval=choose(last([r.present for r in rows[:6]]),answers)
    wanttarget=O(*actors)
    all_values=O(want_total,h('did they','were there in all','have they','do they','between them','as a group','altogether','in the entire','both of them'))
    named_only=A(independent,N(r0.rel),N(r0.link),N(seen[6]),O(*resolved),N(e['given_total']),N(h('than half','less than half','more than half','years ago','in the future','times a day','after','in a week','as a group of','years later','days later','remaining','original','sold for','per day','per month','each','per hour','per item','per week','daily','weekly','for every')),
                 comparative,N(transfer),N(split),N(want_old),N(e['qremaining']),N(freq))
    confident=A(named_only,fraction,O(*named),N(price),N(e['given_diff']))
    assigned=A(named_only,O(fraction,multiple),N(e['given_diff']),N(want_diff),all_values,N(A(price,h('profit','sale','cost each'))))
    candidate(A(confident,all_values,N(want_diff)),sum_values,3,series)
    candidate(A(confident,want_diff,wanttarget,exactly(2,actors)),
              gap(choose(first(actors),answers),requested),3,series)
    candidate(A(confident,N(all_values),N(want_diff),exactly(1,actors)),requested,3,series)
    candidate(A(named_only,N(want_diff),N(all_values),N(wanttarget),exactly(1,labels)),specific,2,series)
    candidate(A(assigned,N(wanttarget),O(e['qtotal'],h('altogether','together','in all'))),sum_values,2,series)
    candidate(A(named_only,N(want_diff),N(all_values),N(wanttarget)),lastval,1,series)
    # Fractional comparison inversion. For two owners the sum or
    # difference scales by d+n or |d-n|. The requested owner decides
    # which numerator to multiply by after the inversion.
    relative=factor(a)
    whole=O(e['given_total'],h('between them','combined they','in all they','both have','have a total','their combined'))
    sum_denom=gap(a.d,relative).pick(e['given_diff'],a.d+relative)
    subject=A(a.who,N(a.owner))
    reference=A(a.owner,N(a.who))
    less=O(a.less,a.down)
    large=h('the larger','the greater','the older','the taller','the bigger')
    small=h('the smaller','the younger','the shorter','the lower')
    which=O(subject,A(N(reference),O(A(small,less),A(large,N(less)))))
    inverse=A(independent,fraction,rcount(1),pcount(1),comparative,N(e['qtotal']),N(e['qdiff']),N(cumulative),N(split),
               O(whole,e['given_diff']),O(subject,reference,small,large),N(freq))
    source_factor=relative.pick(which,a.d)
    solved=ratio(x,source_factor,sum_denom)
    candidate(inverse,solved,3,[(1,'Given aggregate in hundredths',x),(1,'Combined ratio units',sum_denom),(1,'Requested ratio units',source_factor)])
    basevalue=ratio(x,a.d,relative)
    direct=ratio(x,relative,a.d)
    # A known subject next to its relative may be either operand.
    pair=A(independent,fraction,rcount(1),pcount(1),comparative,N(whole),N(e['given_diff']),N(split),N(cumulative),N(freq),
           N(want_old),N(want_left),N(transfer),O(*a.target))
    unknown=A(equal_key(i.name,a),N(equal(i.name,a.target)),O(*i.name))
    secondval=basevalue.pick(unknown,direct)
    comparison_log=[(1,'Known value in hundredths',x),(1,'Related value in hundredths',secondval)]
    candidate(A(pair,want_diff,O(a.pct,a.frac)),gap(x,secondval),3,comparison_log)
    candidate(A(pair,want_total,N(want_diff)),x+secondval,2,comparison_log)
    candidate(A(pair,N(want_total),N(want_diff),reference,unknown),basevalue,3,comparison_log)
    candidate(A(pair,N(want_total),N(want_diff),subject,N(unknown)),direct,3,comparison_log)


    # A second recurrence treats a change of state as an operation on a
    # stock, rather than as a new owner. An operation can apply to the
    # initial, latest, or most recently transferred quantity. All three
    # potential reference values remain independently addressable.
    def swap(p,left,right):
        out={}
        for key in vars(left):
            a0,b0=getattr(left,key),getattr(right,key)
            if hasattr(a0,'bits'):out[key]=a0.pick(p,b0)
            elif isinstance(a0,list):out[key]=c.pick(p,a0,b0)
            else:out[key]=c.mux(p,a0,b0)
        return SimpleNamespace(**out)
    firstop=swap(r0.rel,r0,r1)
    leading=O(N(r0.rel),N(r1.rel))
    events=[firstop,r2,r3,r4,r5,r6]
    initial=x
    balance=x
    consumed=zero
    last_event=zero
    changes=[]
    levels=[]
    projected=[]
    finalsale=[]
    finalprice=[]
    last_operands=[]
    history=[(1,'Opening amount in hundredths',x)]
    sale_words=h('sell/sold/sells/selling','earned/earn/earns','worth','costs','cost','money did','income','revenue','sale')
    expense=h('paid/pay/pays','bought/buy/buys','spends/spend/spent','charge/charged','purchased/purchases')
    passive=h('ruined','damaged','wasted','lost','dead','not','missing','broken','failed','did not','didn t','stolen','dropped','gone','rotten','absent','thrown','eaten','donated','spoiled','burned','sick','used','unusable','destroyed')
    remainder=A(implied,N(A(e['qtake'],N(e['qremaining']),N(e['qhave']))))
    increases=h('interest','tax','tip','up','higher','increases','increase','increased','markup','appreciates','receives','earned','gains','more expensive')
    explicit=A(O(cumulative,e['change']),N(transfer))
    gain_terms=h('additional','more','others','also','as well','added','extra','received','receives','new','found','bought','gained','earned')
    for pos,r in enumerate(events):
        value=r.n*hundred/r.d
        literal_last=A(r.present,N(seen[pos+2]))
        # A unit-priced sale and even distribution consume the resulting
        # quantity and terminate the path; neither is an extra transfer.
        sell=A(literal_last,N(r.rel),r.cash,sale_words,priceask,N(i.cash))
        share_end=A(literal_last,N(r.rel),split,O(e['qrate'],h('each receive','each have','how many people','how many groups','per person')))
        demand=A(literal_last,N(r.rel),need,priceask,h('per','each','every','cost','price'))
        enduse=O(sell,share_end,demand)
        down=O(r.down,A(r.use,N(r.up)),A(r.less,r.than))
        up=O(r.up,A(r.gain,N(r.down)),A(r.more,r.than))
        plus=A(up,N(down))
        adjust=A(r.rel,O(r.down,r.up,A(cumulative,r.pct)))
        rise=O(A(r.up,N(r.down)),A(N(down),N(r.down),increases,N(low)))
        # Multiple shares of the initial stock and shares of a changed
        # amount differ by a single memory bus.
        current=O(r.rest,r.multi,sources,adjust,
                  A(e['sequence'],O(transfer,cumulative),N(r.orig),N(h('same','original','entire','total number of'))))
        prev_amount=A(nested,N(current),N(transfer),N(remainder),N(r.orig),O(*last_event.bits))
        base=initial.pick(O(r.orig,N(current)),balance)
        base=last_event.pick(prev_amount,base)
        if pos==0:base=initial
        amount=ratio(base,r.n,r.d).pick(r.rel,value)
        positive=O(A(adjust,rise),A(N(adjust),plus,N(r.rel)),A(r.rel,r.more,N(r.less),N(transfer),N(cumulative)))
        # A multiplier describes the new balance. Remaining fractional
        # terms describe either changes of the balance or extracted parts.
        scaled_balance=amount.pick(A(r.multi,N(adjust)),balance.plus(amount,N(positive)))
        updated=scaled_balance.pick(r.present,balance)
        balance=balance.pick(enduse,updated)
        consumed=consumed+amount.pick(A(r.present,N(enduse)),zero)
        last_event=amount.pick(A(r.present,N(enduse)),last_event)
        levels.append(balance)
        changes.append(amount)
        finalsale.append(sell)
        finalprice.append(demand)
        projected.append(share_end)
        last_operands.append(A(literal_last,r.present))
        history.extend([(A(r.present,N(enduse),r.rel),'Fraction applied to hundredths',base),
                        (A(r.present,N(enduse)),'Operation amount in hundredths',amount),
                        (A(r.present,N(enduse)),'New balance in hundredths',balance)])
    sold_final=O(*finalsale)
    requested_price=O(*finalprice)
    divide_final=O(*projected)
    tailraw=choose(last_operands,[r.n/r.d for r in events])
    tail=choose(last_operands,[r.n*hundred/r.d for r in events])
    present_adjust=O(*(A(r.present,r.rel,O(r.up,r.down)) for r in rows))
    regular=A(N(need),N(want_diff),N(comparative),N(freq),N(period))
    transition=A(independent,leading,ps[0],fraction,N(want_old),N(want_pct),N(e['compare']),N(h('average','mixed','ratio','as many','as much','as old','twice as','twice the','double the','percent of the rest cost','are left after buying','how much longer','speed','how far','per minute','percent more than','how much less than','how many more than','down payment','the first','tax on','part of a','percentage point','per hour','per day','a day','a week','daily','a year','half an hour','half hour','overtime','times per','a month','how many weeks','how many days','minutes','hours')),
                    N(multiple),N(period),N(h('commission','annual interest','simple interest','halfway','deposit','mortgage','per month','twice as much','interest rate','on sale for')))
    direct_tape=A(transition,N(O(sold_final,requested_price,divide_final)),N(split),
                  N(h('each','apiece','per','every','each day','for every','includes','included','without','a pair of','the other half','profit','the same number','as much','as many','saved up','each cost','make a profit','the other','have to pay')))
    hasdeposit=O(*(A(r.present,N(r.rel),r.gain) for r in events))
    # Multiple explicit changes. With at least three changes, the
    # recurrence has more evidence than a short two-operand phrase.
    clearly=A(N(r0.rel),seen[3],O(want_left,e['qremaining'],e['qfinal'],need),N(e['qtake']),N(want_diff),N(e['qwhich']),N(nested))
    long_chain=A(direct_tape,clearly,O(transfer,passive,cumulative),N(h('of which','twice','of tickets','sold for','of them are','per','that amount','did not','of those who','of which','need to sell','originally','increase of','each','not enough','all together')))
    candidate(A(long_chain,ps[1],rs[1],N(e['qsave'])),balance,3,history)
    candidate(A(direct_tape,rcount(1),pcount(3),O(transfer,passive),N(r0.rel),N(r1.rel),N(r2.rel),r3.frac,
                O(e['qtake'],h('how many','how much','what is')),N(want_left),N(e['qtotal']),N(want_diff),
                O(r1.use,r1.gain),O(r2.use,r2.gain),O(r3.use,r3.rest,sources),N(cumulative)),last_event,3,history[:-1])
    candidate(A(direct_tape,clearly,N(e['qsave']),O(transfer,cumulative,passive)),balance,2,history)
    candidate(A(direct_tape,seen[2],e['qtake'],e['qtotal'],N(hasdeposit),N(want_left),N(want_diff),transfer),consumed,2,history)
    candidate(A(direct_tape,seen[2],e['qtake'],N(e['qtotal']),N(want_left),N(want_diff),transfer),last_event,2,history)
    candidate(A(transition,sold_final,N(want_diff),N(profit),O(sources,want_left,transfer),N(i.cash),N(expense),N(e['qrate']),N(O(*[v.time for v in rows]))),
              balance*tail/hundred,2,history+[(1,'Sale price in hundredths',tail)])
    candidate(A(transition,divide_final,split,N(want_diff),N(price)),balance/tailraw,2,history+[(1,'Number of recipients',tailraw)])
    candidate(A(transition,requested_price,N(want_diff),N(want_left),N(i.cash)),balance*tail/hundred,1,history)
    # Parallel subsets. A repeated noun or ordinal determines which
    # subset the user asks for. Text that mentions a residual population
    # may select the complement of the explicitly named categories.
    direct_one=A(independent,pcount(1),fraction,N(multiple),N(want_old),N(comparative),N(cumulative),
                 N(split),N(period),N(freq),N(h('interest','times','before','the original','originally','after selling','before selling')))
    first_amount=ratio(x,a.n,a.d)
    rest=x-first_amount
    gap_ratio=gap(first_amount,rest)
    next_amount=ratio(rest.pick(O(sources,b.rest),first_amount.pick(nested,x)),b.n,b.d)
    second_remainder=rest-next_amount
    subset=A(direct_one,rcount(1),N(e['qtake']),N(transfer),N(e['qfinal']),N(e['qsave']))
    candidate(A(subset,want_diff,O(h('than','difference','larger','smaller'),e['qdiff']),N(need)),gap_ratio,3,
              [(1,'First set in hundredths',first_amount),(1,'Complement in hundredths',rest)])
    candidate(A(direct_one,rcount(1),want_left,N(want_diff),N(a.asked),N(h('represent','represents','remainder of','left over after','of what','account for','accounts for'))),rest,2)
    candidate(A(direct_one,rcount(1),N(want_left),N(want_diff),N(e['qremaining']),N(need)),first_amount,1)
    subset2=A(direct_one,rcount(2),N(transfer),N(e['qremaining']),N(e['qtotal']),N(want_left),N(sources))
    candidate(A(subset2,want_diff,N(nested)),gap(first_amount,next_amount),2)
    candidate(A(subset2,N(want_diff),nested,h('of those','of these','of which','of whom'),N(want_total),N(h('another','also','of them','both','the rest'))),next_amount,3)
    candidate(A(subset2,N(want_diff),nested),next_amount,2)
    candidate(A(direct_one,rcount(2),want_left,N(want_diff),N(nested)),second_remainder,2)
    # Invert a chronological list of amount changes. Traversing
    # operations backwards applies the inverse in the opposite order.
    rev=choose(last(seen[:7]),scaled)
    reverse_log=[(1,'Final amount in hundredths',rev)]
    reverse_ok=O(want_old,h('to begin with','how many were there before','original amount','before any','how much was there','start out with','initial balance'))
    for idx in reversed(range(6)):
        op=rows[idx]
        plus=O(op.up,A(op.gain,N(op.use)))
        coefficient=op.n.pick(op.multi,op.d.plus(op.n,N(plus)))
        facrev=ratio(rev,op.d,coefficient)
        delta=rev.plus(scaled[idx],plus)
        inv_step=facrev.pick(op.rel,delta)
        rev=inv_step.pick(seen[idx+1],rev)
        reverse_log.append((seen[idx+1],'Prior amount in hundredths',rev))
    rewind=A(independent,reverse_ok,N(freq),N(period),N(split),N(comparative),r0.rel,N(mask(last(seen[:7]),rational)),
             N(h('each','per','every','equal','times a','times every','down payment','first half','profit','sale price is','of the original','of the initial','together','other','how many more','how many less','times as many as')))
    candidate(A(rewind,seen[2],e['sequence'],O(e['nesting'],transfer,e['change']),N(nested)),rev,3,reverse_log)
    candidate(A(rewind,seen[2],O(transfer,low,high),N(nested)),rev,2,reverse_log)
    candidate(A(rewind,N(transfer),N(cumulative),N(e['qremaining']),N(nested)),ratio(x,a.d,a.n),1)
    # If an explicitly known amount is the part or the remainder,
    # enforce both directions of the relation by exact rational inversion.
    remaining_given=O(i.rest,h('are left','were left','remaining amount','still has','have left','remaining balance','the others','remaining are','there are still','now has','left with','the rest are','were the rest','the other'))
    part_given=h('represents','represent','equals','equal to','is equivalent','correspond','account for','accounts for','makes up','make up','are exactly','which is','that is','this is','constitutes','known that','which was','was worth')
    universe=ratio(x,a.d,a.n.pick(part_given,a.d-a.n))
    candidate(A(independent,pcount(1),rcount(1),fraction,N(cumulative),N(split),N(need),N(period),N(freq),N(comparative),
                O(part_given,A(ax,remaining_given)),N(e['qdiff']),N(e['qrate']),O(e['qinverse'],e['qtotal'])),universe,2)
    candidate(A(independent,pcount(1),rcount(1),fraction,N(cumulative),N(split),N(need),N(period),N(freq),N(comparative),
                O(A(part_given,want_left),A(ax,remaining_given,e['qtake'])),N(e['qdiff']),N(e['qtotal']),N(want_old)),universe-x,2)


    # Volume, time and price enter as distinct dimensions. Where the
    # unit price and total quantity exchange positions in the sentence,
    # the same scaling operation applies. Keep costs, revenues and a
    # final stock separately available to the readout.
    pair_price=c.xor(i.cash,j.cash)
    gross=ratio(x,y,hundred)
    unitprice=x.pick(i.cash,y)
    quantity=y.pick(i.cash,x)
    countval=yraw.pick(i.cash,xraw)
    residual=A(O(a.down,low,want_left,transfer),N(O(a.up,high)))
    multiplier=a.d.plus(a.n,residual).pick(O(cumulative,h('discounted discount','markup','off'),want_left,transfer),a.n)
    selected=x.pick(j.cash,y)
    sharefirst=ratio(x,a.n,a.d)
    subtotal=ratio(gross,a.n,a.d)
    sum2=A(independent,rcount(1),pcount(2),N(split),N(multiple),N(comparative),fraction,N(want_old),
           N(h('interest rate','compounded','calendar','twice a','per person','how many more','each month for','every day for','earns per','overtime','after each')))
    under=h('unsold','others','rest','remaining','remainder','rest of','rest are','leftover','left over','left','everything else','remaining items','does not','not','wasn t','donates','donated','gave away','keeps','sets aside','kept','set aside','gives away','gives','spoiled','broken','away','damaged','used')
    all_money=O(priceask,h('how much was','what is the total','what was the total','pay in all','profit','what are the total'))
    relevant=A(sum2,pair_price,all_money,N(period),N(h('after buying','each of','a month','weekly','what is the profit','tip','all but','per hour','every day','hours','minutes','seconds')))
    quoted=O(h('each','apiece','every','per','unit','costs','piece','cost','worth','a piece','for one','sold for','pays','for a'),a.rate,i.rate,j.rate)
    candidate(A(relevant,quoted,under,N(cumulative),sale_words,N(expense),N(e['qrate']),N(e['qsave']),N(need)),
               gross-subtotal,3,[(1,'Full revenue in hundredths',gross),(1,'Reserved amount in hundredths',subtotal)])
    candidate(A(relevant,quoted,N(cumulative),N(under),N(e['qrate']),N(e['qremaining']),N(need),N(profit)),subtotal,2)
    adjusted_gross=ratio(gross,multiplier,a.d)
    candidate(A(relevant,quoted,cumulative,N(e['qrate']),N(e['qsave']),N(need),N(profit),N(want_diff)),adjusted_gross,2)
    candidate(A(relevant,quoted,cumulative,amount_only,N(need)),subtotal,2)
    # Sell one fraction at a quoted unit price and the complement
    # at another unit price. Permit the stock count anywhere in the
    # three-number stream. Payout equals gross minus total cost only
    # for a question explicitly asking for earnings after purchase.
    three_cash=[i.cash,j.cash,k.cash]
    pairs=[x,y,z]
    noncash=[N(bit) for bit in three_cash]
    n=choose(noncash,[xraw,yraw,zraw])
    p1=choose(first(three_cash),pairs)
    p2=choose(last(three_cash),pairs)
    amount1=ratio(n*hundred,a.n,a.d)
    amount2=n*hundred-amount1
    sold_amount=amount2.pick(under,amount1)
    first_income=amount1*p1/hundred
    second_income=amount2*p2/hundred
    combo=A(independent,rcount(1),pcount(3),fraction,price,all_money,N(e['qrate']),N(period),N(freq),
            N(want_old),N(comparative),N(e['qdiff']),exactly(2,three_cash),N(h('tax','bonus','tip','instead of','budget','per day','interest rate','savings','loan','income tax')))
    both_sales=O(h('rest','remaining','other','others','remainder','everything else'),e['nesting'])
    resale=h('sold','sells','sell','selling')
    purchase=h('bought','buys','purchased','purchases','paid','spent','cost','pays','purchased','bought for')
    sale_history=[(1,'First allocation in hundredths',amount1),(1,'First sale in hundredths',first_income),
                  (1,'Second allocation in hundredths',amount2),(1,'Second sale in hundredths',second_income)]
    candidate(A(combo,both_sales,resale,N(purchase),N(cumulative),N(profit)),first_income+second_income,3,sale_history)
    candidate(A(combo,both_sales,resale,N(cumulative),N(profit)),first_income+second_income,2,sale_history)
    candidate(A(combo,quoted,resale,purchase,profit,under,N(cumulative),N(h('of the remainder','cost of','spent a total','paid a total'))),
              sold_amount*p2/hundred-n*p1,2)
    # A single discount with explicitly separate fixed and variable
    # charges, including a flat charge that is excluded from the base.
    flat=h('cleaning fee','flat fee','fixed fee','delivery fee','flat charge','shipping','service fee','handling','one time fee','fixed charge','flat','one-time','one time','delivery charge','activation fee')
    discount=h('discount','discounted','off','coupon','lowered','reduced')
    first_flat=O(h('plus a flat','plus a cleaning','plus a fixed','plus a delivery','plus a service','plus shipping','additional fee','fee of','cleaning fee of','delivery fee of','plus a charge','plus an additional','flat cleaning'),N(h('flat fee and','charge and','fee plus','fee with')))
    application=O(h('room','night','daily','fee','initial','per','each','weekly','a day','a night','per day','each day','per night','item','items','per person'))
    adjusted=ratio(n*p1,a.d-a.n,a.d)+p2
    reverse_adjusted=ratio(n*p2,a.d-a.n,a.d)+p1
    both_adjusted=ratio(n*p1+p2,a.d-a.n,a.d)
    flatgate=A(independent,rcount(1),pcount(3),fraction,price,a.pct,all_money,exactly(2,three_cash),flat,discount,
               application,N(e['qrate']),N(profit),N(split),N(comparative),N(e['qsave']),N(want_old))
    candidate(flatgate,both_adjusted.pick(h('entire bill','whole bill','entire cost','everything'),adjusted.pick(first_flat,reverse_adjusted)),3)
    # Repeated preservation or deposit of a rational share. Turn daily
    # and weekly scopes into the requested period before applying the
    # rate. A target amount is an inverse time calculation.
    into_year=h('a year','per year','in one year','yearly','annual','annually','entire year','in a year','whole year','in the year')
    into_week=h('a week','per week','in a week','whole week','each week','weekly','in one week')
    daily=h('a day','daily','per day','every day','each day','each night','every night')
    weekly=h('a week','weekly','every week','per week','each week')
    monthly=h('a month','each month','every month','per month','monthly')
    yearfactor=Q(365).pick(daily,Q(52).pick(weekly,Q(12).pick(monthly,one)))
    times=yearfactor.pick(into_year,Q(7).pick(A(daily,into_week),one))
    income=h('paycheck','salary','income','pay','wages','earned','earns','makes','revenue','paychecks','paid','earns','gets','allowance','receives')
    spent=h('spend','spends','spent','paid','payments','rent','bills','expense','expenses','food','pays','costs','uses','gives','donates')
    save=O(e['qsave'],e['qremaining'],h('put aside','set aside','savings','how much can','save','has left','keep','retains','how much does he have','how much money will'))
    saving=A(spent,save,N(h('off','discount','tax return','tip','sale price','of his/her savings')))
    take=a.d.plus(a.n,low).pick(cumulative,(a.d-a.n).pick(saving,a.n))
    recurring=A(independent,rcount(1),fraction,N(comparative),freq,N(split),N(want_old),N(e['qdiff']),
                N(h('time and a half','days per week','hours per day','days a week','days each week','weeks per year','per hour','an hour','during the week','how many months','for the first','annual interest','compounded')))
    periodiclog=[(1,'Amount before scaling in hundredths',gross),(1,'Period multiplier',times)]
    candidate(A(recurring,pcount(2),pair_price,N(period),resale,into_year,O(daily,weekly,monthly),priceask,N(under),N(cumulative)),
              subtotal*times,3,periodiclog)
    candidate(A(recurring,pcount(2),pair_price,N(period),resale,O(daily,weekly,monthly),h('share','commission','revenue','income','earned','earnings','collect','collects','retains','receives','keeps','savings'),N(under),N(cumulative)),
              subtotal*times,3,periodiclog)
    candidate(A(recurring,pcount(2),period,pair_price,income,save,saving,N(cumulative)),
              ratio(gross,a.d-a.n,a.d),3,periodiclog[:1])
    candidate(A(recurring,pcount(2),period,pair_price,N(cumulative),N(saving),N(under),all_money),
              subtotal,2,periodiclog[:1])
    candidate(A(recurring,pcount(1),income,e['qmoney'],N(h('per hour','hours','minutes'))),ratio(x,take,a.d)*times,2)
    savings=ratio(x,take,a.d)
    candidate(A(e['qtime'],rcount(1),pcount(2),fraction,i.cash,j.cash,save,freq,income,N(cumulative),N(split),N(want_old),N(comparative)),y/savings,3,
              [(1,'Deposit per period in hundredths',savings),(1,'Target in hundredths',y)],True)
    # A fraction may describe a remaining sub-population whose size
    # depends on a second independent fraction or another count.
    branch=A(independent,rcount(2),pcount(2),fraction,N(multiple),N(price),N(period),
             N(freq),N(want_old),N(comparative),N(split),N(h('discount','tax','tip','each','per')))
    # An explicit pair of bases may be followed by two shares,
    # rather than two nested reductions of only the first population.
    # Preserve both key assignments until they have been compared.
    def association(base,share):
        return O(*(equal(t,u) for t in (base.adj,base.category)
                                for u in (share.name,share.adj,share.category,share.target)))
    pair_inv=O(association(i,b),association(j,a))
    pair_dir=O(association(i,a),association(j,b))
    swap_rates=A(pair_inv,N(pair_dir))
    hy=ratio(y,b.n,b.d)
    share_a=ratio(y.pick(swap_rates,x),a.n,a.d)
    share_b=ratio(x.pick(swap_rates,y),b.n,b.d)
    union=share_a+share_b
    base_sum=x+y
    simultaneous=A(branch,N(ax),N(ay),N(by),N(transfer),N(e['sequence']),N(cumulative),N(nested),
                    N(e['qsave']),N(a.rest),N(b.rest),O(pair_inv,pair_dir,h('respectively','while','whereas','and')),
                    O(want_total,want_diff,a.asked,b.asked,h('how many','how much')))
    candidate(simultaneous,gap(share_a,share_b).pick(want_diff,(base_sum-union).pick(want_left,union)),4,
               [(1,'First part in hundredths',share_a),(1,'Second part in hundredths',share_b)])
    unit1=x-first_amount
    unit2=y-hy
    part1=first_amount.pick(N(want_left),unit1)
    part2=hy.pick(N(want_left),unit2)
    sequence_between=A(c.xor(ax,ay),N(bx),N(r0.rel),N(r2.rel))
    parallel=O(A(ax,N(bx),by),sequence_between,A(N(ay),N(by),N(transfer),want_total,h('and','while','but'),N(nested)))
    candidate(A(branch,parallel,N(sources),N(nested),N(e['sequence']),N(transfer),O(want_total,want_diff)),gap(part1,part2).pick(want_diff,part1+part2),3,
              [(1,'First selected population in hundredths',part1),(1,'Second selected population in hundredths',part2)])
    candidate(A(branch,N(want_diff),parallel,N(cumulative),N(transfer),want_total),part1+part2,2)
    # Apply an identical shift to two related values or a per-person
    # unit quantity to the entire group. Verify by rebuilding the parts.
    shared=A(independent,rcount(1),pcount(2),comparative,N(period),N(want_old),N(e['given_total']),N(e['given_diff']),N(e['qdiff']),N(want_left),N(freq),N(split),N(r0.rel),r1.rel)
    joint=x+direct
    each_extra=h('each got','each received','each bought','each picked','each found','each earned','each gained','both received','both got','each gained','each collected','each lost','each gave','each ate','each spent','each donated')
    candidate(A(shared,want_total,each_extra,N(price)),joint.plus(y*Q(2),j.use),3,
              [(1,'Original combined amount in hundredths',joint),(1,'Change for each owner in hundredths',y)])
    candidate(A(shared,j.cash,N(i.cash),resale,quoted,priceask),joint*y/hundred,2)


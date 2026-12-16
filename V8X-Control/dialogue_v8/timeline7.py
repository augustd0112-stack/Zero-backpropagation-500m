"""Compile dimension-tagged quantities and inverse timeline relations.

All computation here emits threshold rows. On a token clock the network
stores numeric labels and roles in parallel buffers. On the final clock it
partitions these into rates, amounts, durations, and unknowns and solves
the corresponding conservation equations over checked integer arithmetic.
"""
import witness as ar
from rates6 import TIME, FACTORS

def _read(E):
    c,t,L,C=[E[k] for k in ('c','t','lex','count')]
    A,O,N=c.all,c.any,c.inv
    W=lambda txt:L.is_(*dict.fromkeys(txt.split()))
    after=lambda txt:t.is_(*dict.fromkeys(txt.split()))
    sticky=lambda x:ar._sticky(c,x)
    delay=lambda x:ar._delay(c,x)
    with c.phase('read'):
        marker=W('how what')
        end=W('! ? . ;')
        close=O(marker,end,W('then but although so however and or while ,'))
        ask=c.bit()
        c.set(ask,O(marker,A(ask,N(O(end,W('if provided assuming given suppose'))))))
        now=[A(N(bit),C[i-1] if i else 1) for i,bit in enumerate(C)]
        def note(mask):return [sticky(A(mask,e)) for e in now]
        def before(txt):return note(A(N(ask),W(txt)))
        def query(txt):return sticky(A(ask,W(txt)))
        def near(txt):return note(A(adjac,W(txt)))[1:]
        last=delay(L.number)
        adjac=O(last,A(delay(last),delay(W('more additional extra full whole entire working long regular such -'))))
        potential=O(adjac,delay(adjac),delay(delay(adjac)),delay(delay(delay(adjac))))
        prefix=delay(W('an a every each per / one'))
        often=W('per every each daily hourly weekly nightly monthly annually yearly annually')
        morning=W('morning mornings afternoon afternoons evening evenings night nights day days')
        people=W('people workers employees students friends children men women girls boys persons customers families helpers machines printers robots factories plants cows trees horses hoses factories pumps taps dogs machines members rooms')
        time=[W(w) for w in TIME]
        time[3]=O(time[3],W('weekday weekdays workday workdays'))
        time[4]=O(time[4],W('weekend weekends'))
        unit=[note(A(adjac,v))[1:] for v in time]
        U=list(zip(*unit))
        adverb=[0,0,W('hourly mph kmh kph'),W('daily nightly everyday'),W('weekly'),W('monthly'),W('yearly annually')]
        each=[A(prefix,x,N(adjac)) for x in time]
        # A postposed 'each morning' provides a daily denominator.
        each[3]=O(each[3],A(morning,prefix,N(adjac)))
        denom=[O(e,a) for e,a in zip(each,adverb)]
        for i,m in enumerate(denom):
            if i==3:denom[i]=O(m,A(morning,delay(W('the')),potential,N(ask)))
        # Do not treat "in a week" at the end of a question as a
        # denominator belonging to the previous clause.
        within=A(prefix,delay(delay(W('in during throughout after for over within'))))
        qspan=O(within,delay(W('this next one entire whole')))
        implicit=[sticky(A(v,N(adjac),qspan)) for v in time]
        requested=[sticky(A(ask,N(adjac),v,delay(W('in many more additional extra fewer total whole full long of complete remaining another')))) for v in time]
        unit_query=[sticky(A(ask,N(qspan),v)) for v in denom]
        # Scope a rate to the count it modifies. Keep a preposed cue
        # if separated by a comma but not by a full sentence boundary.
        last_active=c.bit()
        c.set(last_active,O(L.number,A(last_active,N(close))))
        post=[A(x,N(qspan),O(A(last_active,potential),A(last_active,N(ask))),N(ask)) for x in denom]
        pre=c.reg(7)
        opening=A(N(O(last_active,ask)),O(*denom),N(qspan))
        ar._write(c,pre,O(opening,L.number,end),[A(opening,d) for d in denom])
        D=list(zip(*[note(A(r,L.number))[:6] for r in pre]))
        D=[[O(u,v) for u,v in zip(front,back)] for front,back in zip(D,zip(*[note(x)[1:] for x in post]))]
        street=near('mile miles kilometer kilometers kilometre kilometres km feet meters meter metre metres yards yard laps steps blocks')
        person=note(A(adjac,people))[1:]
        event=near('trip trips times sessions visits rounds shifts laps classes games meals stops breaks times errands flights routes deliveries')
        speed=near('mph kph kmh')
        pace=note(A(last_active,O(W('mph kph kmh'),A(delay(W('mile miles kilometer kilometers km kilometres metres meters feet blocks yards')),W('per a an / each every')))))[1:]
        skipped=before('misses missed stops stopped pauses paused rested spent rests waits waited break skipped skips leaves lunch absent off')
        orders=before('goal target trying supposed wants plans want ordered hope needs requires must need trying finish fill complete total assigned')
        personhead=note(A(L.number,W('two three four'),after('runners walkers friends pilots buses people cars vehicles men women girls boys engineers trains machines printers pipes taps hoses hoses planes cyclists hikers joggers workers students sisters brothers workers pumps parties')))[0]
        semantic=note(A(ask,L.number))
        ceased=note(end)
        gain=W('makes made make add adds added produces produce raises fill fills filling grows grew increases gains gains earns pours enters deposits collect collects reads prints completes finishes types builds receives saves buys earns collects sends flows')
        loss=W('uses use spends spent loses loses leaks leak drains drain leaves removes empties empties sold sells sells gives drinks consumes burns falling decreased shrinks goes')
        action=c.reg(2)
        ar._write(c,action,O(L.number,gain,loss,end),[gain,loss])
        outflow=note(A(L.number,action[1]))[:6]
        intake=note(A(L.number,action[0]))[:6]
        modifier=before('more additional extra rest remaining left other going another')
        stop=before('already now total in complete combined together has have had started contains current currently initially total wants needs')
        agecmp=before('older younger elder younger youngest senior junior')
        ratio=note(A(last,W('times fold')))[1:]
        kin=W('father mother mom sister brother grandmother grandfather dad aunt uncle parent daughter son cousin child niece nephew grandpa grandma baby husband wife grandson granddaughter')
        name=A(L.word,N(L.numeral),N(W('i he she it they my his her their our then when after today right now in if how what at a an the both two as and or but before years year first each one when next last together sum age here between this who there several for currently since with will from suppose many later old which was were during younger older after once still')),\
                 O(kin,delay(t.capital),A(ask,delay(W('will is were was would might of'))),after('is was has had will turns turned would')))
        actor=c.reg(16)
        ar._write(c,actor,A(name,N(ask)),L.id)
        asked=c.reg(16)
        ar._write(c,asked,A(name,ask),L.id)
        ids=[]
        for i in range(4):
            reg=c.reg(16)
            ar._write(c,reg,A(now[i],L.number),actor)
            ids.append(reg)
        markerage=note(A(L.number,delay(W('in after next over within another since'))))
        elapsed=note(A(W('later ago hence earlier'),delay(O(time[6],time[5]))))
        birth=before('born birth')
        short=before('younger junior')
        diff=query('less more difference farther shorter longer additional fewer older younger extra further')
        requested_rate=query('rate speed fast mph kph kmh velocity average')
        reqtime=query('long duration time')
        reqdist=query('far miles kilometers distance metres meters km apart')
        remain=query('need needed required left remaining remain remains still rest until reach complete finish finished')
        sumq=query('total sum overall both together combined all altogether')
        agepast=query('ago was were earlier before')
        agenow=query('now today currently')
        agegap=query('older younger differ difference apart')
        agefar=query('then')
        repeat=before('twice double')
        triple=before('thrice triple')
        allage=before('sum add adds together combined total ages')
        comp=before('between than as')
        corrected=before('more additional another')
        before_start=before('ago previously before earlier')
    return locals()

def extend(E):
    c,s,t,Q,offer,M=[E[k] for k in ('c','s','t','Q','offer','magnitudes')]
    A,O,N=c.all,c.any,c.inv
    x,y,z,w,u,v=M
    C=E['count']
    h=s.has
    a=_read(E)
    one,two,three,four,five,six=cards=[E[k] for k in 'one two three four five six'.split()]
    U,D=a['U'],a['D']
    known=C[:6]
    timed=[O(*row) for row in U]
    rate=[O(*row) for row in D]
    money=O(*E['cash'],h('cents','dollars','bucks','money','pennies','%','pay','prices','earn','earned','earns','paid','pays'))
    query=O(E['query'],h('what age','how much longer','what speed','what average','which year','what year','in what year','how soon','how often','how much time','at what speed','at what rate','total distance','how many'))
    base=A(query,C[0],N(C[6]),N(E['percentage']),N(E['overflow']),N(E['numeric_separator']),N(A(E['expr'],N(E['bad']))),
           N(h('negative','million','billion','=','*','+','<','>','percent','ratio','which of','options','how many words','what time','what day','what date','first letter','probability','in order','overtime','digits','objects','which one','number of letters','perimeter','angles','clockwise','latitude','how many ways','left of','right of','starting point','north','south','west','east')))
    ask_t=O(a['reqtime'],O(*a['requested']),h('how many seconds/minutes/hours/days/weeks/months/years/workdays','number of days/hours','how much longer','how many more hours/days/minutes/weeks'))
    ask_rate=O(a['requested_rate'],O(*a['unit_query']))
    distance=a['reqdist']
    difference=O(a['diff'],E['more'])
    seconds,minutes,hours,days,weeks,months,years=[[r[i] for r in U] for i in range(7)]
    onehot=lambda i:[int(i==j) for j in range(7)]
    def single(bits):return A(O(*bits),N(c.ge(2,*bits)))
    def exact(bits,n):return A(c.ge(n,*bits),N(c.ge(n+1,*bits)))
    def same(row,srow):return O(*(A(f,g) for f,g in zip(row,srow)))
    def nth(bits,j=0):return [A(b,exact(bits[:i],j)) for i,b in enumerate(bits)]
    def select(bits,vals=M):
        return type(x)(c,c.select([(bit,val.bits) for bit,val in zip(bits,vals)],32),O(*(A(bit,val.bad) for bit,val in zip(bits,vals))))
    def value(bits,j=0):return select(nth(bits,j))
    def labels(bits,rows,j=0):
        return c.select(zip(nth(bits,j),rows),len(rows[0]))
    def sumif(bits,vals=M):
        total=Q(0)
        for bit,val in zip(bits,vals):total=total+select([bit],[val])
        return total
    def high(x,y):return x.pick((y-x).bad,y)
    def low(x,y):return y.pick((y-x).bad,x)
    def gap(x,y):
        d=x-y
        return (y-x).pick(d.bad,d)
    def ceil(x,y):
        q,rem,zero,err=ar._divide(c,x.bits,y.bits)
        return type(x)(c,q,O(x.bad,y.bad,err,zero))+Q([O(*rem)]+[0]*31)
    def gate(valid,mask,amount,level=3):
        offer(A(valid,mask),amount,level=level)
    # Unit conversion is a 7x7 matrix of ordered, positive rational
    # gains. No month/day equivalence. Standard years and 52-week
    # annual schedules require the corresponding calendar cue.
    def scale(src,dst):
        table=list(FACTORS)+[(6,4,52),(6,3,365)]
        def choose(a,b):
            choices=[(A(a[i],b[j]),k) for i,j,k in table]
            enabled=O(*(t for t,_ in choices))
            return Q(c.select([(f,c.const(k,32)) for f,k in choices]+[(N(enabled),c.const(1,32))],32)),enabled
        num,f=choose(src,dst)
        den,g=choose(dst,src)
        return num,den,A(single(src),single(dst),O(same(src,dst),f,g))
    def scaled(test,amount,source,target,level=3):
        up,down,valid=scale(source,target)
        offer(A(test,valid),amount*up/down,level=level)
    valid=A(base,N(money),N(E['fraction_word']),N(h('half','quarter','thirds','double time','triple time')))
    _ages(E,locals())
    _journey(E,locals())
    _capacity(E,locals())
    _flow(E,locals())


def _ages(E,g):
    c,s,t,Q,offer,M,A,O,N,C,h,a,x,y,z,w,one,two,three,four,value,labels,select,exact,high,low,gap,base,ask_t,years,rate=[g[k] for k in 'c s t Q offer M A O N C h a x y z w one two three four value labels select exact high low gap base ask_t years rate'.split()]
    age=O(h('how old','their ages','age of','how many years older','what age','what year','which year','age now','how many years ago','was born','year of birth','what is the age'),
          A(ask_t,h('years old','as old as','times the age','younger than','older than')))
    valid=A(base,age,N(g['money']),N(O(*rate)),N(h('combined cost','hours','days','minutes','years per','mean age','average age','born on','each year','annually')))
    def give(mask,amount,level=3):offer(A(valid,mask),amount,level=level)
    # Three dates need three distinct variables: date of a quoted age,
    # date of a comparison and date of the question. Only a temporal
    # preposition or 'ago'/'later' makes an age numeral a time shift.
    marker=a['markerage']
    elapsed=a['elapsed']
    querynum=a['semantic']
    prefix=a['agecmp']
    time=[A(b,O(marker[i],elapsed[i+1],A(querynum[i],years[i],N(prefix[i+1]))),N(prefix[i+1])) for i,b in enumerate(C[:6])]
    ratio=a['ratio']
    agegap=prefix[1:]
    old=O(*a['short'])
    triple=h('thrice','triple','three times','3 times')
    twin=h('twice','double')
    half=h('half as old','half the age')
    multiply=O(*ratio,twin,triple,half)
    explicit=O(*ratio)
    number=value(ratio).pick(explicit,Q(3).pick(triple,Q(2)))
    total=O(*a['allage'],h('total age','combined ages','sum of','sum equals','ages together','ages add up','combined age'))
    sameyear=O(h('older','younger','junior','senior','age gap','age difference'),O(*agegap))
    def match(p,q):return A(O(*p),c.same(p,q))
    ids=a['ids']
    first=match(ids[0],a['asked'])
    second=match(ids[1],a['asked'])
    shared=match(ids[0],ids[1])
    # A difference of two ages cancels any common shift and gives an
    # invariant check on the two event clocks.
    birth=h('born','birth')
    explicit_date=[A(b,(Q(999)-amt).bad) for b,amt in zip(C,M)]
    countdates=O(*explicit_date)
    date=value(explicit_date)
    other=value([A(k,N(f)) for k,f in zip(C,explicit_date)])
    give(A(two,birth,exact(explicit_date,2)),gap(x,y),4)
    give(A(two,birth,exact(explicit_date,1),h('what year','which year','year of birth','in what year')),date.plus(other,N(h('turn','become','will turn','will be','reach'))).pick(h('will be born','was born in','born in the year'),date-other),4)
    give(A(two,birth,N(countdates),N(multiply),h('when'),h('now','today','currently')),x+y)
    give(A(two,h('difference in age','how many years older/younger','age difference'),N(multiply),N(O(*agegap))),gap(x,y),2)
    no_birth=A(N(countdates),N(birth),N(h('ratio','increase','increases','twins')))
    positive=h('ago','before','earlier')
    summon=O(a['sumq'],h('what will the sum','what is the sum'))
    just=A(no_birth,N(sameyear),N(multiply),N(total),N(summon))
    source_age=value([A(b,N(tv)) for b,tv in zip(C,time)])
    shift=value(time)
    askpast=a['agepast']
    give(A(just,two,exact(time,1),O(querynum[0],querynum[1])),source_age.plus(shift,askpast))
    give(A(just,two,exact(time,1),N(querynum[0]),N(querynum[1]),a['agenow']),source_age.plus(shift,N(positive)))
    # If the current age is known and a past or future age is given,
    # the elapsed years are their absolute difference.
    give(A(just,two,ask_t,h('until','when','ago','before','in how many years','how many years from now')),gap(x,y),2)
    give(A(just,three,time[1],time[2],positive), (x+y).plus(z,askpast))
    give(A(just,three,time[0],time[2],positive), (x+y).plus(z,askpast))
    give(A(just,three,h('when','at the time'),N(O(*time)),N(ask_t),h('now','today','currently')), (x+z-y).pick(O(first,match(ids[1],ids[2])),y+z-x))
    give(A(no_birth,three,N(multiply),N(sameyear),h('as old as','same age'),time[1],time[2]),(x+y).plus(z,askpast))
    # A named comparison maps the requested name to the actor, not the
    # numeric order of the records. A shift on an age sum contributes
    # once for each individual.
    askdelta=O(a['agegap'],h('how many years older','how many years younger'))
    plain_age=[A(bit,N(o),N(ti),N(ra)) for bit,o,ti,ra in zip(C,agegap,time,ratio)]
    fixed=value(plain_age)
    interval=value(agegap)
    shiftq=O(*(A(b,f) for b,f in zip(querynum,time)))
    ageA=labels(plain_age[:4],ids)
    ageB=labels(agegap[:4],ids)
    namedA=A(match(a['asked'],ageA),N(match(a['asked'],ageB)))
    namedB=match(a['asked'],ageB)
    offset=A(no_birth,N(multiply),sameyear,exact(agegap,1),exact(plain_age,1),N(O(*a['allage'])))
    opposite=A(match(ageA,ageB),N(askdelta),N(summon),N(a['agenow']))
    target=fixed.pick(namedA,fixed.plus(interval,c.xor(old,opposite)))
    give(A(offset,three,exact(time,1),shiftq,N(summon),N(askdelta)),target.plus(shift,askpast))
    give(A(offset,three,exact(time,1),shiftq,summon), (fixed+fixed).plus(interval,old).plus(shift+shift,askpast))
    give(A(offset,three,askdelta),interval)
    give(A(offset,two,N(O(*time)),N(askdelta),N(summon),O(namedA,namedB)),target,2)
    give(A(no_birth,three,summon,N(multiply),N(sameyear),exact(time,1)), (value(plain_age)+value(plain_age,1)).plus(shift+shift,askpast))
    # An age ratio r and sum S yield younger age S/(1+r). An
    # invariant age gap d and ratio r instead yield d/(r-1). A ratio at
    # age t and two known ages determine t from the same invariant.
    small=O(h('younger one','youngest','the younger'),A(old,namedB),A(N(old),N(namedB)))
    both_age=A(total,N(multiply),sameyear,exact(plain_age,1),exact(agegap,1),no_birth)
    youngest=(fixed-interval)/Q(2)
    atsum=youngest.pick(small,youngest+interval)
    give(A(both_age,three,exact(time,1),shiftq),atsum.plus(shift,askpast))
    give(A(both_age,three,exact(time,1),N(shiftq)),atsum.plus(shift,N(positive)))
    ratio_owner=labels(ratio[:4],ids)
    askratio=O(match(a['asked'],ratio_owner),A(N(explicit),first))
    known_ratio=A(no_birth,multiply,exact(plain_age,1),N(sameyear),exact(time,1),shiftq)
    young=fixed/number
    large=number*fixed
    give(A(known_ratio,total,N(summon)), (fixed/(number+Q(1))).pick(N(c.xor(askratio,half)),fixed*number/(number+Q(1))).plus(shift,askpast))
    give(A(known_ratio,summon,N(O(*a['allage']))), (fixed+young.pick(half,large)).plus(shift+shift,askpast))
    give(A(known_ratio,N(total),N(summon)),fixed.pick(match(a['asked'],ageA),young.pick(half,large)).plus(shift,askpast))
    give(A(no_birth,multiply,ask_t,N(O(*time)),exact(plain_age,2),N(sameyear),N(total),h('until','before','ago','when','from now')),
         gap(high(x,y),low(x,y)*number)/(number-Q(1)),4)
    relation=A(no_birth,multiply,exact(agegap,1),N(O(*plain_age)),exact(time,1),N(total))
    ondate=interval/(number-Q(1))
    whom=ondate.pick(N(c.xor(askratio,half)),ondate+interval)
    give(A(relation,a['agefar']),whom)
    give(A(relation,a['agenow']),whom.plus(shift,N(positive)))



def _journey(E,g):
    c,s,t,Q,offer,M,A,O,N,C,h,a,x,y,z,w,one,two,three,four,five,value,labels,select,exact,high,low,gap,valid,ask_t,U,D,rate,timed,scale,onehot,gate,scaled,distance=[g[k] for k in 'c s t Q offer M A O N C h a x y z w one two three four five value labels select exact high low gap valid ask_t U D rate timed scale onehot gate scaled distance'.split()]
    moving=O(h('trip','journey','drives','drive','drove','driveway','travels','travel','walks','walk','walked','driving','speed','mph','flies','car','plane','train','rode','rides','bicycle','route','boat','traveling','ride','walked','hikers','rides','traveled','walking','distance','swims','swam','runs','ran','bus','running'),*a['pace'])
    clean=A(valid,moving,N(h('as fast','twice as','three times','twice the','per gallon','every other','more than','less than','longer than','faster than','slower than','slowest','fastest','how old','years old','three quarters')))
    def give(mask,amt,level=3):offer(A(clean,mask),amt,level=level)
    linear=[O(A(road,r,dd[2]),sp,A(ps,O(dd[0],dd[1],dd[2]))) for road,r,sp,ps,dd in zip(a['street'],rate,a['speed'],a['pace'],D)]
    path=[A(road,N(r)) for road,r in zip(a['street'],linear)]
    hour=onehot(2)
    minute=onehot(1)
    two_rates=exact(linear,2)
    one_rate=exact(linear,1)
    raw=A(N(O(*linear)),O(*path))
    V=value(linear)
    V2=value(linear,1)
    X=value(path)
    Y=value(path,1)
    T=value(timed)
    T2=value(timed,1)
    T3=value(timed,2)
    unit=labels(timed,U)
    unit2=labels(timed,U,1)
    denom=labels(linear,D)
    M1,HH,norm=scale(unit,hour)
    ask_m=O(a['requested'][1],h('how many minutes','total minutes','in minutes','how many more minutes','how many additional minutes'))
    elapsed=O(ask_t,ask_m)
    askspeed=O(a['requested_rate'],h('at what rate','at what speed','average speed','how fast'))
    roundtrip=h('both ways','round trip','returns','to and from','return trip','each way','there and back','and back','same way','return journey','then back','back home','same route','there and home','on the way back','return home','come back','comes back','goes back','go back','to work and back','traveling back')
    one_way=h('in one direction','one way only','each direction','for one way','one way distance','only one way')
    unit_count=O(*a['event'])
    weekday=h('weekday','weekdays','school days','business days','working days')
    weekend=h('weekend','weekends','saturday and sunday','saturdays and sundays')
    times=O(h('every','each','daily','a day','per day','times','each week','weekly','per week','a week'),unit_count)
    count=Q(5).pick(weekday,Q(2).pick(weekend,Q(7)))
    perweek=O(weekday,weekend,h('daily','each day','every day','a day','every morning','every night','per day'))
    specific=O(h('monday/tuesday/wednesday/thursday/friday/saturday/sunday','mondays/tuesdays/wednesdays/thursdays/fridays/saturdays/sundays'),
               A(h('morning/mornings'),h('evening/evenings/afternoon/afternoons/night/nights')))
    repeat=A(clean,N(specific),raw,exact(path,1),N(one_way),N(elapsed),N(askspeed),N(a['diff']),N(h('remaining','rest of the way','still','except','missed','stops','extra','additional','triple','twice')))
    factor=Q(2).pick(roundtrip,Q(1))
    all_trips=[A(bit,N(pp),N(tt),N(a['personhead'] if i==0 else 0)) for i,(bit,pp,tt) in enumerate(zip(C,path,timed))]
    visits=value(all_trips)
    wk=A(g['single'](unit),unit[4])
    oneday=O(unit[3],wk,unit[5],unit[6])
    weekly=O(wk,unit2[4],a['implicit'][4],a['unit_query'][4],a['requested'][4],h('in a week','over the week','this week'))
    repeats=O(times,perweek,roundtrip)
    gate(repeat,A(two,oneday,exact(timed,1),repeats,N(a['personhead'])),X*T*factor*count.pick(A(wk,perweek),Q(1)))
    gate(repeat,A(three,weekly,g['same'](unit,onehot(3)),unit2[4],roundtrip),X*T*T2*factor,4)
    gate(repeat,A(three,weekly,unit[4],unit2[3],roundtrip),X*T*T2*factor,4)
    gate(repeat,A(one,weekly,repeats),X*factor*count.pick(perweek,Q(1)))
    gate(repeat,A(two,unit_count,N(O(*timed)),weekly),X*visits*factor*count.pick(perweek,Q(1)))
    gate(repeat,A(two,roundtrip,N(weekly),unit_count,N(O(*timed))),X*visits*factor)
    gate(repeat,A(three,exact(timed,1),exact(all_trips,1),times,oneday,unit_count),X*visits*factor*T*count.pick(A(wk,perweek),Q(1)))
    gate(repeat,A(one,roundtrip,N(weekly)),X*factor,2)
    give(A(two,roundtrip,elapsed,unit_count,exact(timed,1),N(O(*path)),N(O(*linear)),N(one_way)),T*visits*Q(2))
    # A speed is a distance divided by a period. For a meeting,
    # opposite directions add velocities, parallel directions subtract.
    together=h('toward each other','towards each other','toward one another','towards one another','opposite','opposing','meet','approaching','approach','toward him','towards him','toward her','towards her','apart')
    parallel=h('same direction','catch','catching','catches','caught','overtake','overtakes','pass him','pass her','head start','pursuit','chase','chasing','follows','ahead')
    pursuit=O(parallel,together)
    rel=gap(V,V2).pick(parallel,V+V2)
    delayed=h('head start','later','ahead','after','behind','earlier','before','starts first')
    towards=h('toward','towards','approaching','approach','meeting','until they meet')
    shift=Q(60).pick(ask_m,Q(1))
    hourly=O(h('per hour','an hour','mph','kph','kmh'),denom[2])
    group=A(clean,pursuit,two_rates,hourly,N(askspeed))
    gate(group,A(elapsed,exact(path,1),N(O(*timed))),X*shift/rel,4)
    gate(group,A(N(elapsed),exact(timed,1),N(O(*path)),norm),rel*T*M1/HH,4)
    gate(group,A(N(elapsed),exact(timed,1),exact(path,1),norm),gap(X*HH,rel*T*M1).pick(towards,X*HH+rel*T*M1)/HH,4)
    gate(group,A(elapsed,exact(timed,1),N(O(*path)),delayed,norm),V*T*shift*M1/(HH*rel),4)
    # Recover missing times, distances or velocities from total and
    # completed segments. Keep products in minute-miles to defer division.
    first=O(h('remaining','rest','entire','must','needs','need','left','complete','finish','reach','still','already','first','required','another','total of','goal','last'),a['remain'])
    total=h('total','all','altogether','whole','including','entire','in all','both','combined')
    rawpair=A(clean,exact(path,2),N(O(*linear)),N(pursuit))
    gate(rawpair,A(askspeed,exact(timed,1),first,norm,N(h('average','in total','overall'))),gap(X,Y)*HH/(T*M1),4)
    gate(rawpair,A(askspeed,exact(timed,2),first,unit[2],unit2[2],N(h('average','each way','round trip'))),gap(X,Y)/gap(T,T2),4)
    gate(rawpair,A(askspeed,exact(timed,1),total,norm,h('average')), (X+Y)*HH/(T*M1))
    residual=A(clean,one_rate,exact(path,1),exact(timed,1),N(pursuit),norm,hourly)
    lost=O(a['diff'],h('remaining','rest','further','remain','still','left','to go','already','to finish','away from','remaining distance'))
    gate(residual,A(N(askspeed),N(elapsed),lost),gap(V*T*M1,X*HH)/HH)
    gate(residual,A(N(askspeed),N(elapsed),N(lost),O(total,h('then','and','additional','extra','further','more'))),(V*T*M1+X*HH)/HH)
    gate(residual,A(elapsed,h('break','resting','rest for','stopped','stop for','wait','stops','stopping','visit','visits','spent'),N(h('remaining','rest of'))), (X*factor*HH+T*M1*V)*shift/(V*HH),4)
    gate(residual,A(elapsed,first,N(total),N(roundtrip)),gap(X*HH,V*T*M1)*shift/(V*HH))
    goal=A(clean,one_rate,exact(path,1),exact(timed,2),askspeed,first,N(h('average')),unit[2],unit2[2],hourly)
    gate(goal,1,gap(X,V*low(T,T2))/gap(T,T2),4)
    gate(clean,A(one_rate,exact(path,2),N(O(*timed)),elapsed,N(pursuit),first,hourly),gap(X,Y)*shift/V,4)
    gate(clean,A(one_rate,exact(path,1),N(O(*timed)),elapsed,N(pursuit),hourly),X*factor*shift/V,3)
    gate(clean,A(raw,exact(path,1),exact(timed,2),askspeed,h('including','includes','overall','whole'),h('rest','break','stop','stopped'),norm),X*HH/(T*M1))
    # Integrate several legs after converting durations. Stationary
    # intervals have zero velocity and contribute to the mean's divisor.
    legs=A(clean,two_rates,hourly,N(pursuit),N(h('average rate of','speed increased','speed decreased')))
    gate(legs,A(elapsed,exact(path,2),N(O(*timed))), (X*V2+Y*V)*shift/(V*V2))
    gate(legs,A(elapsed,exact(path,1),roundtrip,N(O(*timed))), X*(V+V2)*shift/(V*V2),4)
    interval=A(exact(timed,1),O(unit[1],unit[2]),h('rest','stop','break','stopped','spend','spent','there','visited','visit'))
    minutes=Q(1).pick(unit[1],Q(60))
    gate(legs,A(elapsed,exact(path,1),roundtrip,interval), (X*(V+V2)*Q(60)+T*minutes*V*V2)*shift/(V*V2*Q(60)),4)
    gate(legs,A(askspeed,exact(path,2),N(O(*timed)),h('average')), (X+Y)*V*V2/(X*V2+Y*V))
    gate(legs,A(askspeed,roundtrip,exact(path,1),N(O(*timed)),h('average')), V*V2*Q(2)/(V+V2))
    times=O(exact(timed,2),exact(timed,3))
    last=labels(timed,U,2)
    seconds=Q(1).pick(unit2[1],Q(60))
    lastunit=Q(1).pick(last[1],Q(60))
    finaltime=(T3*lastunit).pick(exact(timed,3),T2*seconds)
    firsttime=T*minutes
    miles60=firsttime*V+finaltime*V2
    stop=h('break','stop','stopped','stops','rest','rests','rested','spent','wait','waited','pause','paused')
    usable=A(times,O(unit[1],unit[2]),O(unit2[1],unit2[2]),O(exact(timed,2),A(stop,O(last[1],last[2]))),N(O(*path)))
    gate(legs,A(usable,N(askspeed),N(elapsed),N(a['diff'])),miles60/Q(60),4)
    gate(legs,A(usable,askspeed,h('average')),miles60/(firsttime+finaltime+select([exact(timed,3)],[T2*seconds])),4)
    gate(legs,A(usable,a['diff'],N(askspeed),N(elapsed)),gap(firsttime*V,finaltime*V2)/Q(60))
    # Equivalent slopes for one free interval. When a duration is
    # queried in a different unit, cross-multiply before division.
    plain=A(clean,one_rate,N(pursuit),N(askspeed),N(h('toward','return','twice','trips','days','weeks','every day','each day','another')))
    gate(plain,A(two,exact(timed,1),N(elapsed),N(O(*path)),norm,hourly),V*T*M1/HH,2)
    gate(plain,A(two,exact(path,1),elapsed,N(O(*timed)),hourly),X*shift/V,2)




def _capacity(E,g):
    c,Q,offer,M,A,O,N,C,h,a,x,y,z,w,one,two,three,four,five,value,labels,select,exact,high,low,gap,valid,ask_t,U,D,rate,timed,scale,onehot,gate,scaled,same=[g[k] for k in 'c Q offer M A O N C h a x y z w one two three four five value labels select exact high low gap valid ask_t U D rate timed scale onehot gate scaled same'.split()]
    workers=a['person']
    machine=h('machines/machine/workers/worker/printers/printer/teams/helpers/pumps/pipe/pipes/faucet/hoses/hose/people/carpenters','workers','students','robots','builders','painters')
    duty=h('job','work','task','tank','pipe','project','pool','together','alone','combined','machine','working','drain','fill','water','finish','complete','worker','workers','printer')
    negative=h('drain','drains','empty','empties','leak','leaks','leaking','outflow','remove','draining')
    joint=h('together','same time','at once','both working','both open','working with','combined','simultaneously','cooperating','join forces','team up')
    unitjob=h('job','task','tank','room','work','wall','house','pool','project','alone','himself','herself','open','by themselves','fill','empty')
    individual=h('alone','by himself','by herself','by themselves','on his own','on her own','on their own')
    tail=h('take alone','by herself','by himself','working alone','work alone','on his own','on her own','need alone','on her own','by themself','by themselves','him alone','her alone','working by')
    rows=[A(bit,N(tm),N(actor),N(a['personhead'] if i==0 else 0)) for i,(bit,tm,actor) in enumerate(zip(C,timed,workers))]
    tm1=value(timed)
    tm2=value(timed,1)
    tm3=value(timed,2)
    t1=labels(timed,U)
    t2=labels(timed,U,1)
    O1=value(rows)
    O2=value(rows,1)
    O3=value(rows,2)
    R1=value(workers)
    R2=value(workers,1)
    samejob=h('same job','same task','same project','same work','same rate','same time','same speed','same efficiency','same amount','same order','same number','same quantity','same load')
    noextra=O(a['personhead'],N(O(*workers)))
    clean=A(valid,O(duty,machine),N(h('as many','as much','than','half','twice','completion rate','remaining part','per person','paid','average','ago','age','years old','miles','kilometers','mph','speed','except','first day')))
    # Times for a common unit job are inverse rates. A counteracting
    # flow subtracts. Recover the second time if the joint time and
    # one individual time are given, without truncating the reciprocal.
    common=A(clean,joint,unitjob,noextra,N(O(*rows)),same(t1,t2))
    both=tm1*tm2
    unitcap=(tm1+tm2).pick(N(negative),gap(tm1,tm2))
    requested=a['requested']
    inv=A(individual,O(tail,A(h('how long would','how long does','how many hours would','how many minutes would'),h('alone'))),N(h('how long together','how long working together','how long will they','how many hours will they','how many minutes will they')))
    exact2=exact(timed,2)
    gate(common,A(exact2,ask_t,inv),both/gap(tm1,tm2),4)

    up,down,good=scale(t1,requested)
    gate(common,A(exact2,ask_t,N(inv),good),both*up/(unitcap*down),4)
    gate(common,A(exact2,ask_t,N(inv)),both/unitcap,4)
    together_time=A(common,exact(timed,3),same(t1,labels(timed,U,2)))
    gate(together_time,A(N(ask_t),h('jobs','tasks','work','job','tanks','pools')),tm3*unitcap/both)
    gate(together_time,A(ask_t,h('starts','before','first','after','alone for','then')),tm2*(tm1-tm3)/unitcap)
    # Output O is proportional to workforce W and interval T. The
    # missing cell equals a product ratio from two complete rows.
    matrix=A(clean,machine,exact(workers,2),N(a['personhead']))
    gate(matrix,A(exact(timed,1),N(O(*rows)),O(samejob,ask_t)),R1*tm1/R2)
    gate(clean,A(machine,exact(workers,1),exact(timed,2),N(O(*rows)),samejob,N(ask_t)),R1*tm1/tm2,4)
    gate(matrix,A(exact(timed,1),exact(rows,2),ask_t),tm1*R1*O2/(R2*O1),4)
    qworkers=h('how many workers/machines/printers/people/pumps/robots/teams/helpers','number of workers/machines/people')
    mat=A(clean,exact2,machine)
    C1,C2,compatible=scale(t2,t1)
    gate(mat,A(exact(workers,1),exact(rows,2),qworkers,compatible),R1*O2*tm1*C2/(O1*tm2*C1),4)
    gate(mat,A(exact(workers,2),exact(rows,1),compatible,N(ask_t),N(qworkers)),O1*R2*tm2*C1/(R1*tm1*C2),4)
    gate(mat,A(exact(workers,1),exact(rows,1),N(qworkers),N(ask_t),compatible,h('such','each','machines','per machine')),O1*R1*tm2*C1/(tm1*C2),4)
    gate(mat,A(exact(workers,1),exact(rows,1),N(qworkers),N(ask_t),compatible,N(h('such','each','machines'))),O1*tm2*C1/(R1*tm1*C2),2)
    # Two measured work rates have a common denominator T1*T2.
    more=A(clean,joint,same(t1,t2),noextra)
    work=(O1*tm2).plus(O2*tm1,negative)
    gate(more,A(exact(timed,3),exact(rows,2),same(t1,labels(timed,U,2)),N(ask_t)),work*tm3/both,4)
    gate(more,A(exact(timed,2),exact(rows,3),ask_t),both*O3/work,4)
    gate(more,A(exact(timed,2),exact(rows,2),N(ask_t),O(*a['unit_query'])),work/both)


def _flow(E,g):
    c,Q,offer,M,A,O,N,C,h,a,x,y,z,w,one,two,three,four,five,value,labels,select,exact,high,low,gap,valid,ask_t,U,D,rate,timed,scale,onehot,gate,scaled,same,ceil,single,sumif=[g[k] for k in 'c Q offer M A O N C h a x y z w one two three four five value labels select exact high low gap valid ask_t U D rate timed scale onehot gate scaled same ceil single sumif'.split()]
    targets=a['requested']
    output=O(*targets)
    direct=O(g['distance'],g['ask_rate'])
    timedaily=h('each day','daily','every day','per day','a day','each night','every morning','a night','each morning','each evening','in a day')
    recurring=O(*rate,timedaily,h('every','per','times a','each','weekly','daily','monthly','yearly'))
    week=h('week','weeks','weekly')
    weekly=h('weekdays','weekday','weekend day','weekend days','school day','school days','weekends')
    actual=[O(u,d) for u,d in zip(a['implicit'],a['unit_query'])]
    possible=O(*actual)
    raw=[A(k,N(t),N(r),N(a['personhead'] if i==0 else 0)) for i,(k,t,r) in enumerate(zip(C,timed,rate))]
    rates=[A(r,N(t)) for t,r in zip(timed,rate)]
    periods=[A(t,N(r)) for t,r in zip(timed,rate)]
    volume=[A(k,N(t)) for t,k in zip(timed,C)]
    V=value(rates)
    V2=value(rates,1)
    V3=value(rates,2)
    R=value(raw)
    R2=value(raw,1)
    P=value(periods)
    P2=value(periods,1)
    dst=labels(rates,D)
    dst2=labels(rates,D,1)
    src=labels(periods,U)
    src2=labels(periods,U,1)
    goal=O(a['remain'],h('need','needs','wants','plans','want','reach','goal','complete','until','longer','still','required','to get','finish','to make','to fill','achieve','at least','can read','take to','use up','last','how long'))
    delta=O(h('remaining','remaining days','left','used up','short of','difference','plus','another','still','missing','in total','altogether','in all','end up','end of','now'),a['remain'],a['sumq'])
    existing=h('already','so far','currently','still','more days','more hours','remaining','now','has','at first','started','in the beginning','at the start')
    expense=h('eats','eaten','give','gives','used','uses','use','eat','drinks','drank','wastes','leaks','costs','consumes','removes','spent','sold','sells','lost','spends','lose','gave','drains')
    counter=O(h('leaks','drains','but loses','but gives','empties','but uses','but adds','loses','decreases','goes down','out of','offset','opposite'),A(O(*a['outflow']),O(*a['intake']),N(h('together','combined','same rate'))))
    exclude=h('one half','age','as many','more than','less than','times as','average speed','head start','faster','slower','average','as old','twice as','half as','triple','double','doubles','doubled','triples','than last','previous day','each successive','next day','another hour','every other','round trip','each way','and back','stops','vacation','off work','absent','missed','skipped','except','break')
    clean=A(valid,recurring,N(exclude),N(O(*a['speed'])),N(h('miles per hour','km per hour','same job','ratio')))
    # A family of concurrent rates reduces to one signed slope when
    # their period labels agree. raw stock + slope*time = goal. Use
    # exact quotient for divisible cases and explicit whole periods
    # for deadlines or the minimum full number of shifts.
    no_raw=N(O(*raw))
    no_span=N(O(*periods))
    rate1=exact(rates,1)
    rate2=exact(rates,2)
    field=exact(raw,1)
    fields=exact(raw,2)
    span=exact(periods,1)
    # A duration that itself carries a rate must be substituted into
    # its parent's denominator, not dropped from a single-slope fit.
    compound=O(*(A(tm,rr) for tm,rr in zip(timed,rate)))
    work=A(clean,N(compound),N(weekly),single(dst))
    jointly=O(a['sumq'],h('together','combined','both','join','in total','altogether','collectively','total of'))
    matched=A(rate2,same(dst,dst2))
    threeways=A(exact(rates,3),same(dst,dst2),same(dst,labels(rates,D,2)))
    active=O(rate1,matched,threeways)
    net=(V+V2+V3).pick(threeways,gap(V,V2).pick(counter,V+V2).pick(matched,V))
    leftover=O(expense,a['remain'],h('uses','consumes','drinks','lost','eats','runs out','run out','depleted','drain','sells','leaking','leak','donate'))
    needed=R.pick(field,gap(R,R2))
    qtime=A(ask_t,no_span,active,O(field,fields),N(O(*a['person'])),N(h('in how many','before','after','by the time','more than','fewer','from now','compare','longer than')))
    qdays=O(ask_t,output)
    ceilreq=O(h('minimum','at least','how many days','how many more days','full','whole','must','need to','required to'),a['remain'])
    denom=[c.mux(output,g1,g2) for g1,g2 in zip(targets,dst)]
    up,down,ok=scale(dst,denom)
    exacttime=needed*up/(net*down)
    after=ceil(needed*up,net*down)
    gate(work,A(qtime,ok,O(goal,existing,jointly),N(h('more than','teams','same job','overtime'))),after.pick(ceilreq,exacttime),3)
    gate(work,A(qtime,ok),exacttime,2)
    # Reconstruct amount over a stated period. A stock is kept
    # separate from a dimensionless multiplier (people or trips).
    up,down,ok=scale(src,dst)
    accrued=net*P*up/down
    productive=O(h('makes','makes a','made','produces','adds','add','grows','reads','fills','gains','saves','increases','writes','prints','receives'),*a['intake'])
    main=A(work,N(ask_t),active,span,ok,N(a['diff']),N(O(*a['unit_query'])))
    gate(main,A(no_raw,O(matched,threeways)),accrued)
    gate(main,A(field,delta,O(existing,expense),N(O(*a['person'])),N(O(*a['event'])),N(h('for each','per person','each of','each one','every person','per worker','each worker','every worker'))),
         R.plus(accrued,O(A(rate1,expense),A(matched,a['outflow'][1],N(a['intake'][1]),N(h('enters','fills','increases','adds','grows','inflow'))))),3)
    actors=O(*a['person'],*a['event'],h('each of','apiece','per person','each person','per worker','per family','every worker','times per','per item','trips per','several workers'))
    gate(main,A(field,rate1,actors,N(h('shared','share','every other','remains','left','remaining','per team'))),V*P*R*up/down,3)
    gate(main,A(field,rate1,N(delta),N(expense)),V*P*R*up/down,2)
    gate(main,A(no_raw,rate1,N(h('twice','thrice'))),accrued,2)
    gate(work,A(span,ok,matched,no_raw,a['diff'],N(ask_t),N(goal)),gap(V,V2)*P*up/down)
    up,down,ok=scale(actual,dst)
    gate(work,A(no_raw,no_span,ok,active,possible,N(ask_t),N(a['diff']),N(h('twice','thrice'))),net*up/down,3)
    gate(work,A(no_span,field,ok,rate1,possible,actors,N(ask_t),N(h('twice','thrice'))),R*V*up/down,3)
    # Distinct legs can have different rates. Zip the ordered rate
    # and duration lists. Require both conversions to be defined.
    f,g1,test=scale(src,dst)
    f2,g2,test2=scale(src2,dst2)
    legs=A(clean,no_raw,rate2,exact(periods,2),test,test2,N(ask_t),N(weekly),N(h('before','left','still','finish','remaining')))
    s1=V*P*f/g1
    s2=V2*P2*f2/g2
    gate(legs,O(a['sumq'],a['diff'],h('then','next','later','after','another')),gap(s1,s2).pick(a['diff'],s1+s2))
    gate(legs,1,s1+s2,2)
    # Repeated obligations across the day can share a multiplier even
    # when only one clause names it. For a duration numerator we first
    # coalesce the parts, then convert the result to the requested unit.
    dayparts=O(h('morning','mornings','breakfast','before work'),h('at noon','lunchtime'))
    split=A(dayparts,h('afternoon','evening','night','after school','after work','dinner','lunch','evenings','nightly','bedtime'))
    nd=[A(kk,g['days'][i]) for i,kk in enumerate(C[:6])]
    nw=[A(kk,g['weeks'][i]) for i,kk in enumerate(C[:6])]
    cycle=A(valid,split,N(exclude),N(weekly),N(a['diff']),N(h('hourly','per hour','per minute','a minute','each minute','a second','each hour','every hour')))
    daily=sumif(volume)
    gate(cycle,A(N(ask_t),exact(volume,2),O(one,two,three),N(O(*nd,*nw)),week),daily*Q(7),4)
    gate(cycle,A(N(ask_t),O(exact(volume,2),exact(volume,3)),exact(nd,1),N(O(*nw))),daily*value(nd),4)
    gate(cycle,A(N(ask_t),O(exact(volume,2),exact(volume,3)),exact(nw,1),N(O(*nd))),daily*value(nw)*Q(7),4)
    summed=[O(j,k) for j,k in zip(g['minutes'],g['hours'])]
    qmin=sumif(g['minutes'])+sumif(g['hours'])*Q(60)
    measure=Q(60).pick(targets[2],Q(1))
    gate(cycle,A(ask_t,O(targets[1],targets[2]),exact(summed,2),exact(nd,1)),qmin*value(nd)/measure,4)
    gate(cycle,A(ask_t,O(targets[1],targets[2]),exact(summed,2),exact(nw,1)),qmin*value(nw)*Q(7)/measure,4)
    # Each stated workday contributes once. An exception replaces the
    # default number of active days rather than changing the amount.
    recurrence=A(valid,week,exact(nw,1),N(h('ratio','same job','first day','previous day')))
    weekday=h('weekdays','weekday')
    weekend=h('weekends','weekend day','weekend days','each day of the weekend')
    both=A(weekday,weekend)
    gate(recurrence,A(both,exact(summed,2),ask_t,O(targets[2],targets[1]),same(labels(summed,U),labels(summed,U,1)),h('weekday','weekdays')), (value(summed)*Q(5)+value(summed,1)*Q(2))*value(nw),2)
    skipped=h('except on','not on','except for','apart from','other than','takes off')
    twice=h('twice a day','twice per day','twice daily','twice each day','twice every day')
    inminutes=A(recurrence,ask_t,twice,exact(summed,1),two,O(targets[1],targets[2]))
    gate(inminutes,1,qmin*value(nw)*Q(14)/measure,4)
    gate(recurrence,A(twice,two,exact(volume,1),N(ask_t)),daily*value(nw)*Q(14),4)
    shut=[h(x,x+'s') for x in 'monday tuesday wednesday thursday friday saturday sunday'.split()]
    available=Q(7)
    for off in shut:available=available-select([off],[Q(1)])
    gate(recurrence,A(skipped,timedaily,two,exact(volume,1),O(*shut),N(ask_t)),daily*value(nw)*available,4)


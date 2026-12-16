"""Gregorian civil time. Gate generation only, with no runtime calendar library."""
from arithmetic import _addc,_sum,_delay,_write,_sticky,_signed
from clockmath import _divmod,DAYS
from build import decimal
from bindings import option
from layout import options
import graph,witness

MONTHS="january february march april may june july august september october november december".split()
LENS=(31,28,31,30,31,30,31,31,30,31,30,31)
LOW,HIGH=1601,2399
D=21

def before(y):
    z=y-1
    return 365*z+z//4-z//100+z//400

def offset(y):
    return before(y)-before(LOW)

def tests(c,num,k):
    return c.threshold([(x,1<<i) for i,x in enumerate(num)],k)

def lookup(c,values,x,width):
    return c.select([(e,c.const(k,width)) for e,k in zip(values,x)],width)

def year_column(c,year):
    """One-hot integer year to ordinal of January 1 and leap predicate."""
    years=range(LOW,HIGH+1)
    bits=[c.match(year,y) for y in years]
    leap=c.any(*(hit for hit,y in zip(bits,years) if before(y+1)-before(y)==366))
    return lookup(c,bits,map(offset,years),D),leap,c.any(*bits)

def month_column(c,m,leap):
    bits=[c.match(m,i) for i in range(1,13)]
    start=lookup(c,bits,[sum(LENS[:i]) for i in range(12)],D)
    count=lookup(c,bits,LENS,6)
    return (_addc(c,start,[0]*D,c.all(leap,c.any(*bits[2:])))[0],
            _addc(c,count,[0]*6,c.all(leap,bits[1]))[0],c.any(*bits))

def ordinal(c,ymd):
    y,m,d=ymd[:12],ymd[12:16],ymd[16:]
    y0,leap,valid=year_column(c,y)
    m0,length,mvalid=month_column(c,m,leap)
    ok=c.all(valid,mvalid,c.any(*d),_addc(c,length,[c.inv(x) for x in d],1)[1])
    days=_sum(c,_addc(c,y0,m0)[0],d+[0]*(D-6))[0]
    return days,ok

def invert(c,days):
    """One-based days since 1601. Thermometer thresholds invert monotone starts."""
    A,O,N=c.all,c.any,c.inv
    years=range(LOW,HIGH+1)
    past=[tests(c,days,offset(y)+1) for y in range(LOW,HIGH+2)]
    bits=[A(a,N(b)) for a,b in zip(past,past[1:])]
    yy=lookup(c,bits,years,12)
    leap=O(*(hit for hit,y in zip(bits,years) if before(y+1)-before(y)==366))
    doy=_sum(c,days,lookup(c,bits,map(offset,years),D),1)[0][:10]
    prev=[c.threshold([(x,1<<j) for j,x in enumerate(doy)]+[(leap,-int(i>=2))],sum(LENS[:i])+1) for i in range(13)]
    months=[A(a,N(b)) for a,b in zip(prev,prev[1:])]
    mm=lookup(c,months,range(1,13),4)
    first=lookup(c,months,[sum(LENS[:i]) for i in range(12)],10)
    day=_sum(c,doy,_addc(c,first,[0]*10,A(leap,prev[2]))[0],1)[0][:6]
    return yy,mm,day,O(*bits)

def add(c,t,s,g):
    A,O,N=c.all,c.any,c.inv
    has=s.has
    opts,resolve=options(c,t)
    with c.phase('read'):
        old=lambda x:_delay(c,x)
        seen=lambda x:_sticky(c,x)
        L=t.is_
        def latest(enable,x):
            r=c.reg(len(x))
            _write(c,r,enable,x)
            return r
        def seq(x,n):
            out=[x]
            for i in range(n): out.append(old(out[-1]))
            return out
        # Numeric forms M/D/Y and Y-M-D. A separator marks each boundary.
        val=seq(t.value[:12],4)
        digit=seq(t.number,4)
        sep=seq(L('/','-','.'),3)
        year=lambda y:A(tests(c,y,LOW),N(tests(c,y,HIGH+1)))
        numeric=A(digit[0],sep[1],digit[2],sep[3],digit[4])
        iso=year(val[4])
        date1=c.pick(iso,val[4]+val[2][:4]+val[0][:6],val[0]+val[4][:4]+val[2][:6])
        malformed=c.mux(iso,O(*val[2][4:],*val[0][6:]),O(*val[4][4:],*val[2][6:]))
        mon=[L(m,m[:3]) for m in MONTHS]
        month=O(*mon)
        month_id=lookup(c,mon,range(1,13),4)
        prev_mon=latest(month,month_id)
        # Keep a short civil-date phrase until its final year is read.
        daynum=A(t.number,N(O(*val[0][5:])),O(*val[0]))
        daybits=latest(daynum,val[0][:6])
        recent=O(*seq(month,6)[1:])
        recday=O(*seq(daynum,6)[1:])
        ordinal_first=O(*seq(L('first'),5)[1:])
        ordinal_last=O(*seq(L('last','final'),5)[1:])
        textdate=A(t.number,year(val[0]),recent,O(recday,ordinal_first,ordinal_last))
        newyear=O(*seq(s.event('new year'),5)[1:])
        janone=A(t.number,newyear,year(val[0]))
        # Year anchors also allow an explicit first / last day of a month.
        textm=c.pick(janone,c.const(1,4),prev_mon)
        textd=c.pick(O(janone,ordinal_first),c.const(1,6),daybits)
        civil=A(N(opts),O(textdate,janone,A(numeric,N(malformed))))
        packet=c.pick(numeric,date1,val[0]+textm+textd)
        captured=seen(civil)
        too_many=seen(A(captured,civil))
        first=latest(A(civil,N(captured)),packet)
        second=latest(civil,packet)
        endmonth=seen(A(civil,ordinal_last,N(numeric)))
        # Capture date alternatives separately from dates in the problem.
        label=latest(A(old(L('(')),L(*'abcdefghijklmnop')),t.id)
        alternatives=[c.reg(38) for _ in range(16)]
        for row,src in zip(alternatives,[label+packet]+alternatives):
            _write(c,row,A(opts,O(numeric,textdate)),src)
        ask=L('what','which','find','give','calculate','determine','how','when','tell')
        asking=seen(ask)
        # Duration phrases are independent of digit tokens in the anchor itself.
        nums='zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split()
        words=[L(w) for w in nums]
        words[1]=O(words[1],L('a','an','next','last','previous','prior','another'))
        amount=old(c.pick(t.number,t.value[:16],lookup(c,words,range(len(words)),16)))
        unit=[L('day','days'),L('week','weeks'),L('hour','hours','hrs'),L('month','months'),L('year','years')]
        take=A(O(*unit),O(*amount),N(opts))
        delta=latest(take,amount+unit)
        delta_present=seen(take)
        # If a deictic phrase sets the reference, subtract its relative offset.
        ago=L('earlier','ago','before','prior','back','previous','last','yesterday','subtract','minus')
        ahead=L('later','after','next','hence','tomorrow','add','plus')
        forward=seen(A(ahead,N(opts)))
        reverse=seen(A(ago,N(opts),N(L('last')),N(L('yesterday'))))
        backward_unit=seen(A(old(L('last','previous','prior')),O(*unit)))
        yday=L('yesterday')
        tmr=L('tomorrow')
        ref=A(N(asking),N(captured),N(opts))
        ref_y=seen(A(yday,ref))
        ref_t=seen(A(tmr,ref))
        goal_y=seen(A(yday,N(ref),N(opts)))
        goal_t=seen(A(tmr,N(ref),N(opts)))
        ref2=seen(A(ref,O(s.event('day before yesterday'),s.event('day after tomorrow'))))
        goal2=seen(A(N(ref),O(s.event('day before yesterday'),s.event('day after tomorrow'))))
        dated=seen(A(N(opts),L('date','calendar','weekday','yesterday','tomorrow','today')))
        derive=seen(A(N(asking),N(opts),L('today','now'),captured))
        reference_shift=seen(A(N(asking),N(captured),take))
        queryshift=seen(A(asking,take))
    last=c.state(22)
    base=c.pick(captured,first,last)
    year0,month0,day0=base[:12],base[12:16],base[16:]
    begin,leap,yr_ok=year_column(c,year0)
    start,length,mo_ok=month_column(c,month0,leap)
    day0=c.pick(endmonth,length,day0)
    valid=A(yr_ok,mo_ok,O(*day0),_addc(c,length,[N(bit) for bit in day0],1)[1])
    anchor=_addc(c,_addc(c,begin,start)[0],day0+[0]*(D-6))[0]
    span,other_ok=ordinal(c,second)
    between=A(too_many,other_ok,has('how many days','days between','difference in days'))
    diff=_sum(c,span,anchor,1)[0]
    n=delta[:16]+[0]*(D-16)
    days,weeks,hours,months,years=delta[16:]
    hours24,remaining=_divmod(c,n,24)
    week=_sum(c,[0]*3+n[:-3],n,1)[0]
    duration=c.select([(days,n),(weeks,week),(hours,hours24)],D)
    direction=c.xor(O(reverse,backward_unit),A(reference_shift,N(queryshift),N(derive),has('ago','from today','from now')))
    shifted=_signed(c,duration,direction)
    # Month/year adjustment clamps at the last day of the target month.
    total=_addc(c,[0,0]+year0+[0]*7,[0]*3+year0+[0]*6)[0]
    total=_addc(c,total,month0+[0]*(D-4))[0]
    increment=c.select([(months,n),(years,_addc(c,[0]*2+n[:-2],[0]*3+n[:-3])[0])],D)
    z=_sum(c,_sum(c,total,increment,direction)[0],c.const(1,D),1)[0]
    y,r=_divmod(c,z,12)
    m=_addc(c,r,[0]*D,1)[0][:4]
    jan,leap2,good=year_column(c,y[:12])
    start2,len2,_=month_column(c,m,leap2)
    day=c.pick(_addc(c,len2,[N(bit) for bit in day0],1)[1],day0,len2)
    rebased=_addc(c,_addc(c,jan,start2)[0],day+[0]*(D-6))[0]
    result=_addc(c,c.pick(O(months,years),rebased,anchor),shifted)[0]
    for flag,twice,neg in [(goal_t,goal2,0),(goal_y,goal2,1),(ref_y,ref2,0),(ref_t,ref2,1)]:
        result=_sum(c,result,[A(flag,N(twice)),A(flag,twice)]+[0]*(D-2),neg)[0]
    yy,mm,dd,in_range=invert(c,result)
    month_name=c.select([(c.match(mm,i),t.code(name)) for i,name in enumerate(MONTHS,1)])
    wd=_divmod(c,result,7)[1]
    weekday=c.select([(c.match(wd,(i+1)%7),t.code(day)) for i,day in enumerate(DAYS)])
    exact=[c.same(row[16:],yy+mm+dd) for row in alternatives]
    selected=option(c,t,c.select(zip(graph.first(c,exact),[row[:16] for row in alternatives])))
    dow=has('weekday','day of the week','day of week','which day','what day')
    wantweekday=O(has('weekday','day of the week','day of week'),A(dow,N(has('date','day of the month','day of month'))))
    reuse=A(O(*last),N(has('monday/tuesday/wednesday/thursday/friday/saturday/sunday','how many','cost','hours in','total','how much')),O(dated,dow,A(delta_present,O(forward,reverse))))
    eligible=A(O(captured,reuse),O(asking,has('?'),forward,reverse),O(dated,dow,delta_present,between))
    usable=A(eligible,valid,in_range,N(too_many),N(A(hours,O(*remaining))),N(A(O(months,years),O(N(good),*y[12:]))))
    invalid=A(eligible,captured,N(valid),N(too_many))
    g.act(invalid,'invalid date')
    span_gate=g.act(A(between,valid),decimal(c,t,_signed(c,diff,diff[-1]),0),'days')
    label_day=resolve(weekday)
    name=g.either(O(*label_day),label_day,weekday)
    date=g.phrase(month_name,decimal(c,t,dd,0),',',decimal(c,t,yy,0))
    gate=g.act(usable,g.either(wantweekday,name,g.either(O(*selected),selected,date)))
    g.act(A(captured,valid,N(too_many),N(asking),N(has('?')),has('today is','the date is','remember','start date')),'i will use',date,'as the date.')
    c.write(last,c.pick(gate,yy+mm+dd,c.pick(A(valid,captured),year0+month0+day0,last)))
    witness.line(c,O(gate,span_gate),'Starting date (year month day)',year0+[0],month0+[0],day0+[0])
    witness.line(c,A(gate,O(*shifted)),'Day offset',shifted)
    witness.line(c,gate,'Calendar result',date,weekday)
    witness.line(c,invalid,'The given date is outside the calendar or has no such day.')

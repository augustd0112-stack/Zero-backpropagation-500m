"""Compiled rates and measurement relations.

A rate is an amount with a numerator unit, a denominator unit and an
optional denominator magnitude. Unit labels and role choices are latched
by the token scan. Only checked integer circuits evaluate the relations.
"""
import witness as ar


# Secondary calendar units only have exact conversion where the calendar
# is unambiguous. In particular no fixed number of days is assigned to a
# month or a year.
TIME = ('second seconds secs sec', 'minute minutes min mins',
        'hour hours hr hrs', 'day days night nights',
        'week weeks', 'month months', 'year years yr yrs')
FACTORS = ((1, 0, 60), (2, 1, 60), (2, 0, 3600), (3, 2, 24),
           (3, 1, 1440), (3, 0, 86400), (4, 3, 7), (4, 2, 168),
           (4, 1, 10080), (4, 0, 604800), (6, 5, 12))


def _units(E):
    c,L,gaps=E['c'],E['lex'],E['count']
    A,O,N=c.all,c.any,c.inv
    word=L.is_
    with c.phase('read'):
        lag=lambda k:ar._delay(c,k)
        remember=lambda k:ar._sticky(c,k)
        # The k-th interval lasts from number k until the next numeral.
        at=[A(gaps[k],N(gaps[k+1])) for k in range(6)]
        number=lag(L.number)
        second=lag(number)
        just=A(second,lag(word('full','more','extra','additional','other','working','consecutive','-','whole')))
        adjacent=O(number,just)
        series=[word(*names.split()) for names in TIME]
        adj=[0,0,word('hourly','mph','kph','kmh'),word('daily','nightly','everyday'),
             word('weekly'),word('monthly'),word('annually','yearly')]
        period=lag(word('a','an','per','every','each','/'))
        specified=lag(word('per','each','every','/'))
        q=E['seen_question']
        if_clause=c.bit()
        c.set(if_clause,A(N(word('how','what')),O(if_clause,A(q,word('if','when','assuming','given')))))
        body=O(N(q),if_clause)
        near=O(adjacent,second,lag(second),lag(lag(second)),lag(lag(lag(second))))
        def intervals(events):
            return [[remember(A(pos,sig)) for sig in events] for pos in at]
        unit=intervals([A(adjacent,signal) for signal in series])
        denominator=intervals([A(O(body,near),O(a,A(t,period,N(adjacent),
                                    O(specified,near)))) for a,t in zip(adj,series)])
        # The requested interval may be a singular implicit duration.
        within=lag(lag(word('in','during','over','for','after','throughout','within')))
        implicit=[remember(A(q,period,within,t)) for t in series]
        time_ask=[remember(A(q,t,lag(word('many','additional','more','fewer','less','total','in'))))
                  for t in series]
        per_ask=[remember(A(q,N(if_clause),O(a,A(t,period,N(within))))) for a,t in zip(adj,series)]
        frequency=intervals([A(number,word('times','sessions','trips','visits','rounds','shifts','laps','sets'))])
        cost=intervals([A(body,word('pay','pays','spent','spends','spend','spending','loses',
                               'fee','expenses','uses','eats','gives','donates','takes','wastes'))])
        repetition=remember(A(word('times'),L.t.is_('a','an','per','each','every','daily','weekly','monthly')))
        # A denominator following an explicit every/per pair differs from
        # an ordinary duration following "for". Keep that narrower signal.
        explicit=intervals([A(number,lag(specified),O(*series))])
        entry=intervals([A(number,word('feet','foot','miles','yards','metres','meters',
                                      'kilometers','kilometres','km','cm','pages','steps','laps'))])
    return unit,denominator,implicit,time_ask,per_ask,[f[0] for f in frequency],[f[0] for f in cost],repetition,[f[0] for f in explicit],[f[0] for f in entry]


def extend(E):
    c,s,Q,answer,rescue=[E[k] for k in 'c s Q answer rescue'.split()]
    O,A,N=c.any,c.all,c.inv
    has=s.has
    x,y,z,w,u,v=M=E['magnitudes']
    one,two,three,four,five,six=cards=[E[k] for k in 'one two three four five six'.split()]
    U,D,implicit,time_ask,per_ask,F,expense,freq,interval,road=_units(E)
    elapsed=[O(*r) for r in U]
    R=[O(*r) for r in D]
    rate=O(*R)
    same=lambda p,q:O(*(A(i,j) for i,j in zip(p,q)))
    query=O(E['query'],has('what distance','what amount','what rate','what average','what score',
                           'how often','what was','what would','what is','what will','what should'))
    clean=A(query,E['ordinary'],N(O(E['percentage'],*E['slash'])),
            N(has('median/ratio/ratios','years old','years ago','older/younger','what time',
                  'how many years ago','how long ago','how many years older','what day','what date',
                  'calendar','how old','than last','next number','square','area/volume/perimeter')))
    plain=A(clean,N(E['fraction_word']),N(E['verbal']),N(has('times as','times more','as many as','as much as')))
    ask_t=O(E['asks_time'],O(*time_ask),has('how many more/extra/additional/total hours/days/weeks/months/years/minutes/seconds',
                'how much time','how many seconds','number of hours/minutes/days','how many nights'))
    request=O(*per_ask,has('average speed','how fast','speed in','at what rate','what speed',
                            'how many per','what is the rate'))
    multiple=O(E['each_before'],freq,has('per','each','apiece','daily','weekly','monthly','annually','every'))
    delta=O(E['more'],has('than','difference','how much longer','how many more','how much further/farther'))
    goal=has('goal','wants','want','plans','planned','aims','target','must','needed','requires','needs','need','required','enough')
    remain=O(E['remain'],has('still','yet','rest of','left','to go','how many more'))
    subtract=O(remain,has('used','uses','pay','spent','spends','lost','sells','sold','removed','gave','away','consumes','eats','each lost'))
    profit=has('profit','net','savings','save','keep','left','difference','balance','have left')
    about=has('each way','both ways','round trip','and back')
    total=O(E['total'],has('in all','sum','in a single','over','combined','both','for the entire'))
    shared=has('combined','together','both','in total','altogether','in all','working together','combined rate')
    travel=O(*road,has('mph','kph','speed','travels','travel','driving','drives','walks','runs','rides','cycling','round trip',
                        'traveled','travelled','distance','kilometers','miles','how far'))
    money=E['cash']
    price=E['price']
    wage=has('earn/earns/earned/earning','salary/pay/makes/made/paid/wages/pays','charge/charges/charged')
    work=has('works','worked','work','job','jobs','shifts','schedules','reads','runs','each','machines','daily')
    avg=has('mean','average','averages','averaged')
    # Select a unit conversion once and perform the division last. This
    # allows e.g. 90 minutes at 38 per hour to yield exactly 57.
    def scales(src,dst):
        def factor(a,b):
            expansion=[(A(a[i],b[j]),c.const(k,32)) for i,j,k in FACTORS]
            # All triggers are disjoint when both units are unambiguous.
            return Q(c.select(expansion+[(N(O(*(h for h,_ in expansion))),c.const(1,32))],32))
        up= factor(src,dst)
        down=factor(dst,src)
        return up,down,A(N(c.ge(2,*src)),N(c.ge(2,*dst)),O(same(src,dst),
                       N(c.match(up.bits,1)),N(c.match(down.bits,1))))
    def convert(test, value, src,dst, divisor=None):
        up,down,ok=scales(src,dst)
        den=down if divisor is None else divisor*down
        answer(A(test,ok),value*up/den)
    def diff(a,b):
        return (a-b).pick((b-a).bad,b-a)
    def choose(s,p,q):
        return [c.mux(s,a,b) for a,b in zip(p,q)]
    def ceil(a,b):
        q,r,zero,bad=ar._divide(c,a.bits,b.bits)
        return type(x)(c,q,O(a.bad,b.bad,zero,bad))+Q([O(*r)]+[0]*31)
    xy=x*y
    yz=y*z
    zw=z*w
    xyz=xy*z
    wholetime=O(*elapsed)
    simple=A(plain,N(delta),N(has('left','rest','remaining','difference','other','minus','already','fewer','instead','still')))
    _schedules(E,locals())
    # A half-hour, or a decimal count of hours, represents an exact
    # rational duration. Clear the denominator only after forming the
    # product with the rate. The unit of a decimal follows the suffix.
    half=has('half an hour','half hour','half a day','half a minute','half a week','half a year')
    half_plus=has('and a half hours','and a half days','and a half minutes','and a half weeks','and a half years',
                  'hour and a half','day and a half','minute and a half','week and a half','year and a half')
    half_case=A(clean,N(E['verbal']),N(delta),N(ask_t),N(request),N(avg),rate)
    answer(A(half_case,half,one),x/Q(2))
    answer(A(half_case,half_plus,two),xy+x.pick(R[0],y)/Q(2))
    numeric=A(query,E['safe'],E['point'],O(E['tenth_digits'],E['hundredth_digits']),N(E['percentage']),
              N(E['fraction_word']),N(delta),N(request),N(avg),N(E['verbal']))
    # A thresholded wage has a base amount for regular hours and a
    # premium for excess hours. Only an explicit multiplier enables
    # a premium. No local wage rule is assumed.
    overtime=has('overtime','extra hours','beyond','in excess','hours over','hours above')
    limit=has('first','over','above','beyond','after','exceeding','more than','up to','in excess')
    premium=has('time and a half','time and half','time and one half','double time','twice','double','triple')
    mult=Q(6).pick(has('triple'),Q(4).pick(has('twice','double'),Q(3)))
    ordinary_wage=A(clean,price,three,overtime,premium,limit,N(ask_t),N(request),
                    c.ge(2,U[0][2],U[1][2],U[2][2]),N(c.ge(2,*money)))
    hourly=x.pick(money[0],y.pick(money[1],z))
    hours_a=y.pick(money[0],x)
    hours_b=y.pick(money[2],z)
    # Mark the threshold next to "first", "over", "after" etc.
    # A short shift below the threshold earns no premium.
    with c.phase('read'):
        L=E['lex']
        cue=ar._delay(c,L.is_('first','over','above','beyond','after','exceeding','than','to'))
        limits=[ar._sticky(c,A(cue,L.number,N(E['count'][i]),E['count'][i-1] if i else 1)) for i in range(4)]
    first_cap=O(limits[0],A(money[0],limits[1]))
    cap=hours_a.pick(first_cap,hours_b)
    worked=hours_b.pick(first_cap,hours_a)
    excess=worked-cap
    regular=worked.pick(excess.bad,cap)
    extra=Q(0).pick(excess.bad,excess)
    answer(A(ordinary_wage,O(*money),O(*limits)),hourly*(regular*Q(2)+extra*mult)/Q(2))
    # If the premium is specified as another hourly rate, attach that
    # rate to the excess alone. The two rates can flank a stated cap.
    thresholded=A(plain,four,overtime,limit,N(ask_t),N(request),money[0],money[2],U[1][2],U[3][2])
    answer(A(thresholded,limits[1]),x*w.pick((w-y).bad,y)+z*Q(0).pick((w-y).bad,w-y))
    shift=Q(10).pick(E['tenth_digits'],Q(100))
    start_dot=E['point_gap'][1]
    written_time=choose(start_dot,U[1],U[2])
    whole=x.pick(start_dot,y)
    part=y.pick(start_dot,z)
    measured=whole*shift+part
    decimal_rate=x.pick(N(start_dot),z)
    decimal_unit=choose(start_dot,D[2],D[0])
    convert(A(numeric,three,N(ask_t)),measured*decimal_rate,written_time,decimal_unit,shift)
    convert(A(numeric,two,ask_t),measured,U[1],time_ask,shift)
    # Recurrent session counts ("twice every week") and outward +
    # return legs imply a factor independent of output unit conversion.
    duplicate=has('twice a','twice each','twice per','twice every','twice daily/weekly/monthly',
                  'twice in a','twice an hour')
    loop=A(about,travel,N(has('total distance of','round trip of','there and back in')))
    twice=A(clean,N(E['fraction_word']),N(delta),N(avg),N(request),O(duplicate,loop))
    for count_card,amount in ((one,x),(two,xy),(three,xyz)):
        answer(A(twice,count_card,N(ask_t),O(rate,wholetime,F[0],F[1],about),N(O(*implicit))),amount*Q(2))
    convert(A(twice,one,R[0],N(ask_t)),x*Q(2),implicit,D[0])
    # Different units in a compound schedule telescope, e.g.
    # count/hour * hours/day * days/week. An implicit terminal period
    # has magnitude one and can therefore still select that product.
    asked_period=[O(a,b) for a,b in zip(implicit,per_ask)]
    nested0=A(R[0],R[1],same(D[0],U[1]))
    nested1=A(R[0],R[1],same(D[1],U[0]))
    nested=A(simple,two,O(nested0,nested1))
    outer=choose(nested0,D[1],D[0])
    inner=choose(nested0,U[0],U[1])
    convert(A(nested,N(ask_t)),xy,asked_period,outer)
    convert(A(nested,ask_t,same(outer,asked_period)),xy,inner,time_ask)
    # Rates per event and quantities of events per period.
    often=A(simple,two,rate,O(freq,F[0],F[1]),N(O(nested0,nested1)))
    active=choose(R[0],D[0],D[1])
    event_unit=choose(elapsed[0],U[0],U[1])
    convert(A(often,N(ask_t)),xy,asked_period,active)
    convert(A(often,ask_t,same(asked_period,active)),xy,event_unit,time_ask)
    # A sequence of recurring amounts can share a terminal period.
    # Distinguish two concurrent rates from a nested chain above.
    pair=A(simple,two,same(D[0],D[1]),N(ask_t),N(avg),N(O(nested0,nested1)),O(total,shared,profit))
    convert(pair,diff(x,y).pick(A(profit,expense[0]),x+y),asked_period,D[0])
    # An output rate and duration determine an amount, regardless of
    # surface order. A duration can itself be the requested output.
    a_rate=A(R[0],elapsed[1])
    b_rate=A(R[1],elapsed[0])
    two_rate=A(simple,two,c.xor(a_rate,b_rate),N(avg),N(O(*interval)))
    rate_units=choose(a_rate,D[0],D[1])
    time_units=choose(a_rate,U[1],U[0])
    product_units=choose(a_rate,U[0],U[1])
    by_time=A(two_rate,ask_t,O(*product_units))
    # If both source and output units are durations, apply a second
    # conversion to the requested unit (e.g. minutes/day -> hours).
    up,down,ok=scales(time_units,rate_units)
    bigger,smaller,supported=scales(product_units,time_ask)
    answer(A(by_time,ok,supported),xy*up*bigger/(down*smaller))
    answer(A(two_rate,N(ask_t),ok,N(request)),xy*up/down)
    # Unmarked singular "in a week", "in an hour", etc.
    convert(A(simple,one,R[0],N(ask_t)),x,asked_period,D[0])
    convert(A(simple,one,R[0],ask_t,same(U[0],time_ask)),x,asked_period,D[0])
    # Inverse of amount = rate * time, including a target unit.
    single_rate=c.xor(R[0],R[1])
    inverse=A(plain,two,single_rate,ask_t,N(O(*elapsed)),N(delta))
    quantity=y.pick(R[0],x)
    pace=x.pick(R[0],y)
    denom=choose(R[0],D[0],D[1])
    convert(inverse,quantity,denom,time_ask,pace)
    answer(A(inverse,N(O(*time_ask))),quantity/pace)
    # A requested rate applied to a known amount and a known duration.
    rate_ask=A(plain,two,request,c.xor(elapsed[0],elapsed[1]),N(rate),N(delta))
    elapsed_unit=choose(elapsed[0],U[0],U[1])
    duration=x.pick(elapsed[0],y)
    count=y.pick(elapsed[0],x)
    convert(rate_ask,count,per_ask,elapsed_unit,duration)
    answer(A(rate_ask,N(O(*per_ask))),count/duration)
    # A fixed increment per stage generates an arithmetic sequence. The
    # first observation is the value at stage 1. Pairing the two ends
    # of the series gives sum = stage_count * (first + last) / 2.
    steps=has('each day/week/month/year/hour/round','every day/week/month/year/hour/round',
              'per day/week/month/year/hour','each subsequent','each following','every subsequent',
              'than the previous','than the day/week/month before','than the prior')
    starts=has('first day/week/month/year/hour/round','started/starts/starting with','beginning with',
               'day/week/hour/month one','initially','the first','at first')
    downstep=has('fewer','decreases','decreased','less','decreasing','drops by','dropped by','loses')
    step=O(downstep,has('more','increases','increased','increasing','additional','add','adds','grows by'))
    stages=A(plain,three,steps,starts,step,N(ask_t),N(request),N(avg),
             O(elapsed[2],has('rounds','stages','levels','steps')),N(same(U[0],U[2])))
    last=x.plus((z-Q(1))*y,downstep)
    # A changing rate is a progression even when a comparison word
    # could also describe a fixed offset between two named quantities.
    start_series=len(E['selections'])
    answer(A(stages,has('last day/week/month/year/hour/round','final day/week/month/year/hour/round')),last)
    answer(A(stages,O(total,has('during','the first','throughout','altogether','combined'))),
           (x+last)*z/Q(2))
    _prioritize(E,start_series)
    # Two recurring amounts over a common span, or equivalent effort
    # when changing group size. The unit cost follows from the product
    # of the number of participants and their time, in either order.
    workers=has('people','employees','workers','machines','printers','pumps','helpers','painters','builders',
                'volunteers','gardeners','students','teams','devices','trucks','drivers','computers')
    effort=A(simple,three,workers,N(rate),N(avg),N(O(*money)),N(has('times','other','more','additional')),
             has('finish','complete','do the','same','take','takes','job','build','work','worked','working'))
    answer(A(effort,ask_t,c.xor(elapsed[0],elapsed[1]),N(elapsed[2])),xy/z)
    answer(A(effort,N(ask_t),c.xor(elapsed[0],elapsed[1]),elapsed[2],
             has('how many people/employees/workers/machines/printers/pumps/helpers/painters/builders/volunteers/teams')),xy/z)
    scaled=A(simple,five,workers,N(rate),N(request),N(avg),N(O(*money)),has('same','at this rate','can','takes','take'))
    answer(A(scaled,N(ask_t),elapsed[2],elapsed[4]),y*w*u/(x*z))
    answer(A(scaled,ask_t,elapsed[2],N(elapsed[4])),x*z*u/(y*w))
    # Proportional throughput. Infer count vs time from the query even
    # when the first clause puts the duration before the amount.
    consistent=has('same rate','same speed','at this rate','at that rate','constant','can','takes','take','able','for every','in','over')
    ratio=A(simple,three,consistent,N(avg),N(request),N(rate),c.xor(elapsed[0],elapsed[1]))
    convert(A(ratio,elapsed[2],N(ask_t),N(multiple)),count*z,U[2],elapsed_unit,duration)
    convert(A(ratio,N(elapsed[2]),ask_t),duration*z,elapsed_unit,time_ask,count)
    answer(A(ratio,N(elapsed[2]),ask_t,N(O(*time_ask))),duration*z/count)
    # Work per interval, e.g. 8 rows every 3 minutes for 2 hours.
    every=A(plain,three,N(delta),interval[1],elapsed[2],N(ask_t))
    convert(every,x*z,U[2],U[1],y)
    convert(A(plain,two,interval[1],N(ask_t),N(delta)),x,implicit,U[1],y)
    convert(A(plain,three,interval[1],ask_t,N(elapsed[2]),N(delta)),y*z,U[1],time_ask,x)
    answer(A(plain,three,interval[1],ask_t,N(elapsed[2]),N(delta),N(O(*time_ask))),y*z/x)
    # Shares of a common period. Aggregate concurrent rates before
    # multiplying by time. A recurring expense has negative direction.
    together=A(plain,three,R[0],R[1],elapsed[2],same(D[0],D[1]),N(ask_t),N(request))
    outgoing=O(A(profit,expense[0]),has('less per','fewer per','net','leaks','drains'))
    both=(x+y).pick(N(O(outgoing,delta)),diff(x,y))
    convert(together,both*z,U[2],D[0])
    dual=A(plain,three,R[0],R[1],N(elapsed[2]),N(R[2]),O(shared,has('opposite directions','same direction','apart','catch up')))
    net=diff(x,y).pick(has('same direction','catch up','overtake','leaks','drains'),x+y)
    answer(A(dual,ask_t),z/net)
    reverse=A(plain,three,R[1],R[2],N(elapsed[0]),ask_t,shared)
    answer(reverse,x/diff(y,z).pick(has('same direction','leaks','drains'),y+z))
    # A regular interruption changes the count of active intervals.
    # For a weekly schedule, missing days are subtracted after expansion.
    missed=has('missed','skipped','absent','off','vacation','rested','closed','except','sick','away')
    span=A(plain,three,missed,N(ask_t),N(request),N(delta))
    answer(A(span,D[0][3],U[1][4],U[2][3]),x*(y*Q(7)-z))
    answer(A(span,D[0][3],U[1][3],U[2][4]),x*(z*Q(7)-y))
    answer(A(span,D[2][3],U[0][4],U[1][3]),z*(x*Q(7)-y))
    # Combining two independently specified times for one common job
    # requires summing reciprocals, not the two completion times.
    together_work=A(plain,two,elapsed[0],elapsed[1],same(U[0],U[1]),ask_t,shared,
                    has('alone','by himself/herself','working together','work together','can finish/complete','same job'))
    answer(together_work,xy/(x+y))
    # Two legs of motion, earnings or consumption. Compute both products
    # separately. For an average speed, divide their sum by total time.
    d1=choose(a_rate,U[1],U[0])
    d2=choose(R[2],U[3],U[2])
    leg1=O(a_rate,b_rate)
    leg2=O(A(R[2],elapsed[3]),A(R[3],elapsed[2]))
    twolegs=A(plain,four,leg1,leg2,same(d1,d2),same(d1,rate_units),
              same(d2,choose(R[2],D[2],D[3])))
    elapsed_sum=y.pick(a_rate,x)+w.pick(R[2],z)
    answer(A(twolegs,avg,request),(xy+zw)/elapsed_sum)
    answer(A(twolegs,N(ask_t),N(request)),diff(xy,zw).pick(delta,xy+zw))
    # Two raw distances, two times.
    legs=A(plain,four,travel,road[0],elapsed[1],road[2],elapsed[3],N(rate))
    answer(A(legs,request),(x+z)/(y+w))
    answer(A(legs,N(request),N(ask_t),N(delta)),x+z)
    # A total and one measured segment determine the residual segment.
    residual=A(plain,three,remain,travel,N(request))
    answer(A(residual,leg1,N(elapsed[2]),N(ask_t)),diff(z,xy))
    answer(A(residual,R[1],elapsed[2],N(ask_t)),diff(x,yz))
    answer(A(residual,R[2],elapsed[1],N(ask_t)),diff(x,yz))
    answer(A(residual,road[0],road[1],R[2],ask_t),(x-y)/z)
    # Pure dimensional products over nested schedules. A separate count
    # (people, visits, batches, machines) is dimensionless when it names
    # the entity to which a per-unit amount applies.
    recurring=O(freq,has('twice a day/week/month','times per','times a','times each','times every','times daily/weekly'))
    chain01=O(A(R[0],R[1],same(D[0],U[1])),A(R[0],R[1],same(D[1],U[0])))
    chain12=O(A(R[1],R[2],same(D[1],U[2])),A(R[1],R[2],same(D[2],U[1])))
    chain02=O(A(R[0],R[2],same(D[0],U[2])),A(R[0],R[2],same(D[2],U[0])))
    chain=A(simple,three,N(request),O(A(chain01,elapsed[2]),A(chain02,elapsed[1]),A(chain12,elapsed[0])))
    # If the inner duration is in minutes but work is priced per
    # hour, account for that unit before permitting a plain product.
    chain_minutes=A(simple,three,N(ask_t),N(request),O(
        A(D[0][2],U[1][1],same(D[1],U[2])),
        A(D[2][2],U[0][1],same(D[0],U[1])),
        A(D[2][2],U[1][1],same(D[1],U[0]))))
    answer(chain_minutes,xyz/Q(60))
    answer(A(chain,N(ask_t),N(chain_minutes)),xyz)
    is_count=O(has('people','children','students','employees','machines','workers','friends','family','teams','books',
                      'times','trips','sessions','sets','orders','boxes','each','per person','a piece'),freq)
    times=A(simple,three,multiple,wholetime,N(c.ge(2,*money)),N(chain_minutes),O(recurring,is_count,work,A(price,wage)),
             N(avg),N(request),N(has('change','break','spent','plus','bonus','lost','how many more','already',
                                      'goals','goal','balance','starts','savings','another','first','second','instead','later')))
    # Session time multiplied by session frequency may be requested
    # in a different unit. Only the non-frequency duration is converted.
    convert(A(times,ask_t,recurring,F[1],same(D[1],U[2])),xyz,U[0],time_ask)
    convert(A(times,ask_t,recurring,F[0],same(D[0],U[2])),xyz,U[1],time_ask)
    convert(A(times,ask_t,recurring,F[0],same(D[0],U[1])),xyz,U[2],time_ask)
    answer(A(times,N(ask_t),recurring,c.ge(1,*elapsed)),xyz)
    answer(A(times,ask_t,recurring,O(same(U[0],time_ask),same(U[1],time_ask),same(U[2],time_ask))),xyz)
    answer(A(times,N(ask_t),c.ge(2,*elapsed),N(same(U[0],U[1])),N(same(U[1],U[2])),N(same(U[0],U[2]))),xyz)
    answer(A(times,N(ask_t),is_count,c.ge(1,*R),has('each','apiece','per person'),N(c.ge(2,*R))),xyz)
    rescue(A(times,N(ask_t)),xyz)
    longer=A(simple,four,wholetime,c.ge(2,*R),O(recurring,chain01,chain12,chain02),N(request),N(ask_t))
    answer(longer,xyz*w)
    # An explicit time penalty or skipped period changes participation,
    # not the magnitude of the rate.
    skip=has('missed','skipped','except','break','breaks','rest','stopped','pause','off','away','vacation','absent')
    answer(A(plain,three,skip,R[0],same(U[1],U[2]),N(ask_t)),x*(y-z))
    answer(A(plain,three,skip,R[0],U[1][2],U[2][1],N(ask_t)),x*(y*Q(60)-z)/Q(60))
    # Starting inventory, per-period changes and a remaining or desired
    # amount. Allow either order of time and rate.
    carry=A(plain,three,N(price),N(request),N(ask_t),N(recurring),N(avg),N(c.ge(2,*R)),
            N(c.ge(2,*elapsed)),N(has('than','each of','for each')))
    spend=O(expense[0],A(subtract,N(has('earns','earned','additional','added','saved','receives','receiving'))))
    answer(A(carry,N(elapsed[0]),N(R[0]),O(A(R[1],elapsed[2]),A(R[2],elapsed[1])),
             O(remain,goal,expense[0],has('now','already','starts','started','has','had','saves','savings'))),
             x.plus(yz,spend))
    answer(A(carry,leg1,N(elapsed[2]),N(R[2]),O(remain,expense[1],has('plus','bonus','additional','fee','extra'))),
           xy.plus(z,O(expense[1],remain)))
    # Invert a recurring change to solve goal = initial +/- rate * time.
    backwards=A(plain,three,N(price),ask_t,rate,N(wholetime),N(request),N(delta),O(goal,remain,has('already','saved','has','had')))
    answer(A(backwards,R[2]),diff(x,y)/z)
    answer(A(backwards,R[1]),diff(x,z)/y)
    answer(A(backwards,R[0]),diff(y,z)/x)
    # If the amount itself is the repeated unit, convert time after
    # composing the count with the per-event duration.
    two_events=A(simple,two,ask_t,c.xor(elapsed[0],elapsed[1]),N(rate),O(is_count,multiple,has('takes','lasts')))
    convert(two_events,xy,elapsed_unit,time_ask)
    answer(A(two_events,N(O(*time_ask))),xy)
    # Distinct events measured in hours and minutes, converted to a
    # requested common unit.
    answer(A(simple,two,U[0][2],U[1][1],time_ask[1],N(rate)),x*Q(60)+y)
    answer(A(simple,two,U[0][1],U[1][2],time_ask[1],N(rate)),y*Q(60)+x)
    # Two parallel schedules, including monetary and non-monetary rates.
    schedule=A(plain,four,multiple,wholetime,N(ask_t),N(request),O(same(U[0],U[2]),same(U[1],U[3])),
               O(shared,total,delta,has('and','also','then','different')))
    answer(schedule,diff(xy,zw).pick(delta,xy+zw))
    # Mean = sum / n. Include a missing observation, a changed average
    # after one more measurement, or a pair of disjoint subpopulations.
    unknown=has('need/needs/needed','missing','remaining','next','must/should','final','last','other','what score')
    weighted=A(plain,four,avg,N(rate),N(unknown),N(travel),O(shared,total,has('average of','overall','combined')),
               has('people/students/children/members','class/classes','groups','students','boys/girls','teams','subgroups'))
    answer(weighted,(xy+zw)/(x+z))
    old=A(plain,three,avg,N(travel),N(rate),N(ask_t),N(delta),N(unknown),has('another','new','one more','added','adds'))
    answer(old,(xy+z)/(x+Q(1)))
    raw=A(query,E['safe'],avg,N(rate),N(travel),N(E['percentage']),N(E['fraction_word']),N(E['point']),N(ask_t))
    with c.phase('read'):
        mean_first=ar._sticky(c,A(N(E['count'][0]),E['lex'].is_('mean','average','averaged','averages')))
    for i,card in enumerate(cards[2:],2):
        n=i-1
        declared=O(c.match(x.bits,n+1),c.match(x.bits,n))
        subtotal=E['all_totals'][i-1]-x
        explicit=has('test/tests/exams/exam/grades/scores','games','rounds','assignments')
        answer(A(raw,card,unknown,mean_first),x*Q(i+1)-(E['all_totals'][i]-x))
        answer(A(raw,card,unknown,declared,explicit),M[i]*Q(n+1)-subtotal)
    # A group with a known capacity is the divisor. Subtract partial
    # allocations before rounding up. "One" can name the container
    # even when it has arrived through the numeric token channel.
    load=has('fit','fits','seats','hold','holds','capacity','can carry','can take','can store','can contain','can seat',
             'maximum','can fit','can accommodate','at most','up to','seated','full','seats','seating')
    need=O(goal,has('minimum','at least','how many trips','how many vehicles','how many buses','how many boxes'))
    capacity=A(plain,load,N(rate),N(ask_t),N(price),N(travel),N(delta),need,N(avg))
    larger=x.pick((y-x).bad,y)
    smaller=y.pick((y-x).bad,x)
    article=has('in one','on one','inside one','for one','into one','per one','onto one','to one')
    answer(A(capacity,three,c.match(z.bits,1),article),ceil(larger,smaller))
    answer(A(capacity,three,c.match(x.bits,1),has('one','a single'),N(article)),ceil(z,y))
    answer(A(capacity,two,N(has('how many people','how many students','how many items','how many seats','how many passengers',
                               'how many can','in all','altogether'))),ceil(larger,smaller))
    answer(A(capacity,three,has('already','left','remaining','still','more','others')),ceil(x-y,z))
    answer(A(capacity,three,has('and','plus','also'),N(remain),N(elapsed[0]),N(elapsed[1]),N(elapsed[2])),
           ceil(x+y,z))
    # Lower priority proposals only fill unclaimed quantity readouts.
    rescue(A(plain,two,c.xor(elapsed[0],elapsed[1]),N(ask_t),N(request),N(delta),N(avg),
             O(work,price,travel),multiple),xy)
    rescue(A(plain,two,travel,ask_t,N(delta),N(wholetime)),larger/smaller)
    rescue(A(plain,three,travel,ask_t,R[2],road[0],road[1],N(delta)),(x+y)/z)
    rescue(A(plain,three,multiple,elapsed[2],N(request),N(ask_t),N(remain),N(delta),N(avg),N(E['division']),N(c.ge(2,*money))),xyz)



def _prioritize(E,start):
    """Explicit period matches take precedence over untyped products."""
    rows=E['selections']
    boundary=E['at6']
    rows[boundary:]=rows[start:]+rows[boundary:start]


def _schedules(E,r):
    """Cancel unit labels along a chain of time-indexed quantities.

    The permutation search is entirely at build time. One-hot wires choose
    which units appear in a common conversion block. This constrains cost
    even for chains with multiple plausible links.
    """
    from itertools import permutations,combinations
    c,s,Q,L,C=[E[k] for k in ('c','s','Q','lex','count')]
    U,D,R,F,timed,asked,implicit,perask,request,ask_t=[r[k] for k in
      'U D R F elapsed time_ask implicit per_ask request ask_t'.split()]
    A,O,N=c.all,c.any,c.inv
    h=s.has
    answer=E['answer']
    same,scales,ceil,diff=[r[k] for k in 'same scales ceil diff'.split()]
    x,y,z,w,u,v=E['magnitudes']
    xy,yz,zw,xyz=r['xy'],r['yz'],r['zw'],r['xyz']
    one,two,three,four,five,six=cards=r['cards']
    start=len(E['selections'])
    with c.phase('read'):
        q=E['seen_question']
        prev=ar._delay(c,L.number)
        def slots(words,when=1):
            sig=A(when,L.is_(*words.split()))
            return [ar._sticky(c,A(sig,N(C[i]),C[i-1] if i else 1)) for i in range(7)]
        stopped=slots('missed misses missing skipped skips absent away vacation sick closed cancelled canceled off break breaks rested rests rest pause pauses stops stopped stop unavailable')
        limit=slots('must goal goals needs need has holds starts initially started contains intends wants wants hopes')
        use=slots('spends spent uses used consumes consume consumed sells ate eats eat gives gives loses drains wastes wasted costs')
        plus=slots('adds deposits makes earns gets receives saves produces')
        session=slots('meetings sessions visits practices lessons walks trips rounds classes workouts batches deliveries runs shifts games shows sets matches loads trains',prev)
        weekend=slots('weekend weekends')
        weekday=slots('weekday weekdays')
        per=ar._delay(c,L.is_('every','each','per','a','an'))
        daytime=slots('day night morning afternoon evening',per)
        special=slots('fortnight fortnights')
        startday=ar._sticky(c,A(N(q),L.is_('every','each','per','everyday','daily','nightly')))
        # Keep a set, since days repeated in the question or the same
        # day mentioned twice do not describe two different weekdays.
        named=[ar._sticky(c,A(N(q),L.is_(name,name+'s'))) for name in
               'monday tuesday wednesday thursday friday saturday sunday'.split()]
        occurrence=ar._sticky(c,A(q,L.is_('times','days','visits','shifts','meetings','lessons','classes','sessions')))
    rate=O(*R)
    delta=r['delta']
    normally=A(r['plain'],N(r['avg']),N(h('time and a half','overtime','discount','tax','ratio','years old','each way','round trip','and back','doubles','triples','quadruples','halves','doubled','tripled','quadrupled','halved','grows by','grows to','increases','decreases')))
    direct=A(normally,N(delta),N(h('left','rest','remaining','difference','other','minus','already','fewer','instead','still','initially','originally',
                                  'both','together','another','another day','also','how many more','first','last','later','next','then')),
             N(c.ge(2,*E['cash'])),N(O(*stopped)),N(O(*r['interval'])))
    # One term j corresponds to amount M[j] per D[j]. Other terms i
    # with unit U[i] equal to D[j] can replace that unit. Enforce exact
    # links first, then paths requiring one or two conversions.
    # The only permissible cross-scale joins here are the fixed
    # hour/minute/second, week/day and year/month ratios.
    def convertible(a,b):
        return O(*(O(A(a[i],b[j]),A(a[j],b[i])) for i,j,k in FACTORS))
    def known(unit):
        return A(O(*unit),N(c.ge(2,*unit)))
    # A frequency (sessions/week) consumes an untyped per-session amount.
    # Durations and times are distinct if "3 times per day" follows an
    # interval described in minutes. A question can supply the last link.
    asks=[O(a,b) for a,b in zip(implicit,perask)]
    any_ask=O(*asks)
    freq=[O(F[i],session[i+1]) for i in range(6)]
    # Prefer a full path with exact joins. Each conversion description
    # is a tuple of gate, original output, source period and destination.
    paths=[[],[],[]]
    zero=[0]*7
    for n in range(1,5):
        for count in (n,n+1):
            if count>4:continue
            for p in permutations(range(count)):
                outer=U[p[n]] if n<count else asks
                j=p[0]
                origin=U[j]
                mask=[cards[count-1],known(outer),N(freq[j]),c.mux(ask_t,known(origin),N(timed[j]))]
                if n<count:mask.extend([N(R[p[n]]),N(any_ask)])
                links=[]
                for i in range(n):
                    a=p[i]
                    b=p[i+1] if i+1<n else None
                    denom=D[a]
                    if b is None:target=outer
                    else:target=U[b]
                    # "N minutes X times per week" or "N callers X
                    # visits daily" has an omitted event denominator.
                    event=A(freq[b],N(R[a])) if i==0 and b is not None else 0
                    mask.append(O(event,A(known(denom),known(target))))
                    links.append((O(event,same(denom,target)),target,denom))
                common=A(*mask)
                exact=[eq for eq,_,_ in links]
                near=[convertible(src,dst) for _,src,dst in links]
                for depth in range(3):
                    for edits in combinations(range(n),depth):
                        mask=A(common,*[near[i] if i in edits else exact[i] for i in range(n)])
                        scales_to_apply=[unit for k in edits for unit in links[k][1:]]
                        paths[depth].append((mask,origin,*scales_to_apply,*([zero]*(4-2*depth))))
    prior=0
    choices=[]
    for enabled,*labels in sum(paths,[]):
        fire=A(enabled,N(prior))
        prior=O(prior,enabled)
        choices.append((fire,*labels))
    out_unit,src,dst,src2,dst2=[c.select([(p[0],p[i]) for p in choices],7) for i in range(1,6)]
    gross=x.pick(one,xy.pick(two,xyz.pick(three,xyz*w)))
    up,down,ok=scales(src,dst)
    up2,down2,ok2=scales(src2,dst2)
    expand,shrink,bound=scales(out_unit,asked)
    total=gross*up*up2
    down=down*down2
    matched=A(direct,prior,O(ok,N(O(*src))),O(ok2,N(O(*src2))),N(O(*weekday,*weekend,*special)),
              N(h('every other','each other','next','twice','per person','per worker','per child')),
              N(c.ge(2,*named)),N(h('how many times','how many sessions','how many trips')))
    answer(A(matched,N(ask_t),N(h('speed','how fast','average','how many per'))),total/down)
    answer(A(matched,ask_t,bound),total*expand/(down*shrink))


    # Weekly calendars distinguish a weekend visit from work on each
    # weekend day. Named days are counted once via cardinality thresholds.
    basis=Q(c.select([(A(c.ge(i,*named),N(c.ge(i+1,*named))),c.const(i,32))
                      for i in range(1,8)],32))
    sat_sun=h('weekend day','weekend days','day of the weekend','day on the weekend','both days of the weekend','on weekends')
    weekend_days=Q(2).pick(sat_sun,Q(1))
    weekdays=O(*weekday,h('monday to friday','monday through friday'),A(h('working days','school days','workdays'),N(h('how many full workdays','how many workdays','how many working days','how many school days'))))
    weekends=O(*weekend)
    named_day=O(*named)
    named_recurs=A(named_day,O(startday,h('mondays/tuesdays/wednesdays/thursdays/fridays/saturdays/sundays','per week','each week','every week')),
                   N(h('to','through','until','between','except','excluding')))
    workweek=Q(5).pick(weekdays,weekend_days.pick(weekends,basis))
    perweek=O(named_recurs,weekdays,weekends)
    implicit_week=O(implicit[4],perask[4],h('in a week','one full week','per week','weekly','a week','in the week','over the week'))
    calendar=A(normally,perweek,N(delta),N(r['remain']),N(O(*stopped)),N(h('also','another','then','weeks ago','past week')))
    uniform=A(calendar,N(A(weekdays,weekends)))
    output_time=O(N(ask_t),same(U[0],asked))
    answer(A(uniform,one,implicit_week,N(U[0][4]),output_time),x*workweek)
    answer(A(uniform,one,U[0][4],O(occurrence,h('how many practices','how many sessions','how often','how many times','how many lessons'))),x*workweek)
    answer(A(uniform,two,c.xor(U[0][4],U[1][4]),output_time),xy*workweek)
    answer(A(uniform,two,N(ask_t),implicit_week,h('per','each'),N(O(*timed)),N(named_day),N(h('and'))),xy*workweek)
    pair=A(calendar,weekdays,weekends,output_time,N(occurrence),
           O(A(weekday[1],weekend[2]),A(weekday[2],weekend[1])))
    weekly=x.pick(weekday[1],y)*Q(5)+y.pick(weekday[1],x)*weekend_days
    answer(A(pair,two,implicit_week),weekly)
    answer(A(pair,three,U[2][4]),weekly*z)
    # Other common recurrence scales. Every other day is unambiguous
    # only for even time spans if no starting phase is given.
    active=A(normally,N(delta),N(r['remain']),N(ask_t),N(request),N(r['avg']),N(O(*stopped)))
    alternate=h('every other day','on alternate days','every second day','every other night')
    answer(A(active,alternate,two,U[1][4]),x*(y*Q(7)/Q(2)))
    answer(A(active,alternate,two,U[1][3]),x*(y/Q(2)))
    answer(A(active,alternate,two,U[0][4]),y*(x*Q(7)/Q(2)))
    answer(A(active,alternate,two,U[0][3]),y*(x/Q(2)))
    answer(A(active,one,D[0][3],special[1]),x*Q(14))
    answer(A(active,two,O(A(D[0][3],special[2]),A(D[1][3],special[1]))),xy*Q(14))
    morning=h('every morning','each morning','in the morning','a morning','mornings')
    evening=h('every evening','each evening','in the evening','every night','each night','evenings','and evening','and night')
    multiple=O(A(morning,evening),h('twice a day','twice daily','twice each day','twice per day','twice every day'))
    daily_loop=A(r['clean'],multiple,N(E['fraction_word']),N(ask_t),N(request),N(delta),N(O(*stopped)))
    answer(A(daily_loop,two,O(U[0][4],U[1][4])),xy*Q(14))
    answer(A(daily_loop,one,implicit_week),x*Q(14))
    answer(A(daily_loop,two,U[1][3]),xy*Q(2))
    answer(A(daily_loop,one,implicit[3]),x*Q(2))
    daily=O(D[0][3],daytime[0],daytime[1],morning,evening)
    answer(A(active,daily,N(multiple),two,U[1][4],N(perweek),N(alternate),N(occurrence)),xy*Q(7))
    # Quantities per person, per container, or per machine scale
    # independently of the duration. Require a named repeated unit.
    countable=h('plants','animals','workers','people','machines','robots','families','students','children','jobs','classrooms','teams','members','friends','pets','customers','adults','each','apiece','per person')
    scalar=A(direct,three,countable,N(ask_t),N(request),N(perweek),N(alternate),
             N(c.ge(2,*timed)),N(c.ge(2,*R)),N(h('how long','how often','how many days','same job','same work','balance','starts','start','has','had','combined','and')))
    week_product=O(A(U[2][4],O(D[0][3],D[1][3])),A(U[1][4],O(D[0][3],D[2][3])),A(U[0][4],O(D[2][3],D[1][3])))
    answer(A(scalar,week_product),xyz*Q(7))
    answer(A(scalar,O(*[D[k][5] for k in range(3)]),O(*[U[k][6] for k in range(3)])),xyz*Q(12))


    # Missing time can be deducted from the whole span or from each
    # copy of a repeating span. Test the denominator of the lost term.
    interruption=O(*stopped,h('stops','stop','unavailable','canceled','took off','did not work','skips','missing','takes off'))
    removed=A(normally,interruption,N(ask_t),N(request),rate,N(delta),N(h('overtime','pay','money','salary','income','hours of sleep')))
    answer(A(removed,three,daily,U[1][4],U[2][3],D[2][4]),xy*(Q(7)-z))
    answer(A(removed,three,daily,U[1][3],U[2][4],D[1][4]),x*(Q(7)-y)*z)
    cancelled=A(removed,four,R[0],R[1],same(D[0],U[1]))
    # X per hour, Y hours per day, Z days, W hours of downtime.
    answer(A(cancelled,same(D[1],U[2]),same(U[1],U[3])),x*(yz-w.pick(N(R[3]),z*w)))
    # X per hour, Y hours per day, Z hours off, W days.
    answer(A(cancelled,same(D[1],U[3]),same(U[1],U[2])),x*(y*w-z.pick(N(R[2]),zw)))
    # X per hour, Y hours per day, Z days per week, W weeks,
    # U days missed, possibly recurring.
    lost=A(removed,five,same(D[0],U[1]),same(D[1],U[2]),same(D[2],U[3]))
    answer(A(lost,same(U[2],U[4])),xy*(zw-u.pick(N(R[4]),u*w)))
    answer(A(lost,same(U[1],U[4])),x*(y*zw-u.pick(N(R[4]),u*w)))
    answer(A(lost,same(U[3],U[4])),xyz*(w-u))
    # Deduct a recurring lunch break in minutes from a span in hours.
    answer(A(removed,four,D[0][2],U[1][2],D[1][3],U[2][1],U[3][3]),x*w*(y*Q(60)-z)/Q(60))
    answer(A(removed,four,D[0][2],U[1][2],D[1][3],U[3][1],U[2][3],D[3][3]),x*z*(y*Q(60)-w)/Q(60))

    # A stock X changes at rate Y per interval, Z intervals per span,
    # W spans. Solving for W is the inverse of computing the balance.
    base=A(normally,N(r['avg']),N(request),N(perweek),N(interruption),
           N(c.ge(2,*E['cash'])),N(h('first day','last day','other day','hour and a half','per person')))
    starts=O(limit[0],h('has','had','start','starts','started','initially','already','began','begins','owns','originally','have'))
    target=O(r['goal'],h('to read','to do','to make','to print','to finish','to complete','to produce','to deliver','to travel'))
    need=O(r['goal'],h('minimum','at least','required','enough','take','takes','complete','finish','schedule'))
    decline=O(use[1],r['remain'],target)
    chain12=A(same(D[1],U[2]),R[2])
    chain23=A(same(D[2],U[3]),R[3])
    answer(A(base,four,N(ask_t),N(R[0]),N(timed[0]),starts,chain12,same(D[2],U[3]),
             O(r['remain'],target,use[1],plus[1],h('now','after'))),x.plus(yz*w,decline))
    inverse=A(base,O(ask_t,h('how many full workdays','how many workdays','how many working days','how many school days')),O(target,starts,need),N(timed[0]),N(R[0]))
    def in_requested(k):
        return O(same(D[k],asked),N(O(*asked)),A(h('workdays'),D[k][3]))
    answer(A(inverse,three,chain12,in_requested(2)),ceil(x,yz))
    answer(A(inverse,four,chain23,N(timed[1]),N(R[1]),in_requested(3)),ceil(diff(x,y),zw))
    answer(A(inverse,four,chain12,N(timed[3]),N(R[3]),in_requested(2)),ceil(diff(x,w),yz))
    answer(A(inverse,four,chain12,chain23,in_requested(3)),ceil(x,yz*w))
    # When the activity amount comes before the target capacity.
    answer(A(base,three,ask_t,need,same(D[0],U[1]),R[1],in_requested(1),N(timed[2]),N(R[2])),ceil(z,xy))
    # Resource target divided by worker count times productivity.
    work=A(base,three,ask_t,need,N(r['wholetime']),countable,N(delta),N(c.ge(2,*R)),
           N(h('already','left','remaining','saved','balance','another')))
    answer(A(work,R[1],in_requested(1),h('each','every','per person')),ceil(z,xy))
    answer(A(work,R[2],in_requested(2),h('each','every','per person')),ceil(x,yz))
    # Exact unit conversion on either leg of a trip. Normalize all
    # durations to minutes before reducing a weighted mean.
    mph=h('mph','miles per hour','kilometers per hour','km per hour','kph')
    journey=A(r['plain'],r['travel'],N(delta),N(r['remain']),N(O(*E['cash'])),
              N(h('ahead','opposite','apart','slower','faster','left','more than','less than')))
    average=O(r['avg'],request,h('average speed','how fast'))
    returning=h('returns','returned','return','out and back','each way','back','round trip','same distance')
    answer(A(journey,two,average,returning,D[0][2],D[1][2],N(O(*timed))),xy*Q(2)/(x+y))
    pure=A(journey,four,D[0][2],D[2][2],O(U[1][1],U[1][2]),O(U[3][1],U[3][2]))
    m1=(y*Q(60)).pick(U[1][2],y)
    m2=(w*Q(60)).pick(U[3][2],w)
    segment=x*m1+z*m2
    answer(A(pure,average),segment/(m1+m2))
    answer(A(pure,N(average),N(ask_t)),segment/Q(60))
    road=r['road']
    speedpairs=A(journey,four,average,mph,road[0],D[1][2],road[2],D[3][2],N(O(*timed)))
    answer(speedpairs,(x+z)*y*w/(x*w+z*y))
    raw=A(journey,four,average,road[0],road[2],O(U[1][1],U[1][2]),O(U[3][1],U[3][2]),N(O(R[0],R[2])))
    answer(raw,(x+z)*Q(60)/(m1+m2))
    answer(A(journey,five,average,road[0],road[3],U[1][2],U[2][2],U[4][2],
             h('break','rest','stopped','rests','rested','pause'),N(h('excluding','without'))),(x+w)/(y+z+u))
    duration=A(r['plain'],four,r['travel'],ask_t,N(request),N(delta),N(r['avg']),O(same(asked,U[0]),same(asked,U[1]),N(O(*asked))))
    answer(A(duration,U[0][2],D[1][2],road[2],D[3][2]),x+z/w)
    answer(A(duration,U[1][2],D[0][2],road[2],D[3][2]),y+z/w)
    _prioritize(E,start)




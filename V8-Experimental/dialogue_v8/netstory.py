"""Typed quantity graphs, ledger reduction and equation selection for story math.
All routines build static threshold circuits. This file is unused by chat.
"""
import witness as ar
import graph

UNITS={
'second':'second seconds sec secs',
'minute':'minute minutes min mins',
'hour':'hour hours hr hrs',
'day':'day days night nights',
'week':'week weeks',
'month':'month months',
'year':'years year yrs',
'distance':'mile miles kilometer kilometers km feet foot meters meter inches inch yards yard metres metre meters centimeters laps',
'weight':'pounds pound ounces ounce oz lb lbs kilograms kilogram grams gram kg tons ton',
'volume':'gallon gallons liters liter litres litre ml cups cup bottles buckets pints pint quarts quart',
'actor':'friends friend brothers sisters students student pupils kids children boys girls parents customers people workers family members employees clients guests women men adults families teachers players runners girls participants attendees visitors babies fans neighbors residents passengers volunteers',
'group':'rows boxes groups box group baskets piles containers cartons trays bags bundles sets trays crates racks packages packets shelves packs batches tables buses classes vans cars trips teams jars books plots pans pairs bins cases parties classrooms rooms loads stacks dozens sections clubs schools seats legs batches floors machines pages batches flights rounds groups packets boxes plates stacks',
'rate':'mph kph kmh hourly daily weekly monthly yearly annually',
}
LOSS="""sell sells sold selling consume consumes consumed used use uses using give gave gives
giving spent spends spend spending pay pays paid sent send sends left leaves lost lose
loses losing lend lent lends hand hands handed ate eats eat eating drinks drank drink
takes take took taken taking wasted wastes donates donated donating donate cuts cut get
rid discards threw throws thrown away expired removed removes killed broken breaks broke
made into returned returns tossed gone leave eaten missing damaged dropped completed
finished finishes read reads wrote out distribute distributes distributed"""
GAIN="""buys buy bought received receives gets receive got purchased purchases pick picks picked
found finds earned earns saved saves returns returned gained won collects collected added
adds adding made makes grew produces planted grows gathered brings brought delivered
arrives arrived join joined deposited puts put acquired harvests harvested"""
ACTORS='children friends kids students workers people adults players families girls boys customers parents employees guests passengers people'
CAPACITY='holds hold held fit fits can carry takes carries contain contains store stores fill fills capacity seats houses accommodates'
SCALE='each every apiece per individually'
TOTAL='altogether total combined together overall altogether'
DEFICIT='left leftover remain remaining remains need needs needed require required still rest short spare unused'
QUESTION='how what calculate determine find'
CHANGES='then afterward afterwards another additional next extra more'
def words(s):return tuple(dict.fromkeys(s.split()))

def read(E):
    c,t,L=E['c'],E['t'],E['lex']
    C=E['count']
    A,O,N=c.all,c.any,c.inv
    with c.phase('read'):
        end=L.is_('.','?','!',';')
        split=O(end,L.is_(',', 'then','but','and','while','although','after','before'))
        q=c.bit()
        c.set(q,O(L.is_('how','what'),A(q,N(O(end,L.is_('if','when','suppose','assuming','given'))))))
        at=[A(N(bit),C[i-1] if i else 1) for i,bit in enumerate(C)]
        prev=ar._delay(c,L.number)
        lexical=lambda w:L.is_(*words(w))
        def flag(test):
            return [ar._sticky(c,A(b,test)) for b in at]
        def body(s):return flag(A(N(q),lexical(s)))
        def asked(s):return ar._sticky(c,A(q,lexical(s)))
        def near(s):return flag(A(prev,lexical(s)))
        # The most recent event verb governs the following numeral.
        # A coordinator can extend an existing event, while a full stop
        # terminates it. State, transfer and production are disjoint roles.
        move=lexical('give gives gave giving handed passed sends sent donated donates give')
        plus=lexical(GAIN)
        minus=lexical(LOSS)
        stock=lexical('had has owns have started owns began contained holds owned contains holds contains held ordered wants needs were expected is are')
        incoming=ar._delay(c,move)
        role=c.reg(3)
        ar._write(c,role,O(end,L.number,plus,minus,stock),[minus,A(plus,N(minus)),A(stock,N(plus),N(minus))])
        loss=flag(A(role[0],L.number))
        gain=flag(A(role[1],L.number))
        state=flag(A(role[2],L.number))
        dates=flag(A(L.number,t.is_('am','pm','st','nd','rd','th')))
        passive=flag(A(N(q),O(prev,ar._delay(c,L.is_('were','are','got','was','been'))),
                 lexical('missing absent broken stolen lost ruined thrown left ate spent donated missing damaged eaten used wasted removed sold defective failed lost rotten taken sick spoiled dead bad missing')))
        implied=flag(A(N(q),lexical('remaining rest others rest remaining leftover remainder other')))
        clauses=flag(A(N(q),split))
        stop=flag(A(N(q),end))
        # Noun candidates are captured by token and inflectional root.
        noun=E['relations']['first']
        root=ar._delay(c,t.root) if hasattr(t,'root') else [0]*16
        nominal=c.pick(O(*root),root,L.id)
        ids=[c.reg(16) for _ in range(6)]
        for i,r in enumerate(ids):ar._write(c,r,A(at[i+1],prev,L.word,N(L.numeral)),nominal)
        tags={k:near(v) for k,v in UNITS.items()}
        over=body('for over in during throughout after across')
        rate=body(SCALE+' daily hourly weekly monthly yearly individually')
        cap=body(CAPACITY)
        hasof=body('of times with')
        pluslink=body('and also plus additional another more together including extra')
        div=body('divide divides divided distributed evenly equally among shared share split splits receive between')
        expended=body(LOSS)
        growing=body(GAIN)
        goal=body('goal target plans wants want needs need needed requires required must hopes decided order ordered preparing intends wants promised plans intended trying')
        known=body(TOTAL+' all sum')
        diff=body('fewer more higher cheaper older greater bigger smaller lower less shorter longer closer less younger than')
        first=body('first initially originally started start beginning')
        close=body('remaining left ended now finally after finished end last rest remainder')
        seq=body('another more additional other extra again also third second next later then after')
        duration=body('time hours minutes days weeks years months seconds')
        delta=asked('difference fewer further less more additional extra longer behind ahead farther cheaper shorter older younger change')
        remain=asked(DEFICIT)
        old=asked('originally initially started start first before begin beginning')
        overall=asked(TOTAL+' both all altogether')
        flagrate=asked('per every each apiece one single')
        howlong=asked('long days months weeks seconds minutes hours years nights')
        howfar=asked('far distance miles meters kilometers feet')
        howfast=asked('speed rate fast average mph')
        sought=asked('get buy bought collected donated sold give paid rode walk ran ate spent lost use used thrown spend earned receive donated gave earn received gave sold sell send donate lose eat buy collect')
        price=asked('money earn profit dollars cost income price dollars cash costs pay paid earn make makes made')
        splitask=asked('divide divided shared equally among evenly apiece')
        capacity=asked('fit need needs needed required minimum fewest least necessary require')
        groups=asked(UNITS['group']+' '+UNITS['actor'])
        more=asked('more fewer less shorter longer bigger')
        even=body('equally evenly equal identical')
        # Recognize the denominator unit of a rate even where the noun
        # has no explicit cardinality, e.g. "pages in one minute".
        bindword=ar._delay(c,lexical('a an per each every'))
        scale=flag(A(bindword,N(q),lexical('second minute hour day week night month year')))
        qnum=flag(A(q,L.number))
    return locals()

def extend(E):
    c,t,s,Q=E['c'],E['t'],E['s'],E['Q']
    A,O,N=c.all,c.any,c.inv
    h=s.has
    r=read(E)
    x,y,z,w,u,v=M=E['magnitudes']
    one,two,three,four,five,six=cards=[E[k] for k in 'one two three four five six'.split()]
    count=E['count']
    tags=r['tags']
    names=r['ids']
    def matches(a,b):return A(O(*a),c.same(a,b))
    def identical(i,j):
        return O(matches(names[i],names[j]),*(A(f[i+1],f[j+1]) for k,f in tags.items() if k not in ('actor','group','rate','weight','volume','distance')))
    def greater(a,b):return (b-a).bad
    def maximum(a,b):return a.pick(greater(a,b),b)
    def minimum(a,b):return b.pick(greater(a,b),a)
    def gap(a,b):return (a-b).pick(greater(a,b),b-a)
    def quotient(a,b):return maximum(a,b)/minimum(a,b)
    def upward(a,b):
        q,m,zero,bad=ar._divide(c,a.bits,b.bits)
        return type(a)(c,q,O(a.bad,b.bad,zero,bad))+Q([O(*m)]+[0]*31)
    def strong(m,a):E['answer'](A(active,m),a)
    def maybe(m,a):E['propose'](A(active,m),a)
    def backup(m,a):E['rescue'](A(active,m),a)
    timed=[O(*(tags[k][i] for k in ('year','month','week','day','hour','minute','second'))) for i in range(7)]
    containers=[O(tags['actor'][i],tags['group'][i]) for i in range(7)]
    ask_count=O(E['query'],h('what amount','what number','find the number','how high','how tall','what total','what should','how often'))
    surface=O(h('how many/much','how long/far/fast/high/tall/old','find the total','in all','what is/was/will/would/are','what s'),E['query'])
    symbolic=O(A(E['expr'],N(E['bad'])),h('=','*','+','/','%','^','<','>','divided by','minus','plus','negative/million/billion'))
    prohibit=O(h('color of','letters/characters/vowels/syllables/digits','how many times does the letter','sort','list of','different ways','possibilities','sequence','equation','prime numbers','in order','options','which of','perimeter','ratio','what time','what date','how many words in','what is the next','day of the week','clockwise','left of','right of','steps north','starting point','turned left','turn right','calendar','above the','line up','from left','remainder when','how many objects','equation','how many more times','how many times as','square root'),
               O(*r['dates']))
    narrative=A(s.count[11],count[1],N(count[6]),ask_count,surface,N(prohibit),N(symbolic),E['ordinary'])
    transfer=O(*r['loss'],*r['passive'],h('given away','gives away','sold','ate','discarded','eaten','ruined','lost','spent','using','leaves','used'))
    group=O(*r['rate'],*r['scale'],h('per','apiece','each','for every'))
    comparison=h('as many','as much','more than','fewer than','less than','older than','more expensive','times as','times the','times that','cheaper than','younger than')
    freq=O(h('times a','times per','times every','times each','times over','times in','times on','times during','times daily/weekly','times an','times for'),A(h('times'),N(comparison)))
    fractional=O(E['percentage'],E['fraction_word'],h('percent','twice','thrice','double','triple','doubled','tripled','halves','halved','quarters'))
    # Keep old two-party transfer and graph queries out of fallback.
    named=O(A(h('give/gives/gave/pass/passed/handed/sent'),h('how many/much did/does'),N(h('in all','still','now','together','left','at first','originally','more')),N(group),two),
            A(h('how many','how much'),h('before','ago'),h('older','younger')))
    fee=O(*E['cash'],h('cent/cents/money/dollars','price of','cost of'))
    changes_each=h('previous day/week/month/year','day/week/month/year before','previous term','each successive','each subsequent')
    active=A(narrative,N(O(fee,fractional,named,comparison,changes_each)),N(h('area/volume/width/radius/diameter/average/mean','how old')))
    query_id=s.after('how many/much','what number of',n=1,exclude='more fewer less remaining additional extra other total whole full different new')[0]
    sameask=[O(matches(query_id,a),matches(query_id,b)) for a,b in zip(r['noun'],E['relations']['second'])]
    qleft=O(r['remain'],h('still has/have','what is left','are there now','what remains','have now','what is the remainder'))
    qdiff=O(r['delta'],E['more'],h('difference between','less than','how much farther','how much further'))
    jointly=O(r['overall'],h('added together','combined','together','in all','in total','altogether','in the entire','sum of'))
    inverse=O(r['old'],h('did they/he/she start','to begin with','did they/he/she originally'))
    apart=O(r['splitask'],*r['even'],h('divide/divides/divided/split/distributes/distributed','shared equally','shared among','an equal number','same number of','equally','evenly'))
    qa=O(r['flagrate'],r['splitask'],h('in each','each receive','for one','each get'))
    short=O(h('to reach','to complete','left to','need/needs/required/still','goal','missing','short of','have to','ahead of'),r['capacity'])
    moving=O(*tags['rate'],h('speed','mph','miles per','distance','fast','how far','kilometers per','meters per','walks','traveled','drives','drove'))
    timeask=r['howlong']
    regular=O(*r['scale'],h('daily/weekly/yearly/monthly','each week/day/minute/hour/night','every week/day/minute/hour/night','per year/week/month/day/hour/minute/second'))
    objective=A(r['goal'][0],O(short,r['more']),N(jointly))
    partition=O(h('out of','from the','of which','of those','of them','of these','the remainder','the remaining','the others','the rest','left over','the other','how many are not','did not','how many were not','how many weren','how many other','how many were left','how many are left','how many fewer'),*r['implied'])
    xy=x*y
    yz=y*z
    zw=z*w
    xyz=xy*z
    ps=x+y
    delta=gap(x,y)
    pair=xy+zw
    debits=[0]*6
    credits=[0]*6
    for i in range(1,6):
        credits[i]=O(r['gain'][i],A(r['growing'][i],N(r['expended'][i])),E['gain'][i])
        inherit=A(debits[i-1],r['pluslink'][i],N(r['stop'][i]),N(r['state'][i]),N(credits[i]))
        debits[i]=O(r['loss'][i],r['passive'][i+1],inherit,A(r['expended'][i],N(credits[i]),N(r['state'][i])))
    # A count can either expand its local neighboring amount or pair
    # with a remote amount of the same unit. Match explicit unit pairs
    # before falling back to an unspecified multiplication order.


    # Match units across elapsed periods, then solve direct and inverse
    # proportions by multiplying before dividing. A matching pair is the
    # same dimension on opposite sides of a proportionality equation.
    same12=identical(0,1)
    same23=identical(1,2)
    same13=identical(0,2)
    same24=identical(1,3)
    same34=identical(2,3)
    incompatible=O(h('for the same job','same task','same work','same project','same amount','same distance','same load','same time'),
         A(timeask,O(containers[1],containers[2]),h('take','takes','to finish','workers','machines')),
         A(timeask,h('how many hours'),O(tags['minute'][1],tags['minute'][2])),
         A(timeask,h('how many minutes'),O(tags['hour'][1],tags['hour'][2])))
    transport=A(three,N(incompatible),c.xor(same13,same23),N(same12),N(transfer),N(inverse),N(jointly),
                O(h('at this rate','at the same rate','at that rate','same speed','at this speed','at this pace',
                    'same pace','if','in order to','how long will','how long would','how many days would','another',
                    'how many can','how many could'),r['qnum'][2]))
    strong(A(transport,same13,O(sameask[1],timeask,regular,r['qnum'][2])),yz/x)
    strong(A(transport,same23,O(sameask[0],timeask,regular,r['qnum'][2])),x*z/y)
    convert=A(three,N(incompatible),r['qnum'][2],N(O(jointly,qleft,qdiff,apart,inverse)),N(same12),N(transfer))
    strong(A(convert,timed[2],timed[3],same23,N(timed[1])),x*z/y)
    strong(A(convert,timed[1],timed[3],same13,N(timed[2])),y*z/x)
    more_time=A(three,N(incompatible),timeask,same13,timed[2],N(timed[3]),N(jointly),N(transfer),N(group))
    strong(A(more_time,r['more']),gap(x,z)*y/x)
    maybe(A(more_time,N(r['more'])),y*z/x)

    # A quantity filled/used at a repeating rate. With n periods
    # remaining, the net is initial plus deposits minus withdrawals.
    elapsed=O(*timed)
    notime=N(elapsed)
    r1,r2,r3,r4,r5=[O(r['rate'][i],r['scale'][i],r['cap'][i]) for i in range(1,6)]
    question_div=O(timeask,r['howfast'],qa)
    budget=O(qleft,qdiff,objective,partition)
    forward=A(N(inverse),N(question_div),N(apart))
    net=O(*debits,transfer)
    pertime=O(regular,group)
    firstpair=A(r1,N(r2),N(same12))
    lastpair=A(r3,N(r1),N(same23))
    strong(A(three,regular,timeask,same12,r3,N(timed[3]),O(qleft,qdiff,short,r['implied'][2])),upward(delta,z))
    strong(A(three,regular,timeask,same13,r2,N(timed[2]),O(qleft,qdiff,short)),upward(gap(x,z),y))
    strong(A(three,regular,timeask,same23,r1,N(timed[1]),O(qleft,qdiff,short)),upward(gap(y,z),x))
    strong(A(three,regular,forward,same12,timed[3],N(timed[1]),N(r1),r2,O(debits[1],credits[1],qleft,objective),N(jointly)),
           x.plus(yz,O(debits[1],qleft,objective)))
    strong(A(three,regular,forward,same13,timed[2],N(timed[1]),N(timed[3]),O(qleft,debits[2],credits[2],qdiff)),
           xy.plus(z,O(debits[2],qdiff,qleft)))
    strong(A(three,regular,same13,forward,timed[2],N(timed[1]),r3,N(r1),O(qleft,debits[2])),x-yz)
    bothrates=A(three,timed[3],N(timed[1]),regular,r1,r2,N(apart),N(question_div),N(inverse))
    strong(A(bothrates,O(same12,qdiff),O(jointly,qdiff)),ps.pick(N(qdiff),delta)*z)
    strong(A(bothrates,same12,N(jointly),O(debits[1],qleft)),delta*z)
    strong(A(four,same12,same13,regular,r2,r3,timed[4],O(qleft,debits[2]),N(timeask),N(r1)),x+(y-z)*w)
    leaves=O(qleft,h('per day','every day','each day'))
    # Mixtures of intervals converted into a single unit before adding
    # durations. Two segments can be asked for in minutes or hours.
    hour=tags['hour']
    mins=tags['minute']
    day=tags['day']
    week=tags['week']
    month=tags['month']
    year=tags['year']
    hours_to_minutes=x*Q(60)+y
    target_minutes=h('how many minutes','total minutes','in minutes')
    target_hours=h('how many hours','total hours','in hours')
    mixed=A(three,hour[1],mins[2],N(timed[3]),N(moving),O(group,jointly),N(qdiff))
    strong(A(mixed,target_minutes),hours_to_minutes*z)
    strong(A(mixed,target_hours),hours_to_minutes*z/Q(60))
    strong(A(four,hour[1],mins[2],hour[3],mins[4],target_minutes,O(jointly,qdiff)),gap(hours_to_minutes,z*Q(60)+w).pick(qdiff,hours_to_minutes+z*Q(60)+w))
    # Commuting two per-duration legs, including distance, rest and
    # different velocities on the return leg.
    velocity=h('miles per hour','km per hour','mph','kilometers per hour','miles an hour','per minute','per second')
    speedflags=tags['rate']
    remaining_distance=A(moving,three,O(r['howfar'],qleft,qdiff),velocity,N(timeask))
    strong(A(remaining_distance,timed[3],N(timed[1]),N(timed[2]),N(r1),O(qleft,objective)),gap(x,yz))
    strong(A(remaining_distance,timed[2],N(timed[1]),N(timed[3]),O(qleft,objective)),gap(xy,z))
    segment=A(four,moving,N(timeask),N(r['howfast']),N(apart))
    strong(A(segment,O(r1,speedflags[1]),timed[2],O(r3,speedflags[3]),timed[4],same24),gap(xy,zw).pick(qdiff,pair))
    strong(A(segment,r2,timed[1],r4,timed[3],same13),gap(xy,zw).pick(qdiff,pair))
    # Compute a pair of expansions and bind them to the query before
    # dropping a distractor. A directional transfer acts on the result,
    # not just the last amount in its text.
    p=r['rate']
    cap=r['cap']
    pairs=O(A(O(p[1],p[2],cap[1]),O(p[3],p[4],cap[3])),A(containers[1],containers[3]),A(containers[2],containers[4]),
            A(same13,same24,N(same12)),A(h('per','every','each'),O(same13,same24),N(c.ge(3,*timed))))
    both=A(four,pairs,N(inverse),N(question_div),N(apart),N(regular),N(moving))
    strong(A(both,qdiff),gap(xy,zw))
    strong(A(both,jointly,N(qdiff),N(qleft)),pair)
    strong(A(both,same13,containers[1],c.xor(sameask[1],sameask[3]),N(same24),N(qdiff),N(qleft)),xy.pick(sameask[1],zw))
    strong(A(both,same24,containers[2],c.xor(sameask[0],sameask[2]),N(same13),N(qdiff),N(qleft)),xy.pick(sameask[0],zw))
    strong(A(both,qleft,O(debits[2],debits[3],objective)),gap(xy,zw))
    # First divide into two sets, then multiply the two remaining
    # populations by their different rates. A single missing count is
    # determined by subtraction.
    split_groups=A(four,forward,partition,group,N(regular),N(moving))
    strong(A(split_groups,O(r['implied'][3],r['implied'][2]),same12,N(same23)),yz+(x-y)*w)
    strong(A(split_groups,r['implied'][3],same13,N(same12),r2),xy+(x-z)*w)
    strong(A(five,pairs,apart,r['div'][4],N(inverse)),pair/u)
    nested_stock=A(five,forward,O(qleft,objective),O(p[2],p[3]),O(p[4],p[5]),
                   O(containers[2],containers[3],same12,same13),N(regular))
    strong(nested_stock,x-yz-w*u)
    strong(A(five,pairs,forward,O(debits[4],credits[4]),N(r5),N(qdiff),N(timed[5]),N(nested_stock)),pair.plus(u,debits[4]))
    strong(A(six,pairs,forward,O(p[5],p[6],containers[5]),jointly),pair+u*v)
    # A wanted quantity with a known yield per group. Count all
    # completed groups and scale only the unrepeated part.
    unitcap=O(h('how many boxes/bags/groups/packets/packages/containers/buses/cars/teams/rows/trips/tables',
               'how many full','how many more boxes/bags','per box','per group','divide equally into'),r['groups'])
    rounding=O(r['capacity'],h('minimum','at least','in order to','need/needs/needed','necessary','requires','required'))
    unitask=A(unitcap,N(jointly),N(timeask),N(inverse),N(regular),N(moving))
    strong(A(two,unitask,rounding,O(cap[1],cap[2],h('fit','seats','at most','can hold','can fit'))),upward(maximum(x,y),minimum(x,y)))
    strong(A(three,unitask,group,same12,N(same23),O(transfer,objective,partition)),upward(delta,z).pick(rounding,delta/z))
    strong(A(three,rounding,group,same12,N(same23),jointly,unitcap,N(transfer)),upward(ps,z))
    strong(A(three,unitask,p[1],same13,N(same12),r['more']),upward(gap(x,z),y))
    # Small unit packets: an explicitly described dozen, time block,
    # pair of shoes, number of legs, wheels or faces per object.
    legs=h('how many legs','number of legs','how many feet')
    wheels=h('how many wheels','number of wheels','how many tires')
    polygons=h('how many sides','how many corners','total number of sides')
    traits=[
        ('horses horse goat goats cows cow dogs dog cats cat pig pigs sheep cattle elephant elephants lions rabbits rabbits buffaloes tigers zebras bears giraffes deer rabbits',4,legs),
        ('chickens chicks hens ducks roosters birds geese turkeys people kids children men boys girls humans students',2,legs),
        ('beetles flies ants insects grasshoppers bees',6,legs),('spiders',8,legs),
        ('cars vans wagons trucks',4,wheels),('bicycles motorcycles bikes scooters',2,wheels),('tricycles',3,wheels),
        ('triangles',3,polygons),('squares rectangles',4,polygons),('pentagons',5,polygons),('hexagons',6,polygons)]
    allcount=Q(0)
    accepts=[]
    for i,term in enumerate(M[:4]):
        cues=[A(flag,O(*(graph.lex(c,t,id_,words(text)) for id_ in [r['noun'][i],E['relations']['second'][i]])))
              for text,j,flag in traits]
        mult=Q(c.select([(hit,c.const(j,32)) for hit,(_,j,_) in zip(cues,traits)],32))
        allcount=allcount+term*mult
        accepts.append(O(*cues))
        strong(A(cards[i],*accepts,N(O(group,transfer,qdiff))),allcount)
    # Bounded ledgers for unseen objects. The matching ledger is
    # invariant to unrelated nouns. Another ledger records all transfers
    # and the complementary remainder. Propagate change direction only
    # across coordinated arguments of the same verb.
    book=A(notime,N(group),N(moving),N(apart),N(inverse),N(freq))
    remain=x
    take=Q(0)
    total=x
    sumdebit=Q(0)
    for i in range(1,6):
        amt=M[i]
        total=total+amt
        take=take+amt
        sumdebit=sumdebit+amt.pick(debits[i],Q(0))
        remain=remain.plus(amt,debits[i])
        if i<2:continue
        exact=A(cards[i],book)
        allterms=A(*(O(debits[j],credits[j]) for j in range(1,i+1)))
        complete=A(*[identical(0,j) for j in range(1,i+1)])
        strong(A(exact,allterms,N(qdiff),N(jointly),O(complete,qleft),N(r['sought'])),remain)
        strong(A(exact,complete,O(jointly,qleft),N(qdiff),N(inverse),N(transfer),N(partition)),total)
        strong(A(exact,partition,N(O(*credits[1:i+1])),N(jointly),N(r['sought']),N(qdiff),N(O(*r['gain'][1:i+1])),
                 O(r['implied'][i+1],h('the rest','the others','the remainder','did not','are not','were not','how many other'))),x-take)
        maybe(A(exact,O(transfer,qleft),N(qdiff),N(jointly),N(r['sought']),allterms),remain)
        maybe(A(exact,O(objective,qleft),N(jointly),N(transfer),N(r['sought']),N(O(*credits[1:i+1])),N(c.ge(2,*sameask))),x-take)
        maybe(A(exact,N(transfer),jointly,N(qdiff),N(c.ge(2,*sameask)),N(partition)),total)
        maybe(A(exact,complete,N(qdiff),N(partition),N(transfer)),total)
        backup(A(exact,transfer,r['sought'],N(qleft),N(qdiff),c.ge(2,*debits[1:i+1])),sumdebit)
    strong(A(three,book,r['known'][2],same12,qdiff,N(transfer)),gap(ps,z))
    # Repeated rates where period count is last may have a different
    # denominator than either preceding count.
    metrics=A(three,forward,N(inverse),N(moving),N(regular))
    strong(A(metrics,r3,same12,N(same23),O(jointly,qdiff),N(timed[1]),N(p[1]),N(h('handed','gave','keep','kept'))),ps.pick(N(qdiff),delta)*z)
    strong(A(metrics,r1,same23,N(same12),O(jointly,qdiff),N(timed[3]),N(p[3])),x*(y+z).pick(N(qdiff),gap(y,z)))
    strong(A(metrics,containers[1],p[2],p[3],O(transfer,r['passive'][3]),N(jointly)),x*(y-z))
    strong(A(metrics,containers[1],same13,transfer,N(same12),p[2],N(p[3]),N(qdiff)),(x-z)*y)
    # Set up proportions and residual counts, preserving the direction
    # of inverse questions about a starting amount or number of groups.
    strong(A(three,inverse,group,O(p[1],p[2]),O(qleft,r['close'][3]),N(regular)),xy+z)
    strong(A(three,inverse,group,p[3],N(p[1]),O(qleft,r['close'][1]),N(regular)),x+yz)
    maybe(A(three,O(qa,apart),N(regular),N(elapsed),r['div'][2],N(r1)),ps.pick(N(O(debits[1],qleft)),delta)/z)
    maybe(A(three,forward,containers[1],r2,O(transfer,qleft),r['loss'][2]),xy-z)
    maybe(A(three,forward,r3,O(qleft,qdiff,objective),N(r1),N(r['passive'][3])),gap(x,yz))
    maybe(A(three,forward,freq,N(O(qleft,qdiff,partition))),xyz)
    maybe(A(three,forward,N(O(qleft,qdiff,partition)),O(A(r1,r2),A(r2,r3)),N(same12),N(same23)),xyz)
    maybe(A(two,forward,N(O(qleft,qdiff,partition)),N(transfer),O(freq,A(group,N(same12))),N(jointly)),xy)


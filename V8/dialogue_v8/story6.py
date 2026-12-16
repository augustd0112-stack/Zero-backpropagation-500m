"""Compile V6's word-problem features and arithmetic hypotheses into threshold rows."""
import witness as ar

def numerals(c,t,L):
    """Repair thousands groups using one lookahead ID beyond the punctuation.
    Three digits are recognized by their spellings including leading zeroes.
    The expression parser has its own, unmodified input.
    """
    A,O,N=c.all,c.any,c.inv
    digits=ar._delay(c,t.number)
    triplets=[str(i).zfill(3) for i in range(1000)]
    for form in triplets:t.code(form)
    tri=O(*(c.match(t.nextid,t.lex[form]) for form in triplets))
    joins=A(digits,t.is_(','),tri)
    prev=c.reg(32)
    continued=ar._delay(c,ar._delay(c,joins))
    # (1024 - 16 - 8) * a + b. Carry across repeated groups.
    ext=prev+[0]*10
    shift=lambda k:[0]*k+ext[:-k]
    big=ar._sum(c,ar._sum(c,shift(10),shift(4),1)[0],shift(3),1)[0]
    result=ar._sum(c,big,L.value+[0]*10)[0]
    joined=result[:31]+[O(*result[31:])]
    L.value=c.pick(continued,joined,L.value)
    ar._write(c,prev,joins,L.value)
    # Suppress pronouns and narrative time markers, retain unit multipliers.
    start=ar._delay(c,t.first)
    boundary=ar._delay(c,L.is_('.','!','?',',',';'))
    noncount=A(L.is_('one'),O(t.is_('of','another','such'),A(O(start,boundary),
        t.is_('day','morning','night','evening','afternoon','weekend','time'))))
    # A distributive pronoun refers back to a count already supplied.
    proform=A(L.is_('one'),ar._delay(c,L.is_('each','every','another','remaining','other','extra')),
              t.is_('costs','cost','is','was','has','had','contains','holds','can','of','sells','gets','gives','for','at'))
    # An index identifying a document, room, or route is orthogonal
    # to a quantity in the body. Recognize only digit labels with a
    # clear noun or explicit number marker. Leave dates, durations,
    # sizes and the numeric expression parser unchanged.
    stamp=L.is_(*'part task chapter page diagram problem question example item figure exercise section case test worksheet version file ticket scenario experiment entry lesson step quiz reference sample table card class row group desk room suite shelf locker aisle grade station bus flight train route gate apartment building platform box lot jersey batch label code id serial model floor track lane team'.split())
    document=L.is_(*'task chapter diagram problem question example figure exercise section case test worksheet version file scenario experiment entry lesson step quiz reference sample label code id serial'.split())
    mark=L.is_('#','number','no',':')
    prev=lambda bit:ar._delay(c,bit)
    stamp0=prev(stamp)
    punct=t.is_('.',',',':',';','!','-')
    loc=A(stamp0,O(punct,t.is_('has','contains','is','costs','holds','there','and','can','sells','where','they','she','he','we','of','with','was','had','are','but','to','on','for','in','from')))
    tagged=A(digits,O(A(prev(document),punct),A(prev(mark),prev(stamp0)),loc,prev(L.is_('#'))))
    L.number=A(L.number,N(O(joins,noncount,proform,tagged)))

def extend(E):




    c,t,L,s,Q,D=[E[k] for k in ('c','t','lex','s','Q','relations')]
    A,O,N=c.all,c.any,c.inv
    M=E['magnitudes']
    x,y,z,w,u,v=M
    one,two,three,four,five,six=cards=[E[k] for k in 'one two three four five six'.split()]
    has=s.has
    with c.phase('read'):
        count=E['count']
        at=[A(N(bit),count[i-1] if i else 1) for i,bit in enumerate(count)]
        isq=c.bit()
        ask=L.is_('what','how')
        c.set(isq,O(ask,A(isq,N(L.is_('if','suppose','given','assuming','?')))))
        def flags(words,scope=1):
            fire=A(scope,L.is_(*dict.fromkeys(words.split())))
            return [ar._sticky(c,A(a,fire)) for a in at]
        def question(words):
            return ar._sticky(c,A(isq,L.is_(*dict.fromkeys(words.split()))))
        left=question('left leftover remains remain remaining rest still change leftwards unused unspent spare keeps keep saved')
        qsum=question('all together altogether total combined both overall collectively sum entire')
        qdiff=question('more less fewer extra difference farther longer greater additional faster shorter cheaper')
        qcost=question('money dollars cost costs price revenue earn earns earned make made pay paid spends spent spend profit profits save saved change cash charge income collect fee')
        qtime=question('days hours minutes seconds months years weeks long')
        qeach=question('each apiece per')
        qhow=question('many much')
        qgain=question('received earned earns make made gain gained receive collected saved save sell selling bought purchased spent used gave sold pay paid')
        qtail=question('last final third second other rest remaining others else')
        qorig=question('originally start first started initially begin before beginning original')
        prefer_large=question('larger bigger longest most eldest older higher more oldest greater longest largest')
        prefer_small=question('smaller fewer younger lower youngest smallest least shorter less')
        previous=ar._delay(c,L.number)
        # Verbs and prepositions refer to their own argument, with separate
        # postposed predicates for passive voice.
        outflow=flags('lost loses spend spent spends gave gives give giving used uses ate eats paid pays pay deducted donates donated donate handed sent sends lent sold sells sell took takes removed thrown threw wasted cost costs costing keeping kept keeps consumed borrowed subtracted left leaves lose shared burned drives drove walked walks ran completed read drank drinks',N(isq))
        acquire=flags('get gets got receives receive received earns earn earned adds added add saves save saved brought finds find found wins won made makes brings collect collected collects gains gained joined bought buys purchases purchased deposited delivered returned put',N(isq))
        negative=flags('fewer less smaller shorter cheaper younger lower below lighter slower',N(isq))
        comparative=flags('more extra taller longer older higher heavier larger faster greater bigger additional',N(isq))
        relative=flags('than compared',N(isq))
        per=flags('per each every apiece daily weekly hourly annually yearly monthly',N(isq))
        part=flags('rest remaining remainder leftover remains left others other latter balance half',N(isq))
        known_sum=flags('all total together altogether overall combined both sum',N(isq))
        pack=flags('boxes packs bags baskets packages piles crates bins jars bunches tubes trays groups sets stacks rows batches cases bundles tubs kits packets cans bottles collections pairs cartons containers',N(isq))
        goal=flags('want wants need needs needed must requires required goal plan plans target total costs price decided intends supposed ordered expected cost expects',N(isq))
        bundle=flags('of holds contain contains holding with containing',N(isq))
        split=flags('split equally evenly divide shared share distributed divided among between distribute',N(isq))
        earning=flags('sold sell sells selling makes make made earns earn earned receives received gets got saved revenue income profit profits charges charged',N(isq))
        itemcost=flags('buy buys bought purchased purchase purchases paid spend spent pays pay spends costing worth price cost costs',N(isq))
        time=flags('hours hour minutes minute week weeks year years month months seconds days day nights night',previous)
        adj_times=flags('times fold',previous)
        age=flags('years year',previous)
        eq=flags('twice doubles doubled double thrice triples tripled triple',N(isq))
        plural=flags('together combined altogether',N(isq))
        literal_price=flags('dollars dollar bucks euros euro pounds pound cents cent',previous)
        money=[O(E['money'][i],literal_price[i+1]) for i in range(6)]
        frac_words=flags('half quarter third halves quarters thirds fourth fourths')
        under=flags('in into for over among between',N(isq))
        dots=flags('.',A(previous,t.number))
        # Alternative role for multiplication markers, exact cents and decimals.
        tens=flags(' '.join(str(k) for k in range(10)),ar._delay(c,L.is_('.')))
        cents=flags('cent cents',previous)
        three_places=ar._sticky(c,A(previous,L.is_('.'),t.number,N(t.is_(*(str(k).zfill(2) for k in range(100)),*(str(k) for k in range(10))))))
        # Bind an indirect object and a comparison antecedent to their
        # own names. Do not let fallback arithmetic hide an actor query.
        recipient_word=c.reg(16)
        send=L.is_('gave','give','gives','sent','send','sends','hands','handed','passes','passed','donates','donated','gives')
        transfer=ar._sticky(c,send)
        ar._write(c,recipient_word,A(N(isq),L.word,N(L.numeral),
                    ar._delay(c,O(send,A(transfer,L.is_('to'))))),L.id)
        anchor=c.reg(16)
        ar._write(c,anchor,A(N(count[0]),L.word,N(L.numeral),t.is_('has','owns','had','bought','sold',
                    'earned','scored','collected','made','weighs','is','received','got','found','saved','keeps')),L.id)
        question_count=[ar._sticky(c,A(isq,a,L.number)) for a in at]
    query=O(E['query'],A(qhow,has('how')),has('what fraction','determine the number','how high','how large','how expensive'))
    # Protect lists, literal arithmetic, other symbolic tasks, proper negatives
    # and queries about word/letter positions, instead of returning a guess.
    exclude=has('what date','what day','what time','on what','sort','alphabetical','median','mode','distinct letters',
           'letters in','characters in','list of','sequence','options','how many times does the',
           'objects are there','objects do i have','word count','count the words','what color','birthday',
           'which of','ordered from','digits','is divisible','prime numbers','probability','odds','binary',
           'what number comes','equation','variable','how many paths','number line','terms','coordinate',
           'calculate the sum of','pattern','how many steps','clockwise','degrees','turn left','turn right')
    query_name=s.after('does/did/do','will','can','would','could','has',n=1)[0]
    named_recipient=A(transfer,O(*recipient_word),c.same(recipient_word,query_name),N(O(qsum,left,qdiff)))
    symbolic=A(E['expr'],N(E['bad']))
    permitted=A(query,N(named_recipient),N(symbolic),N(E['overflow']),N(count[6]),N(exclude),N(has('million/billion','negative','=','+','*','<','>')))
    intact=A(permitted,N(E['numeric_separator']),N(E['percentage']),N(has('percent/percentage','ratio','average/mean','/')))
    normal=A(intact,N(O(*frac_words)),N(has('area/perimeter/volume/radius','square root','how many times')))
    plain=A(normal,N(O(*eq,*adj_times)))
    def solve(mask,amt):E['answer'](A(normal,mask),amt)
    def soft(mask,amt):E['rescue'](A(normal,mask),amt)
    def diff(a,b):
        sub=a-b
        return (b-a).pick(sub.bad,sub)
    def larger(a,b):return a.pick((b-a).bad,b)
    def smaller(a,b):return b.pick((b-a).bad,a)
    def ratio(a,b):return larger(a,b)/smaller(a,b)
    def ceil(a,b):
        q,r,f,h=ar._divide(c,a.bits,b.bits)
        return type(a)(c,q,O(f,h,a.bad,b.bad))+Q([O(*r)]+[0]*31)
    def identity(a,b):return A(O(*a),c.same(a,b))
    same=[identity(D['first'][i],D['first'][i+1]) for i in range(5)]
    united=O(qsum,has('altogether','in total','total number','combined','together','in all','between them','they have','they own','did they','both of them','sum of'))
    rem=O(left,has('left over','remain/remains/remaining/remainder','still need/needs/needed','yet to','rest of','how many more','short of','away from','still have','still has','how much change','more does','to reach','short','missing'))
    compare=O(qdiff,E['more'],has('difference between','compared to','more than','less than','fewer than'))
    fee=O(*money)
    rate=O(*per,has('a week/day/month/year/minute/second/night','an hour','every','for each','per','apiece'))
    div=O(*split,has('equally/evenly/distribute/divided','split between/among','shared among','split into'))
    annual=has('per year/month/day/week','a year/day/month/week','hours a','an hour','daily/weekly/monthly/yearly/hourly/annually')
    # Reuse each partial product, sum and difference across interpretations.
    xy=x*y
    yz=y*z
    zw=z*w
    ps=x+y
    delta=diff(x,y)
    total3=ps+z
    triple=xy*z
    gap=diff(xy,z)
    tailgap=diff(x,yz)
    pairs=xy+zw
    pairs_gap=diff(xy,zw)
    paid=has('spent/pay/paid/costs/cost/spend/pays/price/payment/bought/buys/buy/purchase/purchased','charges')
    profit=has('profit/profits/profited','net income','net earnings','after expenses','how much did he/she lose','more money')
    goal_short=O(A(O(goal[0],goal[1]),O(rem,qdiff)),has('in order to','needs to','how much longer','to afford','left to','still needs','more money','how far away'))
    # Each family only generates weights. Conditions here are input wires.


    # Currency values. Reduce one decimal suffix to hundredths and select
    # the other operand by position. A decimal's zero prefix is significant.
    dec=A(permitted,N(E['percentage']),O(*dots),N(c.ge(2,*dots)),N(three_places),
          N(has('half','/','ratio')),O(fee,rate,has('dollar/dollars','cost/costs/pay/price')))
    decval=[]
    for i in range(4):
        decval.append(M[i]*Q(100)+(M[i+1]*Q(10)).pick(tens[i+1],M[i+1]))
    mon=E['monetary']
    mon(A(dec,three,dots[1],N(rem),N(qeach)),decval[0]*z)
    mon(A(dec,three,dots[2],N(rem),N(qeach)),x*decval[1])
    mon(A(dec,three,dots[1],qeach,N(rate)),decval[0]/z)
    mon(A(dec,three,dots[2],qeach,N(rate)),decval[1]/x)
    mon(A(dec,four,dots[3],money[0],O(rem,paid),money[2]),x*Q(100)-y*decval[2])
    mon(A(dec,four,dots[1],money[0],money[3],rem),w*Q(100)-decval[0]*z)
    mon(A(dec,four,dots[2],money[1],N(money[0]),money[3],rem),w*Q(100)-x*decval[1])
    mon(A(dec,four,dots[2],money[0],money[1],rem),x*Q(100)-decval[1]*w)
    for i in range(3):
        a0,b0=[a for j,a in enumerate(M[:4]) if j not in (i,i+1)]
        mon(A(dec,four,dots[i+1],N(rem),N(O(*money[:i],*money[i+2:])),rate),decval[i]*a0*b0)
    mon(A(dec,five,dots[2],money[1],money[4],N(rem)),x*decval[1]+zw*Q(100))
    mon(A(dec,five,dots[4],money[1],money[3],N(rem)),xy*Q(100)+z*decval[3])
    mon(A(dec,five,dots[1],money[0],money[2],N(rem)),decval[0]*w+z*u*Q(100))
    # Paired receipts where both prices have cents.
    both_dec=A(permitted,six,dots[2],dots[5],money[1],money[4],N(three_places),N(E['percentage']))
    unit2=w*Q(100)+(u*Q(10)).pick(tens[4],u)
    unit3=u*Q(100)+(v*Q(10)).pick(tens[5],v)
    mon(both_dec,x*decval[1]+w*unit3)
    mon(A(permitted,six,dots[1],dots[4],money[0],money[3],N(three_places),N(E['percentage'])),decval[0]*z+unit2*v)

    # Comparative relations. Compose directed updates before choosing
    # whether the question asks for one entity, their difference or sum.
    cmp=[A(relative[i],O(negative[i],comparative[i])) for i in range(7)]
    multiple=O(*eq,*adj_times)
    qtysum=O(qsum,has('how many/much do they','how many/much did they','in all','altogether',
                       'together','combined','both of them','total number','total amount'))
    timeago=has('ago','from now','years later','years older','years younger','in the future')
    age_ask=has('how old','what age','age of','ages of')
    future=has('will','from now','later','in the future','will be','will he/she/they','turns')
    ago=has('ago','before','earlier')
    offset12=x.plus(y,negative[2])
    shared_ref=O(identity(anchor,D['compare'][3]),identity(D['compare'][2],D['compare'][3]))
    nextvalue=x.pick(shared_ref,offset12).plus(z,negative[3])
    solve(A(three,plain,cmp[2],cmp[3],N(qdiff)),(x+offset12+nextvalue).pick(qtysum,nextvalue))
    solve(A(three,plain,age_ask,cmp[2],timeago,age[3],O(future,ago)),offset12.plus(z,ago))
    solve(A(two,plain,age_ask,ago,N(has('than'))),x.plus(y,N(future)))
    # The ratio equation a=k*b and a+b=T determines b. Unit and
    # grammatical cues decide which component is requested.
    twice=O(*E['twice'])
    verbal=O(twice,*E['triple'])
    factor=Q(2).pick(twice,Q(3))
    k=y.pick(adj_times[2],x).pick(N(verbal),factor)
    base=x.pick(O(verbal,adj_times[2]),y)
    proportional=has('as many','as much','as old','as long','as large','as heavy','times the number',
                     'times the amount','times more','times that','twice','double','triple')
    collective=O(*plural,known_sum[0],known_sum[1],has('in all','in total','between them','sum of'))
    locate=O(prefer_small,has('the smaller','the younger','the shorter','the cheaper'))
    share=base/(Q(1)+k)
    solve(A(O(A(one,verbal),A(two,N(verbal))),multiple,proportional,collective,
        N(qsum),O(locate,prefer_large)),share.pick(locate,base-share))
    # Time-frequency 'times a day' counts as a rate, not a comparison.
    rep=A(proportional,N(annual),N(div))
    twice_mid=O(eq[1],eq[2])
    multiplier=x*factor
    verbal2=A(two,verbal,rep,N(O(*adj_times)))
    solve(A(verbal2,twice_mid,cmp[2],eq[2]),
          (x+offset12+offset12*factor).pick(qtysum,offset12*factor))
    reference=identity(anchor,D['compare'][2])
    after=x.pick(reference,multiplier).plus(y,negative[2])
    solve(A(verbal2,eq[1],cmp[2]),(x+multiplier+after).pick(qtysum,after))
    solve(A(verbal2,eq[2],N(cmp[2]),qtysum,N(rate),N(fee),N(timeago)),x+y+y*factor)
    solve(A(verbal2,eq[1],qtysum,N(cmp[2]),N(timeago),N(fee),N(rate),N(negative[2])),x+multiplier+y)
    solve(A(verbal2,timeago,age_ask,eq[1]),multiplier.plus(y,ago))
    # Multiple groups with a common base or a succession of factors.
    chain=A(three,rep,N(verbal))
    nextscaled=x.pick(shared_ref,xy).plus(z,negative[3])
    solve(A(chain,adj_times[2],cmp[3]),(x+xy+nextscaled).pick(qtysum,nextscaled))
    solve(A(chain,adj_times[3],cmp[2]),(x+offset12+offset12*z).pick(qtysum,offset12*z))
    solve(A(chain,adj_times[2],adj_times[3]),(x+xy+triple).pick(qtysum,triple))
    solve(A(chain,adj_times[2],N(cmp[3]),N(adj_times[3]),qtysum,N(rate),N(fee),N(outflow[2])),x+xy+z)
    solve(A(chain,adj_times[3],N(cmp[2]),N(adj_times[2]),qtysum,N(rate),N(fee)),x+y+yz)
    solve(A(two,plain,cmp[2],qtysum,N(qdiff),N(qorig),N(has('total of','combined total','between them','in all','together they','are there in total'))),x+offset12)
    solve(A(two,plain,cmp[1],qtysum,N(qdiff),N(qorig),N(has('total of','combined total','between them','in all','together they','are there in total'))),y+y.plus(x,negative[1]))
    solve(A(three,plain,cmp[2],O(left,acquire[2],outflow[2]),N(fee),N(rate),N(qdiff),N(qtysum)),offset12.plus(z,outflow[2]))
    solve(A(three,plain,cmp[2],qtysum,N(fee),N(rate),N(qdiff),N(outflow[2])),x+offset12+z)
    solve(A(three,plain,cmp[3],qtysum,N(fee),N(rate),N(qdiff),N(outflow[2])),x+y+y.plus(z,negative[3]))
    # Changing a baseline by a multiple and solving inverse constraints.
    mshape=A(three,O(*adj_times),N(verbal),N(rep))
    solve(A(mshape,adj_times[2],O(rate,annual,fee),N(rem),N(qdiff),N(outflow[2])),triple)
    solve(A(mshape,adj_times[3],O(rate,annual,fee),N(rem),N(qdiff)),triple)
    soft(A(three,rep,adj_times[1],N(verbal)),xy.plus(z,outflow[2]))
    soft(A(two,verbal,O(rate,fee),N(rem),N(qdiff)),xy*factor)
    soft(A(two,verbal),multiplier.plus(y,O(left,outflow[1],negative[2])))
    soft(A(three,adj_times[2],O(rem,qdiff,outflow[2])),gap)
    soft(A(three,adj_times[3],O(rem,qdiff,outflow[1])),tailgap)
    soft(A(three,multiple,N(verbal)),triple)
    soft(A(three,verbal,eq[1]),(multiplier+y).plus(z,outflow[2]))
    soft(A(four,multiple,N(verbal),O(annual,rate)),triple*w)


    # Cash roles are independent of grammatical order. C is a price or
    # currency amount, N is a count. A per-item price and a flat charge
    # must be kept distinct before joining receipt lines.
    def mask(shape):
        return A(*[money[i] if k=='C' else N(money[i]) for i,k in enumerate(shape)])
    balance=O(left,qdiff,goal_short,profit,has('left over','money left','how much change','money does','money will',
        'difference','still owe/owes','owe/owes','money did','budget','enough money','lose','lost','gain','change back'))
    moneyask=O(qcost,has('how much','how many dollars','value of','what is the total','total price','what was the price',
        'how much money','what is the cost','what will','how many cents'))
    buy=O(*itemcost)
    sell=O(*earning)
    gross=has('revenue','from selling','collect from','earn from','did he/she/they sell','sales')
    bid=A(plain,fee,N(has('how many times')),N(O(*cents)),N(O(*cmp)),N(qorig))
    bill=A(bid,moneyask,N(qeach),N(qtime))
    whole_bill=O(qsum,has('in all','altogether','together','total cost','overall','combined'))
    remaining_bill=O(left,profit,qdiff,has('money left','have left','change','still need','more money','short','return','net','back','difference','earn after','enough'))
    # Inventory * margin, instead of multiplying every monetary value.
    recipient=has('gives/gave/give/given/sent/sends/handed/donated/giving them/him/her/us/me','sent to them/him/her/us/me')
    solve(A(bid,two,recipient,N(qorig),N(qdiff),N(rate),N(left),N(has('how much did','how many did'))),ps)
    margin=A(bill,three,O(profit,A(buy,sell,N(whole_bill),N(gross),has('earn','lose','gain'))))
    both_unit=O(A(per[2],per[3]),has('per','each','apiece','for one','a piece','a profit per'))
    solve(A(margin,mask('NCC'),both_unit,N(part[2])),(x*diff(y,z)).pick(O(per[2],N(per[3])),diff(x*z,y)))
    solve(A(margin,mask('CNC'),N(part[2])),diff(yz,x).pick(N(per[1]),y*diff(x,z)))
    solve(A(margin,mask('CCN'),both_unit),delta*z)
    # Monies on both sides of an inventory indicate different flows.
    spend=A(bill,three,O(remaining_bill,A(itemcost[2],N(whole_bill),has('had','has','have','saved'))))
    solve(A(spend,mask('CNC'),N(per[1])),tailgap)
    solve(A(spend,mask('NCC'),O(per[2],left,has('change'))),gap)
    solve(A(spend,mask('CCN'),N(per[1])),tailgap)
    savings=A(bill,three,N(remaining_bill),N(div),O(has('earns/earned/makes/gets/receives','saved/saves','plus','additional','fee','extra','base','bonus','flat','starting'),whole_bill))
    solve(A(savings,mask('CCN'),O(per[2],annual),N(per[1])),x+yz)
    solve(A(savings,mask('CNC'),per[3],N(per[1])),x+yz)
    solve(A(savings,mask('NCC'),per[2],N(per[3]),N(sell)),xy+z)
    solve(A(savings,mask('CCN'),N(per[2]),per[1]),x*z+y)
    solve(A(savings,mask('CCN'),O(A(per[1],per[2]),has('each of','apiece for','per person')),N(left)),ps*z)
    solve(A(savings,mask('NCC'),per[2],per[3]),x*(y+z))
    # Solve backward for the missing count. Round up when saving for a
    # goal, round down for maximum affordable integral units.
    unitcount=A(bid,three,N(moneyask),O(qtime,has('how many more','how many can','afford','how many','how long')),N(whole_bill))
    solve(A(unitcount,mask('CCC'),O(per[3],qtime),N(per[1])),ceil(delta,z).pick(qtime,delta/z))
    solve(A(unitcount,mask('CCC'),per[2],N(per[3])),ceil(diff(x,z),y).pick(qtime,diff(x,z)/y))
    solve(A(unitcount,mask('CCC'),per[1],N(per[2]),N(per[3])),ceil(diff(y,z),x).pick(qtime,diff(y,z)/x))
    solve(A(bid,three,mask('CNC'),qeach,remaining_bill),diff(x,z)/y)
    # Two prices on successive subsets of a stock, or a repeated
    # transaction over a known number of periods.
    solve(A(bill,four,mask('NNCC'),part[3],sell),yz+(x-y)*w)
    solve(A(bill,four,mask('NCNC'),part[3],sell,N(time[3])),y*z+(x-z)*w)
    linepair=A(bill,four,O(mask('NCNC'),mask('CNCN'),mask('CNNC'),mask('NCCN')))
    solve(A(linepair,O(remaining_bill,profit),N(O(part[2],part[3]))),pairs_gap)
    solve(A(linepair,N(remaining_bill),N(O(part[2],part[3])),O(whole_bill,A(buy,N(sell),N(qgain)),A(sell,N(buy)))),pairs)
    solve(A(bill,four,mask('CCNN'),O(remaining_bill,whole_bill),N(rate)),diff(x*z,y*w).pick(remaining_bill,x*z+y*w))
    solve(A(bill,four,mask('NNCC'),O(remaining_bill,whole_bill),N(rate)),diff(x*z,y*w).pick(remaining_bill,x*z+y*w))
    solve(A(bill,five,O(mask('CNCNC'),mask('CCNCN')),O(left,goal_short,remaining_bill)),diff(x,yz+w*u))
    solve(A(bill,five,O(mask('NCNCC'),mask('CNCNC')),left,money[4],N(money[0])),diff(pairs,u))
    solve(A(bill,five,O(mask('NNCNC'),mask('NCNCN')),N(money[0]),N(left),O(time[5],per[5],time[1])),
           (pairs*u).pick(mask('NCNCN'),x*(yz+w*u)))
    # A lone price can expand a selected, depleted or grouped inventory.
    one_price=A(bill,N(c.ge(2,*money)),N(div))
    single3=A(one_price,three)
    solve(A(single3,money[2],N(time[1]),N(time[2]),O(part[2],A(outflow[1],N(earning[1]),sell))),delta*z)
    solve(A(single3,money[0],O(left,goal_short),N(time[2]),N(time[3]),N(per[1])),tailgap)
    solve(A(single3,money[2],O(same[0],has('and another','and bought','and got','and sold','both','in all')),N(time[2]),N(time[1]),N(O(pack[1],per[1]))),
        ps*z)
    solve(A(single3,O(time[1],time[2],time[3],A(pack[1],O(bundle[1],per[2])),has('per day','per week','a day','an hour')),
           N(O(rem,qdiff)),N(has('how much per','how much does one','in total for','at the same rate')),N(div)),triple)
    net_items=x.plus(y,outflow[1]).plus(z,outflow[2])
    solve(A(one_price,four,money[3],O(part[3],A(sell,O(outflow[1],outflow[2]))),N(time[2]),N(time[3]),N(per[1])),net_items*w)
    solve(A(one_price,four,money[3],O(pack[1],per[1]),O(outflow[2],part[3])),gap*w)
    # Fall back to dimensionally consistent pairings only after all
    # high-confidence rules and inherited V5 paths were considered.
    soft(A(bill,three,mask('CCC'),O(remaining_bill,goal_short)),diff(x,y+z))
    soft(A(bill,three,mask('CCC'),whole_bill),total3)
    soft(A(bill,three,mask('CCC'),O(itemcost[1],itemcost[2])),x.plus(y,itemcost[1]).plus(z,itemcost[2]))
    soft(A(bill,three,mask('CNC')),tailgap.pick(balance,x+yz))
    soft(A(bill,three,mask('NCC')),gap.pick(balance,xy+z))
    soft(A(bill,three,mask('CCN')),tailgap.pick(balance,x+yz))
    soft(A(linepair,profit),pairs_gap)
    soft(linepair,pairs)
    soft(A(one_price,three,money[2],O(left,part[2])),delta*z)
    soft(A(one_price,three,money[2],O(outflow[1],acquire[1],same[0])),ps*z)
    soft(A(one_price,three,rate),triple)
    soft(A(one_price,three,money[1],O(question_count[2],has('would','same rate'))),y*z/x)
    soft(A(one_price,three,money[0],O(question_count[2],has('would','same rate'))),x*z/y)
    soft(A(bill,four,mask('CNNC'),O(remaining_bill,outflow[2])),diff(x,y*z*w))
    soft(A(bill,four,money[3],N(money[0]),N(money[1]),N(money[2]),O(rate,pack[1])),triple*w)
    soft(A(bill,four,mask('CCCC'),whole_bill),total3+w)



    # Conservation and repeated groups. Distinguish a new allocation from
    # a new group, then fold signed amounts within the selected group.
    count_story=A(plain,N(fee),N(age_ask),N(has('miles per hour','mph','how fast','average speed')))
    shortfall=O(goal_short,has('to go','behind','short by','still have to','still has to','not yet','needs to','left to','in order to'))
    partition=O(*part,has('of these','of those','of them','of which','all but','the others','the rest','others','remainder','remaining','rest are','are not','how many other'))
    extra_group=O(pack[1],D['multiples'][0],D['multiples'][1],D['multiples'][2])
    nested12=O(A(pack[1],O(bundle[1],per[2])),A(per[1],N(under[1])),A(per[2],N(under[1])),has('each has','each have','in each','each of','each contains'))
    nested23=O(A(pack[2],O(bundle[2],per[3])),per[3],A(per[2],N(extra_group)))
    prior=O(qorig,has('start with','begin with','at the beginning','at first','originally'))
    paired=A(N(annual),N(div),N(O(*cmp)))
    product_first=A(count_story,three,nested12,N(nested23),N(annual),N(div),N(O(*cmp)))
    product_last=A(count_story,three,nested23,N(nested12),N(annual),N(div),N(O(*cmp)))
    solve(A(product_first,N(A(per[2],outflow[2],N(pack[1]),N(per[1]))),O(outflow[2],left,shortfall),N(qorig),N(pack[3]),N(per[3]),N(same[0]),N(same[1]),N(plural[1])),gap)
    solve(A(product_first,O(acquire[2],comparative[3]),N(rem),N(qdiff),N(same[0]),N(same[1]),N(per[3]),N(pack[3])),xy+z)
    solve(A(product_last,O(outflow[1],left,shortfall),N(qorig),N(per[1]),N(same[0]),N(time[3])),tailgap)
    # Disjoint categories with a common parent. Credit the parent total
    # only once. Non-negative remainder is a consistency condition.
    sub=A(count_story,paired,N(rate),N(qtime),N(prior),N(qsum),N(O(*time)),N(qgain))
    solve(A(sub,three,partition,O(qtail,part[3],has('the rest','the remainder')),N(O(*pack)),N(acquire[1]),N(acquire[2]),N(div),N(qdiff),N(outflow[0]),N(outflow[1]),N(outflow[2])),x-y-z)
    solve(A(sub,four,partition,O(qtail,part[4],has('the rest','the remainder')),N(O(*pack)),N(O(*acquire)),N(qdiff)),x-y-z-w)
    solve(A(sub,five,partition,N(O(*pack)),N(O(*acquire)),N(qdiff)),x-y-z-w-u)
    # Group adjustment, consuming an equal number of items from each batch.
    solve(A(count_story,three,pack[1],same[1],per[3],outflow[2],N(div)),x*(y-z))
    solve(A(count_story,three,same[0],N(pack[1]),N(qtime),rate,O(per[1],per[2]),time[3],N(qeach),N(div),N(annual),N(cmp[2])),
           ps.pick(N(O(outflow[1],qdiff)),delta)*z)
    # Split after a deposit, withdrawal, or expansion. An explicit
    # capacity request selects ceiling division over exact division.
    sharing=A(count_story,N(annual),O(div,qeach),N(O(*cmp)),N(qtime))
    alter=O(outflow[1],left,A(part[2],N(acquire[1])))
    subtotal=delta.pick(alter,ps)
    solve(A(sharing,three,split[2],N(split[1]),N(nested12),N(per[1]),N(qdiff),N(prior)),subtotal/z)
    solve(A(sharing,three,split[2],O(pack[1],per[1]),N(split[1]),N(qdiff),N(prior)),xy/z)
    solve(A(sharing,four,split[3],N(split[1]),N(split[2]),N(prior),O(nested12,pack[1])),xy.plus(z,O(outflow[2],left))/w)
    solve(A(sharing,four,split[3],N(rate),N(O(*pack)),N(prior)),net_items/w)
    solve(A(sharing,five,split[4],N(prior),O(pack[1],per[1]),O(pack[3],per[3])),pairs/u)
    solve(A(count_story,three,has('at most','at least','minimum','needed to'),O(rate,pack[3]),N(qgain),N(qsum),N(annual),N(div),N(per[1]),N(pack[1])),ceil(subtotal,z))
    # Multiple distinct products and one-time changes.
    pair12=O(pack[1],per[1],per[2],time[1],time[2],A(same[1],N(same[0])))
    pair34=O(pack[3],per[3],per[4],time[3],time[4])
    couple=A(count_story,pair12,pair34,N(div),N(O(*cmp)),N(qtime),N(qeach))
    solve(A(couple,four,N(prior),O(A(qsum,N(left)),A(same[0],same[2],N(qdiff),N(left)))),pairs)
    solve(A(couple,four,O(qdiff,A(outflow[2],left))),pairs_gap)
    solve(A(couple,five,O(outflow[4],acquire[4],left)),pairs.plus(u,O(outflow[4],left)))
    solve(A(couple,six,O(qsum,united),O(pack[5],per[5],per[6],time[6])),pairs+u*v)
    # Derive a total through a length, width, or depth difference.
    missing=O(left,shortfall,qdiff)
    bigtarget=A(count_story,five,N(div),O(per[2],pack[2],per[3]),O(pack[4],per[4],per[5]),missing)
    solve(bigtarget,diff(x,yz+w*u))
    # Repeated inventories followed by several changes to the expanded total.
    series=A(count_story,N(div),N(annual),N(O(*cmp)),N(qtime),N(qeach),N(prior))
    events=O(outflow[2],acquire[2],outflow[3],acquire[3])
    solve(A(series,four,O(A(pack[1],bundle[1]),A(per[2],N(pack[2]))),events,N(pair34),N(per[3])),
          xy.plus(z,outflow[2]).plus(w,outflow[3]))
    solve(A(series,three,pack[1],pack[2],O(per[2],bundle[1]),O(per[3],bundle[2]),N(rem)),triple)
    solve(A(series,four,pack[1],pack[2],pack[3],N(rem),N(outflow[3])),triple*w)
    # Reverse an initial balance from the terminal amount. A positive
    # transaction is subtracted when stepping back through the sequence.
    rev=A(count_story,prior,N(rate),N(div),N(O(*cmp)),O(outflow[0],acquire[0]),N(goal[0]),N(united))
    solve(A(rev,three,O(left,part[3],has('now','finally')),O(outflow[1],acquire[1])),z.plus(y,N(outflow[1])).plus(x,N(outflow[0])))
    solve(A(rev,four,O(left,part[4],has('now','finally')),O(outflow[1],acquire[1]),O(outflow[2],acquire[2])),
          w.plus(z,N(outflow[2])).plus(y,N(outflow[1])).plus(x,N(outflow[0])))
    # Find a missing initial amount, shortfall, or complement when a total
    # appears late. Signed alternatives are suppressed on underflow.
    solve(A(count_story,three,paired,N(rate),O(known_sum[2],goal[2]),N(qsum),N(qdiff),O(qtail,left,shortfall),N(prior)),z-ps)
    solve(A(count_story,three,paired,N(rate),O(known_sum[1],goal[1]),N(qsum),N(qdiff),qtail,N(prior),N(known_sum[0])),y-x-z)
    # Graded fallback. These candidates only compete on otherwise
    # unanswered questions. Prefer explicit units and relations over
    # lexical associations. No search over solutions or target values.
    fallback=A(plain,N(qorig),N(age_ask))
    two0=A(fallback,two)
    soft(A(two0,O(div,qeach,A(qtime,rate),has('how many times','afford','last','how long'))),ratio(x,y))
    soft(A(two0,O(left,qdiff,shortfall),N(O(cmp[1],cmp[2]))),delta)
    soft(A(two0,O(rate,pack[1],c.xor(*money[:2]),A(time[2],N(time[1])))),xy)
    soft(A(two0,cmp[2]),offset12)
    soft(A(two0,cmp[1]),y.plus(x,negative[1]))
    soft(A(two0,O(outflow[1],partition,compare)),delta)
    soft(A(two0,O(united,same[0],qhow)),ps)
    n3=A(fallback,three)
    soft(A(n3,div,O(pack[1],per[1],per[2])),xy/z)
    soft(A(n3,O(div,qeach,qtime),O(left,shortfall,outflow[1])),delta/z)
    soft(A(n3,O(div,qeach),O(united,same[0])),ps/z)
    soft(A(n3,div),subtotal/z)
    soft(A(n3,rate,qtime,per[1]),z/ps)
    soft(A(n3,rate,qtime),x/(y+z))
    soft(A(n3,O(question_count[2],has('same rate','at this rate','same speed')),O(rate,time[2],time[3],same[1])),x*z/y)
    soft(A(n3,question_count[2],O(same[0],same[1],time[1])),y*z/x)
    soft(A(n3,O(pack[1],per[1],per[2]),O(outflow[2],left,shortfall,qdiff)),gap)
    soft(A(n3,O(pack[2],per[2],per[3]),O(outflow[1],left,shortfall,qdiff)),tailgap)
    soft(A(n3,rate,O(same[0],same[1]),N(same[0])),x*(y+z))
    soft(A(n3,O(annual,rate,pack[1],pack[2]),same[0],N(time[2])),subtotal*z)
    soft(A(n3,O(annual,A(time[2],time[3]),A(pack[1],pack[2]),c.ge(2,*per))),triple)
    soft(A(n3,O(pack[1],per[1],per[2],time[2])),xy+z)
    soft(A(n3,O(pack[2],per[3],time[3])),x+yz)
    soft(A(n3,partition,N(qsum),N(acquire[1])),x-y-z)
    soft(A(n3,cmp[2],qsum),x+offset12+z)
    soft(A(n3,cmp[3]),y.plus(z,negative[3]))
    soft(A(n3,O(qdiff,shortfall),O(goal[2],known_sum[2])),diff(ps,z))
    soft(A(n3,O(rem,shortfall),N(qsum),N(acquire[1]),N(acquire[2])),x-y-z)
    soft(A(n3,c.ge(1,outflow[1],outflow[2]),N(qsum)),net_items)
    soft(A(n3,O(rem,shortfall),N(qsum)),diff(ps,z))
    soft(A(n3,O(qsum,united,same[0],same[1],qhow)),total3)
    soft(A(fallback,four,O(pair12,pair34),O(missing,profit)),pairs_gap)
    soft(A(fallback,four,O(rate,pack[1],pack[3],A(same[0],same[2]))),pairs)
    soft(A(fallback,four,partition),x-y-z-w)
    soft(A(fallback,four,O(left,outflow[1],outflow[2],outflow[3])),net_items.plus(w,outflow[3]))
    soft(A(fallback,four,O(united,qhow)),total3+w)
    soft(A(fallback,five,O(pair12,pair34)),pairs.plus(u,outflow[4]))
    soft(A(fallback,five,united),total3+w+u)
    soft(A(fallback,six,rate),pairs+u*v)
    soft(A(fallback,six,united),total3+w+u+v)




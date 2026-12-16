"""Query-dependent projection of an event ledger onto the requested unit.

The reader collects both endpoints and polarity of each change. In the final
phase, six equality tests per role suppress unrelated units and people. The
reduction supports repeated purchases, reversals and independent transfers.
Only the constructed gates run at inference.
"""
import witness as ar


def extend(E):
    c,s,t,L,Q,M,C,offer,R=[E[k] for k in ('c','s','t','lex','Q','magnitudes','count','offer','chart_roles7')]
    A,O,N,h=c.all,c.any,c.inv,s.has
    zero,one=Q(0),Q(1)
    rows=range(6)
    def live(key):return O(*key)
    def eq(a,b):return A(live(a),c.same(a,b))
    def same(i,j):return O(*(eq(R[x][i],R[y][j]) for x in ('fst','snd') for y in ('fst','snd')))
    def addall(terms):return sum(terms,zero)
    def total(bits,vals=M):return addall(v.pick(bit,zero) for bit,v in zip(bits,vals))
    def gap(x,y):
        d=x-y
        return (y-x).pick(d.bad,d)
    def exact(v,n):return A(c.ge(n,*v),N(c.ge(n+1,*v)))
    def first(v):return [A(bit,N(O(*v[:i]))) for i,bit in enumerate(v)]
    def last(v):return first(v[::-1])[::-1]
    def active(v):return O(*(A(k,f) for k,f in zip(C,v)))
    def bound(v):return [A(x,y) for x,y in zip(C,v)]
    def marked(col):return R['mark'](col)
    with c.phase('read'):
        W,asked,words=R['W'],R['asked'],R['gap']
        before=R['before']
        prev=lambda v:ar._delay(c,v)
        question=R['q']
        start=R['stop']
        capital=prev(t.capital)
        pronoun=W('i me we he she they it her his them our mine you your their yours hers its the a an how what')
        no_name=W('there that then if when after until now before with last first finally originally later and but in of which some this at from on one next each every for both as only since all new yesterday today during another while together once morning to by total per instead most more much does has have did many much almost')
        named=A(L.word,capital,N(pronoun),N(no_name),N(L.numeral))
        subject=c.reg(16)
        peer=c.reg(16)
        to=prev(W('to for'))
        source=prev(W('from'))
        ar._write(c,subject,A(named,N(O(to,source,question))),L.id)
        ar._write(c,peer,O(A(named,O(to,source)),start,L.number),c.pick(start,[0]*16,L.id))
        names=[]
        who=[]
        recipient=[]
        for i in rows:
            curr=A(L.number,R['at'][i])
            name=c.reg(16)
            ar._write(c,name,curr,subject)
            names.append(name)
            who.append(ar._sticky(c,A(question,named,eq(L.id,name))))
            to_id=c.reg(16)
            ar._write(c,to_id,O(A(curr,N(c.same(peer,[0]*16))),A(R['at'][i+1],named,to)),c.pick(curr,peer,L.id))
            recipient.append(ar._sticky(c,A(question,named,eq(L.id,to_id))))
        firstword=[ar._sticky(c,A(question,R['nominal'],eq(R['key'],x))) for x in R['fst']]
        secondword=[ar._sticky(c,A(question,R['nominal'],eq(R['key'],x))) for x in R['snd']]
        # A quantity modified by 'more' or 'additional' names its
        # object one word later than an unqualified cardinal.
        qualified=A(prev(A(before,W('more another new other extra additional fewer different further'))),R['nominal'])
        delayed=R['collect'](qualified)
        companion=[ar._sticky(c,A(question,R['nominal'],eq(R['key'],x))) for x in delayed]
        outbound=words('gave gives give sold sells spent spends used uses lost loses lost ate eats removed destroyed broke broke dropped donated handed gifted discarded sent transfers subtract subtracted throws left borrowed consumed drank paid returned missing cut away')
        inbound=words('found gets got bought buys received receives earned added made makes gained wins won joined arrived found picked collects collected brings brought delivered purchased planted extra another more acquired grew baked deposited returned additional')
        base=words('has had have began started owns owned contains carry carries holding holds collected made saved stored were was started began')
        residual=words('left remains remaining now end ended balance after still today later finally kept unused rest')
        lastleft=R['item']('left remaining remain')
        loss=asked('gave gives give sell sold spend spent use used donated donate lost lose eat ate threw broken removed discarded handed taken missing damaged taken sent')
        acquire=asked('received receive earned earn bought buy found find added collected got gain gained get purchased won')
        current=asked('has owns have own left remaining remains stay still now keep kept total altogether together combined available balance end remain')
        past=asked('before initially originally first beginning begin start started initially')
        extra=asked('more fewer less extra additional longer difference')
        left_why=asked('needs need short required necessary left remain remaining')
        search=asked('did does can would could has have were was had')
        goal=words('wants want goal needs requires aim must need target plans enough trying promised ordered costs total expected meant')
        per=words('per each every apiece individually')
        divided=words('split divided divides shared assigned distributed equally evenly among')
        signal=O(outbound[0],inbound[0])
        additive=words('also then next extra more additional second another plus and besides together combined both')
        person=R['item']('friends people students children boys girls kids teams players customers neighbors pupils teachers workers members guests participants families adults')
        misc=R['item']('old years age hours days weeks months minutes seconds km miles pages dollars cents feet meters kilograms dollars euros')
        discard=words('before ago old year address room record grade first last number birthday year during date')
        countleft=asked('more additional less fewer difference')
        transfer=words('gave gives give sent sends handed donated lends lent sold passed paid')
        distribute=asked('each per every apiece')
        comparison=asked('than difference apart')
        go=R['mark'](A(question,L.number))
    asking=O(E['query'],h('how much','how many','what number','how large','what will','what was','how far','how long'))
    livecase=A(asking,C[1],N(C[6]),E['ordinary'],s.count[8],N(A(E['expr'],N(E['bad']))),N(E['percentage']),N(E['fraction_word']),
        N(h('half','halfway','third/thirds','fourth/fourths','quarter/quarters','twice/double','triples/triple','times','thrice',
            'percentage','dozen','each other','either','ratio','mean','average','median','chance','probability','possible ways','old','age','older','younger',
            'how many letters','how many words','how many objects','how many characters','options','alphabetically','sort','sequence','pattern',
            'area','perimeter','volume','right angle','how many times','square','divisible','digit','digits','options','what time','which','days ago','years ago','negative',
            'at the same rate','total distance','percent','+','-','/','*','million','billion','sum of the','value of the expression')))
    money=O(*E['cash'],*R['cash'])
    time=active(R['clock'])
    rate=O(*per,distribute,h('daily','every','apiece','monthly','weekly','hourly'))
    split=O(*divided,h('equally','evenly','shared','divided','share','same number','split into'))
    sequence=A(livecase,N(money),N(time),N(rate),N(split),N(R['qnum']),N(h('than','per','more than','less than','fewer than','as many as','consists of','contained in','capacity','in each','full of','all except','in groups','in packs','of these','of those','out of','altogether there were','out of which')))
    down=[O(R['passive'][i],R['minus'][i],A(outbound[i],N(R['plus'][i]),N(A(residual[i],N(transfer[i]),N(R['minus'][i]))))) for i in rows]
    up=[A(N(down[i]),O(R['plus'][i],inbound[i])) for i in rows]
    changed=[O(a,b) for a,b in zip(down,up)]
    asks_stock=O(current,R['remain_ask'],R['total_ask'],h('in all','in total','how many are there','how many were there'))
    covered=bound([O(a,b,d) for a,b,d in zip(firstword,secondword,companion)])
    # An adjective or compound head shared by all items carries no
    # disambiguating information. Use a narrower matching field when present.
    narrow=O(*(A(firstword[i],C[i],O(*(A(C[j],N(firstword[j]),eq(R['snd'][i],R['snd'][j])) for j in rows))) for i in rows))
    hit=[A(k,O(N(narrow),f)) for k,f in zip(covered,firstword)]
    # Treat a bare "another n" as an elliptical continuation, unless a
    # second explicit nominal anchor makes its antecedent ambiguous.
    for i in range(1,6):
        hit[i]=O(hit[i],A(C[i],hit[i-1],N(live(R['fst'][i])),changed[i],N(misc[i])))
    def different(k):return O(*(A(C[j],N(k[j])) for j in rows))
    def haskey(k):return O(*k)
    uncertain=O(h('left to','needs','how many will it take','how many more','how much more','rest of','what fraction','how many other','total of','remaining ones','all the other','what is the difference','how many different'),extra,comparison)
    nochange=A(N(loss),N(acquire))
    events=A(sequence,nochange,asks_stock,N(past),N(uncertain))
    netA=total([A(f,N(m)) for f,m in zip(hit,down)])
    netB=total([A(f,m) for f,m in zip(hit,down)])
    net=netA-netB
    explicit=A(haskey(hit),different(hit),O(*inbound,*outbound,*base))
    # Bind a named subject before deciding whether a repeated noun is
    # relevant. An amount sent from A to B has opposite signs at A and B.
    person_hit=[A(C[i],O(who[i],recipient[i])) for i in rows]
    several=O(*(A(C[i],C[j],live(names[i]),live(names[j]),N(eq(names[i],names[j]))) for i in rows for j in range(i)))
    actor=A(haskey(person_hit),several,different(person_hit),N(R['total_ask']),N(h('between them','in all','together','collectively','combined','in total')))
    selected=[A(f,O(N(haskey(hit)),hit[i])) for i,f in enumerate(person_hit)]
    credits=total([A(f,O(A(who[i],N(down[i])),A(recipient[i],transfer[i]))) for i,f in enumerate(selected)])
    charges=total([A(f,who[i],down[i]) for i,f in enumerate(selected)])
    offer(A(events,actor,haskey(selected),N(h('and then','from him','from her','his friend','her friend'))),credits-charges,4)
    owner_free=A(N(actor),N(A(several,haskey(person_hit),N(R['total_ask']))))
    filtered=A(events,explicit,owner_free,N(active(R['group'])),N(h('all together','in the collection')),N(transfer[0]))
    offer(A(filtered,c.ge(2,*hit),N(h('equal','fewer','each','less','whole','in addition to those'))),net,4)
    offer(A(filtered,exact(hit,1),N(h('all','combined','altogether','together','in total','a total','of them','in both'))),net,3)
    # Action-specific totals use the query verb and a unit key. A
    # condition requesting a final stock does not ask for the debit.
    subset=[A(C[i],O(N(haskey(hit)),hit[i]),O(N(actor),person_hit[i])) for i in rows]
    moves=A(sequence,N(uncertain),N(current),N(h('still use','can use','could use','can still','could still')),N(past),N(h('have left','does she have','does he have','what remains','now have','left after','how much remains','still has','how many remain','how many are left','how many have')))
    paid=[A(f,d) for f,d in zip(subset,down)]
    arrived=[A(f,u) for f,u in zip(subset,up)]
    offer(A(moves,loss,N(acquire),O(*paid),N(h('if','before','how many did','were there')),O(explicit,c.ge(2,*paid))),total(paid),3)
    offer(A(moves,acquire,N(loss),c.ge(2,*arrived),O(explicit,R['total_ask'])),total(arrived),3)
    # Unknown initial state X. An explicit final balance may occur at
    # the beginning or the end. Verify the forward trajectory equation.
    final=[A(C[i],O(lastleft[i],A(residual[i],N(O(inbound[i],transfer[i])),N(R['passive'][i])))) for i in rows]
    stopped=O(*final,h('has now','there are now','had left','ended up with','has left','remained','left over'))
    last_event=last(bound([O(d,u) for d,u in zip(down,up)]))
    fallback=last(C[:6])
    reference=[O(A(exact(final,1),f),A(N(exact(final,1)),z)) for f,z in zip(final,fallback)]
    balance=total(reference)
    debits=total([A(C[i],N(reference[i]),down[i]) for i in rows])
    income=total([A(C[i],N(reference[i]),up[i]) for i in rows])
    original=balance+debits-income
    check=original+income-debits
    valid=A(N(check.bad),c.same(check.bits,balance.bits))
    inverse=A(sequence,past,stopped,valid,N(h('gave me','gave him','gave her','gave them','gave us','was given','were given','was handed')),N(active(R['group'])),N(uncertain),
              *(O(N(C[i]),reference[i],changed[i]) for i in rows),O(*down,*up))
    offer(inverse,original,4)
    # Multiple additions and subtractions to a single account. Avoid
    # interpreting differences, unit conversions or subsets as events.
    allup=total([A(C[i],N(down[i])) for i in rows])
    alldown=total(bound(down))
    consistent=A(*(O(N(C[i]),changed[i],A(additive[i],base[i])) for i in range(1,6)))
    solo=A(events,consistent,N(active(R['group'])),N(explicit),N(several),N(down[0]),
        O(R['stock'][0],base[0],h('began','started')),N(h('need','needed','a total of','already','enough','originally','was left','total number of','half')))
    offer(A(solo,C[2],active(down),active(up)),allup-alldown,3)
    # Comparison of two observed collections, or a sum if their union
    # was requested explicitly. A distributive count cannot enter here.
    compare=A(livecase,E['two'],N(rate),N(split),N(time),N(past),N(money),N(down[0]),N(down[1]),N(h('how many are missing','before','enough','if','how many left','should','required','needs','still')))
    offer(A(compare,comparison,O(extra,h('difference','how many more','how many fewer')),N(R['comparing'][1]),N(R['delta'][1])),gap(M[0],M[1]),4)
    offer(A(compare,R['total_ask'],N(extra),N(active(goal)),N(R['comparing'][1]),N(h('remaining','only','including','of them','left','already','gave'))),M[0]+M[1],2)
    # Independent multiplicity links. A dependency group has a count,
    # a unit amount and possibly a discount or fixed surcharge. Exclude
    # unrelated values by membership in the dependency graph.
    grouped(E,R,asking,livecase,hit,down,up,per,person,goal,split,rate,extra,past,additive)


def grouped(E,R,asking,livecase,hit,down,up,per,person,goal,split,rate,extra,past,additive):
    c,s,t,L,Q,M,C,offer=[E[k] for k in ('c','s','t','lex','Q','magnitudes','count','offer')]
    A,O,N,h=c.all,c.any,c.inv,s.has
    x,y,z,w,u,v=M
    rows=range(6)
    zero=Q(0)
    def eq(a,b):return A(O(*a),c.same(a,b))
    def same(i,j):
        return O(*(eq(R[a][i],R[b][j]) for a in ('fst','snd') for b in ('fst','snd')))
    def sum_n(bits,vals=M):return sum((v.pick(b,zero) for b,v in zip(bits,vals)),zero)
    def match(i,j):
        return O(*(eq(R[a][i],R['tail'][j]) for a in ('fst','snd')))
    def gap(a,b):
        r=a-b
        return (b-a).pick(r.bad,r)
    def floor(a,b):
        q,r,err,bad=ar._divide(c,a.bits,b.bits)
        bad=O(a.bad,b.bad,err,bad)
        return type(a)(c,q,bad),type(a)(c,r,bad)
    with c.phase('read'):
        words,asked=R['gap'],R['asked']
        containers=R['item']('groups boxes baskets crates bags bins rows shelves bouquets cases packages packs cartons trays bundles bunches packets teams tables classrooms classrooms classes vehicles cars buses stores friends players people workers cabinets sets stacks piles machines trees plates batches loads walls trucks floors seats jars cans lots books shops locations buildings pallets')
        load=words('in per each of every has have had with holds held holding filled containing contains contain includes holds carrying carry carries produce produces gets seats makes made sells eats costs')
        period=R['item']('hours minutes days weeks months years nights shifts seconds')
        spaces=words('another added additional extra more plus added brings buy buys bought found received buys purchases ordered new gets gets acquired')
        hold=words('contains contained have had holding holds has makes makes produces packed carrying stores carried')
        debit=words('gave used lost sold spent discarded broke removed ate handed donated distributed passed gave takes took throws threw')
        ask_rem=asked('remain remaining left over still end now rest have has altogether keep kept total')
        ask_total=asked('total combined together sum overall altogether both all')
        ask_goods=asked('donated used gave away sold bought purchased collected buy sell had gave give made pay spent spend cost earn earned needs')
        capacity=asked('least minimum need required necessary enough fit carry fill complete full packs boxes bags packages trips buses groups cars vehicles')
        residual=asked('remain remains leftover left over unused spare extra unfilled unoccupied remainder')
        multi=words('daily hourly weekly monthly yearly each per every apiece')
        effort=words('work works earns per each every an hour hourly daily')
        package=words('each per every apiece total piece')
        distinguish=asked('more fewer less difference extra additional')
        by=words('by for during over across throughout per every each')
        target=asked('need needs required must additional short missing still more another')
        splitform=asked('share shares divide divided split each evenly apiece per')
    money=O(*R['cash'],*E['cash'])
    price=O(R['value_ask'],h('cost','spent','how much','worth','dollars','price'))
    value=[O(m,f) for m,f in zip(E['cash'],R['cash'])]
    time=O(*period)
    total=O(ask_total,h('altogether','in all','combined','in total','all together'))
    changes=O(*down[1:])
    distribute=O(split,splitform)
    none=A(N(money),N(time))
    blocked=O(past,h('than','profit','dozen','half','each of them','discount','one less','as many','instead of','every other','whole number','number of different','groups of equal','how many different','what is the difference','from each','left over after','maximum number of different'))
    sizes=A(livecase,N(past),N(R['time_ask']),N(h('profit','discount','twice','each of them','left to distribute','maximum number of different','instead of','times as many','ratio','as many as','less than','more than')))
    usable=A(livecase,N(blocked),N(R['time_ask']),N(h('together can','same speed','at this rate','at that rate','same rate','less than','as much','how many different','dollars per hour','equal amounts')))
    two,three,four,five,six=[E[k] for k in ('two','three','four','five','six')]
    # Query-conditioned dot product. Each adjacent pair only contributes
    # if its unit occurs in the requested noun phrase. Distinct groups
    # need not exchange quantities. Match the same role in each pair.
    pair=[]
    for j in (0,2,4):
        pair.append(A(C[j+1],containers[j],N(containers[j+1]),O(load[j+1],per[j+2]),N(down[j]),N(down[j+1])))
    pairs=[x*y,z*w,u*v]
    fixed=A(usable,none,N(distribute),N(distinguish),N(changes),O(four,six),pair[0],pair[1],O(four,pair[2]))
    desc=[hit[j] for j in (1,3,5)]
    members=[hit[j] for j in (0,2,4)]
    offer(A(fixed,O(*desc),N(A(*desc[:2],O(four,desc[2]))),N(h('different','between them'))),sum_n(desc,pairs),4)
    offer(A(fixed,O(*members),N(O(*desc))),sum_n(members,[x,z,u]),4)
    # A per-unit price and two unambiguously linked counts compose
    # into a product independent of the order of price and package.
    bulk=A(usable,money,price,N(time),N(split),N(extra),N(past),N(h('paid with','money left','change','budget','afford','bills','tip','tax','resell','profit','savings','discount','less','more than','sold the rest')))
    onecash=A(c.ge(1,*value),N(c.ge(2,*value)))
    loose=O(A(value[2],containers[0],O(load[1],per[2])),A(value[0],containers[1],O(load[2],per[3])),A(value[1],containers[0],O(load[2],per[3])))
    offer(A(bulk,three,onecash,loose,rate,N(splitform),N(debit[1]),N(debit[2])),x*y*z,3)
    # Forward schedules with a product of two compatible durations.
    # A time unit is never a generic grouping noun for this rule.
    schedule=A(usable,three,time,N(money),N(split),N(past),N(ask_goods),N(extra),N(changes),rate,
               c.ge(2,*period),N(c.ge(3,*period)),N(h('morning and','faster','minutes per hour','miles per hour','mph','km','every other','each way','a week','in an hour','per minute for','in a day','every month','weekdays','weekends','twice','combined','before')))
    related=O(*(A(period[i],period[j],N(same(i,j)),O(match(i,j),match(j,i))) for i in (0,1,2) for j in range(i)))
    offer(A(schedule,related,O(total,ask_rem)),x*y*z,2)
    # For a single event following several complete groups, decide
    # whether the group created the stock or consumed it. Linked roles
    # identify the repeated operand even when its noun is omitted.
    left=O(A(ask_rem,N(ask_goods)),h('still have','how many will be left','how many remain'))
    chain=A(usable,none,three,N(split),N(extra),N(splitform),N(h('of these','of those','rest','in total','every one','for each group','in each group','for each of','for every','new groups','groups of equal','same size','each had','all of them','in each box','per container')))
    first=A(containers[0],N(containers[1]),O(load[1],per[2],match(0,1)))
    last=A(containers[1],N(containers[2]),O(load[2],per[3],match(1,2)))
    back=A(containers[2],N(containers[1]),O(per[2],per[3],match(2,1)))
    independent=O(same(0,1),same(0,2),A(hit[0],O(hit[1],hit[2])))
    each_loss=O(h('to each','for each','from each','on each','to every','every one','each receive','each got'),per[2])
    offer(A(chain,left,O(last,back),independent,each_loss,O(debit[1],down[1]),N(h('in total he','out of','some','rest','already'))),x-y*z,4)
    offer(A(chain,left,last,independent,down[1],N(h('from each','in all he','only'))),x-y*z,4)
    offer(A(chain,first,N(containers[2]),N(down[2]),O(spaces[2],additive[2]),O(total,left),O(same(1,2),A(hit[1],hit[2]))),x*y+z,3)
    # Joint requirement / inverse stock. A verified balance can be
    # negative only as a positive shortage or as an absolute comparison.
    goalcase=A(usable,none,three,N(split),N(splitform),O(target,distinguish),N(h('than','what was','how many left','each need','each require','groups are there')))
    offer(A(goalcase,first,goal[2],N(containers[2]),O(same(1,2),hit[2])),z-x*y,3)
    offer(A(goalcase,O(last,back),goal[0],independent,N(down[1])),x-y*z,3)
    offer(A(goalcase,first,goal[0],N(containers[2]),O(same(1,2),hit[2])),x*y-z,3)
    # Discrete container allocation and remainders. Check Euclidean
    # decomposition independently before accepting a rounded answer.
    fill=h('fit','holds','hold','seats','capacity','packs','pack','carry','contain','contains','loading','cars','buses','trips','full','fill','at most','at least','groups of','divided into')
    roundup=h('at least','needed','needs','least number','required','to take all','to carry','to fit','to hold','minimum','must','will it take','will be necessary','will it need')
    which_group=O(capacity,h('how many full','how many complete','how many groups','how many whole'))
    for use,a,b in [(two,x,y),(A(three,O(additive[1],spaces[1]),O(same(0,1),A(R['extra'][1],R['delta'][2]),A(spaces[1],R['delta'][2])),N(down[1])),x+y,z),(A(three,down[1],same(0,1)),x-y,z)]:
        swap=(a-b).bad
        stock=b.pick(A(swap,two),a)
        size=a.pick(A(swap,two),b)
        q,r=floor(stock,size)
        reconstruct=q*size+r
        valid=A(N(reconstruct.bad),c.same(reconstruct.bits,stock.bits),(r-size).bad)
        allocate=A(sizes,none,use,fill,valid,N(h('in total','total number of','contains a','more than','fill up','without any','how many more','altogether','how many additional','lots of','how many items are there')))
        offer(A(allocate,which_group,roundup,N(residual),N(h('how many can','how many could','maximum','how many students','how many people'))),q+Q([O(*r.bits)]+[0]*31),4)
        offer(A(allocate,h('full','whole','complete'),N(residual),N(roundup),which_group),q,3)
        offer(A(allocate,residual,h('left over','leftover','remainder','left after packing','left after filling'),N(roundup)),r,4)


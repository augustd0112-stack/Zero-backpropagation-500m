"""Build equations whose terms can have different repetition scopes."""
import arithmetic as ar
import witness
from chart7 import roles

def extend(E):
    R=roles(E)
    E['chart_roles7']=R
    c,s,t,Q,M,L=[E[k] for k in ('c','s','t','Q','magnitudes','lex')]
    A,O,N=c.all,c.any,c.inv
    h=s.has
    cards=[E[k] for k in ('one','two','three','four','five','six')]
    one,two,three,four,five,six=cards
    count=E['count']
    x,y,z,w,u,v=M
    with c.phase('read'):
        W=R['W']
        g=R['gap']
        ask=R['asked']
        unit_rate=g('per every each apiece individually respectively')
        # Bind a distributor to the clause containing the upcoming
        # numeral. "each. They lost" describes the preceding group.
        per_clause=c.bit()
        c.set(per_clause,A(N(O(L.number,R['stop'])),O(per_clause,A(N(R['q']),W('each every per apiece')))))
        dist=R['mark'](A(L.number,per_clause))[:6]
        per_item=R['mark'](A(N(R['q']),W('per each every'),ar._delay(c,W('from in inside on within of for to'))))
        out=g('give gives gave send sent return sell sells sold lose loses lost used ate eats removed take takes took left pays spent spend handed distributed deposited cuts removed handed recycled damaged donated discarded thrown borrowed missing stolen ruined smashed bad broken expired')
        part=g('of from out in which')
        pack=g('with filled contains have holds holding of containing comprise holds holding each')
        replace=g('found gained received earned added gives receives add supplies gets gets buys bought more returns returned put additional added another')
        fee=g('paid spends pays buys paid spending spent rent charge cost bill expenses fee price fees owes bills costs expense deducted spends food charges payment purchase purchased loses loses lost debt')
        want=g('requires wants want needs need goal target hopes plans reach enough costs afford price trying worth cost wants pay wants saving budget')
        have=g('have has had already saved saves deposited earns gets received owns currently now collected earned began started contains')
        explicit=g('next other after then instead later more another extra plus second additional')
        interval=g('daily monthly weekly hourly yearly annually')
        aunit=ar._delay(c,W('an a every each per'))
        pace=R['mark'](A(N(R['q']),aunit,W('minute hour day week month night year shift class trip time session workout sale item job mile kilometer')))
        missing=R['mark'](A(O(R['before'],ar._delay(c,W('were got was are'))),
             W('bad defective broken ruined missing sold lost cracked damaged eaten absent destroyed spilled rotten spoiled expired sick stolen unwanted')))
        oneoff=g('total single once extra additional flat initial fixed upfront left originally first down')
        article=R['mark'](A(N(R['q']),W('a an per each every'),t.is_('box','group','person','package','crate','bag','pack','team','day','batch','load','class','pupil','student','child','kid','carton','trip','week','bundle','row','shelf','table','item','month','year')))
        subquery=ask('fewer more difference less extra additional short longer')
        asks_rem=ask('left remaining remains still rest now keep kept usable good available working unbroken intact unaffected survive remain undamaged extra unused left money balance')
        asks_orig=ask('before initially originally first start started begin beginning')
        asks_consumed=ask('sold sell spent gave give lose use lost handed broken cracked damaged removed cut ate donated shared taken used bad defective')
        wants_count=ask('how many boxes packs groups bunches trips vehicles buses containers loads days hours packages least necessary need')
        bodybuy=g('bought buys purchased orders ordered stores has had packed collected found')
        paid=R['mark'](A(N(R['q']),W('$ dollars cents euros')))
        number_in_goal=R['mark'](A(R['q'],L.number))[:6]
    exclude=h('average/mean/median','ratio','percent','half/halves','times as','double/doubles/doubled','twice','triple/thrice/triples','older','younger','than','at the same rate','what time','probability','what date','in order','left of','north/south/east/west','how many letters','how many objects','how many words','options','number of words','how old','age','area/volume/radius','perimeter','discount','interest','per hour for','per week for','times per','dozen','cents','trillion','million','billion','negative','+','-','*','/','^','=', '%','sequence','pattern')
    live=A(s.count[10],E['query'],N(count[6]),N(exclude),N(E['numeric_separator']),N(E['overflow']),N(E['percentage']),N(E['fraction_word']),N(A(E['expr'],N(E['bad']))))
    def issue(mask,num,level=4):E['offer'](A(live,mask),num,level=level)
    def eq(a,b):return A(O(*a),c.same(a,b))
    def related(i,j):
        return O(*(eq(R[f][i],R[g][j]) for f in ('fst','snd') for g in ('fst','snd')))
    def matches(i):
        return O(*(eq(R[f][i],key) for f in ('fst','snd') for key in R['targets']))
    def ceil(a,b):
        q,m,zero,bad=witness._divide(c,a.bits,b.bits)
        return type(a)(c,q,O(zero,bad,a.bad,b.bad))+Q([O(*m)]+[0]*31)
    def gap(a,b):
        d=a-b
        return (b-a).pick(d.bad,d)
    cash=E['cash']
    money=O(*cash)
    cost=O(R['value_ask'],money)
    recurring=O(*interval,*pace,*unit_rate)
    duration=R['time_ask']
    period=O(*R['clock'])
    later=R['period']
    split=O(*R['explicit'],h('shared equally','evenly','divided','in each','in every'))
    grp=R['group']
    active=O(asks_rem,R['remain_ask'],h('total','altogether','together','in all'))
    demand=O(R['shortage_ask'],R['diff_ask'],h('to reach','need to','must','in order to','required','to meet','short of','can afford'))
    correction=O(asks_consumed,h('missing','damaged','spoiled','broken','bad','stolen','missing','used up','given away','sick','thrown','defective','lost','give','gives','gave'))
    clock=N(O(money,period,duration))
    plain=A(clock,N(asks_orig),N(subquery),N(split))
    # A defective count can apply once or per container. The amount
    # of good material G satisfies G + k*d = k*u for per-box loss,
    # while the total-loss interpretation has G + d = k*u.
    per_loss=A(three,clock,N(asks_orig),N(subquery),correction,grp[0],N(grp[1]),N(grp[2]),
               O(unit_rate[2],unit_rate[3]),O(pack[1],unit_rate[1],unit_rate[2],R['stock'][1]),
               N(related(0,2)),N(h('responsible for','later received','later bought')))
    repeated=O(A(dist[2],later[2]),per_item[2],per_item[3],A(unit_rate[3],N(h('in all','left in all'))),
        h('from each','in every','from every','out of each','per group','per pack','per box','on each','of each','every one','from all of the'))
    count_bad=O(asks_consumed,h('how many were lost','how many were damaged'))
    issue(A(per_loss,repeated,active,N(count_bad),N(related(0,1))),x*(y-z))
    issue(A(per_loss,repeated,count_bad,N(asks_rem),N(h('how many are not','how many were not'))),x*z,4)
    issue(A(per_loss,N(repeated),active,N(count_bad),O(R['passive'][2],missing[3],out[2]),N(related(0,1))),x*y-z)
    # Build a signed sum with the repetitions bound to their own
    # quantities. Only permit ordinary non-credit changes when the
    # recipient and transferred thing are not explicitly incompatible.
    per_group=A(plain,grp[0],N(grp[1]),O(unit_rate[1],unit_rate[2],pack[1]),N(related(0,1)))
    good=x*y
    debits=Q(0)
    all_signed=1
    foundloss=0
    for j in range(2,6):
        per=O(A(unit_rate[j+1],N(R['period'][j+1])),per_item[j+1],A(dist[j],R['period'][j]),h('each group lost','every group lost'))
        minus=O(R['minus'][j],R['passive'][j],missing[j+1])
        plus=O(R['plus'][j],A(replace[j],N(minus)))
        taken=M[j] * x
        size=taken.pick(per,M[j])
        good=good.plus(size,minus)
        debits=debits+size.pick(minus,Q(0))
        all_signed=A(all_signed,O(plus,minus),N(grp[j]))
        foundloss=O(foundloss,minus)
        valid=A(cards[j],all_signed,per_group,foundloss,N(h('gave each','to each of','for each of','divided among')))
        issue(A(valid,asks_rem,N(asks_consumed)),good,3)
        issue(A(valid,asks_consumed,N(asks_rem),R['total_ask']),debits,3)
    # Multiple fully specified lots are additive even if "bought"
    # occurs only once. A trailing adjustment attaches to the sum.
    pairs=A(clock,N(asks_orig),N(subquery),N(split),grp[0],grp[2],N(grp[1]),N(grp[3]),
            O(related(1,3),A(matches(1),matches(3))),O(unit_rate[1],pack[1],unit_rate[2]),O(unit_rate[3],pack[3],unit_rate[4]),
            N(R['minus'][2]),N(R['minus'][3]))
    joint=x*y+z*w
    issue(A(pairs,four,O(active,R['dispensed'],h('how many'))),joint)
    issue(A(pairs,five,O(R['minus'][4],R['plus'][4],missing[5]),active),joint.plus(u,O(R['minus'][4],missing[5])))
    issue(A(pairs,six,grp[4],related(1,5),N(grp[5]),N(R['minus'][4]),O(active,R['dispensed'])),joint+u*v)
    # Build two sides independently and test their equality. Select
    # the one unknown in a target/initial-at-hand/recurrence triple.
    timed_rate=[O(pace[i+1],interval[i+1],article[i+1]) for i in range(6)]
    saving=h('goal','target','saved','saving','save','afford','saving up','raise','put aside','set aside','needs','costs','price','reach','aim','pay for','to buy','still needs','finish','complete','enough')
    budgeting=A(three,duration,saving,N(period),N(asks_orig),O(*timed_rate),N(h('how much per','interest','percent','overtime','weeks in','hours in','every other')))
    for i,j,k in ((0,1,2),(0,2,1),(1,2,0)):
        a,b,velocity=M[i],M[j],M[k]
        valid=A(budgeting,timed_rate[k],N(timed_rate[i]),N(timed_rate[j]),O(N(money),A(cash[i],cash[j],cash[k])))
        goal=a.pick((b-a).bad,b)
        start=b.pick((b-a).bad,a)
        rem=goal-start
        number=ceil(rem,velocity)
        reached=start+number*velocity
        previous=start+(number-Q(1))*velocity
        verified=A(N(reached.bad),N(previous.bad),N((reached-goal).bad),(previous-goal).bad)
        issue(A(valid,verified),number)
    # Transfer an amount over a repeating period after reserving a
    # fixed stock at the start. The two types commute on one side of
    # the schedule, so first/last positions need not be assumed.
    remain=A(plain,asks_rem,N(recurring),N(R['dispensed']))
    balance=x
    allchanges=1
    for i in range(1,6):
        change=O(R['minus'][i],R['passive'][i],missing[i+1])
        plus=O(R['plus'][i],h('another','extra','were added','added','received','more arrived'))
        allchanges=A(allchanges,O(change,plus))
        balance=balance.plus(M[i],change)
        if i<2:continue
        issue(A(cards[i],remain,allchanges,N(grp[0]),*(O(related(0,j),N(O(*R['fst'][j])),missing[j+1]) for j in range(1,i+1))),balance,3)
    # A complementary term (e.g. still needed to make a full group)
    # is a residual modulo group size, not the ordinary remainder.
    qgroup=h('complete','full','evenly','equal groups','no leftovers','without any left','no remainder','fill','fit','divisible','fill up','perfectly','exactly')
    minimum=h('how many more','how much more','how many extra','how many additional','fewest more','least number of')
    for src,capacity,condition in [(x,y,two),(x+y,z,A(three,R['join'][1],N(out[1]))),(x-y,z,A(three,out[1]))]:
        amount=ceil(src,capacity)*capacity-src
        issue(A(condition,clock,qgroup,minimum,N(h('how many more groups','more boxes','more packages','more containers','more trips','more buses','more cars')),N(asks_orig)),amount,3)


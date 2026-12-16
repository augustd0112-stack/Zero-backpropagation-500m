"""A bounded span chart for compositional quantitative reading.

One representation per contiguous span. Scored alternatives share their
children. All ranking, assembly, arithmetic checking and backtracking are
part of the graph, including the validity masks at each branch.
"""
from collections import namedtuple
import arithmetic as ar
import witness
from netstory import UNITS, words

Node=namedtuple('Node','val valid score key qualifier asks fee time pack rate denom loss gain unit known')
WIDTH=11

def roles(E):
    c,t,L,s,C=[E[k] for k in ('c','t','lex','s','count')]
    A,O,N=c.all,c.any,c.inv
    with c.phase('read'):
        def W(v):return L.is_(*words(v))
        def delay(bit):return ar._delay(c,bit)
        before=delay(L.number)
        after=delay(before)
        question=W('what how determine calculate')
        stop=W('. ! ? ;')
        q=c.bit()
        c.set(q,O(question,A(q,N(O(stop,W('if assuming given suppose supposing when unless provided'))))))
        at=[A(N(bit),C[i-1] if i else 1) for i,bit in enumerate(C)]
        def mark(b):return [ar._sticky(c,A(f,b)) for f in at]
        def gap(forms):return mark(A(W(forms),N(q)))
        def item(forms):return mark(A(W(forms),before))[1:]
        def asked(forms):return ar._sticky(c,A(q,W(forms)))
        # Type keys for nouns, subtypes, distributive denominators and
        # event actors. Stems supplement the raw ID for plural matching.
        root=delay(t.root) if hasattr(t,'root') else [0]*16
        key=c.pick(O(*root),root,L.id)
        ignored=W('a an the this that those these on into inside for from of to with than and or at between but of them has is have had there each per every also more less were was are all if in he she it they its her his their were can will would is are did do does will would after now when as until over by then bought sold gets spent sells costs cost earns uses gives this just only')
        nominal=A(L.word,N(L.numeral),N(ignored),N(question))
        def collect(signal,start=1):
            fields=[]
            for a in at[start:start+6]:
                f=c.reg(16)
                ar._write(c,f,A(signal,a),key)
                fields.append(f)
            return fields
        fst=collect(A(before,nominal))
        snd=collect(A(after,delay(A(before,nominal)),nominal))
        tail=collect(A(nominal,delay(W('each per a an every')),N(q)))
        types=collect(A(nominal,t.is_('cost','costs','priced','sells','sold','sell','worth','are','have','contains','is','take','takes','need','needs','can','produce','produces','contain')),0)
        # Event field resets at each number. This avoids assigning a
        # previous withdrawal to a price or the duration it spans.
        outgoing=O(A(L.is_('set','sets','put','puts'),t.is_('aside','away')),W('gives gave give giving hands hand handed passes passed lends lent loses lost lost donated donates donate sells sell selling sold sends sent consumes consumed eats eats ate eat eaten use used uses drinks drank drink paid pay pays spends spent spending breaks broke discarded threw throws misplaced reserved taken took takes cuts cut threw removed removes donated destroys destroyed drops dropped borrowed distributed allocated shared left leave leaves dies died quit quits walked went leaks pumped depleted missing'))
        incoming=W('bought buy buys receives received receive brought picked picked gets get got found finds add added adds collected collects grew caught earned earns saved saves raised won gained made makes produced produces plants planted grew grew builds built purchased collects collected joined joins arrived comes came takes harvested filled collected gathers gathered placed refilled deposited returned puts')
        owned=W('had has have started contains contain contained held holds were owned owns is are stores stocked started began planned plans need needs required requires wanted wants wants brought ordered bought')
        state=c.reg(3)
        change=O(outgoing,incoming,owned)
        ar._write(c,state,O(change,stop,L.number),[outgoing,A(incoming,N(outgoing)),A(owned,N(outgoing))])
        minus,plus,stock=[mark(A(f,L.number))[:6] for f in state]
        passive=mark(A(N(q),O(before,delay(W('were are was got went get fell'))),W('missing stolen broken rotten spoiled eaten bad destroyed lost damaged absent removed defective ruined sold left donated taken dead failed sick wet gone discarded wasted lost expired unfit')))[1:]
        group=item(UNITS['group']+' '+UNITS['actor']+' clubs departments households cartons groups boxes busses pages shelves sections stores piles sets bands trays packets packages companies buses seats rows crates bundles bags handfuls stacks boxes yards packs collections pairs loads bunches')
        clock=item('day days minute minutes hour hours week weeks night nights month months seconds years year seconds second')
        cash=item('dollar dollars cents cent pound pounds euro euros')
        conditional=mark(A(q,L.number))[:6]
        period=mark(A(stop,N(q)))
        join=gap('or plus and also more additional extra another together including besides both')
        transfer=gap('each per every apiece separately individually respectively')
        bundle=gap('contain contains containing hold holds held filled fill full fits carry capacity seats consists including packed packs with of made produces takes requires')
        explicit=gap('among equally evenly divided split distributed shared share divides separate separated dividing')
        deficit=gap('goal target wants wanted needs need hopes plans requires required costs must complete buy wants finish enough promised total amount supposed')
        whole=gap('in total all sum altogether together counted combined overall')
        rem=gap('rest remainder remaining left others other rest balance unused unsold still unspent')
        delta=gap('more less fewer than extra longer shorter bigger additional smaller higher larger lower older cheaper less')
        comparing=gap('than')
        reverse=gap('originally start originally beginning first')
        per_prev=mark(A(before,W('each apiece')))
        during=gap('over within for during at until in throughout by across after')
        scale=gap('times every daily yearly hourly weekly monthly')
        rate=gap('per apiece every each daily monthly weekly yearly annually hourly')
        cut=gap('gave gives give lost donated used sold threw spent remove ate bought paid taken eats takes took cut sells drinks donates left handed placed')
        extra=gap('bought purchased received found gets got another extra more added new joined brought earns deposited')
        transfer_ask=asked('gave give hand sold sell sent bought lose lost used break broke ate spend spent donate donated receive get received collected earn earned need distribute use pay paid put take takes drink eat')
        before_ask=asked('original initially originally first start started begin before beginning')
        remain_ask=asked('left remain remains remaining still keep kept now owns own end ended finish spare unused available rest unsold have has balance leftover unspent stayed change stay')
        diff_ask=asked('more difference less fewer longer further shorter extra additional greater cheaper farther ahead larger behind')
        shortage_ask=asked('need needed needs short required enough lack missing reach require minimum least necessary')
        total_ask=asked('total sum all altogether together overall combined entire both collectively')
        scale_ask=asked('each every per apiece single one individually')
        time_ask=asked('long weeks days hours minutes months years days seconds')
        value_ask=asked('costs cost price earn earned earns paid pay spend spent money revenue cash dollars worth income charge charges salaries charged receive make profit')
        dispensed=asked('sold sell gave give donated donate use used lost spent spend made collected bought buy earn received get pay paid purchase purchased ate consume eat hand distribute')
        component=asked('other others another rest remaining second last third final one rest unknown left')
        asknum=O(*conditional)
        qnum=ar._sticky(c,A(q,L.number))
        bits=c.reg(4)
        # Extract the head and the possible classifier in the requested
        # noun phrase without forcing either to be in a fixed lexicon.
        seed=A(q,W('many much number amount'))
        consume=A(q,nominal,N(W('different combined remaining additional extra other fewer left total whole full separate new largest least fewest small possible many much number amount did does minimum maximum still needed')))
        ar._write(c,bits,O(seed,consume,stop),c.pick(seed,[1,0,0,0],c.pick(stop,[0]*4,[0]+bits[:-1])))
        targets=[c.reg(16) for _ in range(2)]
        for b,f in zip(bits,targets):ar._write(c,f,A(b,consume),key)
    return locals()

def extend(E):
    c,s,t,Q,offer=[E[k] for k in ('c','s','t','Q','offer')]
    O,A,N=c.any,c.all,c.inv
    h=s.has
    r=E.get("chart_roles7") or roles(E)
    C=E['count']
    terms=E['magnitudes']
    cards=[E[k] for k in ('one','two','three','four','five','six')]
    one,two,three,four,five,six=cards
    x,y,z,w,u,v=terms
    def eq(f,g):return A(O(*f),c.same(f,g))
    def typed(i,key):return O(eq(r['fst'][i],key),eq(r['snd'][i],key))
    cash=[O(E['money'][j],r['cash'][j]) for j in range(6)]
    fee=O(*cash)
    period=O(*r['clock'])
    # Leave symbolic tasks, option prompts and questions that require a
    # nonnumeric answer on their previous path. A statement is not a query.
    exclude=h('alphabetical','alphabetically','how many words','how many letters','how many characters','letters in','different ways','combinations','possibilities','binary','digits','objects are there','objects do i','what time','what day','which of','following','order of','next number','sequence','pattern','perimeter','area','angle','degrees','north','south','east','west','coordinate','starting point','options','how many times does','positions','probability','median','prime','equation','what year','how old','age','older than','younger than','square root','on the left','day of','number line','temperature','billion','million','trillion','simplify','plus','minus','negative','what date','rate of change','rectangle','on average','average','mean','median','how many steps')
    frac=O(E['percentage'],E['fraction_word'],h('half/halves/quarter/quarters/thirds/fourths/fifths','percent/percentage','%','ratio','/','two thirds','one third'))
    multiple=h('twice','double','doubled','doubles','thrice','triple','tripled','triples','times as','times more','times less','times the','as many as','as much as','how many times')
    trigger=O(E['query'],h('how high','how expensive','what amount','how many','how much','what proportion','what number','find the number','find the total','how long','what will','how far','what would','what is','what are','how large','calculate the','what was','what does','what should','how fast','how tall','how big','how heavy'))
    base=A(trigger,C[1],N(C[6]),N(E['overflow']),s.count[9],N(exclude),N(A(E['expr'],N(E['bad']))),N(h('=','+','*','<','>','^','@','#')),N(frac),N(multiple),N(E['numeric_separator']))
    money=O(r['value_ask'],A(fee,h('how much','cost of','total price','total amount','in dollars','cost altogether')))
    deficit=O(r['shortage_ask'],h('needed','to reach','short of','still need/needs','to meet','left to','how many more','have to','how much more'))
    backwards=O(r['before_ask'],h('at the start','originally','to begin with','at first','what was the original'))
    delta=O(r['diff_ask'],E['more'],h('what is the difference','how far apart','how much longer'))
    left=O(r['remain_ask'],h('left over','the rest','still has/have','what remains','how many remain','how much remains'))
    overall=O(r['total_ask'],h('altogether','combined','in all','in total','all together','between them','how many in','total amount','the sum','how much altogether','overall'))
    split=O(*r['explicit'],h('equally','apiece','divided','how many each','each get','equally divided','shared among','an equal','equal number','per person'))
    each=O(r['scale_ask'],h('in each','for each','can be made','how many full','how many can','how many could','how many trips','how many groups','how many bags','how many boxes'))
    rate=O(*r['rate'],*r['scale'],h('a piece','each','per','every','each day'))
    needgroups=O(h('how many more','how many full','how many complete','how many packages','how many groups','how many sets','how many bags','how many boxes','how many trips','how many buses','how many tables','how many cars','how many packs','how long','how many hours/minutes/days/weeks'),r['time_ask'])
    div=O(split,each,r['time_ask'],A(needgroups,N(delta)))
    known=O(*r['deficit'],h('goal','in total','had a total','out of','all of','consists of','to reach','in the group','of them','of these','the rest'))
    subtract=O(r['minus'][1],*r['minus'][2:],*r['passive'],h('out of','the rest','were not','did not','remaining','instead of','missing','used up','returned','away','removed','left over','after','used','lost','gave','sold','spent','how many are left'))
    reverse=O(*r['comparing'],h('less than','fewer than','more than'))
    demand=O(deficit,delta,A(left,subtract),h('remain/remains/remaining','how many other','how many of the','the rest','the remainder','how much is left'))
    direct=A(base,N(backwards),N(reverse))
    # Primitive scores are integer description costs with fixed priorities.
    # Forms disallowed by type or arithmetic are masked before comparison.
    # Width 11 exceeds the sum of the five largest local score bounds.
    def bitsval(n):return c.const(n,WIDTH)
    def greater(a,b,atleast=1):
        return c.threshold([(bit,1<<j) for j,bit in enumerate(a)]+[(bit,-(1<<j)) for j,bit in enumerate(b)],atleast)
    def plus(a,b):return ar._addc(c,a,b)[0]
    def score(base_score,*pairs):
        # Each simultaneously true item contributes its weight by an
        # enabled constant. The binary adders are the popcount reduction.
        work=[bitsval(base_score)]+[[wire if bit else 0 for bit in bitsval(n)] for n,wire in pairs]
        while len(work)>1:
            work=[plus(work[i],work[i+1]) if i+1<len(work) else work[i] for i in range(0,len(work),2)]
        return work[0]
    def gt(a,b):return (b-a).bad
    def gap(a,b):
        d=a-b
        return (b-a).pick(d.bad,d)
    def upward(a,b):
        q,m,b0,error=ar._divide(c,a.bits,b.bits)
        return type(a)(c,q,O(a.bad,b.bad,b0,error))+Q([O(*m)]+[0]*31)
    asks=[O(*(typed(i,key) for key in r['targets'])) for i in range(6)]
    pos=r['plus']
    neg=[O(b,d) for b,d in zip(r['minus'],r['passive'])]
    entity=r['group']
    time=r['clock']
    # Source-to-target relation between a later verb and an earlier noun.
    # Resolve lookup within a question by first or second noun token.
    def sametype(i,j):
        return O(typed(i,r['fst'][j]),typed(i,r['snd'][j]),A(cash[i],cash[j]))
    def evidence(i,j):
        return O(typed(i,r['tail'][j]),typed(j,r['tail'][i]),typed(i,r['types'][j]),typed(j,r['types'][i]))
    # Solve an unknown in a three-way ratio by canceling a shared unit.
    # Substitute back to reject truncated quotients and missing factors.
    scalequery=O(r['asknum'],h('at that rate','at this rate','same rate','same speed','same price','same pace','another','same cost','how many can','how many will','how many would','how long would','could she','could he','in order to','to make','can she','could they','for the same'))
    job=O(h('same job','same work','same task','same distance','same project','as fast','workers','do the work','working together'),A(r['time_ask'],O(*entity)))
    special=h('discount','tax','hours and','minutes and','convert','inches','dozen','dimes','nickels','quarters','cents','cent','hour and','a week','per week','in a year','yearly','overtime','a day','an hour','per hour','a minute','a month','profit','percent','pairs','a pair','days a week','mph','weeks','a dozen')
    plain=A(direct,N(special))
    for i,j in ((0,1),(1,0)):
        ref,b=terms[i],terms[j]
        cancel=A(three,plain,sametype(i,2),N(sametype(i,j)),N(sametype(j,2)),N(subtract),N(overall),N(delta),N(split),N(job),N(h('how many minutes/hours/seconds/weeks','can hold','each holds','capacity','fit into')))
        out=b*z/ref
        relation=A(O(*ref.bits),c.same((out*ref).bits,(b*z).bits))
        offer(A(cancel,scalequery,relation,O(asks[j],A(money,cash[j]),r['time_ask']),N(h('left','rest','after'))),out,level=3)
        offer(A(cancel,scalequery,relation),out,level=2)
    # Linear comparison chains. Each mention is a named event or an
    # offset from the last one. The accumulated sum is independent of
    # the requested final unknown.
    less=[O(E['fewer'][i],E['reduction'][i]) for i in range(7)]
    more=E['extra']
    difference=O(*less,*more,h('more than','fewer than','less than','greater than','higher than','shorter than','not as many'))
    head=A(plain,N(rate),N(fee),N(period))
    for i,j in ((0,1),(1,0)):
        d,b=terms[i],terms[j]
        marked=O(less[i+1],more[i+1])
        lessflag=less[i+1]
        amount=b.plus(d,lessflag)
        cmp=A(base,two,N(backwards),N(rate),difference,marked,N(delta),N(period),N(h('average','discount','on sale','tax','share','profit')))
        # A known total T and difference D imply smaller=(T-D)/2.
        part=(b-d)/Q(2)
        first=(part+d).pick(lessflag,part)
        second=part.pick(lessflag,part+d)
        secondtarget=O(asks[i],r['component'])
        offer(A(cmp,r['comparing'][i+1],N(overall),O(*r['whole'],h('between them','together','in total','in all','a total of')),N(sametype(0,1))),second.pick(secondtarget,first),level=2)
        offer(A(cmp,overall,r['comparing'][i+1],N(r['whole'][0]),N(r['whole'][2])),amount+b,level=2)
        offer(A(cmp,N(overall),r['comparing'][i+1],N(known)),amount,level=2)
    # Add signed offsets while keeping absolute quantities separate.
    prior=x
    aggregate=x
    for j in range(1,5):
        term=terms[j]
        step=O(less[j+1],more[j+1],r['comparing'][j+1])
        prior=prior.plus(term,less[j+1]).pick(step,term)
        aggregate=aggregate+prior
        if j>1:
            cmp=A(cards[j],base,N(period),N(fee),N(rate),reverse,N(backwards),N(split),N(delta),N(r['whole'][0]))
            offer(A(cmp,overall),aggregate,level=2)
            offer(A(cmp,N(overall),r['comparing'][j+1]),prior,level=1)
    # A query may be about the amounts transferred, not the inventory.
    # Match the action against the question and mask unrelated amounts.
    # When distribution and pricing do not apply, support sequences of
    # different kinds of withdrawals and receipts as independent ledgers.
    with c.phase('read'):
        mask_stack=[]
        for forms in ('gave give give gives giving hands handed hand distributed shared donated donate sent send gave','eat eats eaten ate consumes consume used uses use drink drinks drank','sold sells selling sell','buy buys purchased purchases bought order ordered','found collected received got get earned makes made earns produced collected','lost loses breaks broke discarded removed threw'):
            ask=r['asked'](forms)
            signs=r['gap'](forms)
            mask_stack.append((ask,signs))
    matching=[O(*(A(q,z[i]) for q,z in mask_stack)) for i in range(6)]
    byaction=Q(0)
    matching_noun=Q(0)
    active_lex=O(*(q for q,_ in mask_stack))
    available=O(*r['stock'])
    net=Q(0)
    line_balance=Q(0)
    noncash=A(base,N(fee),N(period),N(reverse),N(rate),N(backwards),N(split),N(r['time_ask']),N(special))
    for j in range(6):
        byaction=byaction+terms[j].pick(matching[j],Q(0))
        matching_noun=matching_noun+terms[j].pick(asks[j],Q(0))
        net=net.plus(terms[j],neg[j] if j else 0)
        line_balance=line_balance.plus(terms[j].pick(asks[j],Q(0)),neg[j] if j else 0)
        if j<1:continue
        action=A(noncash,N(O(*entity)),cards[j],active_lex,N(delta),N(left),O(*matching[:j+1]),N(h('still','before','need','enough','left','after','given that','the rest','remaining','should','must')))
        designated=A(O(overall,r['dispensed']),N(h('also','altogether','both','in all','together')))
        offer(A(action,c.ge(2,*matching[:j+1]),N(h('also','and then','remaining','rest'))),byaction,level=3)
        offer(A(action,designated,r['stock'][0],N(matching[0])),byaction,level=2)
        if j>1:
            mixed=A(c.ge(2,*asks[:j+1]),N(A(*asks[:j+1])))
            offer(A(noncash,cards[j],mixed,asks[0],O(left,overall),N(delta),N(known),N(r['dispensed']),N(h('missing','of them','rest'))),line_balance,level=4)
            offer(A(noncash,cards[j],mixed,N(subtract),N(demand),overall,N(known)),matching_noun,level=3)
            offer(A(noncash,cards[j],mixed,N(subtract),N(demand),N(known)),matching_noun,level=2)
            signed=A(available,O(*neg[1:j+1]),O(*pos[1:j+1]),*(O(neg[k],pos[k]) for k in range(1,j+1)))
            offer(A(noncash,cards[j],signed,left,N(delta),N(r['dispensed'])),net,level=3)


    # Use the declared goal once. Cardinality of a set of contributors
    # is a label on the group, not a second contribution to the target.
    target=A(plain,deficit,N(fee),N(rate),N(period),r['deficit'][0],N(split))
    label=A(four,target,entity[1],N(asks[1]),O(pos[2],r['extra'][2]),r['join'][3])
    offer(A(label,N(neg[3])),x-z-w,level=4)
    # A common capacity applied to a list of disjoint groups. Check for
    # a later local override giving an explicit yield of another type.
    phrase=h('holds','hold','can fit','contains','contain','fits','can carry','each','apiece')
    coupled=A(plain,four,N(fee),N(period),N(split),overall,phrase,N(delta),N(left),N(subtract))
    separate=A(sametype(0,3),sametype(1,2),N(sametype(0,1)),O(entity[1],entity[2]))
    offer(A(coupled,separate,O(asks[0],asks[3])),x*y+z*w,level=4)
    bundle=A(plain,three,entity[0],N(entity[1]),N(entity[2]),N(fee),N(period),overall,N(delta),
             rate,r['join'][2],N(split),N(sametype(0,1)),N(sametype(0,2)),N(neg[2]),N(pos[2]))
    offer(A(bundle,O(r['rate'][1],r['rate'][3]),N(r['period'][2])),x*(y+z),level=3)
    # Solve the residual before allocating the remaining stock.
    allocation=A(direct,three,split,each,N(fee),N(period),N(neg[2]),N(pos[2]),O(neg[1],h('set aside','the rest','remaining ones')),N(h('total number','in each box originally')))
    offer(A(allocation,O(r['explicit'][2],r['explicit'][3]),N(r['rate'][1])),(x-y)/z,level=4)
    # Parallel max-sum chart. A node carries type constraints, the
    # expression's value and a short backpointer, not a stored answer.
    # For a fixed set of children, the best valid local rule can be
    # chosen before adding their common subtree score.
    derivations=c.computations
    del c.computations
    chart={}
    edges={}
    matches={}
    stop=r['period']
    prefix=r['rate']
    bridge=r['bundle']
    using=O(div,rate,*r['bundle'])
    qdifference=O(delta,h('difference','how many more','how much more','additional'))
    for i,val in enumerate(terms):
        key=r['fst'][i]
        sub=r['snd'][i]
        # A secondary noun is useful in phrases such as "six red pens".
        # Drop a verb that happens to follow a unit.
        denom=r['tail'][i]
        potential=O(A(prefix[i+1],N(stop[i+1])),r['per_prev'][i+1],A(prefix[i],O(entity[i],r['during'][i])))
        unit=O(*key)
        chart[i,i+1]=Node(val,N(val.bad),bitsval(0),key,sub,asks[i],cash[i],time[i],entity[i],potential,denom,neg[i],pos[i],unit,r['stock'][i])
    def prefix_of(lft,rgt):return O(eq(lft.denom,rgt.key),eq(lft.denom,rgt.qualifier))
    def best(candidates):
        # Stable lexicographic reduction with explicit validity bits.
        indices=[]
        enough=0
        points=[0]*WIDTH
        for permit,number,_ in candidates:
            improve=A(permit,O(N(enough),greater(number,points)))
            points=c.pick(improve,number,points)
            enough=O(enough,permit)
            indices.append(improve)
        flags=[0]*len(indices)
        pending=1
        for k in reversed(range(len(indices))):
            flags[k]=A(pending,indices[k])
            pending=A(pending,N(indices[k]))
        return flags,enough,points
    def merge(candidates):
        flags,live,confidence=best(candidates)
        nodes=[v for _,_,v in candidates]
        def mux(get,n):return c.select([(bit,get(v)) for v,bit in zip(nodes,flags)],n)
        def anykey(f):return O(*(A(bit,getattr(v,f)) for v,bit in zip(nodes,flags)))
        def typedword(f):return mux(lambda obj:getattr(obj,f),16)
        result=type(x)(c,mux(lambda obj:obj.val.bits,32),N(live))
        node=Node(result,live,confidence,typedword('key'),typedword('qualifier'),
           anykey('asks'),anykey('fee'),anykey('time'),anykey('pack'),anykey('rate'),
           typedword('denom'),anykey('loss'),anykey('gain'),anykey('unit'),anykey('known'))
        return node,flags
    def reduced(i,k,j,L,R,top):
        u=L.val
        v=R.val
        typed_same=O(eq(L.key,R.key),eq(L.key,R.qualifier),eq(L.qualifier,R.key),eq(L.qualifier,R.qualifier))
        same=O(typed_same,A(L.fee,R.fee))
        unlike=A(N(same),L.unit,R.unit)
        alone=c.xor(L.asks,R.asks)
        prices=c.xor(L.fee,R.fee)
        people=c.xor(L.pack,R.pack)
        clock=c.xor(L.time,R.time)
        factor=O(people,prices,clock)
        packed=O(A(L.pack,N(R.pack)),A(R.pack,N(L.pack)))
        sentence=stop[k]
        known_total=A(i==0,O(r['deficit'][0],L.known,known))
        continued=A(r['join'][k],N(r['comparing'][k]))
        dense=A(j-i==2,N(sentence))
        distributor=O(A(prefix[k],N(sentence)),A(prefix[j],N(stop[j])),r['per_prev'][j],A(prefix[i],N(neg[k]),N(pos[k]),N(sentence)))
        transfer=O(R.loss,R.gain)
        directed=A(R.loss,N(R.gain))
        other=O(r['rem'][k],r['rem'][j],r['passive'][j-1],r['whole'][i])
        # Rate binding: one endpoint supplies the denominator of the
        # other or a group count is explicitly followed by its contents.
        first,second=prefix_of(L,R),prefix_of(R,L)
        directlink=O(first,second,A(dense,evidence(i,k)))
        expl=A(bridge[k],N(sentence),N(continued),N(same),O(L.pack,R.pack,L.rate,R.rate,prices))
        expand=A(distributor,N(same),N(r['explicit'][k]))
        spatial=O(A(r['during'][k],O(R.time,L.time),N(same)),A(prices,N(same),N(L.time),N(R.time)))
        pair=A(N(same),O(directlink,expl,expand,spatial,A(factor,rate)),N(r['explicit'][k]))
        impulse=A(transfer,N(distributor),N(pair))
        split_here=O(r['explicit'][k],A(r['explicit'][j],N(same)),A(top,div,N(same),O(people,rate,prices)))
        united=A(top,overall,N(delta),N(demand))
        takeaway=A(directed,N(pair),O(same,sentence,top))
        partial=A(top,demand,N(united))
        finaldiv=A(top,div,N(delta),N(demand),N(same))
        reverse_div=O(A(R.asks,N(L.asks),N(L.fee),N(R.fee),N(L.pack),N(R.pack),N(overall)),A(L.pack,R.asks,N(R.pack),N(R.fee)),A(L.fee,N(R.fee),N(money),R.rate))
        # Preserve the direction that expresses a group count, except
        # where the two fields have the same type and a ratio is asked.
        turn=A((u-v).bad,O(same,reverse_div,prices,r['explicit'][k],L.pack,L.rate))
        numerator=v.pick(turn,u)
        divisor=u.pick(turn,v)
        product=u*v
        quotient=numerator/divisor
        # Verify the arithmetic assignment by reconstructing the
        # source amount. Inexact divisions have no outgoing edge.
        rec=quotient*divisor
        valid_div=A(N(quotient.bad),N(rec.bad),c.same(numerator.bits,rec.bits),O(*divisor.bits))
        swapped=(u-v).bad
        larger=v.pick(swapped,u)
        smaller=u.pick(swapped,v)
        diff=larger-smaller
        plusval=u+v
        # Scores count syntactic and dimensional evidence. Costs are
        # fixed integers. No corpus frequencies or answer labels enter.
        score_add=score(4,(8,same),(4,continued),(4,A(continued,same)),(4,A(L.asks,R.asks)),(4,R.gain),
            (6,A(L.loss,R.loss)),(3,A(sentence,N(pair))),(7,united),(4,A(united,N(pair))),(7,A(united,same)),
            (3,A(N(factor),N(rate))),(5,A(N(top),L.gain,R.gain)),(4,A(continued,N(factor))))
        score_sub=score(1,(4,same),(11,takeaway),(6,impulse),(6,A(known_total,other)),(7,A(known_total,partial)),
            (3,A(dense,R.loss)),(8,A(known_total,delta,top)),(6,A(top,known_total,deficit)),(11,partial),
            (8,A(top,qdifference)),(3,A(top,left)),(6,A(top,other,N(united))), (8,A(top,left,directed)))
        score_mul=score(0,(14,directlink),(6,dense),(9,expl),(10,expand),(8,spatial),(8,A(pair,factor)),(4,alone),
            (5,A(unlike,distributor)),(11,A(packed,expand)),(6,A(money,prices)),(6,A(L.rate,R.time)),
            (6,A(R.rate,L.time)),(8,A(top,pair,N(div),N(demand))), (4,A(dense,N(same),O(rate,distributor))))
        score_div=score(0,(11,split_here),(9,A(r['explicit'][k],N(same))),(14,finaldiv),
            (7,A(top,each)),(6,A(top,r['time_ask'])),(7,A(people,div)),(8,A(prices,fee,N(money),N(left))),
            (4,A(top,alone)),(10,A(top,r['scale_ask'],each)),(7,A(top,needgroups,rate)))
        plus_ok=A(N(plusval.bad),N(A(R.loss,N(L.loss),N(pair),N(top),i==0,L.known,N(continued))))
        sub_ok=A(N(diff.bad),N(A(i>0,L.loss,R.loss,N(top))),O(directed,partial,other,delta,A(top,demand),A(subtract,left,N(pair))),
                 O(N(swapped),delta,deficit,N(L.known),backwards))
        mul_ok=A(N(product.bad),O(pair,distributor,directlink,spatial,A(rate,unlike)),N(A(L.fee,R.fee)),
                 N(A(same,N(directlink))),N(A(top,finaldiv)),N(A(top,demand,N(prices),N(directlink),N(united),directed)))
        div_ok=A(valid_div,split_here,N(A(top,united,N(r['scale_ask']))),N(A(top,fee,money,N(each),N(r['time_ask']))))
        # Use one winner indicator per arithmetic rule in the selected
        # split to keep traces exact without enumerating nested trees.
        values=[plusval,diff,product,quotient]
        selectors,ok,points=best(list(zip([plus_ok,sub_ok,mul_ok,div_ok],[score_add,score_sub,score_mul,score_div],values)))
        add,sub,mul,divided=selectors
        val=type(x)(c,c.select([(f,o.bits) for f,o in zip(selectors,values)],32),N(ok))
        rhs=O(A(mul,O(A(R.fee,N(L.fee)),A(L.pack,N(R.pack),N(L.fee)),A(L.time,N(R.time)),A(second,N(first)),A(R.asks,N(L.asks),N(L.fee)))),
              A(divided,turn),A(add,N(L.unit),R.unit))
        coin=O(A(add,L.fee,R.fee), A(sub,L.fee,R.fee),A(mul,O(L.fee,R.fee)),A(divided,L.fee,N(R.fee),N(turn)))
        out_left=O(mul,divided)
        def carry(key):return c.mux(rhs,getattr(R,key),getattr(L,key))
        def word(key):return c.pick(rhs,getattr(R,key),getattr(L,key))
        live=A(L.valid,R.valid,ok)
        node=Node(val,live,plus(plus(L.score,R.score),points),word('key'),word('qualifier'),
             c.mux(out_left,carry('asks'),O(L.asks,R.asks)),coin,carry('time'),carry('pack'),
             A(add,L.rate,R.rate),c.pick(add,word('denom'),[0]*16),
             O(L.loss,A(out_left,R.loss)),O(L.gain,A(out_left,R.gain)),carry('unit'),L.known)
        # Trace operands are the actual (possibly reversed) operands.
        flip=O(A(sub,swapped),A(divided,turn))
        line=(c.pick(flip,v.bits,u.bits),[O(sub,divided),O(mul,divided),0],c.pick(flip,u.bits,v.bits),val.bits)
        return node,line,selectors
    for length in range(2,7):
        for i in range(0,7-length):
            j=i+length
            candidates=[]
            traces=[]
            top=cards[j-1] if i==0 else 0
            for k in range(i+1,j):
                v1,v2=chart[i,k],chart[k,j]
                value,trace,ops=reduced(i,k,j,v1,v2,top)
                candidates.append((value.valid,value.score,value))
                traces.append((k,trace,ops))
            result,flags=merge(candidates)
            chart[i,j]=result
            edges[i,j]=[(f,split,*tr) for f,(split,*tr) in zip(flags,traces)]
    c.computations=derivations
    def proof(size):
        def show(fire):
            used={(0,size):fire}
            reports=[]
            for n in reversed(range(2,size+1)):
                for i in range(0,size-n+1):
                    j=i+n
                    for gate,k,line,_ in edges[i,j]:
                        chosen=A(used.get((i,j),0),gate)
                        for span in ((i,k),(k,j)):
                            used[span]=O(used.get(span,0),chosen)
                        reports.append((chosen,line))
            for valid,line in reversed(reports):witness.equation(c,valid,*line)
        return show
    # Root requirements guard strongly typed answers and prevent
    # partition, average or measured-time queries from being treated as
    # unrelated inventory additions. Evidence for each merge matters.
    for n in range(2,7):
        root=chart[0,n]
        acceptable=A(direct,cards[n-1],root.valid,N(h('date of','start with','at the start','cent/cents','inches','cost per hour','every other','two times','each way')))
        compatible=O(N(fee),A(money,root.fee),A(N(money),N(root.fee)))
        add,sub,mul,quo=[O(*(A(f,ops[q]) for f,k,line,ops in edges[0,n])) for q in range(4)]
        typed_root=O(A(overall,add),A(delta,sub),A(left,sub),A(quo,div),A(mul,rate),A(asks[0],subtract,sub))
        coherent=A(compatible,N(h('each pack','per pack','from each','each pile','missing','stolen','each of')),typed_root,N(special),N(period),N(h('double','in all there','how much more than','in total there','different','instead of')))
        checked=A(acceptable,coherent,N(E['strong6']),N(split),N(h('each of','each took','stolen','missing','the remaining')),greater(root.score,bitsval((n-1)*25),0),
                 O(A(sub,N(fee),left,subtract),A(quo,split,N(fee)),A(add,overall,N(fee),N(subtract),N(r['dispensed']))))
        offer(checked,root.val,level=3,proof=proof(n))
        strong=A(acceptable,coherent,N(O(A(n>=3,rate,overall,N(delta)),A(n>=3,r['dispensed'],left))),greater(root.score,bitsval((n-1)*15),0))
        offer(strong,root.val,level=2,proof=proof(n))
        offer(A(acceptable,compatible),root.val,level=1,proof=proof(n))



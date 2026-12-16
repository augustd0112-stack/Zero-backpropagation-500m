"""Compile selective transaction ledgers, including preposed and postposed rates."""
import witness as ar
from netstory import words, UNITS

def extend(E):
    c,L,s,Q,t=[E[k] for k in 'c lex s Q t'.split()]
    A,O,N=c.all,c.any,c.inv
    C=E['count']
    M=E['magnitudes']
    D=E['relations']
    x,y,z,w,u,v=M
    h=s.has
    cards=[E[k] for k in 'one two three four five six'.split()]
    _,two,three,four,five,six=cards
    with c.phase('read'):
        at=[A(N(b),C[i-1] if i else 1) for i,b in enumerate(C)]
        def W(a):return L.is_(*words(a))
        ask=c.bit()
        c.set(ask,O(W('how what'),A(ask,N(W('if assuming suppose when given . ?')))))
        def record(bit):
            return [ar._sticky(c,A(i,bit)) for i in at]
        def cue(form):return record(A(N(ask),W(form)))
        def goal(form):return ar._sticky(c,A(ask,W(form)))
        # The last explicit action seeds a polarity. A number ends the
        # current action. Its other objects can inherit it through
        # 'and', unless another action or a new sentence intervenes.
        send=W('gave gives give giving donates donated donating donate handed hands hand passed passes gave sent sends send offered distributed handed delivered allocates allocated shared shares gifted gifts lends lent lend assigns assigned')
        used=W('put placed sets set spent spends spending spend uses use used ate eaten eat eats consumed consumes lost loses lose drank drinks drink threw removed sold sells sell broke broke wasted wasted left fell released sold lost dropped misplaced disappeared discarded pays paid deleted cut takes took taking distributed depleted burnt burned threw')
        get=W('gets got receives received receive finds found adds added buys bought purchased purchased picked won gained inherited made grew planted picked collected collects delivered earns earned saves saved runs produces baked refilled catches joined deposited deposits delivered brings brought returned')
        state=W('owns owned had has have started starts began contained contains held holds stocked accumulated keeps prepared made there were was needs needed wants goal planned ordered brought')
        stop=W('. ! ? ;')
        debit=O(send,used)
        new=A(O(debit,get,state),N(ask))
        polarity=c.reg(4)
        ar._write(c,polarity,O(new,L.number,stop),[A(new,debit),A(new,get,N(debit)),A(new,state,N(O(debit,get))),A(new,send)])
        minus,plus,initial,giving=[record(A(bit,L.number)) for bit in polarity]
        before=ar._delay(c,L.number)
        part=record(A(before,W('remaining left broken spoiled rotten ruined defective unsold absent stolen used missing damaged destroyed lost sick donated')))
        prefixes=cue('per every each apiece individually daily hourly')
        split=cue('split among divided distributed shared between equal equally evenly')
        connections=cue('and another also plus more or additionally')
        conjunction=cue('and or')
        boundaries=cue('. ; ? !')
        measure=record(A(before,W(UNITS['group']+' '+UNITS['actor'])))
        duration=record(A(before,W('day week month year minute second hour minutes months years weeks days hours seconds nights night')))
        issued=goal('give gave sold sent send sell donate donated hand distribute lost spend spent use used eat ate shared handed receive received distributed pay paid consumed spent collect collected')
        remainder=goal('left remaining remain remains keep kept still leftover leftovers spare now unused have has own owns end unspent balance available retains keeps stay left')
        diff=goal('extra more less difference fewer longer shorter change gap greater further additional bigger larger another')
        backward=goal('initially originally original start first started begin before beginning')
        total=goal('altogether all combined together total overall both whole')
        unit=goal('each every per apiece one individually single')
        timereq=goal('long minutes hours days weeks months years')
        need=goal('need needs needed require requires short required reach necessary')
        goalword=cue('wants wanted trying need needs needed goal target requires requires plans planned expecting must order orders hope hopes reach complete finish trying wants cost want budget requires')
        cost=record(A(W('$ dollars dollar cents cent'),N(ask)))
        late=cue('now finally ended left remaining last end remains')
        rest=cue('left remaining others other rest remainder')
        distance=record(A(before,W('miles miles mile feet mph km yards kilometers seconds minutes meters inches kilograms')))
    reject=h('average/ratio/mean','penny/pennies','%','/','twice','double/doubles/doubled','half/third/quarters/fourth','triple/tripled/triples','percent','more than','fewer than','higher than','less than','as many','times as','times more','younger','older','how old','how far','how fast','earlier','ago','day before','previous day','same rate','another rate','same speed','original price','discount','tax','fee','tip','sale price','overtime','perimeter','area','volume','width','density','questions correctly','letter','letters','characters','items in','objects','different ways','possibilities','options','in order','north','south','east','west','on the left','right of','left of','dozen','dozens','days later','hours later','an hour','a month','in a week','over a year','per week','every week','every year','days per week','times','full weeks','different prices')
    enabled=A(s.count[11],E['query'],C[1],N(C[6]),N(reject),N(E['overflow']),N(E['fraction_word']),N(E['percentage']),
              N(E['numeric_separator']),N(A(E['expr'],N(E['bad']))),N(h('=','+','-','*','>','<','negative','million','billion')))
    currency=O(*cost,*E['cash'])
    cash_only=A(currency,*(O(N(C[i]),E['cash'][i]) for i in range(6)))
    left=O(remainder,h('what remains','left over','still has/have','what number is left','are there now','still in','left in','will be left'))
    target=O(need,h('to reach','to make up','to meet','to complete','need to','goal','short of','to finish'))
    kept=A(left,N(diff))
    # Transactions involving a repeated number of recipients conserve
    # remaining + dispensed = initial, independently of noun spelling.
    def hard(test,value):E['answer'](A(enabled,test),value)
    def soft(test,value):E['propose'](A(enabled,test),value)
    def gap(a,b):
        v=a-b
        return (b-a).pick(v.bad,v)
    p,q=x*y,y*z
    per=O(*prefixes,h('each','per','every','apiece','a piece','each one'))
    standard=A(N(currency),N(O(*distance)),N(unit),N(timereq),N(h('same amount','times','how many hours','how many days')))
    group=A(standard,three,per,N(backward))
    giver=O(giving[1],minus[1])
    post=A(prefixes[2],measure[2],minus[2],N(minus[1]),N(prefixes[1]))
    pre=A(prefixes[1],giving[1],N(boundaries[2]),N(minus[2]))
    front=O(pre,post,A(N(prefixes[1]),O(prefixes[2],prefixes[3]),giver,N(plus[2]),N(minus[2]),N(initial[2]),N(boundaries[2])))
    stock=A(O(initial[0],plus[0],h('started with','at first','to begin','in stock','there are','there were','had','has','have','started','originally')),
            N(O(minus[0],distance[1],duration[1])))
    hard(A(group,stock,front,O(left,target),N(need),N(diff),N(h('each of them has','how many in each'))),x-q)
    hard(A(group,stock,front,issued,N(left),N(diff)),q)
    hard(A(group,stock,front,target,diff),gap(q,x))
    hard(A(group,stock,minus[2],N(giver),N(post),N(plus[1]),O(prefixes[1],prefixes[2]),N(prefixes[3]),kept,N(issued)),p-z)
    hard(A(group,stock,plus[1],N(plus[2]),N(minus[2]),N(prefixes[1]),O(prefixes[2],prefixes[3]),kept,N(issued),N(target),N(O(*split))),x+q)
    # Solve for the unknown in s - k*d = r. If d is asked for and k
    # is given, divide the difference by k. For the initial s, add r.
    inv=A(three,backward,N(currency),per,N(timereq),N(unit),N(diff),N(O(*distance)))
    hard(A(inv,minus[0],N(minus[1]),O(prefixes[1],prefixes[2]),N(prefixes[3]),O(late[2],late[3],h('remaining','left','had','end'))),p+z)
    hard(A(inv,giver,O(prefixes[2],prefixes[3]),N(prefixes[1]),O(late[0],late[1],h('after giving','after donating','after spending','after selling'))),x+q)
    sharing=A(three,stock,unit,N(currency),N(timereq),N(diff),N(backward),O(*split,h('gave','give','gives','receive','received','gave out','handed out','shared','distributes','divided')))
    hard(A(sharing,O(late[2],late[3]),measure[2],N(prefixes[2]),N(minus[2]),N(plus[2])),(x-z)/y)
    hard(A(sharing,measure[3],O(minus[1],rest[2]),N(plus[2]),N(prefixes[1]),N(late[3])),(x-y)/z)
    # Independent ledger and event fields. Every numeric slot can be
    # a standalone withdrawal/deposit or the first half of a product.
    # A maximum matching on a path forbids using any quantity twice.
    neg=[0]*6
    pos=[0]*6
    join=[0]*6
    grouped=[0]*6
    amount=[None]*6
    for i in range(1,6):
        inherited=A(connections[i],N(boundaries[i]),N(initial[i]),N(minus[i]),N(plus[i]),N(join[i-1]))
        neg[i]=O(minus[i],part[i+1],A(inherited,neg[i-1]))
        pos[i]=A(N(neg[i]),O(plus[i],A(inherited,pos[i-1])))
        grouped[i]=A(join[i-1],N(initial[i]),N(minus[i]),N(plus[i]))
        if i<5:
            cross=O(A(prefixes[i],giving[i]),prefixes[i+1],A(prefixes[i+2],N(boundaries[i+1]),O(measure[i+1],measure[i+2],duration[i+2])))
            join[i]=A(C[i+1],N(grouped[i]),N(boundaries[i+1]),N(O(plus[i+1],minus[i+1],initial[i+1])),cross,
                      N(conjunction[i+1]),O(neg[i],pos[i]))
            amount[i]=(M[i]*M[i+1]).pick(join[i],M[i])
        else:amount[i]=M[i]
    # Keep the three accumulators separate so a question about gross
    # sales never reads the balance or the gross inflow by accident.
    balance=x
    credits=Q(0)
    debits=Q(0)
    ledger=A(O(standard,A(cash_only,N(per),N(h('profit','net','income','loan','difference')))),stock,O(N(prefixes[1]),pre),N(diff),N(unit),
             N(O(*split)),N(h('rate','shared','on sale','each day for','every day for','per day for','every month','per year','per hour','every hour','others','the rest','one of')))
    for i in range(1,6):
        term=amount[i]
        outgoing=A(neg[i],N(grouped[i]))
        incoming=A(pos[i],N(grouped[i]))
        debit=term.pick(outgoing,Q(0))
        credit=term.pick(incoming,Q(0))
        debits=debits+debit
        credits=credits+credit
        balance=(balance+credit)-debit
        if i<2:continue
        complete=A(*(O(grouped[j],pos[j],neg[j]) for j in range(1,i+1)))
        any_give=O(*neg[1:i+1])
        any_get=O(*pos[1:i+1])
        ok=A(cards[i],ledger,complete,O(N(per),O(*join[1:i+1])))
        hard(A(ok,N(backward),any_give,kept,N(target),N(issued),N(h('each day','a day'))),balance)
        hard(A(ok,N(backward),any_give,N(any_get),issued,N(left),N(target),total),debits)
        soft(A(ok,N(backward),any_get,N(any_give),N(issued),N(target),left),balance)
        soft(A(ok,N(backward),any_get,any_give,N(issued),N(target),left),balance)
    # Reconstruct the starting balance by reversing every signed change
    # before the final state, excluding any unsupported transition.
    for i in range(2,6):
        acc=M[i]
        for j in range(i-1,-1,-1):
            acc=acc.plus(M[j],plus[j])
        hard(A(cards[i],standard,backward,N(per),N(O(*split)),N(diff),
               O(late[i],late[i+1],h('at the end','finally','now','end up with')),
               *(O(plus[j],minus[j]) for j in range(i))),acc)
    # Demand in an amount left to buy, or missing work to complete.
    short=A(standard,three,N(per),N(unit),N(backward),goalword[0],O(target,diff),N(O(*split)))
    soft(A(short,N(minus[1]),N(minus[2]),N(h('as many','instead','rather than','used','lost','broke','gave away'))),x-y-z)
    soft(A(short,minus[2],N(minus[1])),x-y+z)
    # Revenue from an inventory after prior consumption or spoilage.
    final=A(currency,N(unit),N(diff),N(backward),O(issued,h('money','revenue','earn','make','profit','sell')),N(h('profit margin','discount','tax','cents','monthly','per week','per day','per hour','interest')))
    resale=A(final,h('rest','remainder','remaining','left','others','everything else','the balance'),N(E['cash'][0]),N(O(*duration)))
    for i in range(2,6):
        debit=Q(0)
        for j in range(1,i):debit=debit+M[j]
        key=A(resale,cards[i],E['cash'][i],N(O(*E['cash'][:i])),N(O(*prefixes[:i])),O(*minus[1:i],*part[2:i+1]),N(O(*plus[1:i])))
        soft(key,(x-debit)*M[i])


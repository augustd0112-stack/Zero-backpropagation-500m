"""Typed pairings on unordered price, rate and object fields.

A one-hot graph matches operands using repeating type keys, regardless of
distance between them. A result is promoted only if its assignment survives
the consistency masks. No Python objects here exist in the inference process.
"""
import witness as ar
import graph
from netstory import words, UNITS

def fields(E):
    c,t,L,C=E['c'],E['t'],E['lex'],E['count']
    A,O,N=c.all,c.any,c.inv
    with c.phase('read'):
        p=ar._delay(c,L.number)
        pp=ar._delay(c,p)
        isq=c.bit()
        c.set(isq,O(L.is_('how','what'),A(isq,N(L.is_('if','given','suppose','assuming','.','?')))))
        def w(string):return L.is_(*words(string))
        def asked(string):return ar._sticky(c,A(isq,w(string)))
        loc=[A(N(bit),C[i-1] if i else 1) for i,bit in enumerate(C)]
        def flag(bit):return [ar._sticky(c,A(bit,i)) for i in loc]
        def seen(string):return flag(A(w(string),N(isq)))
        fee=flag(A(p,w('dollar dollars cents cent pounds euros bucks')))
        money=[O(x,y) for x,y in zip(E['money'][:6],fee[1:])]
        noun=A(L.word,N(L.numeral),N(w('an a by the to and or with each every per his her their for does do did costs cost at from then sells sold as gets of is are were was in more than less fewer have has had paid buys buy bought pay sell needs need out got he she it they on only if that any all them when but')))
        # Keep the nominal type both before and after an amount. A price
        # can be predicated of a product, or describe the preceding one.
        stem=ar._delay(c,t.root) if hasattr(t,'root') else [0]*16
        key=c.pick(O(*stem),stem,L.id)
        def slots(mask,off):
            selected=[]
            for i in range(6):
                a=c.reg(16)
                ar._write(c,a,A(mask,loc[i+off]),key)
                selected.append(a)
            return selected
        fst=slots(A(noun,p),1)
        snd=slots(A(noun,pp),1)
        marker=ar._delay(c,w('per each every for a an by one'))
        denominator=slots(A(marker,noun,N(isq)),1)
        subject=slots(A(noun,N(isq)),0)
        plural=slots(A(noun,N(isq),t.is_('sell','sells','cost','costs','is','are','at','for','worth','priced','were','was')),0)
        by=seen('every each per apiece individually a an unit single')
        charge=seen('cost costs costing worth priced price charged charges paid pays spend spent paid sells sell sold')
        finish=seen('left remain remaining remains rest others other remaining extra change')
        reduce=seen('spent paid buys purchases bought eats ate lost give gives gave removed broke donated missing sold wasted rotten used')
        extra=seen('found adds gets gained received earned more extra buys bought another also plus purchased got ordered makes')
        hold=seen('contain contains holds hold held carry store stores packed made packs creates produces makes full')
        div=seen('divide divided distribute distributed shared equally split equal among between evenly')
        total=seen('total combined together overall altogether')
        budget=seen('has had have began starting start started brought budget gave wallet carrying with brought available received need needs wants requires want withdrew gives target goal must saving saved')
        shared=asked('individual one apiece each per single')
        reqtime=asked('long weeks months minutes hours seconds years days')
        dollarq=asked('price dollars cost costs pay paid spend spent charge earn earned money earn earns make made makes cash bill value worth sale income change revenue amount')
        qmore=asked('more fewer less higher difference further greater longer cheaper bigger larger expensive additional extra')
        qrest=asked('rest left remaining remain remains still left change leftover change unused short need needed missing others else')
        qtotal=asked('total all both combined together altogether overall sum entire')
        qname=asked('originally first start started before beginning initially')
        profit=asked('profit profits net gain gains lose loss made')
        capacity=asked('required need needs necessary minimum least needed')
        apiece=asked('afford get purchase buy receive purchases bought buys takes fit fill can could')
        when=flag(A(p,w('day days months years hours weeks days hour minute second seconds minutes week month year night nights')))
        package=flag(A(p,w(UNITS['group']+' '+UNITS['actor'])))
        cents=flag(A(p,w('cents cent pennies penny')))
        activity=seen('split divided equal equally shared giving given hands receive into across')
        anynews=ar._sticky(c,A(isq,L.number))
    return locals()

def extend(E):
    c,s,t,Q,vals=[E[k] for k in ('c','s','t','Q','magnitudes')]
    A,O,N=c.all,c.any,c.inv
    h=s.has
    x,y,z,w,u,v=vals
    x1,x2,x3,x4,x5,x6=cards=[E[k] for k in 'one two three four five six'.split()]
    r=fields(E)
    cash=r['money']
    ntime=r['when'][1:]
    pack=r['package'][1:]
    qcash=O(r['dollarq'],A(h('how much'),O(*cash),N(h('how much time','how much longer','how much more time'))))
    qeach=O(r['shared'],h('how much is a','price of a','cost per','how many per','how much does a','unit cost','cost of one'))
    remaining=O(r['qrest'],h('money left','have left','balance','how many are there now','how much does he/she still'))
    delta=O(r['qmore'],E['more'])
    req=O(r['qtotal'],E['total'],h('all of','entire','everything','all the','total bill','both of','all these','in all'))
    goal=O(h('short of','to reach','goal','still need','in order to','how many more','needed','minimum'),r['capacity'])
    inverse=O(r['qname'],h('start with','to begin with','at first','originally','initially'))
    equal=O(*r['div'],h('equally','evenly','each get','each receive','each have','each take','per person','split among','apiece'))
    scale=O(h('per','each','every','apiece','a piece','cost','costs','worth','packs of','groups of','rows of','bags of'),*r['hold'])
    exclude=h('percent','twice','double/doubles/doubled','triple/triples/tripled/thrice','three times','times as','times more','as many','more than','less than','age','years old',
        'order of','number of letters','characters in','word length','how many times','possibilities','ordered list','options','which of','next in','sequence','value of x','list of','than','sides of','each side','percentages','dozen','average/mean','what time','how old','perimeter','area','square root','sorted','pattern','binary','rectangle','volume','radius','digits','objects are there','different ways','first day','following day','previous week','previous day',
        'how many words','simplify','plus/minus','steps forward','clockwise','latitude','north','south','east','west','weekday','on what','what day')
    base=A(s.count[10],E['query'],N(E['count'][6]),N(E['overflow']),N(E['numeric_separator']),N(E['percentage']),N(E['fraction_word']),N(h('=','*','+','^','<','>','/','million/billion/negative')),N(exclude),N(A(E['expr'],N(E['bad']))))
    # Amount differences are absolute only on comparison questions.
    def gap(a,b):
        diff=a-b
        return (b-a).pick(diff.bad,diff)
    def ceildiv(a,b):
        q,m,zero,error=ar._divide(c,a.bits,b.bits)
        return type(a)(c,q,O(a.bad,b.bad,zero,error))+Q([O(*m)]+[0]*31)
    def strong(mask,result):E['answer'](A(base,mask),result)
    def soft(mask,result):E['propose'](A(base,mask),result)
    def spare(mask,result):E['rescue'](A(base,mask),result)
    def eq(f,g):return A(O(*f),c.same(f,g))
    def match(f,i):return O(eq(f,r['fst'][i]),eq(f,r['snd'][i]))
    def related(i,j):
        return O(match(r['fst'][i],j),match(r['snd'][i],j))
    def link(i,j):
        return O(match(r['denominator'][i],j),match(r['plural'][i],j),match(r['subject'][i],j))
    def exactly(n,bits):return A(c.ge(n,*bits),N(c.ge(n+1,*bits)))
    def select(entries):
        return Q(c.select([(b,v.bits) for b,v in entries],32))
    def nth(n,mask):
        flags=[A(f,exactly(n,mask[:i])) for i,f in enumerate(mask)]
        return select(zip(flags,vals)),flags
    # Matrix P[ij] is true for an amount whose price is field j.
    # Evaluate the three disjoint perfect matchings of four vertices.
    # The pairs need not be consecutive in language order. Reward edges
    # with at least one type key, require both to defeat adjacent pairing.
    fee=O(*cash)
    paired=exactly(2,cash[:4])
    multi=A(x4,paired,qcash,N(qeach),N(remaining),N(inverse),N(r['profit']),N(O(*ntime)))
    two_prices=O(h('cost','costs','each','per','buy','bought','buys','spend','pay','earn','sell','price','worth','charges'))
    matchings=[(0,1,2,3),(0,2,1,3),(0,3,1,2)]
    def rated(i,j):
        return O(A(cash[i],N(cash[j]),link(i,j)),A(cash[j],N(cash[i]),link(j,i)))
    def receipt(gate,number):
        # Only a complete typed assignment may precede a generic receipt.
        # The currency and count readouts both carry two decimal places.
        fixed=number*Q(100)
        E['decimal_selections'].insert(E['dec6'],(A(base,gate,N(fixed.bad),N(O(*r['cents']))),fixed.bits))
    for a,b,d,e in matchings:
        valid=A(c.xor(cash[a],cash[b]),c.xor(cash[d],cash[e]))
        lexical=A(valid,rated(a,b),rated(d,e))
        p=vals[a]*vals[b]
        q=vals[d]*vals[e]
        amount=gap(p,q).pick(delta,p+q)
        receipt(A(multi,lexical,two_prices,N(h('profit','net','loss','earnings','revenue','tax','discount','off','change','sold','refund','spend on'))),amount)
    # Stable pairing between two lists, prices and quantities, allows
    # interleaved amounts and a stock term either before or after them.
    price0,g0=nth(0,cash)
    price1,g1=nth(1,cash)
    goods=[A(E['count'][i],N(f)) for i,f in enumerate(cash)]
    stock0,k0=nth(0,goods)
    stock1,k1=nth(1,goods)
    stock2,k2=nth(2,goods)
    def pair(f,g):
        return O(*(A(b,g[j],link(i,j)) for i,b in enumerate(f) for j in range(6) if i!=j))
    forward=O(pair(g0,k0),pair(g1,k1))
    reverse=A(N(forward),O(pair(g0,k1),pair(g1,k0)))
    t0=price0*stock1.pick(reverse,stock0)
    t1=price1*stock0.pick(reverse,stock1)
    summed=t0+t1
    receipt(A(multi,reverse,two_prices,N(h('profit','earned','net','loss','sold','revenue','tax','discount'))),gap(t0,t1).pick(delta,summed))
    soft(A(multi,two_prices),gap(t0,t1).pick(delta,summed))
    # Infer the missing entry of a two-column receipt, including the
    # inverse form (flat charge, unit cost, total). A change-of-unit
    # question about a budget asks how many whole items can be bought.
    single=exactly(1,cash)
    double=exactly(2,cash)
    triple=exactly(3,cash)
    hasprice=O(h('each','per','apiece','a piece','for one','price of','cost','costs','worth','every','for a','for an','each cost','a ticket','each one'),*r['charge'])
    funds=A(fee,N(O(*ntime)),N(inverse),N(r['profit']),N(O(*r['cents'])),N(h('discount','off','tax','tip','interest','sale price','overtime','hourly','per day','daily','per week','a week','a day','every month')))
    purchasing=A(funds,N(qcash),N(r['reqtime']),O(r['apiece'],goal,h('how many can','how many of','how many more','can afford','how many does','what quantity')))
    def floor(a,b):
        q,_,zero,err=ar._divide(c,a.bits,b.bits)
        return type(a)(c,q,O(a.bad,b.bad,zero,err))
    large=price0.pick((price1-price0).bad,price1)
    small=price0.pick((price0-price1).bad,price1)
    strong(A(x2,purchasing,double,hasprice,N(h('change','more than','remaining balance','profit'))),floor(large,small))
    lot=O(h('packs of','packages of','bags of','boxes of','each has','contains','contain','box of','bag of','comes with','pack of','in each'),*r['hold'])
    receipt(A(x3,purchasing,double,lot,hasprice,N(remaining),N(delta),h('per','costs','cost','charge','worth','each')),floor(large,small)*stock0)
    soft(A(x3,purchasing,double,N(lot),hasprice,delta),floor(large,small)-stock0)
    strong(A(x3,purchasing,double,h('for every','for a pack of','for a set of','for a box of','for a bag of','for a dozen','for a group of')),stock0*large/small)
    P=A(x3,funds,double,qcash,hasprice,N(qeach))
    receipt(A(P,remaining,r['budget'][0],cash[0],O(cash[1],cash[2]),h('each','per','apiece'),N(h('profit','sold','earned','spent a total','also','extra','fee','per day','every day'))),price0-price1*stock0)
    # If stock and unit price are known, what is left or missing?
    strong(A(P,O(remaining,goal),h('each','per','a piece','apiece'),N(h('gave to','after buying','other','another')),r['budget'][0]),gap(large,small*stock0))
    soft(A(P,remaining),gap(large,small*stock0))
    soft(A(P,N(remaining),N(delta),O(req,h('plus','additional','extra','flat','fee','delivery','shipping','another','also'))),
         (price1*stock0+price0).pick(O(pair(g1,k0),h('flat fee of','starting fee','initial fee','plus another')),price0*stock0+price1))
    # One shared price can scope over both conjuncts. The sequence of
    # the two objects is independent of the position of that price.
    common=A(x3,single,funds,qcash,N(qeach),hasprice,N(lot),N(equal))
    singles=stock0+stock1
    stockdiff=gap(stock0,stock1)
    lose=O(*r['reduce'][1:],h('gave','discarded','spoiled','lost','broken','missing'))
    soft(A(common,N(delta),N(remaining),N(lose),O(req,h('and','both','also'))),price0*singles)
    soft(A(common,O(remaining,delta)),price0*stockdiff)
    soft(A(x4,funds,single,qcash,req,hasprice,N(equal),N(lot),N(lose)),price0*(singles+stock2))
    # Convert cents only when the full answer in dollars is exact.
    penny=O(*r['cents'])
    target_cent=h('how many cents','in cents','what is the cost in cents')
    strong(A(x2,penny,qcash,N(target_cent),single,N(qeach),N(O(*ntime))),stock0*price0/Q(100))
    strong(A(x2,penny,target_cent,single,hasprice,N(qeach)),stock0*price0)
    # Marginal revenue vs total revenue from two different prices.
    margin=A(fee,N(O(*ntime)),r['profit'],h('profit/net/gain/gains/lose/loss'),N(remaining),N(qeach))
    unitgross=price1.pick((price0-price1).bad,price0)
    low=price0.pick((price1-price0).bad,price1)
    strong(A(x3,margin,double,h('each','per','apiece','a piece'),N(h('all for','in total','investment','entire','for the lot','total cost','altogether'))),gap(unitgross,low)*stock0)
    soft(A(x3,margin,double),gap(unitgross,low*stock0))
    soft(A(x4,margin,double,N(h('left over','remaining')),N(h('spent a total'))),gap(t0,t1))


    # Incidence graph for repeated units. The unmatched vertex of
    # a three-quantity path is its scale. Direction is fixed by the
    # position of the query, the unit it requests, and relation type.
    query=s.after('how many/much','what number of','number of',n=1,exclude='new other remaining more extra additional total different fewer whole entire')[0]
    asked=[match(query,i) for i in range(6)]
    homogeneous=A(N(fee),N(O(*ntime)),N(inverse),N(h('ago','later','future','last year','length of','width of','speed','miles per')))
    proportion=h('same rate','same speed','same amount','same pace','at that rate','at this rate','like this','similar','same number','same cost','same price','same ratio','at this speed','at that pace','equivalent','proportionally')
    expand=O(req,h('did they','does he','does she','will they','would there','would he','can he','could she','how many are','how many is','how many did','how many will','how many does','will be'))
    remove=O(h('lost','gave','sent','left','remaining','eats','eat','not','remove','sold','used','had to','needed','still','donates','donated','broke','missing','other','rest','aside','except','short','spent'),remaining)
    divide=O(equal,qeach,h('how many full','how many groups','how many complete','can fit','fit into','can be made','can be filled','can she make','can he make','can they make','does it take'))
    # For a dimensional ratio a/b, convert by multiplying the query
    # operand and dividing by the source with the same type. Inverse
    # complements such as "more" use the unit-matched difference.
    for i,j in [(0,1),(1,0)]:
        a,b=vals[i],vals[j]
        align=A(x3,related(i,2),N(related(j,2)),N(related(i,j)),N(inverse),N(equal),N(fee),N(h('workers','machines','age','older','younger','job','more than','remaining days','how long','how many hours','minutes','seconds','month','months')))
        source=O(asked[j],r['anynews'],proportion)
        strong(A(align,proportion,N(delta),N(r['reqtime']),N(remaining),N(req)),b*z/a)
        strong(A(align,proportion,delta,N(r['reqtime'])),b*gap(z,a)/a)
        soft(A(align,source,N(delta),N(remaining),N(lose),N(req),N(scale)),b*z/a)
    # Group a count with its corresponding rate. When two nominally
    # distinct groups have equal types and a common yield, add first.
    for i,j,k in [(0,1,2),(1,2,0),(0,2,1)]:
        a,b,d=vals[i],vals[j],vals[k]
        similar=A(related(i,j),N(related(i,k)),N(related(j,k)))
        reduce=O(delta,remaining,goal,A(remove,N(req)))
        pairtotal=gap(a,b).pick(reduce,a+b)
        grouped=A(x3,homogeneous,similar,scale,N(proportion),N(equal))
        strong(A(grouped,pack[i],pack[j],N(qeach),N(asked[i]),N(asked[j]),N(remaining),O(req,asked[k]),N(h('lost','gave','rest','left over','held back','instead','more than'))),pairtotal*d)
        strong(A(grouped,link(k,i),link(k,j),N(qeach),N(remaining),N(asked[i]),N(asked[j]),N(h('keep','kept','gave','handed','hand','still'))),pairtotal*d)
        soft(A(grouped,pack[k],N(asked[k]),N(qeach),O(req,h('together','total','altogether','all')),N(remaining)),pairtotal*d)
        # Two related totals with a common divisor. A leading stock
        # or a goal quantity is consumed before distribution.
        soft(A(x3,homogeneous,similar,O(divide,pack[k]),N(asked[k]),equal,N(scale),N(proportion)),pairtotal/d)
        left=A(x3,homogeneous,similar,scale,pack[k],O(goal,delta,remaining),N(qeach),N(proportion))
        soft(A(left,N(pack[i]),N(pack[j]),N(asked[k])),gap(a,b*d).pick(O(r['budget'][i],r['by'][j+1]),gap(b,a*d)))
    # A and B packets of C and D items. To choose between adjacent and
    # parallel groupings, test both endpoints of each candidate path.
    for i,j,k,l in matchings:
        arms=A(related(i,k),related(j,l),N(related(i,j)),N(related(k,l)))
        lead=A(related(i,j),related(k,l),N(related(i,k)),N(related(j,l)))
        pa=vals[i]*vals[j]
        pb=vals[k]*vals[l]
        # Cross-link two rates that name their own denominator.
        both=A(O(link(i,j),link(j,i)),O(link(k,l),link(l,k)))
        strong(A(x4,homogeneous,scale,both,N(equal),N(qeach),N(remaining),O(req,delta)),gap(pa,pb).pick(delta,pa+pb))
        soft(A(x4,homogeneous,scale,arms,N(lead),N(qeach),N(remaining),N(equal),O(req,delta)),gap(pa,pb).pick(delta,pa+pb))
    # A joint total can be partitioned by property. If two disjoint
    # subsets are named or one operand is a question, infer the missing
    # cell by subtraction. Mixed signs are kept in separate registers.
    deplete=O(remaining,h('the rest','others','another','how many more','the remaining','were not','did not','are not','number of other','how many other','out of','of them','the remainder','the other','in order to','how many still','all but','except','the balance','need to'))
    joint=A(homogeneous,N(scale),N(divide),N(proportion),N(delta),N(h('as many','same as','number of times')))
    original=O(r['budget'][0],r['total'][0],r['total'][1],h('out of','of them','of these','of those','consists of','of which','in the group'))
    take=Q(0)
    listed=Q(0)
    for i,b in enumerate(vals):
        listed=listed+b
        if i==0:continue
        take=take+b
        exact=A(cards[i],joint)
        subset=A(deplete,original,N(r['qtotal']),N(h('new total','received','added','turned into','bought more','now has','found','picked up')))
        soft(A(exact,subset,N(O(*r['extra'][1:i+1])),N(O(*E['gain'][1:i+1])),N(h('more','altogether'))),x-take)
        spare(A(exact,deplete,N(req)),x-take)
        spare(A(exact,req,N(deplete)),listed)
    # Transfer after joining two stocks, or join the remainders after
    # two independent withdrawals.
    soft(A(x4,joint,r['reduce'][1],r['reduce'][3],N(r['reduce'][2]),O(remaining,req),related(0,1),related(2,3),N(h('buys','bought'))),x+z-y-w)
    soft(A(x3,joint,remaining,r['reduce'][2],N(r['reduce'][1]),O(req,related(0,1))),x+y-z)
    soft(A(x3,joint,remaining,r['reduce'][1],r['extra'][2],N(r['reduce'][2])),x+z-y)
    # Broad fallback considers the textual order of expansion before
    # deciding which product to scale, divide or deduct.
    grid=A(homogeneous,scale,N(delta),N(inverse))
    length=[O(pack[i],r['hold'][i+1]) for i in range(6)]
    ab=x*y
    bc=y*z
    cd=z*w
    spare(A(x2,grid,N(divide),N(deplete)),ab)
    spare(A(x2,grid,divide,goal),ceildiv(x,y))
    spare(A(x2,grid,divide),x/y)
    spare(A(x3,grid,divide,length[0]),ab/z)
    spare(A(x3,grid,divide,remaining),gap(x,y)/z)
    spare(A(x3,grid,deplete,O(length[0],r['by'][1]),N(divide)),gap(ab,z))
    spare(A(x3,grid,deplete,N(divide)),gap(x,bc))
    spare(A(x3,grid,N(remaining),N(lose),N(divide)),ab*z)
    spare(A(x4,grid,expand,N(divide)),gap(ab,cd).pick(remaining,ab+cd))
    spare(A(x5,grid,O(req,remaining),N(divide)),(ab+cd).plus(u,O(remaining,r['reduce'][4])))
    spare(A(x6,grid,req,N(divide)),ab+cd+u*v)


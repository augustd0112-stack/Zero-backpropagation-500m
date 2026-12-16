"""Build exact common-unit arithmetic from a table of integer conversion factors."""
import witness as ar
import graph

# The coordinate origin is always a zero amount. A single compatible
# dimension can therefore use a common denominator across all operands.
SYSTEMS = [
    [(1,'inch inches'),(12,'foot feet ft'),(36,'yard yards yd yds'),(63360,'mile miles')],
    [(1,'mm millimeter millimeters millimetre millimetres'),(10,'cm centimeter centimeters centimetre centimetres'),
     (1000,'m meter meters metre metres'),(1000000,'km kilometer kilometers kilometre kilometres')],
    [(1,'oz ounce ounces'),(16,'lb lbs pound pounds'),(32000,'ton tons')],
    [(1,'mg milligram milligrams'),(1000,'g gram grams'),(1000000,'kg kilogram kilograms')],
    [(1,'milliliter milliliters millilitre millilitres ml'),(1000,'l liter liters litre litres')],
    [(1,'tsp teaspoon teaspoons'),(3,'tbsp tablespoon tablespoons'),(48,'cup cups'),
     (96,'pint pints'),(192,'quart quarts qt'),(768,'gallon gallons')],
    [(1,'penny pennies cent cents'),(5,'nickels nickel'),(10,'dime dimes'),(25,'quarter quarters'),(100,'dollar dollars')],
    [(1,'item items'),(2,'pair pairs'),(12,'dozen dozens')],
    [(1,'year years'),(10,'decade decades'),(100,'centuries century'),(1000,'millennium millennia')],
]

def extend(E):
    c,t,L,C,s,Q=[E[k] for k in ('c','t','lex','count','s','Q')]
    A,O,N=c.all,c.any,c.inv
    h=s.has
    cards=[E[k] for k in ['one','two','three','four']]
    x,y,z,w=[Q(v) for v in E['vals'][:4]]
    with c.phase('read'):
        prev=ar._delay(c,L.number)
        after=[A(C[i],N(C[i+1]),prev) for i in range(4)]
        # Capture a requested dimension, a rate denominator and four
        # explicit unit numerators independently of one another.
        isq=ar._sticky(c,L.is_('how','what','convert','calculate'))
        asks=ar._delay(c,L.is_('many','much','number','total','in','into','to','of'))
        requested=A(isq,asks,N(prev))
        per=ar._delay(c,L.is_('per','each','every','a','an'))
        markers=after+[requested,per]
        table=[(c.const(i+1,4),c.const(f,32),L.is_(*words.split()))
               for i,system in enumerate(SYSTEMS) for f,words in system]
        key=c.select([(en,d+v) for d,v,en in table],36)
        slots=[]
        for tag in markers:
            slot=c.reg(36)
            ar._write(c,slot,A(tag,O(*key),N(O(*slot))),key)
            slots.append(slot)
        verb=ar._sticky(c,L.is_('how','what'))
        priceq=ar._sticky(c,A(verb,L.is_('pay','paid','charge','cost','costs','dollars','price','earn','money','receive','make','spend','worth')))
        needed=ar._sticky(c,A(verb,L.is_('left','need','more','remain','remaining','difference','unused','fewer','longer','shorter','less','taller','heavier')))
        denom=ar._sticky(c,A(verb,L.is_('each','per','every','apiece')))
    active=A(E['query'],N(E['numeric_separator']),N(E['overflow']),N(E['percentage']),
             N(h('percentage','ratio','/','%','=','*','+','negative','average','square','area','perimeter','volume of','twice','triple',
                  'double','half','third','fourths','times as','as much','how old','speed','hours','seconds','minutes','weeks','months','years old','centigrade')))
    a,b,d,e,target,rate=slots
    def valid(slot):return O(*slot[:4])
    def same(a,b):return A(valid(a),c.same(a[:4],b[:4]))
    def same_unit(a,b):return A(same(a,b),c.same(a[4:],b[4:]))
    def factor(a):return Q(a[4:])
    # Strong unit constraints rule out general word-problem fallbacks.
    def dispatch(gate,v):
        E['selections'].insert(E['at6'],(A(active,gate,N(v.bad)),v.bits))
    def money(gate,v):
        E['decimal_selections'].insert(E['dec6'],(A(active,gate,N(v.bad)),v.bits))
    def gap(a,b):
        m=a-b
        return (b-a).pick(m.bad,m)
    def integer(a,b,up):
        q,m,zero,err=ar._divide(c,a.bits,b.bits)
        return type(a)(c,q,O(a.bad,b.bad,zero,err))+Q([A(up,O(*m))]+[0]*31)
    # Convert to hundredths of the requested unit with exact division.
    units=factor(target)
    scaled=[term*factor(slot) for term,slot in zip([x,y,z,w],slots[:4])]
    p,q,r,u=scaled
    source=same(a,target)
    excl=O(*E['money'])
    diff=O(needed,h('difference between','used up','gave away','removed','poured out','used','spent','cut off'))
    combined=O(E['total'],h('in all','combined','add','altogether','all together','sum','how many','what is'))
    groups=O(E['groups'],h('each','per','every','all weigh','together weigh','contain','filled with','of equal','weighing','weighs','holds','contains','packed with'))
    share=O(h('share','split','divided','divide','among','evenly','equally','each receive','each get'),denom)
    share=A(share,N(h('each of','every one','per item')))
    first=A(source,N(excl))
    money(A(cards[0],first,N(same_unit(a,target))),p*Q(100)/units)
    both=A(same(a,b),O(N(same_unit(a,b)),N(same_unit(a,target))))
    mixed=gap(p,q).pick(diff,p+q)
    money(A(cards[1],first,both,combined,N(share)),mixed*Q(100)/units)
    money(A(cards[2],first,same(a,b),same(a,d),combined,N(share),
            O(both,N(same_unit(a,d)))),(p+q+r)*Q(100)/units)
    money(A(cards[3],first,same(a,b),same(a,d),same(a,e),combined,N(share),N(diff),both),(p+q+r+u)*Q(100)/units)
    # Prefer exact unscaled division when centiscale conversion overflows.
    dispatch(A(cards[0],first,N(same_unit(a,target))),p/units)
    dispatch(A(cards[1],first,both,combined,N(share)),mixed/units)
    dispatch(A(cards[2],first,same(a,b),same(a,d),combined,N(share),O(both,N(same_unit(a,d)))),(p+q+r)/units)
    # A weight, length or volume times its group count. The order
    # of the group count does not affect the product.
    pair=A(cards[1],N(excl),groups,N(diff))
    unitpair=O(A(source,N(valid(b))),A(same(b,target),N(valid(a))))
    qty=p.pick(valid(a),q)
    n=y.pick(valid(a),x)
    money(A(pair,unitpair,N(share)),qty*n*Q(100)/units)
    money(A(pair,unitpair,share),qty*Q(100)/(n*units))
    dispatch(A(pair,unitpair,N(share)),qty*n/units)
    dispatch(A(pair,unitpair,share),qty/(n*units))
    # Capacity problems ask for container count instead of a unit.
    capacity=h('how many full','how many more','how many can','how many whole','can be filled','can she fill','can he fill','are needed','can be made','can fit','how many pieces')
    ceil=h('at least','need','needs','needed','minimum','in order to','required')
    dispatch(A(cards[1],N(excl),N(valid(target)),same(a,b),N(same_unit(a,b)),O(groups,capacity),N(priceq)),
             integer(p.pick((q-p).bad,q),q.pick((q-p).bad,p),ceil))
    # Unit pricing requires a count of sale units, not a count of
    # base units. Only explicitly typed denominators activate this path.
    price=O(priceq,h('how much'))
    dollars=E['money']
    for i,(src,amt,cost) in enumerate([(a,p,y),(b,q,x)]):
        money(A(cards[1],price,dollars[1-i],N(dollars[i]),same(src,rate),N(same_unit(src,rate)),N(diff)),
              amt*cost*Q(100)/factor(rate))
    # Fractional pairs or dozens expressed in plain language need
    # a quantity even when the article "a" carried no numeric bits.
    counted=c.match(a[:4],8)
    target_count=h('how many pairs','how many dozen','how many dozens','number of pairs','number of dozen')
    unpack=A(counted,N(target_count),N(valid(target)),N(excl),N(h('of the','of them','are there in a','how many groups')))
    dispatch(A(cards[0],unpack,N(diff),N(h('per','each','every','together with'))),p)
    dispatch(A(cards[1],unpack,N(valid(b)),diff,N(share)),p-y)
    dispatch(A(cards[1],unpack,N(valid(b)),share,N(diff),N(groups)),p/y)
    dispatch(A(cards[1],unpack,same(a,b),combined,N(diff)),p+q)
    dispatch(A(cards[1],N(excl),N(valid(a)),c.match(b[:4],8),N(target_count),groups,N(diff),N(share)),x*q)
    implicit=h('a dozen','a pair of')
    base=Q(12).pick(h('a dozen'),Q(2))
    implicit=A(implicit,N(h('a dozen of','a pair of the','half a dozen')),N(valid(a)),N(target_count))
    dispatch(A(cards[0],implicit,N(excl),diff),gap(base,x))
    dispatch(A(cards[0],implicit,N(excl),groups,N(diff),N(share)),base*x)
    dispatch(A(cards[0],implicit,N(excl),combined,N(diff),N(groups),h('and','plus','another')),base+x)
    money(A(cards[0],implicit,dollars[0],price,h('each','apiece','per','for one','one costs','one cost'),N(diff)),base*x*Q(100))
    denom_count=Q(12).pick(h('how many dozen','how many dozens','number of dozen'),Q(2))
    dispatch(A(cards[0],target_count,N(excl),N(valid(a))),integer(x,denom_count,ceil))



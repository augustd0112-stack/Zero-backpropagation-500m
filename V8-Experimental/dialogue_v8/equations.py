"""Additional constraint patterns compiled into the shared quantity readout."""
import witness as ar
import graph

def extend(env):
    c,t,s,Q,answer,emit,moneyout=[env[k] for k in 'c t s Q answer emit monetary'.split()]
    A,O,N=c.all,c.any,c.inv
    has=s.has
    x,y,z,u,v,w=env['magnitudes']
    one,two,three,four,five,six=[env[k] for k in 'one two three four five six'.split()]
    general,story,more,groups,division,total,remain,ordinary,query,price=[env[k] for k in 'general story more groups division total remain ordinary query price'.split()]
    loss,gain,stock,extra,group,question,cash,units,grouping,temporal=[env[k] for k in 'loss gain stock extra group question cash units grouping temporal'.split()]
    diff=lambda a,b: Q(ar._abs(c,ar._sum(c,a.bits,b.bits,1)[0]))
    join=has('together','total','all together','altogether','combined','in all','sum','put together')
    prior=has('at first','to begin with','initially','previously','originally','at the beginning/start','start/begin with','before')
    unit_req=has('per','each','every','apiece')
    event_loss=O(*loss,has('taken/removed/missing/broken/gone/eaten/sold/left/lost/used/handed/away/sent/given/borrowed/returned'))
    event_gain=O(*gain,has('new/added/arrived/found/received/gained/collected/bought/earned/joined'))
    free=A(story,two,N(division),N(groups),N(more),N(has('ratio/area/perimeter/average/mean','time/clock','later/ago','volume','than')))
    # Back-solutions of stock_after = stock_before + gain - loss.
    solve_before=A(free,prior,O(has('did/was/were','how many/much before'),question[2]),c.xor(event_loss,event_gain))
    answer(solve_before,(x+y).pick(event_loss,diff(x,y)))
    solve_delta=A(free,O(has('how many/much did/do/does/has/have/was/were','what was the change','how many/much more/fewer','how many/much are/is left'),
        A(has('now/currently/remain/remaining/left'),has('some'))),N(prior),N(join),
        O(has('now/remaining/remain/missing','some','left over','end/ended'),stock[1]))
    answer(solve_delta,diff(x,y))
    # Aggregate and component relationships. Select by requested noun rather
    # than the first digit sequence in the utterance.
    key=s.after('how many/much',exclude='other remaining additional more fewer extra',n=1)[0]
    matches=[A(O(*key),c.same(key,k)) for k in units]
    partition=has('the rest','the other','remaining','others','the remainder','of those/them/which/these','all but')
    answer(A(free,partition,N(prior),N(join),N(O(*matches[:2]))),diff(x,y))
    answer(A(free,has('how many/much more','short of','needed','need/needs','to reach','to get to','still need','save up','left to'),N(join)),diff(x,y))
    # One or two children of a total may have explicit names.
    answer(A(story,three,N(groups),partition,N(more),N(join),N(division),N(O(*matches[:3]))),x-y-z)
    # When quantities refer to distinct units, remove distractors under
    # a direct request for one particular kind of object.
    compatible=A(story,N(groups),N(division),N(more),N(prior),N(partition),N(price),
                 N(has('has/have/had more','less/fewer','exchange','to','times','than','area/volume/perimeter')))
    same=c.same(units[0],units[1])
    answer(A(compatible,two,N(same),c.xor(*matches[:2]),N(event_loss),N(remain)),x.pick(matches[0],y))
    for i,j,k in [(0,1,2),(0,2,1),(1,2,0)]:
        answer(A(compatible,three,matches[i],matches[j],N(matches[k])),
               env['magnitudes'][i].plus(env['magnitudes'][j],loss[j]))

    # A group count and capacity can occur in either order. A total need
    # and a per-unit size imply division, rounded up for minimum capacity.
    containers=has('box/boxes/bags/bag/cartons/packs/pack/packet/packets/rows/baskets/basket/containers/buses/bus/cars/trips/trays/cases/groups/sets/teams/piles/tables')
    requested_units=has('how many boxes/bags/trays/teams/trips/cartons/packs/groups/rows/baskets/cars/buses/sets/tables/containers/piles/packets',
                        'how many full/whole','number of groups/boxes/buses/trips','how many more boxes/bags')
    need=has('at least','minimum','need/needed/needs/required/necessary','to carry/hold/seat/transport/fit')
    qr,rem,bad,err=ar._divide(c,x.bits,y.bits)
    # The denomination refers to the capacity when it follows the first
    # quantity. A later "each vehicle" instead introduces the next amount.
    reverse=A(O(group[0],has('each holds','each can hold','each fits','each can seat'),
                A(group[1],N(O(*env['stock'][1:])),has('in each','per vehicle/bag/box/bus/trip','per car'))),
                N(grouping[1]))
    rq,rr,rzero,rerr=ar._divide(c,y.bits,x.bits)
    quotient=c.pick(reverse,rq,qr)
    residue=c.pick(reverse,rr,rem)
    nextval,over=ar._sum(c,quotient,[A(O(*residue),need)]+[0]*31)
    emit(A(story,two,containers,requested_units,O(groups,need,division),N(more)),nextval,
         c.mux(reverse,rzero,bad),c.mux(reverse,rerr,err),over)
    ask_each=has('in each','for each','does each','per group/bag/box/row/person','on each','every one','each get/receive','each have')
    answer(A(story,two,ask_each,N(division),N(has('each of','than','change')),question[2],
             N(O(group[0],group[1])),N(more)),x/y)
    # Rate composition with equal duration, gross earnings, breaks and
    # fixed start-up overhead. Use exact integer division through _Amount.
    rate=O(has('per','every','each','hourly','daily','weekly','monthly','annually','a day/week/month/year/minute','an hour'),O(*group))
    elapsed=has('minutes/hours/days/weeks/months/years')
    income=has('earn/earns/earning/pay/paid/pays/makes/made/salary/wage','how much money')
    per_position=O(group[1],group[2],has('an hour','a day','a week','hourly'))
    answer(A(story,three,rate,elapsed,per_position,temporal[2],temporal[3],income,N(division),N(remain),N(has('bonus/tax/tip/extra/less/more','than'))),x*y*z)
    answer(A(story,three,rate,elapsed,per_position,N(division),has('break/rest/paused/pause/stop/stopped'),
             N(has('half'))),x*(y-z))
    # Equal-duration paths with relative velocity.
    speed=has('mph','kilometers/miles/km per hour','meters per second')
    inverse_time=A(general,two,speed,temporal[1],has('distance','how far','how many miles/km/kilometers'),N(more))
    answer(inverse_time,((x*y)/Q(60)).pick(env['minutes'][1],x*y))
    answer(A(story,three,speed,has('opposite/different directions','apart'),temporal[3]),(x+y)*z)
    answer(A(story,three,speed,has('same direction','overtake','catch up'),temporal[3]),diff(x,y)*z)
    # Infer an unknown side from an area, and recover count or height from
    # perimeter. Geometric cues are required for all inverse branches.
    rect=has('rectangle/rectangular/square','width','length','perimeter')
    dim=has('what is the length/width/height','how long/wide/tall','other side','find the length/width')
    side=A(one,story,dim,has('square'),has('perimeter/area'))
    remainder,root=[0]*18,[0]*16
    for j in range(30,-1,-2):
        candidate=x.bits[j:j+2]+remainder[:-2]
        trial,ok=ar._addc(c,candidate,[c.inv(b) for b in [1,0]+root],1)
        remainder=c.pick(ok,trial,candidate)
        root=[ok]+root[:-1]
    from build import decimal
    radical=O(*remainder)
    env['g'].act(A(side,has('area'),radical),'square root of',decimal(c,t,x.bits,0))
    env['g'].act(A(one,ordinary,has('square root','sqrt'),radical),'square root of',decimal(c,t,x.bits,0))
    answer(A(side,N(radical),has('area')),Q(root+[0]*16))
    answer(A(side,has('perimeter')),x/Q(4))
    answer(A(one,ordinary,has('square root','sqrt'),N(radical)),Q(root+[0]*16))
    answer(A(story,two,rect,dim,has('area'),N(has('perimeter'))),x/y)
    answer(A(story,two,rect,dim,has('perimeter'),N(has('area'))),x/Q(2)-y)
    # Explicit first-person transfers bind the speaker independently
    # of whether the recipient precedes or follows the amount.
    recipient=has('gave/gives/handed/hands/sent/sends/passed/offered me/us','to me/us')
    answer(A(story,two,recipient,N(groups),N(more),has('i/we have/had/own/started','my/our own')),x+y)
    # Arithmetic mean inversions, including a missing score or a new item.
    average=has('mean/average')
    missing=has('remaining/other/missing/final/last/next','need/needed','must/should','what score')
    for card,n in [(three,2),(four,3),(five,4),(six,5)]:
        partial=env['magnitudes'][0]
        for y0 in env['magnitudes'][1:n]:partial=partial+y0
        target=env['magnitudes'][n]
        answer(A(general,card,average,missing,N(has('per/hour/speed','times'))),target*Q(n+1)-partial)
    # One equivalent fraction in a scale change, or a proportional price
    # for a different count. Preserve full precision by multiplying first.
    opposite=A(O(*cash),cash[0],N(cash[1]))
    proportion=A(story,three,N(more),N(remain),N(has('left/after/another','change','sold','plus/minus')),
                 O(has('same rate/price/speed','at this/that rate','at the same','proportion/proportional'),
                   A(O(question[2],question[1]),price,has('cost/costs/paid/price'),N(group[2]))))
    answer(proportion,(x*z/y).pick(opposite,y*z/x))
    # Dimensional units. Avoid implicit conversions if the question does
    # not name the output unit.
    for large,small,k in [('week/weeks','days',7),('day/days','hours',24),('hour/hours','minutes',60),
                           ('minute/minutes','seconds',60),('hour/hours','seconds',3600),
                           ('year/years','months',12),('foot/feet','inches',12),('yard/yards','feet',3),
                           ('meter/meters/metre/metres','centimeters/centimetres/cm',100),
                           ('kilogram/kilograms/kg','grams',1000),('kilometer/kilometers/km','meters/metres',1000),
                           ('liter/liters/litre/litres','milliliters/ml',1000),('dollar/dollars','cents',100)]:
        go=O(has('how many '+small,'in '+small,'to '+small),s.start('convert '+small+' from'))
        back=has('how many '+large,'in '+large,'to '+large)
        use=A(one,ordinary,O(query,s.start('convert')),has(large),has(small),N(has('each','per','every')),c.xor(go,back))
        answer(A(use,go),x*Q(k))
        answer(A(use,back),x/Q(k))

    # Price and count pairs with independent group sizes.
    double_bundle=A(story,four,O(grouping[1],group[2]),O(grouping[3],group[4]),N(more),N(division))
    answer(double_bundle,(x*y).plus(z*u,loss[2]))
    if 'rate_known' in env:
        answer(A(story,four,rate,elapsed,has('extra/additional/bonus','plus','fee','tax'),N(division)),
               (x*y*z).plus(u,O(loss[3],has('fee','spent'))))

def fallback(env):
    """Low-specificity hypotheses are considered only after precise rules fail."""
    c,s,answer,Q,emit=[env[k] for k in 'c s answer Q emit'.split()]
    A,O,N=c.all,c.any,c.inv
    has=s.has
    x,y,z,w,u,v=env['magnitudes']
    story,two,three,more,groups,division,total,remain,price=[env[k] for k in 'story two three more groups division total remain price'.split()]
    avoid=has('than','gave/give/gives/sent/received/receive/gets/hand/handed','second/third/fourth','how many times','time/clock','ratio','median/average/mean')
    use=A(story,two,N(avoid))
    spend=has('purchase/purchases/purchased','spends/spent/pays/paid','buys/bought/buy','charged','fee')
    unchanged=O(has('equally','evenly','per','each','every','apiece'),division,groups)
    diff=Q(ar._abs(c,ar._sum(c,x.bits,y.bits,1)[0]))
    answer(A(use,unchanged,N(more),N(division)),x*y)
    answer(A(use,O(more,remain,A(price,spend),O(*env['loss']),has('change/away/fewer/shorter/missing/left/need/needed/take/remove/ate/used'))),diff)
    answer(A(use,N(unchanged),N(division),O(total,has('and','together','altogether','combined','how many in all','now','after','collect/collected'))),x+y)
    answer(A(story,three,N(more),N(avoid),O(groups,env['rate_known']),remain,N(division)),x*y-z)


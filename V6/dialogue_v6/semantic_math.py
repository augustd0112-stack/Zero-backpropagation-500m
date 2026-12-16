"""Link noun, event and question roles to quantity registers at construction time.

These build gates, not an executable text parser. Each binding is an ID or a
Boolean signal, and arithmetic provenance uses the ordinary V4 witness graph.
"""
import witness as ar
import graph

CONTAINERS = ('boxes bags packages packs bundles groups cases cartons crates sets pairs '
    'baskets rows trays bins shelves tubs pouches batches cans bottles containers jars '
    'packets stacks piles bunches plates packets tables classes teams buses vehicles '
    'trucks cars rooms pages sections racks crates pots cupboards buckets '
    'envelopes divisions drawers kits clusters loads '
    'flocks decks cabinets aisles lots vases').split()
PEOPLE='people children kids friends pupils students players workers members teams families teachers boys girls adults customers passengers guests'.split()
MORE='more extra longer greater larger older farther taller higher additional heavier bigger faster'.split()
LESS='less fewer smaller shorter younger slower lower lighter cheaper'.split()
DROP=('lose loses losing lost misplaced misplaces gives give gave giving gifted donated donates '
      'donate sent send sends uses use used lends lent helps spends spent paying pays paid '
      'sells sell sold selling ate eat eats eaten consumed consumes removes removed remove takes '
      'took taken taking dropped drops discarded discards broke breaks handed hands distributes '
      'distributed passed returned leaves leaving gave threw deletes deducted '
      'wasted expenses decrease declined subtracted left').split()
RISE=('added adds add bought buys buy joined gains gain gained earns earn earned '
      'received receives receive collecting collected collects collect won brought got '
      'gets get found finds find purchased picked picks saved saves save arrived increases '
      'delivered acquired brings deposited harvested made grew grows gathered gathers accumulated').split()
PASSIVE=('misplaced lost missing gone stolen damaged destroyed rotten spoiled sick discarded '
         'wasted broken taken removed used eaten dead expired spoiled sold fell dropped divided '
         'spent lost vanished disappeared flew donated left departed escaped consumed').split()
def facts(E):
    """Read one role per amount. Clause and question boundaries gate every feature."""
    c,t,s,L,count = [E[k] for k in ('c','t','s','lex','count')]
    A,O,N=c.all,c.any,c.inv
    with c.phase('read'):
        q=E['seen_question']
        condition=c.bit()
        c.set(condition,c.mux(L.is_('how','what'),0,O(condition,A(q,L.is_('if','when','assuming','given','supposing')))))
        body=A(O(N(q),condition),N(L.is_('how','what')))
        at=[A(N(bit),count[i-1] if i else 1) for i,bit in enumerate(count)]
        def mark(trigger):
            return [ar._sticky(c,A(a,trigger)) for a in at]
        def flag(words):
            if isinstance(words,str):words=words.split()
            return mark(A(body,L.is_(*dict.fromkeys(words))))
        def read_ids(trigger):
            fields=[]
            for i in range(1,7):
                r=c.reg(16)
                ar._write(c,r,A(at[i],trigger),L.id)
                fields.append(r)
            return fields
        nominal=A(body,L.word,N(L.numeral),N(L.is_(*(
          'was were is are do did does from before after about only during on in out by at '
          'for to of and or but have has had can could if with into off up from then when '
          'also both how what where than which that the them he she they her him my his their '
          'its yours mine next now some last every each per apiece between there own owns loves '
          'per out up off so go goes left still such it remaining among over while as this '
          'these those through until so in a an another all some fit are located stay where').split())))
        prev=ar._delay(c,L.number)
        first=read_ids(A(prev,nominal))
        second=read_ids(A(ar._delay(c,A(prev,nominal)),nominal))
        # Capturing the recipient or subject disambiguates inventory direction.
        transfer=L.is_('gives','give','gave','giving','hands','handed','sends','send','sent','passes','passed','brought','brings','offered','gifted')
        to_me=mark(A(body,L.is_('me','us'),ar._delay(c,O(transfer,L.is_('to')))))
        # An attributive passive usually modifies the preceding quantity.
        # A new clause ends its attachment. A fresh numerator opens a new one.
        scope=c.bit()
        c.set(scope,O(L.number,A(scope,N(L.is_('.','?','!',';',',','and','but','then')))))
        pred=L.is_('is','are','were','was','got','had','went','became','been','be','are')
        pred_active=c.bit()
        c.set(pred_active,A(scope,O(pred,A(pred_active,N(L.number)))))
        passive=mark(A(scope,body,L.is_(*dict.fromkeys(PASSIVE)),O(pred_active,prev)))
        invalid=flag('negative deficit')
        outgoing=flag(DROP)
        incoming=flag(RISE)
        assigned=flag('have has had starts start started began begin owns owned own held contains contain got holds there were')
        multiples=flag('every each per apiece daily weekly monthly annually')
        prefix=flag(MORE)
        minus=flag(LESS)
        paid=flag('price paid pay costs cost spending spend spent charged charge fare fares')
        prior_comparison=flag('than')
        sameness=flag('equal equally evenly distributed split')
        requested=mark(A(q,L.is_('each','every','apiece','per')))
        larger_request=ar._sticky(c,A(q,L.is_('larger','older','greater','more','most','bigger','longer','largest','longest','higher')))
        smaller_request=ar._sticky(c,A(q,L.is_('smaller','fewer','younger','cheaper','shorter','smallest','shortest','less','least')))
        # Bind the referent following the comparative to its local offset.
        compare=read_ids(A(body,L.word,N(L.numeral),ar._delay(c,L.is_('than'))))
    return locals()


def extend(E):
    c,t,s,Q,answer,emit,monetary=[E[k] for k in 'c t s Q answer emit monetary'.split()]
    A,O,N=c.all,c.any,c.inv
    has=s.has
    M=E['magnitudes']
    x,y,z,w,u,v=M
    one,two,three,four,five,six=[E[k] for k in 'one two three four five six'.split()]
    story,more,groups,division,total,remain,ordinary,query,price,together=[E[k] for k in
        'story more groups division total remain ordinary query price together'.split()]
    question,cash,temporal,per,stock,buy,sell=[E[k] for k in 'question cash temporal per stock buy sell'.split()]
    D=facts(E)
    tags,subtypes,per_unit,distributed,principal,secondary,rise,fall,assigned,paid,inverse,recipient=[
        D[k] for k in 'first second multiples sameness prefix minus incoming outgoing assigned paid prior_comparison to_me'.split()]
    pick_id=lambda i,words:graph.lex(c,t,i,words)
    same=lambda a,b:A(O(*a),c.same(a,b))
    def diff(a,b):
        return (a-b).pick((b-a).bad,b-a)
    def larger(a,b):
        return a.pick((b-a).bad,b)
    def smaller(a,b):
        return a.pick((a-b).bad,b)
    def ratio(a,b):
        return larger(a,b)/smaller(a,b)
    def ceiling(a,b):
        q,r,zero,bad=ar._divide(c,a.bits,b.bits)
        q,over=ar._sum(c,q,[O(*r)]+[0]*31)
        return type(x)(c,q,O(a.bad,b.bad,zero,bad,over))
    def unit(i):return O(*tags[i])
    def group(i):return pick_id(tags[i],CONTAINERS)
    def person(i):return pick_id(tags[i],PEOPLE)
    prior=has('at first','to begin/start with','initially','previously','originally','at the beginning/start','start/begin with','before','at the outset')
    # Restrict temporal and relation cues to their respective semantic roles.
    ask_prior=O(has('how many/much originally','how many/much before','at first','to begin/start with','start/begin with',
                     'at the beginning/start'),A(prior,has('did','before','original amount'),N(has('at the end','now','after','still'))))
    partition=has('of those/these/them/which','the rest','all but','the remaining','the other','the remainder','others','other than')
    has_goal=has('need/needs/needed/goal/target/want/wants/wanted/required/ordered/orders/must/requires','to reach','to get to')
    short=has('short','short of','still need/needs/needed/require/expect/want','yet to','how many/much more','left to','must/should i/we/they')
    backwards=has('from the end','before','initially','begin with','originally','at first','at the beginning')
    qr=has('per','each','every','apiece','daily','weekly','monthly','an hour','a week/day/month/year/minute/night','a piece')
    each=O(*D['requested'])
    equal=O(*distributed,has('between them','among','split','shared equally','shared evenly'))
    ask_funds=has('how many dollars','how much money','how much','total amount','revenue','total cost','total price','total bill','change')
    ask_units=has('how many','what number')
    expenses=has('spend/spent/spends/pay/pays/paid/fees/fee/cost/costs','cost of')
    buy_goods=has('buy/ordered/purchased/bought/purchase/gets/get/buys')
    income=has('earned/earns/earn/revenue/proceeds/make/made','money back')
    ask_duration=O(E['asks_time'],has('how many seconds/hours/minutes/years','how long','how many more days/weeks/months'))
    ask_name=s.after('does/did/do','will','can','would','could',n=1)[0]
    key=s.after('how many/much','number of',exclude='other additional remaining extra more fewer less more of the good usable total',n=1)[0]
    named=[O(same(key,tags[i]),same(key,subtypes[i])) for i in range(6)]
    noun_diff=A(unit(0),unit(1),N(same(tags[0],tags[1])))
    p1=O(group(0),person(0))
    wanted_groups=O(pick_id(key,CONTAINERS+PEOPLE),has('how many whole/full','how many more trips/boxes/bags'))
    ask_scale=has('how much per','how much each','what is the price/cost of one/a','what is the unit','how much does one/a','how many in each')
    no_conflict=N(has('area/perimeter/volume/length/width/height','rectangle/triangle/square','ratio/rates',
                      'average/mean/median','number of times','angle/angles','how fast','speed/mph/kmh/kph'))
    basic=A(story,no_conflict,N(has('starting point','walked','ago','later than','day of the','how many times')))
    plain=A(basic,N(division),N(groups),N(qr))
    two_simple=A(plain,two)
    # Credit and debit are fields attached to an operand. A conjunction
    # without a new verb inherits polarity. Unknown transaction types do not
    # blindly convert all credits into debits after the first loss.
    debit=[]
    credit=[]
    for i in range(6):
        current=A(N(recipient[i]),O(fall[i],D['passive'][i+1],A(cash[i],O(buy[i],paid[i]))))
        gain=O(rise[i],recipient[i],E['arrived'][i+1])
        inherited=A(debit[-1],E['linked'][i],N(O(assigned[i],gain))) if i else 0
        debit.append(O(current,inherited))
        credit.append(gain)
    # Arithmetic expressions assembled from explicit relations. Question
    # type chooses the missing variable, not the position of a numeral.
    wants_change=has('how many/much did','how many/much were','how many/much was',
                     'how many/much has','how many/much have','how many/much does','how many/much now')
    wanted_loss=has('give/gave/given/sell/sold/lose/lost/handed/remove/spend/pay/use/eat/send/used/eaten/paid/taken')
    received=has('to me/us','gave/gives/give/sent/handed/hand/hands/gifted me/us')
    ask_mine=has('i/we have/own/get/receive/need','did i/we','do i/we','my/our own','i/we now','i/we had')
    named_person=has('to him/her/them','he/she/they gave','gave/gives/give/handed/sent')
    # Per-unit costs and stock conservation, including inverse problems.
    answer(A(two_simple,received,ask_mine,ask_prior),diff(x,y))
    answer(A(two_simple,received,ask_mine,N(ask_prior),N(more),N(has('some','from me/us'))),x+y)
    answer(A(two_simple,ask_prior,N(more),N(received),N(has('than')),O(debit[0],debit[1],E['departed'][1],E['departed'][2])),x+y)
    answer(A(two_simple,ask_prior,N(more),N(received),N(has('than')),O(credit[0],credit[1])),diff(x,y))
    answer(A(two_simple,N(together),N(ask_prior),has('some'),O(has('now','left','remain/remaining'),assigned[1],wants_change)),diff(x,y))
    answer(A(two_simple,O(more,A(short,has_goal)),N(together)),diff(x,y))
    answer(A(two_simple,N(more),N(ask_prior),N(has('than')),credit[1],N(debit[1]),
             O(principal[2],has('another','again')),N(price)),x+y)
    answer(A(two_simple,N(together),N(has('than')),partition,N(O(credit[1],debit[1])),N(received)),diff(x,y))
    # A is k larger than B. Querying B reverses the offset. This remains
    # true when A is a noun subtype and the two facts share one subject.
    offset_reference=O(same(D['compare'][1],ask_name),same(D['compare'][1],key))
    after_cmp=A(two_simple,inverse[2],O(principal[2],secondary[2]),N(more),N(together))
    answer(A(after_cmp,offset_reference),x.plus(y,N(secondary[2])))
    answer(A(two_simple,has('than'),N(together),N(more),O(principal[1],secondary[1]),N(inverse[2])),y.plus(x,secondary[1]))
    # Compose successive directed comparisons in sequence.
    second=x.plus(y,secondary[2])
    third=second.plus(z,secondary[3])
    answer(A(plain,three,inverse[2],inverse[3],O(principal[2],secondary[2]),O(principal[3],secondary[3]),N(more)),(x+second+third).pick(together,third))
    repeated=A(ordinary,query,no_conflict,two,E['verbal'],has('as many/much'),O(principal[2],secondary[2]),inverse[2],N(more),N(E['fraction_word']),N(E['percentage']))
    mult=x*Q(3).pick(O(*E['triple']),Q(2))
    follow=mult.plus(y,secondary[2])
    answer(repeated,(x+mult+follow).pick(together,follow))

    # Infer scope for multiple groups. Multiplication commutes, division
    # needs an ordered pair. Exact unit matching can reverse a ratio.
    denom=O(per_unit[0],per_unit[1],per_unit[2],qr)
    dayshape=O(temporal[1],temporal[2],temporal[3],temporal[4],has('a day/week/month/year/minute','an hour'))
    count_then_rate=O(A(p1,E['of'][1]),A(group(0),E['contain'][1]),A(p1,denom))
    paired=O(count_then_rate,A(O(per_unit[1],per_unit[2]),N(each)))
    # An explicit one after a numeral can be a rate denominator.
    atomic_denominator=O(has('per one','for one','in one','of one','one costs/cost','does one'))
    single_rate=A(basic,three,atomic_denominator,c.match(z.bits,1),N(more))
    answer(A(single_rate,price,O(ask_scale,ask_funds)),x.pick(cash[0],y)/y.pick(cash[0],x))
    answer(A(single_rate,wanted_groups),ceiling(x,y))
    answer(A(single_rate,each),ratio(x,y))
    # Headcount can precede the thing shared. An unequal group quotient
    # can still yield a meaningful minimum number of containers.
    capacity_need=has('needed/need/needs/minimum/required/necessary','at least','enough','to hold/fit/carry')
    capacity=A(basic,two,denom,wanted_groups,N(more),N(together),N(count_then_rate),N(price),N(ask_duration))
    answer(capacity,ceiling(larger(x,y),smaller(x,y)).pick(capacity_need,ratio(x,y)))
    answer(A(basic,two,O(division,equal),person(0),N(more),O(each,has('equally/evenly'))),y/x)
    answer(A(basic,two,group(0),N(more),N(division),N(price),N(ask_duration),
             O(E['of'][1],E['contain'][1]),N(each),N(wanted_groups)),x*y)
    answer(A(basic,two,each,N(count_then_rate),N(more),N(price),N(together),N(division),
             N(E['each_before']),N(O(*E['group'][:2])),N(dayshape)),ratio(x,y))
    answer(A(basic,two,dayshape,denom,ask_duration,N(more),N(together),N(has('how long ago'))),ratio(x,y))
    answer(A(basic,two,dayshape,qr,N(ask_duration),N(more),N(division),N(each),
             O(temporal[1],temporal[2]),N(has('per hour/minute/day/week/month/year','every day/week/month/year'))),x*y)
    # Equivalent rates; match the supplied target unit to the corresponding
    # side of a prior amount/time or money/quantity relation.
    proportional=A(basic,three,N(more),N(remain),O(question[2],has('same rate/price','at this/that rate')),
                   N(E['rate_known']),N(has('extra/another/additional/more/fewer/left','than')))
    answer(A(proportional,O(A(temporal[2],temporal[3],N(ask_duration)),
                             A(same(tags[1],tags[2]),named[0],N(named[1])))),x*z/y)
    answer(A(proportional,O(A(temporal[2],N(temporal[3]),ask_duration),
                             A(same(tags[0],tags[2]),named[1],N(named[0])))),y*z/x)
    answer(A(basic,two,cash[0],cash[1],O(E['cost'][0],per_unit[1]),ask_units,N(ask_funds),N(more),
             O(buy_goods,expenses)),y/x)
    answer(A(basic,two,cash[0],cash[1],O(E['cost'][1],per_unit[2]),ask_units,N(ask_funds),N(more),
             O(buy_goods,expenses)),x/y)
    answer(A(basic,two,price,N(more),N(remain),c.xor(cash[0],cash[1]),O(ask_scale,A(each,N(E['each_before']),question[2])),
             N(has('how many dollars')),N(together)),x.pick(cash[0],y)/y.pick(cash[0],x))
    answer(A(basic,three,ask_duration,has_goal,qr,cash[0],cash[1],cash[2],N(more)),ceiling(diff(x,y),z))
    # Multi-item receipts have separate debits, credits and net profit.
    receipt=A(basic,four,price,cash[1],cash[3],N(cash[0]),N(cash[2]),N(more),O(*buy),O(*sell))
    left=x*y
    right=z*w
    answer(A(receipt,has('profit/profits/gain')),right-left)
    answer(A(receipt,O(income,has('how much did i/we/they make'))),right)
    answer(A(receipt,expenses),left)

    # Container collection x and a bound capacity y. A change to the count
    # acts before expansion. A per-container adjustment acts on y instead.
    is_group=A(basic,three,N(more),N(division),group(0),N(price),N(has('area/volume')))
    pair_loss=O(debit[2],D['passive'][3],has('missing/damaged/broken/discarded/removed/gone/lost/away'))
    remove_container=A(is_group,same(tags[0],tags[2]),N(wanted_groups),N(per_unit[3]))
    answer(remove_container,x.plus(z,pair_loss)*y)
    per_container=A(is_group,O(per_unit[1],per_unit[3],has('from/in/for/on/out each','for every')),
                    N(group(1)),N(same(tags[0],tags[2])))
    answer(A(per_container,N(named[1]),named[2],N(pair_loss),N(together)),x*z)
    answer(A(per_container,named[1],N(named[2]),N(pair_loss),N(together),unit(2)),x*y)
    answer(A(per_container,O(pair_loss,together,E['linked'][2]),N(has('extra/spare/additional/loose'))),x*y.plus(z,pair_loss))
    # Form inventory and a grouped event, either order. A role on each
    # side of the multiplier determines which operands belong together.
    group_change=O(A(per_unit[2],O(person(1),group(1),cash[1],temporal[3])),
                   A(per_unit[3],O(person(1),group(1),cash[1],temporal[3],cash[2])),
                   A(per_unit[2],p1,N(group(0)),person(2)),
                   has('to/for/among each of','on each of','to every','for every','for each of'),
                   A(group(1),O(E['of'][2],E['contain'][2])),
                   A(O(per_unit[2],per_unit[3]),debit[1],N(p1)))
    batch=A(basic,three,N(more),N(division),group_change,N(p1),N(ask_duration),N(each),
            N(O(per_unit[0],per_unit[1])),N(has('profit','perimeter')))
    out=O(debit[1],debit[2],A(ask_funds,expenses,N(income)),A(remain,N(O(credit[1],credit[2]))),
          A(cash[0],cash[2],buy[1]))
    balance=A(cash[0],N(A(cash[1],cash[2])))
    updates=O(out,credit[1],credit[2],remain,together,balance,has('after','now','still','left','keep'))
    answer(A(batch,updates,N(O(sell[1],sell[2]))),x.plus(y*z,out))
    answer(A(basic,three,ask_prior,paired,N(division),N(more),O(remain,assigned[2]),N(price)),(x*y)+z)
    # Quantity times a delivery schedule plus or minus a one-off event.
    first_pair=A(basic,three,paired,N(more),N(division),N(ask_duration),N(price),N(ask_prior),N(each))
    answer(A(first_pair,N(O(group(1),temporal[3])),N(per_unit[3]),O(debit[2],credit[2],remain,E['extra'][3])),
            (x*y).plus(z,O(debit[2],A(remain,N(credit[2]),N(E['extra'][3])))))
    # A count-based cost with a fixed amount or a shrinking balance.
    currency_delta=A(basic,three,O(cash[0],cash[1]),N(more),N(division),ask_funds,
                     N(has('profit','leftover','per hour','per minute')))
    answer(A(currency_delta,cash[0],N(cash[1]),cash[2],O(remain,has('after','change')),buy[1],N(income)),x-y*z)
    answer(A(currency_delta,cash[0],cash[1],N(cash[2]),O(per_unit[2],per_unit[3]),O(paid[1],buy[1],remain)),x-y*z)
    # Multiple capacity groups and an outstanding target. For repeated
    # measurements share existing multiplication and subtraction gates.
    mixed=A(basic,four,N(more),N(division),N(price),N(ask_duration))
    answer(A(mixed,group(0),group(2),N(group(1)),N(group(3)),
             O(E['of'][1],per_unit[2],E['contain'][1]),O(E['of'][3],per_unit[4],E['contain'][3])),
           (x*y).plus(z*w,debit[2]))
    answer(A(basic,four,has_goal,group(1),O(E['of'][2],per_unit[3]),O(short,remain)),x-y*z-w)
    answer(A(basic,three,has_goal,group(1),O(E['of'][2],per_unit[3]),O(short,remain)),x-y*z)

    # Direct changes to a marked inventory. Restrict queries for an
    # explicitly named actor so the independent actor ledger can handle them.
    compare=O(*inverse)
    distinct_subject=O(A(named_person,N(ask_mine),N(together),N(remain),has('does/did')),
                       A(has('does/did'),N(ask_mine),has('has/owns/had'),assigned[1],N(credit[1]),N(debit[1]),N(together)))
    base=A(plain,N(compare),N(O(*D['invalid'])),N(has('times','calendar','what time','hour/hourly','how long')),
           N(has('then and now','number of pairs','count the','how many times')),N(ask_duration))
    # A target following two or more partial payments.
    need=A(base,has_goal,O(short,remain),N(together))
    remaining_value=x
    for i,card in enumerate([two,three,four,five,six],1):
        remaining_value=remaining_value-M[i]
        answer(A(need,card),remaining_value)
    # Select named units before combining changes, including informative
    # adjective+noun pairs. Ignore only when at least two quantities of
    # the requested unit are present or all units are explicitly distinct.
    unit_scope=A(base,N(price),N(more),N(ask_prior),N(partition),N(has('than','to him/her/them')))
    action=A(unit_scope,O(*debit[1:],*credit[1:],together,has('now','still','there','have','own','all','were')))
    selected=Q(0)
    seen=0
    for j,amount in enumerate(M):
        # Suppressed terms act like no register write. Pick operands instead
        # of whole accumulated expressions to avoid duplicate witness paths.
        op=amount.pick(named[j],Q(0))
        selected=op if not j else selected.plus(op,A(seen,named[j],debit[j]))
        seen=O(seen,named[j])
        if j>=2:
            mismatch=O(*(A(unit(k),N(named[k])) for k in range(j+1)))
            answer(A(action,[one,two,three,four,five,six][j],mismatch,c.ge(2,*named[:j+1]),
                     N(distinct_subject)),selected)
    # An explicit common noun with a different modifier can be a whole
    # set or one shade. Honor either the head or the attribute in the query.
    select_one=A(unit_scope,two,noun_diff,c.xor(named[0],named[1]),N(O(debit[0],debit[1])),
                 N(O(*principal,*secondary)),N(distinct_subject),N(has('some','both')),N(remain))
    answer(select_one,x.pick(named[0],y))
    # Partition: total = named children + unknown. A final query can also
    # ask just for the aggregate removed, rather than remaining stock.
    split_inventory=A(base,partition,N(together),N(more),N(ask_prior),N(O(*credit[1:])))
    event_scope=A(base,N(together),N(more),N(remain),N(has('now','after','still','have left','from me')),
                  O(has('how many did','how much did','how much money did','how many were','how much was'),
                    A(has('did'),O(*named))),wanted_loss,debit[1],N(debit[0]))
    event_sum=y
    for j,card in enumerate([three,four,five,six],2):
        event_sum=event_sum+M[j]
        answer(A(split_inventory,card),x-event_sum)
        answer(A(event_scope,card,*debit[1:j+1]),event_sum)
    # Unknown balances or a stream of changes with concrete signed verbs.
    answer(A(base,three,N(more),N(partition),O(credit[1],debit[1]),O(credit[2],debit[2]),
             N(ask_prior),N(distinct_subject),N(price),N(has('how much more','total cost'))),
           x.plus(y,debit[1]).plus(z,debit[2]))
    answer(A(base,two,partition,N(together),N(more),N(ask_prior),N(credit[1]),N(has('than'))),diff(x,y))
    return D


def backup(E,D):
    """Broad balance hypotheses after the specialized dimensional circuits."""
    c,t,s,Q,answer=[E[k] for k in 'c t s Q answer'.split()]
    A,O,N=c.all,c.any,c.inv
    has=s.has
    M=E['magnitudes']
    x,y,z,w,u,v=M
    one,two,three,four,five,six=[E[k] for k in 'one two three four five six'.split()]
    basic=A(E['story'],N(has('area/volume/perimeter/ratio/time/clock/ago','than','who','right now','temperature','triangle/square','price change')))
    plain=A(basic,N(E['division']),N(E['groups']),N(has('each/per/every/apiece','half','what time','how fast')))
    change=O(has('away','leave/leaves/left/remained/remain/remaining/rest/change/after/missing/fewer/less/more/difference','how many do i need','available','use/used','remain/remains','instead','other'))
    query=E['query']
    credit=D['incoming']
    debit=D['outgoing']
    ask_person=has('to me/us','gave/gives/handed/sent me/us')
    named=A(has('give/gave/gives/handed/sent','sent to','to him/her/them'),N(E['remain']),N(ask_person),has('does/did'))
    onhand=O(has('own/owns/owned/has/had/have/got/brought/contains/held/contains/bought/got/made/purchased/collected/are/were/there/remaining/paid','and','now'),E['total'])
    increase=O(has('all/together/sum/both/total/combined/altogether/overall/amount','more/extra/additional','plus','in all','how many are there'),credit[1],ask_person)
    distribution=O(has('equally/evenly/shared/share/each/per/every/split/among','divide/divided/distribute/grouped/arranged'),E['division'])
    lower=N(O(*D['prior_comparison'],named,has('did i/we/they/he/she start','some','what time')))
    answer(A(basic,two,distribution,N(E['more']),has('equally/evenly','divide/divided','among')),x/y)
    answer(A(basic,two,distribution,N(E['more']),N(has('among','between','equally/evenly','divided','how many each'))),x*y)
    answer(A(plain,two,lower,O(E['more'],A(E['remain'],N(O(credit[1],ask_person))),debit[1],D['passive'][2],has('left to','still have','change','short','need/needs/needed/required'))),
           (x-y).pick((y-x).bad,y-x))
    answer(A(plain,two,lower,O(onhand,increase,has('how many/much'))),x+y)
    running=x
    for i,card in enumerate([two,three,four,five,six],1):
        negative=O(debit[i],D['passive'][i+1],A(E['cash'][i],D['paid'][i]),
                   A(change,N(increase),N(credit[i]),N(ask_person)))
        running=running.plus(M[i],negative)
        if i>=2:answer(A(plain,card,lower,N(E['more']),onhand),running)
    # Prior-turn stock and actual arithmetic outputs are distinct state
    # registers. Only direct continuations may reference them.
    remembered=c.state(33)
    item=c.state(16)
    known_unit=O(*item)
    next_item=D['first'][0]
    # A bare change can inherit the prior noun. A new explicit noun must
    # agree with the saved one, except for common amount modifiers.
    unspecified=O(N(O(*next_item)),graph.lex(c,t,next_item,
                  'more additional extra fewer less another back away altogether remaining'.split()))
    unit_ok=O(N(known_unit),unspecified,c.same(item,next_item),c.same(item,D['second'][0]))
    live=O(remembered[-1],E['prev'][-1])
    prior=Q(c.pick(remembered[-1],remembered[:32],E['prev'][:32]))
    signed=O(A(debit[0],N(ask_person)),D['passive'][1],has('away','fewer/less','take away'))
    action=O(signed,credit[0],has('another','plus','extra','more','add/adds'))
    declare=A(E['ordinary'],one,N(query),N(E['percentage']),N(E['fraction_word']),N(E['repeated']),
              N(has('stories','tell','give me','my name','age','years old','hours/minutes/days','a week','every/per/each','-')),
              O(A(D['assigned'][0],N(D['incoming'][0])),has('i own/have/had','we own/have/had','start with','i begin with')))
    follow=A(live,unit_ok,one,E['ordinary'],action,N(E['percentage']),N(E['fraction_word']),N(E['repeated']),
             N(has('stories/suggestions/examples/ideas','time/hours/minutes','when','dollars each','each/per','than','how many more')),
             O(has('left/now/remain/remains/remaining/still/after','then','next','more','another','i/we','them'),s.start('and/then/now')))
    updated=prior.plus(x,signed)
    answer(A(follow,query),updated)
    update=A(follow,N(query),N(updated.bad))
    requested=s.after('how many/much',n=1,exclude='more good other additional extra total')[0]
    implicit=graph.lex(c,t,requested,'am is are was were did do does would will now then still left remain remaining have can could should'.split())
    recall=A(remembered[-1],N(E['count'][0]),query,has('have/left/own/remaining/now/remain','do i/we','still have','are there'),
             N(has('times','years','days')),O(N(known_unit),implicit,c.same(item,requested),N(O(*requested))))
    answer(recall,prior)
    c.write(remembered,c.pick(declare,x.bits,updated.bits)+[O(declare,update)])
    c.write(item,c.pick(declare,next_item,c.pick(update,item,[0]*16)))

def scale(E,D):
    """Solve proportional updates and cost equations in integer hundredths."""
    c,t,s,Q,answer,monetary=[E[k] for k in 'c t s Q answer monetary'.split()]
    A,O,N=c.all,c.any,c.inv
    has=s.has
    x,y,z,w,u,v=E['magnitudes']
    one,two,three,four,five=[E[k] for k in 'one two three four five'.split()]
    ordinary,query,groups,division,remain,more,together,story=[E[k] for k in
        'ordinary query groups division remain more together story'.split()]
    pct,cash,times,rate=[E[k] for k in 'pct cash times_gap group'.split()]
    cents=Q(100)
    # A specified share can be known or unknown. Cross-multiply before
    # division to retain fractional output when representable in cents.
    base=A(ordinary,query,N(has('ratio','average/mean','seconds','fraction','-')))
    p=A(base,E['percentage'],N(E['fraction_word']),N(E['repeated']))
    equal=has('is/equals/represents/constitutes','accounts for','out of')
    whole=has('original/whole/originally/initial','what number/amount','what total','in all','altogether',
              'total number/amount','how many are there','total population','were there','how many did','how much was')
    inverse=A(p,two,equal,O(has('of what','of which','what number/amount','is what number','of the total/whole'),
                           A(whole,has('account/accounts/represent/represents/make up/of','all the','equal/equals'))),
              N(has('discount/off/tax/increased/decreased','more/less','how many/much of','what percent/percentage')))
    monetary(A(inverse,pct[2],N(pct[1])),x*Q(10000)/y)
    monetary(A(inverse,pct[1],N(pct[2])),y*Q(10000)/x)

    # Several items and the same tax or markdown. A rate applies to an
    # amount, possibly itself the product of two independent quantities.
    debit=has('discount/discounted/reduction/reduced/deducted/markdown/off/cheaper/less')
    increment=has('increase/increased/tip/tax/markup/extra/interest/more/raise')
    delta=has('how much was the discount/tax/interest/tip','how much did i/he/she/we save',
              'what is the discount/tax/interest/tip','how much tax/interest/extra','amount of tax/interest')
    percentage=y.pick(pct[2],x.pick(pct[1],z))
    factor=percentage.pick(delta,cents.plus(percentage,debit))
    pair=A(p,three,c.xor(debit,increment),O(*cash),O(E['price'],has('pay/total/charged/bill/final')),
           N(has('before','original price')))
    line=O(has('each/per/apiece','at a price','sale price'),groups)
    monetary(A(pair,line,pct[1],N(pct[2]),N(pct[3]),c.xor(cash[1],cash[2])),y*z*factor)
    monetary(A(pair,line,pct[2],N(pct[1]),N(pct[3]),c.xor(cash[0],cash[2])),x*z*factor)
    monetary(A(pair,line,pct[3],N(pct[1]),N(pct[2]),c.xor(cash[0],cash[1])),x*y*factor)
    # An original population splits into two percentages of the same
    # base, or successively into a percentage and a share of the rest.
    successive=has('of the rest','of those remaining','of the remaining','of what remained','of the remainder')
    other=has('the rest','remain/remains/remained/others/remaining/neither/other','left over')
    distinct=A(p,three,pct[2],pct[3],N(pct[1]),N(O(debit,increment)),N(has('first one')))
    monetary(A(distinct,other), (x*(cents-y)*(cents-z)/cents).pick(successive,x*(cents-y-z)))
    # A compound price is computed in hundredths. An integer percent is
    # itself a hundredths coefficient.
    rate_basis=y.pick(pct[1],x)
    withdrawal=O(D['outgoing'][2],has('removed/lost/missing/gone/used/spent/sold/gave/ate'))
    extra=O(D['incoming'][2],has('added/another/new'))
    change=A(p,three,N(pct[3]),c.xor(pct[1],pct[2]),N(debit),N(increment),N(E['price']),other,
             c.xor(withdrawal,extra))
    monetary(change,(rate_basis*(cents-percentage)).plus(z*cents,withdrawal))
    # Relative shares. A is f of B, and A+B is known. Solve both by
    # multiplying through by the denominator to avoid rounding.
    ratio=A(base,N(E['percentage']),N(more),N(has('half an hour','half a day')))
    frac=E['fraction_word']
    verbal=E['verbal']
    whole_share=O(has('between them','combined/altogether/together','in all','in total','total of'),
                  has('sum of','total number'))
    ordinal=A(two,verbal,c.match(y.bits,1),has('one is/has/holds/contains','one of them'))
    one_factor=O(A(one,verbal),A(two,O(times[1],times[2])),ordinal)
    large=D['larger_request']
    small=D['smaller_request']
    total=x.pick(O(verbal,times[2]),y)
    multiplier=Q(3).pick(O(*E['triple']),Q(2)).pick(verbal,x.pick(times[1],y))
    share=total/(Q(1)+multiplier)
    answer(A(ratio,one_factor,whole_share,c.xor(small,large),N(frac),N(has('how many/much more'))),
           (total-share).pick(large,share))

    # An expense can be repeated or the sum of a fixed and a variable
    # component. Resolve the time/quantity cost direction locally.
    charges=has('charge/charges/charged/cost/costs/fee/fees/price/rate/paid/pay/total/rent/earn/earns/earned')
    fixed=has('fixed/initial/flat/base/basic','deposit/entry/admission','plus','additional fee','shipping/delivery')
    ask=O(has('how much','how many dollars','what is the total','what will','what is the cost'),together)
    additive=A(story,three,charges,ask,N(more),N(division),N(remain),O(fixed,has('plus/additional/extra/bonus/also')),
               N(has('per hour','per minute','off/coupon/discount/remaining')))
    answer(A(additive,cash[0],cash[1],N(cash[2]),O(rate[2],has('a day/week/month','an hour','for each'))),x+y*z)
    answer(A(additive,c.xor(cash[0],cash[1]),cash[2],N(rate[3]),O(rate[1],rate[2])),x*y+z)
    # Solve an unknown count from a total, one known line item and one
    # unit price. All known prices carry currency roles.
    units=A(story,three,cash[0],cash[1],cash[2],charges,N(more),N(division),N(ask),
            has('how many'),N(E['asks_time']),N(has('how many dollars')))
    answer(A(units,O(rate[2],rate[3]),has('total/included/spent/paid'),fixed),(x-y)/z)
    # Fraction of a collection after a change, or an amount taken from
    # each group. Unit fraction words are independent of numeric tokens.
    simple_fraction=A(ratio,frac,N(E['repeated']),N(O(*E['slash'])),N(has('half an hour')))
    divisor=E['divisor']
    batch=A(simple_fraction,two,groups,N(division),N(E['literal']),N(E['price']))
    part=x*y/divisor
    answer(batch,(x*y-part).pick(remain,part))
    final_share=O(E['halve'][3],E['thirds'][3],E['quarters'][3])
    after=A(simple_fraction,three,final_share,N(E['literal']),N(groups),N(division),N(E['price']))
    net=x.plus(y,D['outgoing'][1]).plus(z,D['outgoing'][2])
    answer(after,(net-net/divisor).pick(remain,net/divisor))
    # A two-term non-integer share when denomination is currency.
    monetary(A(story,two,E['price'],N(more),N(remain),N(division),
               c.xor(cash[0],cash[1]),O(has('how much each','what is the unit','price per','cost per',
                   'how much for one','how much does each','how much did each','price of one'),
                    A(E['question'][2],N(E['each_before']),has('each'),N(together),N(has('how many dollars'))))),
             x.pick(cash[0],y)*cents/y.pick(cash[0],x))


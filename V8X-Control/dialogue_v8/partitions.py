"""Compile multistage partitions into the turn network.

A share has an ordered position in the story, an optional category name,
and a base (the original inventory, a subset, or the previous balance).
All classification and arithmetic here operate on circuit wires at build time.
"""
import shares6
import witness as ar


def extend(E):
    c,s,Q,L,t=[E[k] for k in ('c','s','Q','lex','t')]
    A,O,N,h=c.all,c.any,c.inv,s.has
    D=shares6.extract(E)
    x,y,z,a,b,p,q=[D[k] for k in 'x y z num den n2 d2'.split()]
    mark,choose=D['mark'],D['choose']
    terms,shares=D['terms'],D['shares']
    one,two,three=[A(terms[i],N(terms[i+1])) for i in range(3)]
    cash,dec,inc,pre=D['cash'],D['dec'],D['inc'],D['before']
    with c.phase('read'):
        hit=D['hit']
        stages=[N(shares[0]),A(shares[0],N(shares[1])),A(shares[1],N(shares[2])),shares[2]]
        fourth=ar._sticky(c,A(stages[3],hit))
        third=c.reg(7)
        meta=c.reg(7)
        ar._write(c,third,A(hit,stages[2]),D['at'])
        ar._write(c,meta,A(hit,stages[2]),[D['percentage'],D['literal'],D['supplied']]+D['word_den'])
        # Avoid treating "of what was left" as the question.
        ask=c.bit()
        c.set(ask,O(L.is_('how'),A(L.is_('what'),N(ar._delay(c,L.is_('of')))),
                    A(ask,N(L.is_('if','given','?','.')))))
        def flag(words,scope=1):
            return ar._sticky(c,A(scope,L.is_(*words.split())))
        def query(words):
            return flag(words,ask)
        qleft=query('remaining remain remains remained rest leftover leftovers left unsold unused unspent rest others other neither unclaimed still missing besides not except available balance')
        qwhole=query('whole total all together altogether both combined entire overall')
        qspent=query('sold sell sells donated donate give gives gave spend spent spends used use ate eat lost lose removed read consumed')
        qdiff=query('more fewer less difference')
        qsave=query('saved save savings saves')
        qinitial=query('initial initially original originally start started beginning before begin')
        qmoney=query('money cost price dollars cash revenue profits profit earn earned make made pay paid spend spent receive received collect collected charge charged income')
        qsecond=query('second next latter another additional last')
        qtotalprice=query('including after altogether total final now end')
        qavailable=query('has have owns own keeps keep kept get gets')
        # Track directional words appearing before the rate and a short
        # postpositive modifier ("20 percent off", "a 6% sales tax").
        positive=L.is_(*'increase increased increases increasing raise raised rises rose grew grows growth up higher more markup gain gained appreciated interest tax tip fee surcharge added extra'.split())
        negative=L.is_(*'decrease decreased decreases decreasing reduce reduced reduction drop dropped falls falling fell down lower less fewer discount discounted loss declined depreciated off cheaper markdown'.split())
        barrier=L.is_('and','then','followed','plus','but','.',',',';','before','after')
        after=c.bit()
        c.set(after,O(hit,A(after,L.is_('sales','service','price','additional','income','annual'))))
        signs=[]
        for op in (negative,positive):
            pending=c.bit()
            c.set(pending,A(N(hit),N(barrier),O(pending,A(op,N(after)))))
            signs.append([ar._sticky(c,A(N(ask),O(A(stages[j],hit,pending),A(stages[j+1],after,op))))
                          for j in range(3)])
        # Bind the noun in "the rest are X" separately from the original
        # label. Repeated category names indicate a nested restriction.
        restword=L.is_(*'remaining remain remains remained rest remainder others left leftover leftovers balance unsold'.split())
        body=N(ask)
        rest=ar._sticky(c,A(restword,body))
        restcue=c.bit()
        c.set(restcue,A(N(O(hit,L.is_('.',';',','))),O(restword,restcue)))
        last=c.reg(16)
        cop=ar._delay(c,L.is_('are','were','is','was','be','became','become','turned','rest','others','remainder'))
        ar._write(c,last,A(body,restcue,cop,L.word,N(L.numeral),
                           N(L.is_('of','are','were','is','was','the','a','and','as','has','in','on','at','for','to','by'))),L.id)
        labels=D['labels']+[last]
        matches=[ar._sticky(c,A(ask,O(*v),c.same(v,L.id))) for v in labels]
        # Identify a transaction by the specific expense, recipient or
        # action repeated in the question. Do not choose the last operation
        # merely because it occurs nearest to the question.
        action_sets=('sell sells sold selling','give gives giving gave donate donated donates',
                     'eat eats ate eaten consume consumes consumed','save saves saved keep keeps kept',
                     'spend spends spent use uses used pay pays paid','lose lost loses discard discarded')
        verbs=[L.is_(*group.split()) for group in action_sets]
        asked=[ar._sticky(c,A(ask,verb)) for verb in verbs]
        actions=[[ar._sticky(c,A(body,stages[j],verb)) for verb in verbs] for j in range(2)]
        named=[]
        prep=ar._delay(c,L.is_('on','for','to'))
        for j in range(2):
            key=c.reg(16)
            ar._write(c,key,A(body,stages[j+1],prep,L.word,N(L.numeral),
                              N(L.is_('a','an','the','her','his','their','its','each','them','it'))),L.id)
            named.append(ar._sticky(c,A(ask,O(*key),c.same(key,L.id))))
        # For a comparison with a given sum, the noun after "than" is the
        # base quantity. A preceding "as" can instead lead into "as many".
        cmpbase=c.reg(16)
        ar._write(c,cmpbase,A(body,ar._delay(c,L.is_('than','as')),L.word,N(L.numeral),
                              N(L.is_('many','much','the','a','large','long'))),L.id)
        asks_base=ar._sticky(c,A(ask,O(*cmpbase),c.same(cmpbase,L.id)))
        sum_given=flag('total combined together altogether overall',body)
        repeated=ar._sticky(c,A(body,stages[1],O(*labels[0]),c.same(labels[0],L.id)))
        ofprev=ar._delay(c,L.is_('of','among','from'))
        restricted=ar._sticky(c,A(body,stages[2],O(*labels[0]),c.same(labels[0],L.id),
                                  O(ofprev,ar._delay(c,ofprev))))
        pronoun=ar._sticky(c,A(stages[2],ofprev,L.is_('those','which','whom','these')))
        second_focus=flag('remaining rest remainder leftover others left',A(stages[1],body))
        passive=[ar._sticky(c,A(at,L.is_('broken','removed','lost','dead','damaged','missing','left','gone','sold','wasted','ruined','spoiled','eaten','taken')))
                 for at in D['at']]
        # Add the typed scale of measured half-hours and mixed numbers.
        fractional_hour=flag('hour hours hr hrs',O(ar._delay(c,D['literal']),ar._delay(c,O(*D['names'])),
                                                    ar._delay(c,ar._delay(c,O(*D['names'])))))
        mixed=ar._sticky(c,A(L.is_('and'),ar._delay(c,L.number),t.is_('a','one','half','two','three')))
        mixed_digits=ar._sticky(c,A(L.number,ar._delay(c,L.number),t.is_('/')))
        # Classify the grammatical relation of the stated quantity to its
        # fraction. Modifiers on the question must not update body roles.
        before_frac=A(body,N(shares[0]))
        after_frac=A(body,shares[0],N(shares[1]))
        keepterm='keeps kept keep reserves reserve saves save stores stored retains retained wants'
        qretain=query(keepterm)
        kept=flag(keepterm,before_frac)
        qreceive=query('receive received got get given gets bought buy buys')
        qgood=query('good perfect acceptable remaining usable safe clean unbroken intact undamaged healthy sellable saleable functioning survived survive successful')
        qbad=query('bad rotten damaged lost broken faulty spoiled defective dead failed injured bruised')
        damaged=flag('bad ruined dead unusable rejected absent faulty defective broken injured spoiled rotten damaged flawed bruised missing failed sick',body)
        willing=flag('save saves keep keeps retained saved',body)
        movement=flag('consumes used uses pay paid pays loses spends donate gives lost sold took cost left confiscates ate donated gave sells using selling spending spent paying giving away removing removes threw gone missed missing shipped broke divided',body)
        adjustment_down=flag('coupon discounted deducted off decreased lowered less subtract minus reduced drops fell falls dropped lost decline decrease decreases reduced',after_frac)
        adjustment_up=flag('added extra additional plus more tax fee shipping delivery charge increased increases rises',after_frac)
        change_after=flag('coupon deducted minus reduced removed subtraction less',before_frac)
        event_down=flag('less fewer lower smaller cheaper',after_frac)
        event_up=flag('more higher larger greater extra',after_frac)
        known_part=flag('represent represents representing accounts account equals constituted constitutes corresponds equivalent',body)
        mixed_named=ar._sticky(c,A(L.is_('and'),ar._delay(c,L.number),t.is_('one','two','three','four','five','six','seven','eight','nine')))
        measure_on=ar._delay(c,hit)
        measure_in=ar._delay(c,O(measure_on,A(measure_on,L.is_('a','an','of'))))
        unit_at=O(measure_on,measure_in,ar._delay(c,A(measure_in,L.is_('a','an'))))
        names_of_units=('minute minutes','hour hours','day days','year years','week weeks','yard yards',
                        'foot feet','pound pounds','kilogram kilograms kg','liter liters litres litre',
                        'kilometer kilometers kilometres kilometre km','dozen dozens','mile miles','gallon gallons')
        measured_units=[flag(w,unit_at) for w in names_of_units]
    down,up=signs
    r,d=D['read_fraction'](third,meta)
    post=[mark(col,passive[1:]) for col in D['index']]
    pre2=[O(*(A(on,O(*D['second'][i+1:])) for i,on in enumerate(col))) for col in D['index']]
    expanded=O(E['query'],h('what did','what was','what amount','how high','what portion','how often','what price','how large'))
    scoped=A(expanded,shares[0],N(E['overflow']),N(E['count'][6]),N(D['negative']),
            N(O(*(v.bad for v in E['magnitudes']))),N(E['numeric_separator']),N(fourth),
            O(*b.bits),N(E['repeated']),
            N(h('=','+','*','<','>','negative/million/billion','ratio/average/median','am/pm',
                'date/calendar','letters/characters/syllables','square root','third root',
                'meaning/definition','half past','quarter past/to','first/second half',
                'first/second/third/fourth quarter','third day/week/month/year','what fraction',
                'which is larger/smaller/bigger','what is the word/name')))
    basic=A(scoped,N(terms[3]))
    pct=h('what percent/percentage','what is/was the percent/percentage','by what percentage/percent',
          'overall percentage/percent','net percentage/percent','what is the total percentage/percent')
    plain=A(basic,N(pct))
    single=A(plain,N(shares[1]))
    duo=A(plain,shares[1],N(shares[2]),O(*q.bits))
    trio=A(plain,shares[2],O(*q.bits),O(*d.bits))
    allparts=O(qwhole,h('in all','in total','altogether','combined','together'))
    first,second,final=matches
    first=O(first,named[0])
    second=O(second,named[1])
    split=h('split/splits/divides/divided/distributes/distributed/shared/share','equally/evenly/among',
            'how many does each','how much does each','how many did each','how much did each')
    dividing=A(split,h('each','per','apiece','equally/evenly','how much does','how much did','how many does','how many did'),N(qwhole))
    rate=O(E['groups'],h('each/per/apiece','a day/week/month/year','an hour','daily/weekly/monthly/yearly'))
    objprice=O(qmoney,h('how much','how many dollars'))
    expense=h('buy/bought/purchase/purchased/paid/ordered/spent/cost/costs')
    sales=h('sells/sold/sell/selling/earned/earns/revenue')
    outgoing=O(*D['loss'],h('donating/used/using/consumed/consumes/ate/eaten/eating/lost/missing',
                        'removed/broken/spoiled/rotten/damaged/wasted/discarded/completed/read/finished'))
    left=O(qleft,final,A(qavailable,outgoing,N(qspent)),h('how many more are needed','still need/needs'))
    sequential=h('of the rest','of the remainder','of those remaining','of the remaining','of what',
                 'of that remainder','of the balance','of what remains','of his/her/their remaining',
                 'of the leftovers','of the ones left','of the other','of the leftover','of the unsold',
                 'of the money left','of the amount left','of his/her/their leftovers','of what was left')
    nested=O(repeated,restricted,pronoun,h('of the ones that/who','of those who','of which/whom',
                 'of that group','of this group','of that amount','of that number','of this amount'))
    change=h('discount/discounted/reduction/markdown/off/tax/tip/markup/fee/interest','increased/increases/decreased/decreases',
             'went up/down','rose/fell/grew/dropped/growth/appreciated/depreciated','rise/increase/decrease')
    discount=h('discount/discounted/markdown/off/cheaper','on sale','reduced by','less than')
    original=O(qinitial,h('at first','to begin with'))
    used=O(qspent,h('how many were sold/used/eaten','how much was spent/used'))
    def amount(test,numer,denom):
        # Preserve hundredths when exact. Keep the integer path for large
        # amounts that would overflow if converted to hundredths.
        # Percentage factors already carry a power of ten. Cancel it
        # before multiplying to avoid an unnecessary overflow.
        hundred=c.match(denom.bits,100)
        tenk=c.match(denom.bits,10000)
        reduced=Q(1).pick(hundred,Q(100).pick(tenk,denom))
        E['monetary'](A(test,N(denom.bad)),numer.pick(O(hundred,tenk),numer*Q(100))/reduced)
        E['answer'](test,numer/denom)
    def diff(i,j):
        delta=i-j
        return (j-i).pick(delta.bad,delta)
    ab=b-a
    pq=q-p
    den=b*q
    first_num=a*q
    second_num=b*p
    sum_num=first_num+second_num
    # If a total T is given and one category has r times as many as
    # another, their counts are T/(1+r) and T*r/(1+r). The same
    # construction handles a relative surplus or shortfall.
    cmpmore=h('more than','more as','higher than')
    cmpless=h('fewer than','less than','lower than')
    ratio=a.pick(N(O(cmpmore,cmpless)),b.plus(a,cmpless))
    shares_sum=A(single,one,sum_given,O(*cmpbase),N(qwhole),N(qleft),N(original),
                 O(cmpmore,cmpless,h('as many as','as much as')))
    amount(shares_sum,x*diff(b,ratio).pick(qdiff,b.pick(asks_base,ratio)),b+ratio)
    # Mixed numbers contain a whole unit plus a rational part. Allow a
    # trailing unit count or an explicit conversion to minutes.
    halfhour=h('half an hour','half a hour','a quarter of an hour','quarter hour')
    measured=O(fractional_hour,halfhour)
    minutes=h('how many minutes','in minutes')
    mixed_qty=O(mixed_digits,h('and a half','and one half','and a quarter','and one quarter',
                               'and a third','and one third'),A(mixed,measured))
    blend=A(single,mixed_qty,N(h('of them','of those','of the remaining','of these','of it')))
    whole_num=(x.pick(pre[0],y)*b)+a
    mixed_rate=O(rate,h('at','every','for each','cost/costs'))
    # Select a cross-unit multiplier only when the fractional phrase
    # identifies the source unit. This separates a mixed measure from a
    # fraction of an already counted population or a relative comparison.
    mn,hr,dy,yr,wk,yd,ft,lb,kg,lt,km,dz,mi,gal=measured_units
    conversions=[
        (mn,'seconds/second',60),(hr,'minutes/minute',60),(hr,'seconds/second',3600),
        (dy,'hours/hour',24),(dy,'minutes/minute',1440),(yr,'months/month',12),
        (yr,'weeks/week',52),(wk,'days/day',7),(wk,'hours/hour',168),
        (yd,'inches/inch',36),(yd,'foot/feet',3),(ft,'inches/inch',12),
        (lb,'ounce/ounces',16),(kg,'grams/gram',1000),(lt,'milliliters/millilitres/ml',1000),
        (km,'meters/metres',1000),(mi,'feet/foot',5280),(gal,'quarts/quart',4),
        (gal,'cups/cup',16)]
    scales=[(A(unit,h('how many '+dest,'in '+dest,'per '+dest,'a '+dest,'an '+dest,
                    'each '+dest,'every '+dest,'number of '+dest,'total '+dest,'to '+dest,
                    'is how many '+dest)),c.const(mult,32)) for unit,dest,mult in conversions]
    # "half a dozen" is already scaled in the base quantity stream
    # when it immediately follows a cardinal. Recover the raw cardinal.
    scales.append((dz,c.const(12,32)))
    unit_scale=Q(c.select(scales,32))
    conversion=A(single,O(*unit_scale.bits),N(original),N(D['metadata'][0][0]))
    extended_mix=O(mixed_qty,A(mixed_named,O(*measured_units)))
    mixed_amount=choose(D['index'][0],list(map(Q,E['vals']))).pick(dz,x)
    whole=mixed_amount.pick(N(pre[1]),y)
    component=(whole*b+a).pick(extended_mix,a)
    copies=Q(1).pick(N(terms[0]),x.pick(N(extended_mix),
           (x.pick(pre[1],y)).pick(terms[1],Q(1))))
    amount(A(conversion,N(terms[2]),O(extended_mix,N(terms[0]),rate,h('for','every','each','after','over','in total','in all'))),
           component*copies*unit_scale,b)
    # Reading X items in a fraction a/b of a period implies rate X*b/a.
    proportion=A(single,two,measured,N(extended_mix),pre[0],N(pre[1]),
                 h('in half an hour','in a quarter of an hour','in half a day','in half a minute'),
                 h('in','over','during'),N(h('per','each','every','a minute','per minute')))
    amount(proportion,x*y*b,a)

    # A given remainder determines the initial stock and therefore the
    # missing portion. The inverse case supplies the missing portion
    # first and asks for the remainder.
    plain_one=A(single,one,N(original),N(extended_mix),N(change),N(rate))
    recognized=O(known_part,h('this was','this is','that was','that is','which is','which was',
                             'corresponds to','equal to','made up','accounted for'))
    unaccounted=A(plain_one,pre[0],recognized,N(qwhole),N(qdiff),N(kept),
                  O(left,h('of the whole','of the entire','of the total')))
    amount(unaccounted,x*ab,a)
    gave_rest=A(plain_one,N(pre[0]),rest,N(qwhole),N(qleft),N(qdiff),O(first,qspent,final,qinitial),
                N(h('of the remaining','of the rest','of those left','of what was left','of these')))
    amount(A(gave_rest,N(final)),x*a,ab)
    amount(A(single,two,original,N(pre[0]),N(rate),N(change),N(rest),
             h('more','additional','another'),h('still','after','then','left','remaining')),(x+y)*b,ab)
    # The subject may ask for stock it still owns following a transfer,
    # for the quantity set aside, or for the unsold complementary part.
    retain=O(qretain,qsave)
    amount(A(plain_one,kept,retain,rest),x*a,b)
    amount(A(plain_one,kept,rest,qreceive,N(retain)),x*ab,b)
    quality=A(single,damaged,qgood,N(qbad),N(original),N(change),N(extended_mix))
    # Time scale links an activity rate to a different requested period.
    daily=h('per day','a day','each day','every day','daily')
    weekly=h('per week','a week','each week','every week','weekly')
    monthly=h('per month','a month','each month','every month','monthly')
    annual=h('year','years','yearly','annually','annual')
    working=h('workweek','work week','weekdays','school days','working days')
    duration=h('in a week','over a week','after a week','for a week','per week','each week','one week',
               'how many weeks','weeks','in a year','over a year','after a year','for a year','per year',
               'each year','one year','yearly','annually','annual','years')
    time_scale=Q(12).pick(A(monthly,annual),Q(52).pick(A(weekly,annual),Q(5).pick(working,Q(7))))
    timeframe=A(duration,O(A(daily,weekly),A(daily,h('weeks')),A(monthly,annual),A(weekly,annual)),
                N(h('interest','compound','increase','decrease','how many weeks/months/years')))
    saving_left=A(O(qsave,retain),O(movement,outgoing),N(willing))
    complement=O(A(qleft,N(first)),A(movement,qavailable,N(qspent),N(qreceive)),quality,saving_left)
    periodic=A(single,O(one,two),N(change),N(original),N(extended_mix),timeframe,N(split))
    amount(periodic,x*y.pick(two,Q(1))*time_scale*ab.pick(complement,a),b)
    amount(A(quality,O(one,A(two,rate))),x*y.pick(two,Q(1))*ab,b)
    goal_rate=A(single,two,h('how many weeks/days/months/years','how long'),
                h('save','accumulate','afford','reach','enough'),O(rate,daily,weekly,monthly),N(extended_mix))
    amount(goal_rate,y*b,x*ab.pick(O(outgoing,movement),a))
    yearly_or_weekly=O(daily,weekly,monthly,h('an hour','per hour','every hour','each hour'))
    amount(A(single,two,N(extended_mix),O(saving_left,A(qleft,N(qspent))),yearly_or_weekly,
             N(change),N(dividing),N(original),N(h('interest','discount','how long','how many days/weeks/months/hours'))),x*y*ab,b)
    amount(A(plain_one,pre[0],N(kept),N(recognized),N(qwhole),N(first),N(qspent),N(qdiff),
             O(qleft,A(movement,qavailable)),N(h('as many/much','of what','on sale','than','before','after a'))),x*ab,b)

    # A comparison with ratio R means Y=RX. Together gives X(1+R),
    # and equal later additions translate both variables by the same amount.
    ratio_context=h('as far','as long','as high','as many','as much','as fast','as old','as big',
                    'that number','that amount','that sum','of that','of what','than','as expensive',
                    'of his','of hers','of the amount','times as')
    twice_ref=h('both','in all','in total','altogether','combined','together','total','overall')
    relative=O(A(event_up,N(event_down)),event_down)
    comparison_ratio=b.plus(a,event_down).pick(relative,a)
    sum_both=A(single,one,pre[0],twice_ref,N(qdiff),N(original),N(extended_mix),N(recognized),
               N(h('of what','of the total','of all','of the whole','of the original','on sale','discount')),
               O(ratio_context,A(relative,h('both','weeks','months','days','together','combined','altogether'))))
    amount(sum_both,x*(b+comparison_ratio),b)
    people=A(single,two,twice_ref,pre[0],N(pre[1]),c.match(y.bits,2),
             h('the two','both','two of'),ratio_context,N(extended_mix),N(change),N(original))
    amount(people,x*(b+comparison_ratio),b)
    equal_after=A(single,two,pre[0],N(pre[1]),h('each','both'),h('as many','as much'),twice_ref,
                  O(inc[1],dec[1]),N(original))
    amount(equal_after,(x*(a+b)).plus((y+y)*b,dec[1]),b)
    amount(A(plain_one,qdiff,h('larger','smaller','other group','two groups','remaining ones'),
             N(h('as many','as much'))),x*diff(a,ab),b)
    # Absolute and relative adjustments are independent. Keep signs
    # tied to verbs and resolve whether the question is about all
    # outflows or about the amount currently on hand.
    two_steps=A(single,two,pre[0],N(extended_mix),N(rate),N(split),N(change),N(original),N(qdiff))
    all_out=A(two_steps,N(pre[1]),qspent,N(qleft),O(N(inc[1]),dec[1]),O(movement,outgoing),
               h('another','more','then','later','additional','also'))
    amount(all_out,x*a+y*b,b)
    amount(A(two_steps,N(pre[1]),qleft,N(O(inc[1],dec[1])),h('neither','remaining','rest','not','other')),x*ab-y*b,b)
    adjustment=A(two_steps,pre[1],O(inc[1],dec[1]),N(h('as many/much','than')))
    add_first=A(inc[1],N(dec[1]))
    amount(A(adjustment,add_first,O(qleft,qavailable,qspent)),(x+y)*ab.pick(qleft,a),b)
    amount(A(adjustment,dec[1],qreceive,N(qleft),rest),(x-y)*a,b)
    adjust_three=A(single,three,pre[2],N(rate),N(split),N(change),N(extended_mix),N(original),
                   O(qspent,qleft),N(O(*cash)),O(inc[2],dec[2]),O(inc[1],dec[1]))
    amount(adjust_three,x.plus(y,dec[1]).plus(z,dec[2])*ab.pick(qleft,a),b)

    # A separate fixed charge is outside the percentage. For a tender
    # and a list price, compute change from the adjusted list price.
    price_up=O(up[0],h('tip','sales tax','marked up','markup','interest'))
    price_down=O(down[0],discount)
    price_ratio=b.plus(a,A(price_down,N(price_up)))
    changed=O(change,price_up,price_down)
    pricing=A(single,two,cash[0],cash[1],N(extended_mix),N(original),
              N(h('of the total','interest','profit','invested','worth of','spread over')))
    due=A(pricing,changed,h('how much change','money back','how much more money','still need',
            'how much is left over','have left after','how much more do'))
    price_first=O(A(N(pre[1]),pre[0]),A(N(pre[0]),h('normally costs','price of','marked down','on sale','costs')),
                  h('paid with','pays with','bill of','pay with','gave the cashier'))
    amount(due,diff(x.pick(price_first,y)*price_ratio,y.pick(price_first,x)*b),b)
    # A charge applied to the balance following a coupon.
    amount(A(pricing,pre[1],change_after,price_up,N(qleft),N(qdiff),N(qsave)),
           (x-y)*(b+a),b)
    # Distinguish tax on a purchase from income withheld for tax.
    withheld=O(h('income tax','withheld','in tax','in taxes','pays tax','taxes','taxed','on taxes'),
               A(qleft,h('tax','taxes'),h('earned','earn','earns','salary','income','wages')))
    extra=A(pricing,pre[0],N(pre[1]),N(qdiff),N(qsave),N(due),N(rate),
            O(h('then','plus','also','another','shipping','flat','additional','rent','delivery','deducted','extra'),
              adjustment_down,adjustment_up))
    minusfixed=O(A(withheld,O(qleft,dec[1])),A(adjustment_down,N(down[0])),
                 A(dec[1],qleft,N(adjustment_up)))
    final_factor=ab.pick(withheld,price_ratio)
    amount(A(extra,changed),(x*final_factor).plus(y*b,minusfixed),b)
    # Count x unit-price, then apply a proportional cost and a fixed
    # deduction. The same calculation covers a product discount followed
    # by a fixed shipping charge in addition to the discounted subtotal.
    invoice=A(single,three,pre[0],pre[1],N(pre[2]),rate,c.xor(cash[0],cash[1]),cash[2],
              N(extended_mix),N(original),N(qdiff),N(qsave),N(dividing))
    fixed_charge=h('shipping','delivery','handling','postage','flat','fixed fee','service fee','extra fee')
    amount(A(invoice,fixed_charge,O(changed,h('coupon'))),x*y*ab.pick(h('coupon'),price_ratio)+z*b,b)
    amount(A(invoice,qleft,O(dec[2],outgoing),N(change)),x*y*ab-z*b,b)
    # The duration may follow a quoted per-period price and one
    # additional fixed fee. Only repeated quantities are discounted.
    fee_case=A(single,three,cash[0],cash[1],N(cash[2]),rate,discount,fixed_charge,
               N(extended_mix),N(original),N(qsave),N(qdiff),N(qleft))
    amount(fee_case,x*z*ab+y*b,b)
    # Percentage of proceeds paid out as a fee or a shareable gratuity.
    pooling=A(single,two,dividing,cash[0],N(cash[1]),changed,N(qsave),N(extended_mix),N(original))
    amount(pooling,x*price_ratio,b*y)

    amount(A(blend,one,minutes,measured),(x*b+a)*Q(60),b)
    amount(A(blend,two,mixed_rate,N(pre[1])),whole_num*y.pick(pre[0],x),b)
    amount(A(blend,two,mixed_rate,pre[1]),(y*b+a)*x,b)
    amount(A(single,N(terms[0]),measured,minutes),a*Q(60),b)
    amount(A(single,one,measured,N(mixed_qty),rate,h('per minute','each minute','a minute')),x*a*Q(60),b)
    # An arithmetic phrase can describe two fractional measures without
    # any unbound integers, or independent subsets of two populations.
    minus=h('minus','less','difference','how much more','how much less','how many more','how many fewer')
    plus=h('plus','sum','in all','total','altogether','together','combined')
    amount(A(duo,N(terms[0]),O(plus,minus)),diff(first_num,second_num).pick(minus,sum_num),den)
    amount(A(duo,N(terms[0]),h('of','multiplied by'),N(O(plus,minus))),a*p,den)
    independent=A(duo,two,O(allparts,qdiff,plus),N(O(change,sequential,rate,split)),
                  O(A(pre[0],N(pre[1]),pre2[1]),A(N(pre[0]),pre2[0],N(pre2[1]))))
    xi=x*first_num
    yi=y*second_num
    amount(independent,diff(xi,yi).pick(O(minus,qdiff),xi+yi),den)
    # Resolve percentages of the original population even if no
    # cardinality was given. Split parallel allocations and successive
    # reductions, and use a lexical category link for a nested subset.
    seq=O(sequential,A(second_focus,N(nested)))
    nested_only=A(nested,N(seq))
    next_num=(ab*p).pick(seq,(a*p).pick(nested_only,second_num))
    remainder=(ab*pq).pick(seq,(a*pq).pick(nested_only,den-sum_num))
    consumed=(first_num+next_num).pick(N(nested_only),next_num)
    want_remaining=O(left,A(rest,N(used),N(qsecond),N(qwhole),N(O(first,second))))
    second_only=O(qsecond,A(second,N(first)))
    target=next_num.pick(A(second_only,N(qleft)),first_num.pick(A(first,N(second),N(qleft),N(nested_only)),remainder.pick(
           want_remaining,consumed.pick(O(qwhole,A(used,N(seq),N(nested_only))),next_num))))
    ask_events=[O(*(A(w,v) for w,v in zip(row,asked))) for row in actions]
    by_action=A(c.xor(*ask_events),N(O(qwhole,qsecond,qleft,first,second,final)),N(nested_only))
    target=first_num.pick(ask_events[0],next_num).pick(by_action,target)
    target=diff(first_num,next_num).pick(A(qdiff,N(qleft)),target)
    ask_share=A(basic,pct,N(change),N(shares[2]),N(terms[0]))
    amount(A(ask_share,N(shares[1])),ab.pick(want_remaining,a)*Q(100),b)
    amount(A(ask_share,shares[1]),target*Q(100),den)
    subset=A(duo,one,N(change),N(original),N(h('as many/much','more than','less than')))
    amount(A(subset,O(seq,nested_only,second_only,qdiff,final,A(used,qwhole),first,by_action)),
           x*target,den)
    invert=A(duo,one,original,N(change),O(rest,outgoing))
    amount(invert,x*den,remainder)
    # A final, known piece determines the whole via the fraction left
    # over. The question can also request either earlier subset.
    piece=A(duo,one,N(pre2[0]),rest,N(change),N(nested_only),O(qwhole,first,second),N(qleft))
    amount(piece,x*first_num.pick(first,second_num.pick(second,den)),remainder)
    # Successive or parallel removal of three shares, including a nested
    # series of three restrictions. Never round during a transformation.
    triple_den=den*d
    tri_rem=(ab*pq*(d-r)).pick(sequential,triple_den-(sum_num*d+den*r))
    tri_subset=a*p*r
    tri_num=tri_subset.pick(A(nested,N(left),N(sequential)),tri_rem.pick(
             O(left,rest),triple_den-tri_rem))
    tri_mask=A(trio,one,N(change),N(original))
    E['answer'](tri_mask,x*tri_num/triple_den)
    # Cancel powers of 100 at intermediate exact division points. This
    # avoids expanding a large population by a factor of one million.
    triple_pct=A(*(m[0] for m in D['metadata']+[meta]))
    E['monetary'](A(tri_mask,triple_pct,N(sequential),N(nested)),
                  x*(Q(100)-a-p-r).pick(O(left,rest),a+p+r))
    E['monetary'](A(tri_mask,triple_pct,sequential,O(left,rest)),(x*ab*pq/Q(100))*(d-r)/Q(100))
    E['monetary'](A(tri_mask,triple_pct,nested,N(sequential),N(left)),(x*a*p/Q(100))*r/Q(100))
    E['answer'](A(trio,one,N(change),original),x*triple_den/tri_rem)
    # Ordered price changes. A local postmodifier overrides its default
    # direction. Tax and tip can also be parallel charges on one bill.
    reductions=[O(down[i],A(N(up[i]),discount,N(O(*up)))) for i in range(3)]
    f=b.plus(a,reductions[0])
    g=q.plus(p,reductions[1])
    paired=f*g
    parallel=A(h('tip/gratuity'),h('tax/taxes'),N(h('after tax','after the tax','including tax','then','on the taxed')))
    adjusted=(den+sum_num).pick(parallel,paired)
    baseprice=A(duo,one,change,N(h('as many/much','than','of the rest','of the remainder')))
    saving=O(qsave,qdiff,h('total discount','overall discount','overall increase','overall decrease','total savings'))
    # Recover a whole-unit base before scaling to cents when the product
    # of two percentage denominators would overflow after another x100.
    E['monetary'](A(baseprice,original),(x*den/adjusted)*Q(100))
    amount(A(baseprice,original),x*den,adjusted)
    amount(A(baseprice,saving,N(original)),x*diff(den,adjusted),den)
    amount(A(baseprice,N(original),O(qtotalprice,parallel,discount),N(D['value'])),x*adjusted,den)
    amount(A(basic,pct,N(terms[0]),shares[1],N(shares[2]),change),diff(den,adjusted)*Q(100),den)
    triple_price=paired*d.plus(r,reductions[2])
    E['answer'](A(trio,one,change),x*triple_price/triple_den)
    E['monetary'](A(trio,one,change,triple_pct),((x*f*g)/Q(100))*d.plus(r,reductions[2])/Q(100))
    # A percentage can affect only a subset of a purchase. Split its
    # regular and reduced quantities before applying a single unit price.
    partial=A(duo,two,objprice,O(rate,*cash),change,
              O(rest,h('full price','regular price','normal price','other half','half price')))
    first_changes=O(down[0],up[0])
    subtotal=x*y
    impacted=(a*(q-p)).pick(first_changes,ab*p)
    # If the first fraction is marked down, the other share is full price.
    reduced_quantity=A(h('at a discount','at the discount','at half price','at a reduced','discount on'),
                       N(h('the rest at','the rest for','the remaining','the other half at')))
    loss_num=(a*p).pick(reduced_quantity,impacted)
    amount(partial,subtotal*loss_num.pick(qsave,den.plus(loss_num,discount)),den)
    # Tax or a discount can apply to an entire basket after a unit price
    # and a count, or to a basket containing two separate prices.
    basket=A(duo,two,change,rate,objprice,c.xor(cash[0],cash[1]),N(partial),N(original))
    amount(basket,subtotal*diff(den,adjusted).pick(saving,adjusted),den)
    pair=A(single,two,change,cash[0],cash[1],N(rate),N(original),N(qleft),
           h('both','together','combined','entire purchase','total bill','total order','whole order',
             'whole purchase','total purchase','entire bill'))
    amount(pair,(x+y)*a.pick(saving,f),b)
    # Unit rate applied after disjoint sales, or split a remaining balance
    # evenly. For a remainder sale, the words in the question describe
    # money earned rather than the quantity consumed.
    two_stages=A(duo,two,N(change),N(original),N(independent))
    tail=O(h('the rest','the remainder','the remaining','the leftovers','remaining ones','remaining items'),qleft)
    portion=remainder.pick(tail,target)
    amount(A(two_stages,dividing),x*portion,den*y)
    amount(A(two_stages,N(dividing),O(rate,A(objprice,sales,O(*cash))),N(qdiff)),subtotal*portion,den)
    # An absolute adjustment between fractions changes the base of the
    # second fraction. An adjustment at the end changes only the result.
    minus_y=O(A(dec[1],N(inc[1])),A(post[1],N(inc[1])),A(outgoing,N(inc[1])))
    running=(x*ab).plus(y*b,minus_y)
    end=(x*remainder).plus(y*den,minus_y)
    ordered=A(two_stages,N(rate),N(dividing),O(left,rest),N(qdiff),O(dec[1],inc[1],post[1],outgoing))
    amount(A(ordered,N(pre[1]),pre2[1]),running*pq,den)
    amount(A(ordered,N(pre2[1])),end,den)
    amount(A(ordered,pre[1]),x.plus(y,minus_y)*remainder,den)
    # Selected proceeds plus differently priced remainder, including
    # problems with a separate per-unit purchase or production cost.
    single_sale=A(single,three,objprice,O(sales,expense),N(mixed_qty))
    splitprice=A(single_sale,rest,cash[1],cash[2],N(cash[0]),N(change))
    amount(splitprice,x*(a*y+ab*z),b)
    column,seen=shares6.slots(c,D['plain'],4)
    w=choose(column[3],E['magnitudes'])
    fourth_price=mark(column[3],E['cash'])
    sale4=A(scoped,seen[3],N(seen[4]),N(pct),N(shares[1]),sales,objprice,rest,N(change),
            N(cash[0]),cash[1],cash[2],fourth_price,N(mixed_qty))
    profit=h('profit','profits','net earnings','net income','net gain')
    fixed=h('in expenses','in fees','for supplies','in costs','total cost','in total for')
    cost_first=pre[1]
    price1=z.pick(cost_first,y)
    price2=w.pick(cost_first,z)
    cost=y.pick(cost_first,w)
    proceeds=x*(a*price1+ab*price2)
    amount(sale4,(proceeds-cost*x.pick(N(fixed),Q(1))*b).pick(profit,proceeds),b)
    # Price, count and rate can describe a partially discounted order.
    # The full-price and reduced-price terms have disjoint item counts.
    partial_line=A(single,three,objprice,discount,rate,N(mixed_qty),N(qleft),
                   h('full price','regular price','normal price','remaining','the rest','the others'))
    other=A(h('the rest','remaining','the others'),N(h('at full price','at regular price')))
    count=z.pick(cash[1],y)
    per=y.pick(cash[1],z)
    qty=count.pick(N(other),x-count)
    amount(A(partial_line,N(cash[0]),c.xor(cash[1],cash[2])),per*(x*b-qty*a),b)
    # A proportion sold, spoiled or set aside before a fixed quantity is
    # removed. A unit price or group count consumes the remaining operand.
    final_unit=A(single,three,N(mixed_qty),N(change),N(splitprice),N(original),
                 O(dividing,A(sales,objprice,cash[2],N(O(cash[0],cash[1])))))
    remaining=(x*ab).plus(y*b,minus_y).pick(N(pre[1]),x.plus(y,minus_y)*ab)
    amount(A(final_unit,dividing),remaining,b*z)
    amount(A(final_unit,N(dividing),O(rest,qleft,dec[1],post[1])),remaining*z,b)
    # Budget minus discounted purchases. Quantity and price are
    # interchangeable in the product, while the budget is not.
    budget=A(single,three,discount,cash[0],c.xor(cash[1],cash[2]),O(qleft,h('how much change')))
    amount(budget,x*b-y*z*ab,b)
    # A quoted purchase value is marked up and then reduced by a fixed
    # renovation cost. A percentage of the original value is the gain.
    gain=A(single,two,cash[0],cash[1],h('profit','gain','how much more'),
           h('increased/increase/raised/raises/appreciated/grew/rise/higher','more than','went up'),
           h('cost/costs/paid/spent/repairs/repair/renovations/improvements/invested'))
    amount(gain,x*a-y*b,b)
    # A fixed number removed from the original stock followed by a rate
    # on the remainder. If both are sold, sum their counts.
    debit=A(single,two,pre[0],N(O(rate,change,split,mixed_qty,original)),outgoing,
            O(h('of the remaining','of the rest','of what','of the remainder'),A(qwhole,qspent),qleft))
    net=(x-y)*ab
    amount(A(debit,pre[1]),net.pick(left,(x*b-net).pick(qwhole,(x-y)*a)),b)
    amount(A(debit,N(pre[1]),O(qwhole,left)),(x*a+y*b).pick(A(qwhole,qspent,N(left)),running),b)
    # Undo the proportional debit before reversing a previous fixed debit.
    # If the fixed change follows the fraction, invert it first instead.
    reverse=A(single,two,original,N(rate),N(change),N(split),N(mixed_qty),outgoing,rest)
    amount(A(reverse,pre[0],N(pre[1])),y*b+x*ab,ab)
    amount(A(reverse,N(pre[0])),(x+y)*b,ab)
    # A fixed expense and a percentage of the original budget may be
    # interleaved with other credits. Only propose these where no exact
    # event frame has already resolved the transaction order.
    credit_z=A(inc[2],N(dec[2]))
    ledger=A(single,three,N(O(change,rate,split,original,mixed_qty)),outgoing,qleft)
    E['propose'](A(ledger,N(pre[1])),running.plus(z*b,N(credit_z))/b)
    E['propose'](A(ledger,pre[1],N(pre[2])),((x.plus(y,minus_y)*ab).plus(z*b,N(credit_z)))/b)
    E['propose'](A(ledger,pre[2]),x.plus(y,minus_y).plus(z,N(credit_z))*ab/b)



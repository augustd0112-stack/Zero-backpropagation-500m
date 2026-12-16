"""Compile percentages and rational expressions into arithmetic circuits.

Each grammatical mark owns its numerator and denominator. The remaining
numbers form a second stream of quantities. All tests below are gates and
the only divisions that can win are exact divisions of nonnegative values.
"""
import witness as ar

def slots(c, flags, limit):
    """A one-hot column for each logical index, plus an overflow detector."""
    seen=[0]*(limit+1)
    cols=[[] for _ in range(limit)]
    for active in flags:
        for j,col in enumerate(cols):
            col.append(c.all(active,seen[j-1] if j else 1,c.inv(seen[j])))
        seen=[c.any(prev,c.all(active,p)) for prev,p in zip(seen,[1]+seen)]
    return cols,seen

def extract(E):
    c,L,t,Q,count,amounts=[E[k] for k in 'c lex t Q count magnitudes'.split()]
    A,O,N=c.all,c.any,c.inv
    with c.phase('read'):
        # Gap j follows j magnitudes. Use adjacency to distinguish "20
        # percent" from "what percent" and "one third" from "the third".
        previous=ar._delay(c,L.numeral)
        hyphen=ar._delay(c,L.is_('-'))
        negative=ar._sticky(c,A(hyphen,L.number))
        before_dash=A(hyphen,ar._delay(c,previous))
        supplied=O(previous,before_dash)
        at=[A(N(flag),count[j-1] if j else 1) for j,flag in enumerate(count)]
        def bind(f):
            return [ar._sticky(c,A(f,enabled)) for enabled in at]
        percentage=A(previous,L.is_('%','percent','percentage'))
        literal=A(previous,L.is_('/'),t.number)
        pct=bind(percentage)
        slash=bind(literal)
        names=['half halves','third thirds','quarter quarters fourth fourths',
               'fifth fifths','sixth sixths','seventh sevenths','eighth eighths',
               'ninth ninths','tenth tenths']
        names=[L.is_(*name.split()) for name in names]
        valid=O(supplied,L.is_('half'),t.is_('of','as'),ar._delay(c,L.is_('a','an')))
        word_den=c.select([(f,c.const(i,4)) for i,f in enumerate(names,2)],4)
        spoken=bind(A(supplied,O(*names)))
        question=E['seen_question']
        # Record the grammatical events individually. Two unit fractions
        # may follow one another with no intervening numeral at all.
        hit=O(percentage,literal,A(valid,O(*names)))
        shares=c.reg(3)
        ar._write(c,shares,hit,[1]+shares[:-1])
        where=[]
        metadata=[]
        labels=[]
        multiple=L.is_('twice','double','triple','tripled','times')
        first_multiple=ar._sticky(c,A(multiple,N(shares[0])))
        number_times=bind(A(previous,L.is_('times')))
        separator=bind(A(previous,L.is_('.'),t.number))
        single_digit=bind(A(previous,L.is_('.'),t.is_(*(str(j) for j in range(10)))))
        double_digit=bind(A(previous,L.is_('.'),t.is_(*(str(j).zfill(2) for j in range(100)))))
        prev_cop=ar._delay(c,L.is_('are','were','is','was','became','become','get','got','turned'))
        label_ok=A(prev_cop,L.word,N(L.numeral),N(question),
                  N(L.is_('a','an','the','of','some','how','what','at','than','and','all','only')))
        for j in range(2):
            row=c.reg(7)
            info=c.reg(7)
            selected=A(hit,N(shares[j]),shares[0] if j else 1)
            ar._write(c,row,selected,at)
            ar._write(c,info,selected,[percentage,literal,supplied]+word_den)
            where.append(row)
            metadata.append(info)
            label=c.reg(16)
            ar._write(c,label,A(shares[j],N(shares[j+1]),label_ok,N(O(*label))),L.id)
            labels.append(label)
        def ask(terms):
            return ar._sticky(c,A(question,L.is_(*terms.split())))
        on_date=bind(A(L.is_('one','two','three','four'),ar._delay(c,L.is_('day','week','month','year','round','stage'))))
        # Catch query words appearing between the interrogative and subject.
        subject_ask=ask('does did have has own owns')
        time=bind(L.is_('hour','hours','minute','minutes','year','years','day','days','months','weeks','decades'))
        remainder=ask('left leftover leftovers still remaining remain remains remained rest remainder others other unspent unclaimed unused unsold missing neither not needed keep keeps kept')
        original=ask('initial initially original originally starting start beginning previously before')
        total=ask('both altogether together combined total overall')
        difference=ask('more fewer less difference')
        value=ask('tax taxes discount tip tips savings interest increase decrease gain fee commission extra')
        change=ask('save saves saved lose lost gain gained increase increased decrease decreased grow grew reduce reduced rise rose change')
        target=ask('cost costs spend spends spent pay pays paid receive receives earn earns earned make makes made have has had now final left new after price')
        # Terms that precede a quantity own its change sign. Signs in the
        # main question should not be mistaken for prior events.
        loss=bind(A(N(question),L.is_(*('spent spend spends gave give gives given donated lost lose loses losing used uses use sold sell sells ate eats consume consumed removed removes paid pays took takes taken throws thrown discarded donates broke broken disappeared left sent sends lends distributed donated wasted').split())))
        gain=bind(A(N(question),L.is_(*('received receives got found finding gained gaining added adds earned bought purchased gets acquired saved another extra more new additional collected made').split())))
        down=bind(A(N(question),L.is_(*('reduced decrease decreased shrink decreased reduction decreases discount discounted discounts declined dropped markdown cheaper smaller off less fewer lower lost loss').split())))
        up=bind(A(N(question),L.is_(*('raise raised raises increase increases increased gain gained higher grew increase growth grew increases tip tax fee interest markup extra more larger profit').split())))
    plain=[A(count[i],N(O(on_date[i],pct[i+1],spoken[i+1],slash[i+1],slash[i]))) for i in range(6)]
    index,terms=slots(c,plain,3)
    def choose(mask,values):
        return Q(c.select([(v,k.bits) for v,k in zip(mask,values)],32))
    def mark(mask,features):
        return O(*(A(s,f) for s,f in zip(mask,features)))
    def read_fraction(rows,meta):
        prior=choose(rows[1:],amounts)
        next_amount=choose(rows[:-1],amounts)
        numerator=prior.pick(meta[2],Q(1))
        divisor=Q(100).pick(meta[0],next_amount.pick(meta[1],Q(meta[3:]+[0]*28)))
        return numerator,divisor
    first,second=where
    num,den=read_fraction(first,metadata[0])
    n2,d2=read_fraction(second,metadata[1])
    x,y,z=[choose(col,amounts) for col in index]
    # A bare "half" shares the gap of the preceding integer. "4/7" uses
    # the next register too. These tests refer only to the plain stream.
    before=[O(*(A(on,O(*first[i+1:])) for i,on in enumerate(col))) for col in index]
    dec=[mark(col,loss) for col in index]
    inc=[mark(col,gain) for col in index]
    cash=[mark(col,E['cash']) for col in index]
    durations=[mark(col,time[1:]) for col in index]
    is_multiplier=[mark(col,number_times[1:]) for col in index]
    dot=[mark(col,separator[1:]) for col in index]
    return locals()

def extend(E):
    c,s,Q,answer,monetary,rescue=[E[k] for k in 'c s Q answer monetary rescue'.split()]
    A,O,N=c.all,c.any,c.inv
    has=s.has
    D=extract(E)
    x,y,z,a,b,p,q=[D[k] for k in 'x y z num den n2 d2'.split()]
    before,dec,inc,cash=[D[k] for k in 'before dec inc cash'.split()]
    shares,terms=D['shares'],D['terms']
    percent=O(*D['pct'])
    askpct=has('what percent/percentage','what is/was the percentage','by what percent/percentage')
    # Ordinal dates, clock readings and direct symbolic calculations have
    # their own grammar. Keep this decoder for ordinary quantities.
    allowed=A(E['query'],N(E['overflow']),N(E['count'][6]),N(D['negative']),
           N(O(*(v.bad for v in E['magnitudes']))),
           N(has('=','+','*','<','>','negative/million/billion','average/median','ratio',
                 'pm/am','o clock','quarter past/to','half past','half an hour','and a half',
                 'first/second half','first/second/third/fourth period','quarter of an hour',
                 'meaning/definition/spelling','date/calendar','which is larger/smaller/bigger',
                 'letters/syllables/characters in','what is the word','what is the name',
                 'half a day','square root','first quarter','second quarter','third quarter',
                 'third day/week/month/year','fourth day/week/month/year','what fraction')))
    stem=A(allowed,N(E['numeric_separator']))
    enough=A(N(askpct),shares[0],N(shares[2]),terms[0],N(terms[3]),O(*b.bits))
    base=A(stem,enough)
    single=A(base,N(shares[1]))
    duo=A(base,shares[1],O(*q.bits))
    one=A(terms[0],N(terms[1]))
    two=A(terms[1],N(terms[2]))
    three=A(terms[2],N(terms[3]))
    target=s.after('how many/much','what number of',exclude='are were is was the total of these those still',n=1)[0]
    focus=[A(O(*v),c.same(v,target)) for v in D['labels']]
    left=O(D['remainder'],has('the rest','the remainder','of what remains','of what is left','the others',
                'how many are there now','how many were left','did not','are not','does not','were not',
                'how many more does/do','still need/needs','how many more must'))
    left=A(left,N(O(*focus)))
    # A change in possession expressed in the query can mean "left"
    # without the explicit subtraction word.
    holding=has('now','still have/has','at the end','afterward','afterwards')
    surrender=has('gave/give/gives/giving','spent/spends/spend','donate/donated/donates','ate/eat/eats/eating',
                   'use/uses/used','lost/lose/loses','sold/sells/sell','threw away','sent/sends','stolen')
    left=O(left,A(surrender,holding,D['subject_ask'],N(O(*focus))))
    together=O(D['total'],has('in all','in total','between them','all together'))
    rel=has('than','as many/much/long/large/expensive/fast','of what','of that','of the amount')
    rate=O(E['groups'],has('per','each','every','apiece','daily/weekly/monthly/yearly',
              'a day/night/week/month/year','an hour','a minute','at a rate','a piece','at a price'))
    split=has('split','share/shared/sharing','evenly/equally','among/between','each get/receive/have',
              'does each','can buy/afford','how many hours/days/weeks/months','how long')
    upwards=has('raise/raised/raises/growth/grew/grows/increases/increased/increase/higher/larger/extra',
                 'increase/increases/increased/rise/rose/raises/appreciation/appreciated/gain/gains',
                 'markup/markups/tip/tips/tax/taxes/interest','more than','increased by','went up',
                 'additional fee/charge','more expensive','more of','profit of','profit margin')
    downwards=has('decreased/decreases/decrease/shrank/shrinks/reduction/reduced/reduces/discount/discounts',
                  'discounted/cheaper/declined/drop/dropped/markdown/off/lower/loss',
                  'fall/fell/falls/depreciate/depreciated/depreciates/depreciation/diminished/shrunk',
                  'less than','fewer than','less expensive','went down','on sale','reduced by')
    delta=O(D['difference'],E['just_amount'],has('how much of','how much did/will/does/would i/we/they/she/he save',
               'amount of the discount','how much is the discount','how much tax/tip/interest',
               'how much extra','how much did the price increase/decrease','how many more/fewer',
               'how much did the price drop','how much profit','what is the profit','what was the profit',
               'how much did the price go up/down','how much money did he/she/they save'),
               A(D['value'],N(O(D['target'],together))),A(D['change'],N(D['target'])))
    reduce=O(downwards,A(left,N(upwards)),
             A(has('of the remaining','of the rest','left over'),D['remainder']))
    adjusted=O(upwards,downwards)
    # A change of a/b removes or adds a units per b, whereas a question
    # about the size of the change uses only the numerator.
    scaled=b.plus(a,reduce).pick(A(O(adjusted,reduce),N(delta)),a)
    share_total=A(together,rel,N(D['difference']),N(left),N(has('of what number','increased by','decreased by')))
    factor=(b+scaled).pick(share_total,scaled)
    prior=O(D['original'],has('to begin/start with','at the beginning/start','what number/amount',
              'of what number/amount','of which number','entire population','originally','original price'))
    stated_part=has('represents/represent/equals/equal','accounts for','account for','makes/make up',
                    'which is/was/are','that is/was/are','this is/was','which amounts to','corresponds to',
                    'is/are/was/were only','of the total','of her/his/their total')
    want_whole=O(prior,together,has('how many are there','how many were there','how much does/did',
                  'total amount/number','how many did','how many does','how many students are'))
    reverse=O(has('of what number/amount','of which number','of what is',
                 'before the discount/tax','to begin/start with'),
              A(want_whole,stated_part,N(share_total)),A(D['original'],N(has('of the original price'))),
              A(N(before[0]),want_whole,N(has('what number/amount is','how many/much of','of the','of his/her/their')),
                has('is/are/was/were','equal/equals'),N(adjusted)))
    # "sold p%, leaving X" and "p% were sold, the rest total X"
    # report a remainder, so the known quantity must be divided by 1-p.
    balance=has('remain/remaining/left/remained','the rest','the remainder','leaving','still has/have/had')
    out=O(*D['loss'],has('consumed/gave/spent/sold/removed/donated/missing/damaged/broken/used/wasted',
                          'gave away','ate','were taken','gone','were lost'))
    unknown_base=A(before[0],N(share_total),O(
                A(stated_part,D['subject_ask'],N(O(*focus)),N(has('how much of','how many of'))),
                A(D['total'],has('commission','interest','portion','deposit','tax','fee','tip'),N(adjusted)),
                A(has('of the whole','of all the','of the entire'),want_whole)))
    reverse=O(reverse,unknown_base)
    inverse_factor=(b-a).pick(A(balance,N(adjusted)),scaled)
    reverse=A(reverse,N(has('how many more','how much more','how many fewer')))
    def money(valid,num,den):
        monetary(valid,num*Q(100)/den)

    # Reverse, proportional comparisons, isolated parts and residuals.
    alone=A(single,one,N(E['repeated']))
    implied=A(alone,before[0],has('of what','as many/much as','of the amount'),
              has('this is/was','that is/was','of what','which is/was','only','just','has/have only'),
              N(has('of what number/amount','of what is','of what remains/remained')))
    implied_whole=x*b
    money(A(implied,together),x*(b+a),a)
    money(A(implied,N(together)),implied_whole,a)
    balance_of_whole=A(alone,before[0],has('of'),has('total/whole','combined amount'),D['subject_ask'],N(together),
                       N(has('left','are there','original','originally')),stated_part)
    money(balance_of_whole,x*(b-a),a)
    money(A(alone,reverse),x*b,inverse_factor)
    comparative=A(alone,N(reverse),N(adjusted),N(left),has('as much/many/long/large','of that'))
    money(A(comparative,D['difference']),x*(b-a),b)
    money(A(alone,N(reverse),O(left,share_total,delta,adjusted,N(percent),has('what number/amount is'))),x*factor,b)
    rescue(alone,x*factor/b)
    # Chains of relative quantities. A number before "times" counts as
    # a factor. When two comparisons are chained, the intermediate term
    # belongs in a total, whereas a question about the last subject
    # receives only the product.
    prior_factor=D['first_multiple']
    multiplier_mark=D['is_multiplier']
    spoken_multiple=A(E['verbal'],one)
    numeric_multiple=A(two,c.xor(*multiplier_mark[:2]))
    verbal_factor=Q(3).pick(O(*E['triple']),Q(2))
    multiplier=verbal_factor.pick(spoken_multiple,x.pick(multiplier_mark[0],y))
    origin=x.pick(O(spoken_multiple,multiplier_mark[1]),y)
    scaled_origin=origin*multiplier
    chain=A(single,O(spoken_multiple,numeric_multiple),N(D['original']),
            has('as much/many/long/large','than','as','twice/double/triple','times the'))
    chained=scaled_origin*a
    chain_sum=origin*b+scaled_origin.pick(prior_factor,origin)*b.pick(prior_factor,a)+chained
    answer(chain,chain_sum.pick(together,chained)/b)
    rescue(A(single,two,E['verbal'],rate),x*y*verbal_factor*scaled/b)
    # Cents are a place-value operation within an amount. Preserve a
    # decimal base and a single additional count by keeping hundredths.
    dots=D['dot']
    # A decimal suffix immediately followed by a percent sign belongs to
    # the rate itself. Combine the two digits fields before scaling the
    # principal. Internally use hundredths of a percent (basis points).
    front=A(E['point_gap'][1],E['pct'][2])
    back=A(E['point_gap'][2],E['pct'][3])
    fractional_rate=A(percent,E['three'],E['point'],N(shares[1]),O(front,back))
    p0,p1,p2=E['magnitudes'][:3]
    suffix=p1.pick(front,p2)
    basis_points=p0.pick(front,p1)*Q(100)+(suffix*Q(10)).pick(E['tenth_digits'],suffix)
    active_points=Q(10000).plus(basis_points,reduce).pick(A(adjusted,N(delta)),basis_points)
    monetary(A(fractional_rate,allowed,O(E['tenth_digits'],E['hundredth_digits'])),
             p2.pick(front,p0)*active_points/Q(100))
    marked=A(allowed,enough,E['point'],N(shares[1]),N(E['repeated']),
             N(fractional_rate),O(*D['single_digit'],*D['double_digit']),c.xor(dots[0],dots[1]),N(dots[2]))
    dollars=x.pick(dots[0],y)
    pennies=y.pick(dots[0],z)
    cents=dollars*Q(100)+(pennies*Q(10)).pick(O(*D['single_digit']),pennies)
    quantity=z.pick(dots[0],x)
    monetary(A(marked,two),cents*factor/b)
    monetary(A(marked,three,rate),cents*quantity*factor/b)
    # Use an explicit denominator whenever supplied. A larger numerator is
    # legal, including for requested percentages above one hundred.
    ordinary=A(stem,askpct,N(shares[0]),N(E['repeated']),N(E['fraction_word']),N(terms[3]))
    big=(x-y).bad
    largest=y.pick(big,x)
    smallest=x.pick(big,y)
    change=A(ordinary,two,O(adjusted,has('by what percent/percentage','what percent increase/decrease',
                          'percent change','percentage change')))
    money(change,(largest-smallest)*Q(100),x)
    left_ratio=has('is what percent/percentage','are what percent/percentage','out of','as a percent/percentage of')
    right_ratio=has('what percent/percentage of')
    direct=A(ordinary,two,N(change),N(left))
    money(A(direct,left_ratio),x*Q(100),y)
    money(A(direct,right_ratio,E['question'][0],E['of'][0],N(has('from'))),y*Q(100),x)
    other=A(left,N(D['difference']))
    whole=(x+y).pick(A(has('and','together'),N(has('of them/which/these','out of','is what percent','of the'))),largest)
    money(A(ordinary,two,N(change)),(whole-smallest).pick(other,smallest)*Q(100),whole)
    rescue(A(ordinary,three,left),(x-y-z)*Q(100)/x)
    rescue(A(ordinary,three),(x+y)*Q(100)/z)

    # Couple two rational transformations. Four distinct meanings are
    # possible: parallel subsets, nested subsets, successive removals or
    # compounded growth/discounts. Postpone division until the final term.
    sequential=has('of the rest','of what is/was','of what remained/remains','of those remaining',
                   'of the remaining','of the leftovers','of what he/she/they','of the remainder',
                   'of his/her/their remaining','of the ones left','of that remainder')
    nested=has('of those/them/these','of that/this','of which','of whom','of the ones','of all those',
               'of the people who','of the students who','of the amount')
    change_down=O(*D['down'])
    change_up=O(*D['up'])
    pair_change=A(duo,one,O(change_down,change_up),has('by','sale','price','discount','tax','tip',
                     'increased/decreased','grew','more than','less than','interest'))
    # Associate a direction with its fraction using the nearest relevant
    # gap (before a rate in "discount of", after it in "25% off").
    def near(mark,keys):
        return O(*(A(mask,O(keys[i],keys[i-1] if i else 0)) for i,mask in enumerate(mark)))
    d1,u1=near(D['first'],D['down']),near(D['first'],D['up'])
    d2,u2=near(D['second'],D['down']),near(D['second'],D['up'])
    fall1=O(A(d1,N(u1)),A(change_down,N(change_up)),A(d1,u2,N(d2)))
    fall2=O(A(d2,N(u2)),A(change_down,N(change_up)),A(d2,u1,N(d1)))
    # With one mark of each sign, resolve overlap from a shared gap.
    fall1=O(fall1,A(change_down,change_up,N(u1)))
    fall2=O(fall2,A(change_down,change_up,N(d1)))
    den=b*q
    mixed=b.plus(a,fall1)*q.plus(p,fall2)
    money(A(pair_change,N(delta)),x*mixed,den)
    money(A(pair_change,delta),x*b.plus(a,fall1)*p,den)
    same_base=a*q+b*p
    remainder=(b-a)*(q-p)
    remaining=(den-same_base).pick(N(sequential),remainder)
    overlap=a*p
    second_subset=(b-a)*p
    part=second_subset.pick(sequential,overlap)
    net=remaining.pick(left,(den-remaining).pick(together,part))
    separate=(den-same_base).pick(left,(a*q).plus(b*p,D['difference']))
    direct=net.pick(O(sequential,nested,N(O(together,left))),separate)
    # For two nested fractions, "how many of those were not ..." is
    # relative to the first subgroup, not the entire population.
    direct=(a*(q-p)).pick(A(nested,N(sequential),left,N(out)),direct)
    direct=(a*q).pick(A(focus[0],N(has('of the','of those','of these')),N(focus[1]),N(together)),direct)
    direct=(b*p).pick(A(focus[1],N(focus[0]),N(together),N(nested),N(sequential)),direct)
    money(A(duo,one,N(pair_change),D['original']),x*den,remaining)
    answer(A(duo,one,N(pair_change)),x*direct/den)
    # If two changes are quoted and the total is for a group, the
    # quantity is unchanged by the percentages on the price.
    answer(A(duo,two,rate,O(change_up,change_down),has('discount/tax/markup/fee')),x*y*mixed/den)
    rescue(A(duo,two,rate),x*y*direct/den)
    rescue(A(duo,two,N(rate)),(x*direct/den).plus(y,dec[1]))

    # One fraction and two other operands. Their position relative to the
    # share, cash roles and the grouping verb distinguish quantity x rate
    # from a single debit or credit before or after a proportional change.
    both=A(single,two,N(E['repeated']))
    cost=O(cash[0],cash[1])
    goal=O(E['remain'],has('how much more','how many more','still need/needed','how much is needed',
                  'need/needs/needed','short of','balance','goal','target','must pay','must save'))
    unit_rate=O(rate,has('a piece','a pair','apiece','per','in each','each of','worth',
                    'salary','annual','for each','every','every single','packs of','rows of','groups of'))
    per_cost=A(c.xor(cash[0],cash[1]),has('buy/buys/bought/purchased/sold/sells/pays/earns',
                                      'cost/costs/price/paid/earned/worth'))
    unit=A(O(unit_rate,per_cost),N(A(cash[0],cash[1],N(rate))))
    distribute=A(split,N(O(has('how much did','how many did','in total','for each','of each'),
                           A(E['total'],N(has('how long','how many days'))))))
    sold=A(O(*E['sell'],has('sold/sells/sell/earned/earn')),has('how much','how many dollars'),
           N(has('buy/bought/purchased/paid','spent','discount')))
    # A price and a selected subset imply the cost of the selected
    # quantity unless the prompt explicitly requests the rest of it.
    take_rest=O(has('sell/sells/sold the rest','sell/sells/sold the remaining','sell/sells/sold the other',
                    'for the rest','for the remaining','the leftovers','sells what','sold what'),
                    A(left,N(sold)))
    scale=(b-a).pick(A(take_rest,N(adjusted)),a.pick(A(N(take_rest),N(adjusted)),factor))
    # When the object sought is a number of groups, division is required.
    inverse_rate=O(has('how long','how many days/weeks/months/years/hours','can afford','to each',
                  'can he/she/they buy','how much does each','how many does each','how many did each',
                  'into groups','equally','evenly'),distribute)
    yfirst=A(cash[0],N(cash[1]),N(before[0]),N(E['remain']))
    top=y.pick(yfirst,x)
    bottom=x.pick(yfirst,y)
    divided=top*scale/(b*bottom)
    answer(A(both,inverse_rate,unit),divided)
    # Distinguish the amount spent from the number of items sold or
    # bought. A single interval often describes a change over time.
    amount_only=A(cash[0],cash[1],has('spends/spend/spent/uses/used','for'),unit,
                  has('how much money','how much did','how much does','how much will'),
                  N(E['remain']),N(has('on each','how much for one')))
    duration_only=A(c.xor(*D['durations'][:2]),adjusted,N(rate),N(E['asks_time']),
                 has('over','during','in','after'),N(has('per annum','a year','every','each')))
    # A fixed sum invested at a simple annual rate yields x*a*y/b in
    # interest. The ending balance includes the principal.
    annual=A(both,has('simple interest','annual interest','interest rate','interest per','per annum'),
             O(*D['durations'][:2]),N(has('compound/compounding/compounded')))
    principal=x.pick(D['durations'][1],y)
    years=y.pick(D['durations'][1],x)
    accrued=principal*years*a
    money(annual,(accrued+principal*b).pick(O(together,has('balance','will have','in the account','is worth')),accrued),b)
    money(A(both,amount_only),x*scale,b)
    money(A(both,duration_only),x.pick(D['durations'][1],y)*scale,b)
    money(A(both,unit,N(inverse_rate),N(A(adjusted,goal,N(rate),N(cost)))),x*y*scale,b)
    # Commission or profit on a purchase and subsequent sale.
    expense=has('bought/purchased/buy/buys/paid/spent','expenses/cost/costs/invested')
    earning=has('sold/sells/sell/earned/earns/revenue/gain/profit')
    profit=has('profit','how much more','how much money did he/she/they make')
    answer(A(both,profit,cash[0],cash[1],expense,earning,adjusted),
           (x*factor/b-y-x).pick(A(before[1],upwards),(y*factor/b)-x))
    # Invert an absolute debit followed or preceded by a relative debit.
    reverse_update=A(both,reverse,O(balance,A(surrender,D['original'])),N(before[0]))
    money(reverse_update,(x+y)*b,b-a)
    before_share=A(both,before[1],N(unit))
    subtract=O(dec[1],has('are gone','were lost/sold/removed','minus'),
               A(goal,N(inc[1]),N(has('combined/together/plus'))))
    net=x.plus(y,subtract)
    money(A(before_share,N(reverse_update)),net*factor,b)
    # A later credit or debit modifies the already scaled quantity.
    further=O(has('another','also','additional','more','new','extra','then','later','plus'),
              inc[1],dec[1])
    first_remains=O(A(balance,out),A(goal,out),sequential,
                    A(out,before[0],has('now','still','in all','remaining','have left'),N(together)))
    adjusted_x=x*(b-a).pick(A(first_remains,N(adjusted)),factor)
    subtract=O(dec[1],A(first_remains,N(inc[1])),A(E['more'],N(further)),
               A(has('less/fewer','lost','removed','took'),N(inc[1])))
    update=adjusted_x.plus(y*b,subtract)
    step_after=A(both,N(before[1]),N(unit),N(reverse_update))
    money(A(step_after,O(further,goal,together,D['difference'])),update,b)
    rescue(A(both,distribute),divided)
    rescue(A(both,O(cost,rate)),x*y*scale/b)
    rescue(both,update/b)

    # Split revenue between two unit rates, with the same inventory but
    # a different price on the complement. Use the price roles when
    # possible instead of assuming inventory comes first.
    triple=A(single,three,N(E['repeated']))
    pair_sale=A(triple,has('cost/costs/sell/sells/sold/purchased/buy/bought/paid/earn/earned'),
                O(rate,A(cash[1],cash[2]),A(cash[0],cash[1])),O(left,together,has('other','remaining')))
    order_price=A(cash[0],cash[1],N(cash[2]))
    inventory=z.pick(order_price,x)
    price1=x.pick(order_price,y)
    price2=y.pick(order_price,z)
    money(pair_sale,inventory*(a*price1+(b-a)*price2),b)
    multiple=A(triple,rate,N(pair_sale))
    answer(A(multiple,O(dec[2],inc[2]),N(before[2])),(x*y*scale/b).plus(z,dec[2]))
    answer(A(multiple,O(dec[1],inc[1]),before[1],N(before[2])),x.plus(y,dec[1])*z*scale/b)
    rescue(multiple,x*y*z*scale/b)
    rescue(triple,(x*factor/b).plus(y,dec[1]).plus(z,dec[2]))



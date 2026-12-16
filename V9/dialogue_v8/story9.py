"""V9 event and conservation network. Construction only, no prompt access.

Each numeral stamps the current discourse subject, verb, partner and clock
position onto a record. Item and tender are separate accounts. A transfer
affects both endpoints with opposite signs; a sale changes inventory and
cash in opposite directions. Observations constrain balances but are not
added as income. All candidate choice and arithmetic are learned-free gates.
"""
from collections import namedtuple
from circuits import Circuit
from quantities import _Amount
import arithmetic as ar
import numpy as np
import witness

LIMIT=24
STATE='has had have holds held contains contained owns owned starts started begins began carries carried stores stocked keeps kept owns possesses possessed remains remain remaining'
GET='receives received receive gets got get collects collected gathers gathered adds added add found finds find gains gained wins won earned earns earn saves saved makes made creates created harvests harvested harvest brings brought delivers returned picks picked puts put deposits deposited accepts accepted arrives arrived grows grew joins joined gains gained obtains obtained baked bakes ordered delivered'
GIVE='gives give gave giving sends sent send lends lent hands handed passes passed transfers transferred donates donated shares shared pays paid returns returned mails mailed'
LOSS='uses used eats ate consumes consumed drinks drank uses spends spent loses lost leaves discards discarded destroys destroyed breaks broke damaged ruins ruined wastes wasted throws threw removes removed cuts cut takes took subtracts subtract gifts gifted donates drops dropped sells sold reserves reserved'
BUY='buys buys buy bought buying purchases bought purchased purchasing orders ordered'
SELL='sells sell sold selling trades traded'
FEE='cost costs costing priced charges charged worth price'
WANT='needs need wants want intends plans goal target hopes requires requires wishes'
ACTION=' '.join((STATE,GET,GIVE,LOSS,BUY,SELL,FEE,WANT))
ADJECTIVES='red blue green pink purple yellow orange black white golden silver brown gray grey violet indigo new old small large big long short ripe unripe fresh dry blank spare extra shiny soft hard thick thin chocolate vanilla strawberry plain wooden plastic metal glass cotton silk paper toy stuffed round square striped dotted clean empty unopened unused broken working tiny heavy light dark beautiful colored rubber delicious rare'
ACTOR_STOP='she he it they him her them us we his their our you i me my its there everyone all each both some these those that this now then next later before after also currently originally initially finally today yesterday tomorrow already still total combined other another more most many much left remaining only than together again first second last and or but plus with while so if as at per in on to of for from a an the by every each when out away back up down how what whom who where new same did does do will would could can should then thus during once suddenly eventually just later originally afterward afterwards now'
TIME='days day week weeks hours hour minutes minute months month year years nights night mornings morning afternoons afternoon shifts shift evenings evening rounds round trips trip'
PACK='bags bag box boxes pack packs crate crates sets set carton cartons bunch bunches bundles bundle cases case packets packet trays tray packages package rows row stacks stack shelves shelf bins bin baskets basket bottles bottle containers container jars jar groups group rolls roll batches batch'
P=16

State=namedtuple('State','balance credit debit opening residual seen multiple error contradiction polarity')
def _macro():
    """One typed posting. Simultaneously solve forwards and backwards.

    Before the first observed stock the running balance is the signed
    displacement from the unknown start. The first observation determines
    that start. A subsequent observation measures an unexplained flow.
    """
    c=Circuit()
    c.packed=True
    A,O,N=c.all,c.any,c.inv
    balance,credit,debit,opening,residual,value=[c.alloc(32) for _ in range(6)]
    seen,multiple,error,contradiction,polarity,active,move,negative,unreported=c.alloc(9)
    base=c.size
    flow=A(active,move)
    observe=A(active,N(move))
    change=c.pick(flow,value,[0]*32)
    deposited=c.pick(negative,[0]*32,change)
    withdrawn=c.pick(negative,change,[0]*32)
    after,err=ar._sum(c,balance,change,negative)
    inc,b1=ar._sum(c,credit,deposited)
    out,b2=ar._sum(c,debit,withdrawn)
    implied,b3=ar._sum(c,value,balance,1)
    observed=c.pick(observe,value,after)
    failed=O(error,err,b1,b2,A(observe,b3),A(seen,observed[-1],N(unreported)))
    opened=c.pick(A(observe,N(seen)),implied,opening)
    mismatch=A(observe,seen,O(*implied))
    missing=c.pick(mismatch,ar._abs(c,implied),residual)
    result=observed+inc+out+opened+missing+[O(seen,observe),O(multiple,A(seen,observe)),
           failed,O(contradiction,A(mismatch,O(*residual))),c.mux(mismatch,implied[-1],polarity)]
    word=np.asarray(result,np.int32)
    raw=np.asarray(c.rows,np.int32)
    pos=[]
    i=0
    while i<len(raw):
        k=int(raw[i+2])
        end=i+3+2*(k if k>=0 else (-k-1)//4)
        pos.append(i)
        pos.extend(range(i+3,end,2))
        i=end
    pos=np.asarray(pos,np.int32)
    src=np.abs(raw[pos])
    sign=np.where(raw[pos]<0,-1,1).astype(np.int32)
    def apply(circuit,state,value,live,move,negative,unreported):
        assert circuit.mask==8
        lut=np.arange(c.size,dtype=np.int32)
        lut[2:base]=sum(state[:5],[])+value+list(state[5:])+[live,move,negative,unreported]
        lut[base:]+=circuit.size-base
        data=raw.copy()
        data[pos]=sign*lut[src]
        if not circuit.blocks or circuit.blocks[-1][0]!=circuit.mask:
            circuit.blocks.append([circuit.mask,len(circuit.rows),0])
        circuit.rows.frombytes(data.tobytes())
        circuit.blocks[-1][2]=len(circuit.rows)
        circuit.nsyn+=c.nsyn
        circuit.nneur+=c.nneur
        circuit.size+=c.size-base
        bits=lut[word].tolist()
        return State(*(bits[i:i+32] for i in range(0,160,32)),*bits[160:])
    return apply

def extend(E):
    c,t,L,R,s,offer=[E[k] for k in ('c','t','lex','chart_roles7','s','offer')]
    A,O,N,h,X=c.all,c.any,c.inv,s.has,c.xor
    n=LIMIT
    slots=range(n)
    zero=[0]*32
    null=[0]*P
    one=c.const(1,32)
    saved=c.computations
    del c.computations
    def same(a,b):return A(O(*a),c.same(a,b))
    def first(entries,width=P):
        free=1
        gates=[]
        for gate,value in entries:
            gates.append((A(gate,free),value))
            free=A(free,N(gate))
        return c.select(gates,width)
    with c.phase('read'):
        W,asked,q,stop,key=R['W'],R['asked'],R['q'],R['stop'],R['key']
        lag=lambda x:ar._delay(c,x)
        sticky=lambda x:ar._sticky(c,x)
        def bind(gate,value):
            z=c.reg(len(value))
            ar._write(c,z,gate,value)
            return z
        def pulse(signal,reset):
            z=c.bit()
            c.set(z,O(signal,A(z,N(reset))))
            return z
        C=E['count'][:]
        extra=c.reg(n+1-len(C))
        ar._write(c,extra,L.number,[C[-1]]+extra[:-1])
        C+=extra
        at=[A(N(C[i]),C[i-1] if i else 1) for i in range(n+1)]
        before=R['before']
        def mark(signal,offset=0):
            return [sticky(A(tick,signal)) for tick in at[offset:offset+n]]
        def store(signal,data,offset=0):
            return [bind(A(tick,signal),data) for tick in at[offset:offset+n]]
        def entry(data):return store(L.number,data)
        def gap(forms):return mark(A(N(q),W(forms)))
        def post(forms):return mark(A(N(q),W(forms)),1)
        many=W('many much')
        adjective=W(ADJECTIVES)
        import graph
        adverb=t.is_('then','now','later','still','already','first','next','currently','originally','also','initially','finally','eventually')
        subject_verb=O(t.is_(*ACTION.split()),A(adverb,graph.lex(c,t,t.nextid,ACTION.split())))
        ordinary=A(L.word,N(L.numeral),N(W(ACTOR_STOP+' '+ACTION+' were was are is now later')))
        actor=A(ordinary,subject_verb,N(before),N(q))
        subject=bind(actor,L.id)
        origin=entry(subject)
        hinted=lag(W('did does has have had can could do should would will for by to of'))
        query_name=A(q,ordinary,O(hinted,subject_verb),N(lag(many)),N(adjective))
        requested=bind(A(query_name,N(lag(W('than to from')))),L.id)
        other_requested=bind(A(q,ordinary,lag(W('than from to give send lend pay hand'))),L.id)
        query_qual=bind(A(q,adjective,lag(many)),key)
        adjlead=A(q,O(adjective,W('more less fewer extra additional remaining total many much unbroken good unused left whole other')))
        query_item=bind(A(q,ordinary,N(adjective),O(lag(many),A(lag(adjlead),lag(lag(many))))),key)
        named_first=bind(A(q,ordinary,t.is_('and'),N(lag(many))),L.id)
        named_second=bind(A(q,ordinary,lag(W('and')),N(adjective)),L.id)
        who_both=asked('they together combined both between altogether everyone')
        compare=asked('difference than fewer')
        now_ask=asked('now remain remains remaining still left keep keeps has owns have balance end finally currently usable unbroken unused available')
        beginning=asked('originally initially beginning first start started before begin began')
        asked_gain=asked(GET+' '+BUY+' receive gain find buy purchase collect earn get')
        asked_loss=asked(GIVE+' '+LOSS+' '+SELL+' spend lose eat use pay donate throw lose remove give donate send')
        asked_cash=O(asked('money dollars dollar cash balance spent spend earned earn earnings pay paid charge cost costs revenue price bill save saved'),h('how much did','how much does','how much will'))
        asked_need=asked('more extra additional needs need needed short left lack reach meet')
        asked_revenue=asked('money dollars cost costs spend spent revenue paid pay income')
        cash_in=asked('earn earned make made receive received')
        asked_purchase=asked('buy bought purchase purchased')
        # The predicate persists through coordinated objects, but a new
        # subject or sentence clears it. Distinct cues capture e.g. a sale
        # followed by the price rather than a second inventory withdrawal.
        state,new,loss,give,buy,sell,fee,want=[W(z) for z in (STATE,GET,LOSS,GIVE,BUY,SELL,FEE,WANT)]
        reset=O(stop,actor)
        verbs=[state,new,loss,give,buy,sell,fee,want]
        change=O(*verbs)
        pred=c.reg(len(verbs))
        ar._write(c,pred,O(reset,change),c.pick(change,verbs,[0]*len(verbs)))
        rows=entry(pred)
        same_clause=mark(A(L.number,pulse(L.number,stop)))
        prefix=mark(A(L.number,lag(W('$'))))
        # Scope direct recipients tightly around the outgoing verb.
        prior=store(A(ordinary,lag(O(give,sell)),N(q)),L.id)
        child=store(A(ordinary,lag(W('from to')),N(q),N(subject_verb)),L.id,1)
        after_to=post('to')
        after_from=post('from')
        cash_after=mark(A(before,W('dollar dollars usd bucks euro euros')),1)
        clock=mark(A(before,W(TIME)),1)
        pack=mark(A(before,W(PACK)),1)
        following=lag(A(before,O(adjective,W('more extra additional other new different another remaining'))))
        noun=A(ordinary,N(W('each apiece per every costs cost costing own enough left remain remaining missing broken spoiled damaged bad rotten ruined sold lost stolen eaten donated gave left already ago each total available')))
        item=store(A(noun,O(before,following)),key,1)
        qual=store(A(adjective,before),key,1)
        fee_item=store(A(ordinary,t.is_(*FEE.split()),N(q)),key)
        per_item=store(A(noun,lag(W('per each every')),N(q)),key,1)
        passive=mark(A(N(q),O(before,lag(W('were was are is got went became'))),
                       W('lost missing stolen broken damaged eaten used spoiled rotten ruined discarded damaged dead sold donated thrown')),1)
        count_rate=post('each per every apiece individually')
        connector=gap('at for with of containing contains holds holding cost costs costing priced')
        attached=gap('of containing contains holding holds with')
        temporal=gap('for over during after in')
        pace=post('daily hourly weekly every per each')
        unknown=sticky(A(N(q),W('some several unknown'),O(*pred)))
        uncertain=mark(A(L.number,unknown))
        scale_words=post('hundred thousand dozen dozens')
        raw=entry(L.value)
        too_big=sticky(A(L.number,L.value[-1]))
        ask_at=sticky(A(q,L.number))
        vague=sticky(A(q,W('they their them')))
        generalized=asked('things items objects pieces')
        has_role=sticky(A(N(q),change))
    # Stay out of ratios, decimal currencies, comparisons of costs and
    # unsupported nonlinear scopes. Other experts can still answer those.
    risky=h('percent','%','half','quarter','twice','double','triple','times as','third','average',
            'divided','equally','split','shared','among','ratio','interest','faster','slower','age','old',
            'probability','median','perimeter','area','volume','ratio','capacity','per hour for','per minute for','/','-','*','+','million','billion','cents','profit','discount',
            'each other','tax','instead of','at least','multiple choice','maximum','minimum','more than','less than')
    active=A(E['query'],E['ordinary'],C[1],N(C[n]),N(risky),N(ask_at),N(too_big),has_role)
    cash_question=h('how many dollars','how many euros','how many bucks')
    with c.when(active):
        amounts=[(E['magnitudes'][i].bits if i<6 else raw[i]) for i in slots]
        cash=[O(prefix[i],cash_after[i]) for i in slots]
        state,get,lost,given,bought,sold,fees,needs=map(list,zip(*rows))
        outgoing=[O(lost[i],given[i],sold[i],passive[i]) for i in slots]
        purchase=[O(bought[i],sold[i]) for i in slots]
        incoming=[O(get[i],bought[i]) for i in slots]
        unit=[]
        owner=[]
        other=[]
        debit=[]
        movement=[]
        action=[]
        linked=[]
        quantities=[]
        invalid=[]
        operands=[]
        apply=_macro()
        last=null
        for i in slots:
            present=A(C[i],N(clock[i]))
            group=0
            duration=0
            cost=0
            related=0
            label=item[i]
            source=origin[i]
            dest=c.pick(O(*prior[i]),prior[i],child[i])
            # An omitted noun ("gave Pat three more") inherits the last
            # concrete object. Currency is carried on a separate channel.
            previous=first((A(N(cash[j]),N(clock[j]),same(source,origin[j]),O(*item[j])),item[j])
                           for j in reversed(range(i)))
            antecedent=c.pick(O(*previous),previous,last)
            inferred=c.pick(O(*label),label,antecedent)
            last=c.pick(A(present,N(cash[i]),O(*label)),label,last)
            unit.append(inferred)
            prior_sale=prior_buy=0
            if i:
                j=i-1
                group=A(pack[j],N(cash[i]),N(clock[i]),O(attached[i],count_rate[i]),same_clause[i])
                cost=A(cash[i],N(cash[j]),N(clock[j]),O(purchase[j],fees[i],count_rate[i]),
                       O(connector[i],fees[i],count_rate[i]),same_clause[i])
                prior_sale=A(cost,sold[j])
                prior_buy=A(cost,bought[j])
                related=O(group,cost)
                source=c.pick(related,owner[j],source)
                dest=c.pick(related,other[j],dest)
            if i+1<n:
                duration=A(C[i+1],clock[i+1],N(clock[i]),pace[i],temporal[i+1],same_clause[i+1])
            negative=c.mux(cash[i],O(A(N(O(sold[i],prior_sale)),O(lost[i],given[i],bought[i],prior_buy,fees[i]))),
                           O(outgoing[i],A(group,outgoing[i-1] if i else 0)))
            move=O(outgoing[i],incoming[i],A(group,movement[i-1] if i else 0),cost,fees[i])
            if i:
                negative=c.mux(group,debit[i-1],negative)
                move=c.mux(group,movement[i-1],move)
            owner.append(source)
            other.append(dest)
            debit.append(negative)
            movement.append(move)
            action.append(present)
            linked.append(related)
            base=amounts[i]
            bad=0
            stages=[]
            if i:
                scale=O(group,A(cost,count_rate[i]))
                factor=c.pick(scale,quantities[i-1],one)
                value,error=ar._product(c,base,factor)
                bad=O(error,value[-1],A(scale,invalid[i-1]))
                stages.append((scale,base,factor,value))
                base=value
            if i+1<n:
                factor=c.pick(duration,amounts[i+1],one)
                value,error=ar._product(c,base,factor)
                bad=O(bad,error,value[-1])
                stages.append((duration,base,factor,value))
                base=value
            operands.append(stages)
            quantities.append(base)
            invalid.append(bad)


        # Item lookup by explicit phrase first, with a separate currency
        # coordinate. An absent object can be recovered from a unique type.
        pair_query=A(O(*named_first),O(*named_second),who_both)
        target_owner=c.pick(pair_query,named_first,c.pick(O(*requested),requested,subject))
        explicit_item=O(*query_item)
        money=O(A(asked_cash,O(*cash)),cash_question)
        target_item=c.pick(explicit_item,query_item,last)
        compare_owners=A(compare,O(*other_requested))
        all_owners=A(N(compare_owners),O(pair_query,vague,A(who_both,N(O(*requested)))))
        mixed=A(generalized,N(money))
        has_goal=O(*needs)
        need=A(has_goal,asked_need,N(compare_owners))
        # Recognize a price list in either order: "Pens cost $p each.
        # Uma bought k pens." Named quotes are attributes, never deposits.
        quote_item=[c.pick(O(*fee_item[i]),fee_item[i],per_item[i]) for i in slots]
        quote=[A(cash[i],fees[i],count_rate[i],N(linked[i]),O(*quote_item[i])) for i in slots]
        for i in slots:
            matches=[A(quote[j],same(unit[i],quote_item[j])) for j in slots]
            priced=A(money,purchase[i],N(cash[i]),O(*matches),N(c.ge(2,*matches)),
                     N(linked[i+1] if i+1<n else 0))
            scale=first(zip(matches,amounts),32)
            x=quantities[i]
            y,bad=ar._product(c,x,scale)
            operands[i].append((priced,x,scale,y))
            quantities[i]=c.pick(priced,y,x)
            invalid[i]=O(invalid[i],A(priced,O(bad,y[-1])))
            cash[i]=O(cash[i],priced)
            debit[i]=c.mux(priced,bought[i],debit[i])
            action[i]=A(action[i],N(quote[i]))
        # Separate qualifiers only where the narrative explicitly stocks
        # two distinct variants. A lone adjective can still be omitted in
        # subsequent references to the same inventory.
        variant=[]
        for i in slots:
            variant.append(O(*(A(action[j],N(movement[j]),O(*qual[i]),O(*qual[j]),
                              same(unit[i],unit[j]),N(c.same(qual[i],qual[j]))) for j in slots)))
        def identical(i,j):
            return O(A(cash[i],cash[j]),A(N(cash[i]),N(cash[j]),same(unit[i],unit[j]),
                     O(N(O(variant[i],variant[j])),c.same(qual[i],qual[j]))))
        def object_match(i):
            return c.mux(money,cash[i],A(N(cash[i]),O(mixed,same(unit[i],target_item),same(qual[i],query_item)),
                         O(N(O(*query_qual)),same(qual[i],query_qual))))
        focus=[A(action[i],object_match(i)) for i in slots]
        anchors=[A(focus[i],N(needs[i]),N(movement[i])) for i in slots]
        event=[A(focus[i],movement[i],N(needs[i])) for i in slots]
        stock=O(*anchors)
        shifted=O(*event)
        settlement=O(*(A(focus[i],linked[i]) for i in slots))
        alternative=O(*(A(focus[i],O(*other[i])) for i in slots))
        # Sale and purchase cash are opposite to the underlying stock flow.
        ask_spent=A(asked_loss,N(now_ask),N(beginning),N(need))
        ask_earned=A(asked_gain,N(now_ask),N(beginning),N(need))
        query_event=O(ask_spent,ask_earned)
        positive=c.mux(money,O(cash_in,A(asked_gain,N(asked_purchase))),
                       asked_gain)
        # If the named source has no closing observation, an unexplained
        # transfer can be solved from the receiving account instead.
        counterpart=A(query_event,O(*other_requested),N(compare_owners),N(c.same(other_requested,target_owner)))
        def two_stocks(name):
            return c.ge(2,*(A(anchors[k],same(owner[k],name)) for k in slots))
        peer_solution=A(counterpart,unknown,N(two_stocks(target_owner)),two_stocks(other_requested))
        party=c.pick(peer_solution,target_owner,other_requested)
        target_owner=c.pick(peer_solution,other_requested,target_owner)
        positive=X(peer_solution,positive)
        scoped=A(counterpart,N(unknown))
        # Each unique account has a representative address. Enumerating
        # owner and item independently allows an item received from another
        # owner to be matched to a balance elsewhere in the document.
        owners=[target_owner]+owner
        actor_selected=[]
        for idx,name in enumerate(owners):
            if idx==0:
                actor_selected.append(1)
            else:
                actor_selected.append(A(C[idx-1],O(*name),
                    O(A(all_owners,O(N(pair_query),same(name,named_second))),A(compare_owners,same(name,other_requested))),
                    N(O(*(c.same(name,p) for p in owners[:idx])))))
        type_selected=[A(focus[j],N(O(*(A(focus[k],identical(j,k)) for k in range(j))))) for j in slots]
        goods=[[A(focus[k],identical(j,k),N(needs[k])) for k in slots] for j in slots]
        direction=[]
        membership=[]
        for idx,name in enumerate(owners):
            direct=[O(c.same(name,owner[k]),A(int(idx==0),N(O(*owner[k])),N(O(*name)))) for k in slots]
            peer=[A(movement[k],same(name,other[k]),O(given[k],purchase[k],after_to[k],after_from[k],linked[k])) for k in slots]
            membership.append([A(X(direct[k],peer[k]),O(N(scoped),
                                      A(peer[k],same(party,owner[k])),A(direct[k],same(party,other[k]))))
                               for k in slots])
            direction.append([X(debit[k],peer[k]) for k in slots])
        exposure=[A(focus[i],O(*(A(actor_selected[j],membership[j][i]) for j in range(n+1)))) for i in slots]
        bad_inputs=O(*(A(focus[i],invalid[i]) for i in slots),*scale_words[6:])
        clean=A(N(bad_inputs),O(*exposure),N(A(ask_earned,ask_spent)),
                N(A(has_goal,N(need))),N(A(compare,N(compare_owners))))
    # Only allocate final-phase work to actual distinct accounts. Every
    # block depends on inputs or earlier complete records. Skipped rows
    # never act as true selector wires.
    blank=State(zero,zero,zero,zero,zero,0,0,0,0,0)
    accounts=[]
    for j in slots:
        for idx,name in enumerate(owners):
            eligible=A(active,clean,actor_selected[idx],type_selected[j])
            with c.when(eligible):
                frame=blank
                used=[]
                for k in slots:
                    hit=A(membership[idx][k],goods[j][k])
                    used.append(hit)
                    frame=apply(c,frame,quantities[k],hit,movement[k],direction[idx][k],uncertain[k])
                touch=O(*used)
                mismatch=O(*frame.residual)
                debit_ask=c.pick(positive,frame.credit,frame.debit)
                unobserved=A(frame.multiple,mismatch,query_event)
                residual_ok=A(unobserved,c.eq(frame.polarity,N(positive)))
                guess=c.pick(unobserved,frame.residual,debit_ask)
                result=c.pick(query_event,guess,c.pick(beginning,frame.opening,frame.balance))
                reject=O(frame.error,frame.contradiction,result[-1],A(query_event,unknown,N(mismatch),N(O(*debit_ask))),A(beginning,N(frame.seen)),
                         A(unobserved,N(residual_ok)),A(mismatch,N(query_event),N(unknown)))
                ok=A(touch,N(reject))
                accounts.append((idx,j,eligible,ok,reject,result,frame,touch))
    with c.when(active):
        # Sum requested holders and commodities, with exactly one record
        # per address. A comparison uses two independent holder sums.
        selected=[]
        total=zero
        right=zero
        failed=0
        combination=[]
        mismatch_selected=[]
        has_left=[]
        has_right=[]
        solved=[]
        for idx,j,eligible,ok,reject,bits,frame,touch in accounts:
            choose=A(eligible,ok)
            selected.append(choose)
            failed=O(failed,A(eligible,touch,reject))
            solved.append(A(choose,frame.seen))
            mismatch_selected.append(A(choose,O(*frame.residual)))
            right_side=A(compare_owners,int(idx>0))
            old=c.pick(right_side,right,total)
            value=c.pick(choose,bits,zero)
            subtotal,err=ar._sum(c,old,value)
            failed=O(failed,err)
            combination.append((choose,old,value,subtotal))
            right=c.pick(right_side,subtotal,right)
            total=c.pick(right_side,total,subtotal)
            has_left.append(A(choose,N(right_side)))
            has_right.append(A(choose,right_side))
        gap,error=ar._sum(c,total,right,1)
        comparison_value=ar._abs(c,gap)
        target=first(((A(focus[i],needs[i]),quantities[i]) for i in slots),32)
        due,short_bad=ar._sum(c,target,total,1)
        value=c.pick(need,due,c.pick(compare_owners,comparison_value,total))
        ok=A(clean,O(*selected),N(failed),N(value[-1]),N(A(need,O(short_bad,N(O(*target))))),
             N(A(compare_owners,O(error,N(O(*has_left)),N(O(*has_right))))))
        frequent=c.ge(2,*exposure)
        physical=A(O(*solved),O(shifted,need,alternative,all_owners,compare_owners,query_event,beginning,c.ge(2,*solved)))
        commercial=A(money,settlement,O(query_event,asked_revenue,N(stock)))
        justified=O(physical,commercial,A(scoped,alternative),A(frequent,query_event),A(shifted,frequent,N(stock),N(ask_spent)))
        evidence=A(ok,justified,O(frequent,alternative,settlement),N(A(beginning,N(stock))),
                   N(A(query_event,N(O(*value)),N(unknown))))
        fallback=A(ok,frequent,O(shifted,stock,settlement))
    gate=A(active,evidence)
    E['evidence9']=(gate,value)
    E['story9']=dict(active=gate,answer=value,count=C,owner=owner,recipient=other,item=unit,qualifier=qual,
                     target=target_item,target_owner=target_owner,money=money,relevant=exposure,
                     debit=direction[0],movement=movement,observations=anchors,quantities=quantities,
                     opening=beginning,unknown=unknown,transferred=query_event,positive=positive)
    c.computations=saved
    def proof(fire):
        with c.when(fire):
            for k,terms in enumerate(operands):
                for selected,x,y,z in terms:
                    witness.equation(c,A(fire,exposure[k],selected),x,witness.op(c,2),y,z)
            # Replay the winning account in temporal order. Totals over
            # distinct accounts are projected separately below.
            simple=A(fire,N(mixed),N(all_owners),N(compare_owners),N(c.ge(2,*solved)))
            balance=zero
            previous=seen=0
            subtotal=zero
            omitted=A(query_event,O(*mismatch_selected))
            for k in slots:
                hit=A(exposure[k],N(needs[k]))
                flow=A(hit,movement[k])
                actual=quantities[k]
                updated,_=ar._sum(c,balance,actual,direction[0][k])
                observe=A(hit,N(movement[k]))
                forwards=A(N(query_event),N(beginning),previous)
                live=A(simple,flow,O(forwards,A(beginning,N(seen)),A(omitted,seen)))
                witness.equation(c,live,balance,[direction[0][k],0,0],actual,updated)
                # Recover the unknown opening from the first observation,
                # or a missing flow from an inconsistent later observation.
                residual,_=ar._sum(c,actual,balance,1)
                reverse=A(simple,observe,beginning,N(seen),previous)
                witness.equation(c,reverse,actual,witness.op(c,1),balance,residual)
                difference=A(simple,observe,omitted,seen,O(*residual))
                witness.equation(c,difference,c.pick(residual[-1],balance,actual),witness.op(c,1),
                                 c.pick(residual[-1],actual,balance),ar._abs(c,residual))
                counts=A(flow,c.eq(direction[0][k],N(positive)))
                nxt,_=ar._sum(c,subtotal,actual)
                include=A(simple,counts,query_event,N(omitted),O(*subtotal))
                witness.equation(c,include,subtotal,witness.op(c,0),actual,nxt)
                subtotal=c.pick(counts,nxt,subtotal)
                balance=c.pick(hit,c.pick(flow,updated,actual),balance)
                previous=O(previous,hit)
                seen=O(seen,observe)
            for choose,old,amount,subtotal in combination:
                witness.equation(c,A(fire,choose,O(*old)),old,witness.op(c,0),amount,subtotal)
            witness.equation(c,A(fire,need),target,witness.op(c,1),total,due)
            witness.equation(c,A(fire,compare_owners),c.pick(gap[-1],right,total),witness.op(c,1),
                             c.pick(gap[-1],total,right),comparison_value)
    offer(gate,_Amount(c,value),level=5,proof=proof)
    offer(A(active,fallback),_Amount(c,value),level=2,proof=lambda _:None)


"""Grammar with three parallel rational-valued states per interval.
Only the compiler imports this module. Each reduction emits gates for the
numerator, denominator, sign, validity, semantic attributes and parse score.
Invalid reductions cannot displace a well-typed one in the tournament.
"""
from collections import namedtuple
import arithmetic as ar
import witness
from xsearch import Node,macro

WIDTH=16
def compile_beam(env):
    # Reuse the independent reader of the long chart, including all
    # subject IDs, verb polarity, price, time, clause and distribution cues.
    def read(keys):return [env[k] for k in keys.split()]
    c,A,O,N,X,Q,offer,mulcell,decide,more,sum2,integer=read('c A O N X Q offer mulcell decide more sum2 integer')
    cash,count,card,same,time,pack,money,rate,conn,pause,per,times,loss,gain,during,before=read('cash count card same time pack money rate conn pause per times loss gain during before')
    query,scale,solvable,total,diff,left,sale,clockquery,rate_query,distribute,askshare,h=read('query scale solvable total diff left sale clockquery rate_query distribute askshare h')
    n=WIDTH
    single=env['chart']
    families={}
    # Read-only features precede the conditional blocks so early references
    # cannot depend on a skipped longer suffix.
    unitprice=h('per item','per unit','cost of each','cost for each','for one',
                'how much each','one costs','one cost','cost apiece','unit price')
    divided=O(askshare,unitprice,h('split','shared equally','share equally','equally among',
                'split equally','divided','equally between','per person','apiece'))
    rest=h('left over','has left','have left','remaining','money left','change','had left','still needs',
           'still need','in change','how much more does','how many more does')
    compare=h('how many more','how much more','how many fewer','how much less','difference in','difference between')
    bunch=h('contains','containing','each','every','per','a day','a week','a month','in each','apiece','times','each costing','priced at')
    restricted=h('a dozen','dozens','minutes later','time is it','greater than','percent','discount','tip','markup','tax',
                'years ago','years old','as many','times as','times more','how old','how many different','how many ways',
                'probability','originally','initially','started with how','twice','before','rectangle','area','perimeter','on average')
    live=A(solvable,N(restricted),count[2],N(count[n]),O(total,diff,left,sale,rate_query,scale,clockquery,compare,divided,rest))
    # Two types of evidence for applying a rate: local quantity binding,
    # or a repeated unit in the requested conversion.
    binding=[]
    edges={}
    for k in range(1,n):
        joined=O(conn[k],pause[k])
        grouped=A(pack[k-1],N(pack[k]),N(same(k-1,k)),N(joined))
        unit=O(per[k],per[k+1],rate[k],rate[k-1],times[k],during[k],X(money[k-1],money[k]))
        direct=A(N(joined),N(same(k-1,k)),O(grouped,unit))
        binding.append(direct)
        later_l=O(*(same(k-1,t) for t in range(k+1,n)))
        later_r=O(*(same(k,t) for t in range(k+1,n)))
        edges[k]=joined,grouped,unit,direct,later_l,later_r
    strongpairs=[]
    for j in range(4,n+1,2):
        pattern=A(card(j),*(binding[i] for i in range(0,j-1,2)),
            *(O(conn[k],pause[k],gain[k],loss[k],A(money[k+1],N(money[k]))) for k in range(2,j,2)))
        strongpairs.append(pattern)
    pairseq=O(*strongpairs)
    # Repeated independent packs have an explicit distributive form.
    # Honor a matching factor on each side of every clause boundary.
    # A negative, money-specific or inverse request retains the full chart.
    subtotal=Q(0)
    eligible=A(live,total,N(compare),N(rest),N(divided),N(cash),N(O(*loss)))
    for j in range(2,n+1,2):
        subtotal=subtotal+Q(single[j-2,j-1].num)*Q(single[j-1,j].num)
        def grouped_steps(gate,value=subtotal):
            witness.line(c,gate,'Sum of independent groups',value.bits)
        if j>=4:offer(A(eligible,pairseq,card(j)),subtotal,level=5,proof=grouped_steps)
    apply_money=A(sale,cash,N(unitprice),N(divided))
    for i in range(n):
        s=single[i,i+1]
        debit=O(s.neg,A(int(i>0),O(rest,left),cash,money[i],N(gain[i]),O(loss[i],money[0])))
        families[i,i+1]=[s._replace(neg=debit)]
    permit=[A(live,b) for b in count]
    # Positive lexical evidence and a smaller preference for compact
    # attachment. Thirteen score bits exceed the maximum 15*136.
    def bonus(items):
        bits=[0]*13
        for i,bit in enumerate(items):bits[i]=bit
        return bits
    def choose(options):
        best=options[0]
        for v in options[1:]:
            pick=A(v.valid,O(N(best.valid),more(v.score,best.score)))
            best=decide(pick,v,best)
        return best
    share3,cost=macro(True)
    def transition(i,k,j,u,v):
        tight=int(j-i==2)
        root=A(int(i==0),card(j))
        joined,grouped,unit,direct,later_l,later_r=edges[k]
        same_unit=same(k-1,k)
        priced=X(u.cash,v.cash)
        timed=X(u.period,v.period)
        grouped_edge=X(u.count,v.count)
        compatible=A(N(priced),N(timed))
        paired=A(tight,direct)
        chain=O(u.rate,v.rate,unit)
        distinct=O(priced,timed,grouped_edge)
        required=A(root,O(rest,compare,diff))
        aligned=O(same_unit,A(u.cash,v.cash),A(u.compound,v.compound,compatible),A(u.period,v.period))
        echoed=A(tight,scale,X(later_l,later_r),N(joined),N(same_unit))
        separate=O(joined,loss[k],gain[k])
        # A product has a unit when complementary factors cancel. A rate
        # can instead retain a denominator until a later multiplication.
        left_minus=A(root,O(rest,A(left,cash)),u.cash,v.cash)
        opposite=X(u.neg,v.neg)
        subtract=O(opposite,required,left_minus)
        direction=O(A(echoed,later_l),A(v.cash,N(u.cash),N(echoed),N(distribute[k]),N(before[k])))
        alternatives=share3(c,u,v,subtract,direction)
        for op,(num,den,bad,small) in enumerate(alternatives):
            if op==0:
                evidence=O(aligned,required,opposite,A(separate,compatible),A(compatible,N(chain),N(grouped_edge)))
                agree=A(compatible,N(paired),O(separate,aligned,required,opposite))
                signals=[1,aligned,compatible,opposite,O(required,separate),agree,A(agree,u.compound,v.compound)]
                neg=c.mux(subtract,c.mux(small,v.neg,u.neg),u.neg)
                neg=A(neg,N(A(root,O(compare,diff),N(rest))))
                currency=u.cash
                period=u.period
                packs=A(u.count,v.count)
                price=A(u.rate,v.rate)
                valid=compatible
            elif op==1:
                evidence=O(direct,A(distinct,chain,N(joined)),A(priced,apply_money,chain),A(timed,during[k]),
                         A(grouped_edge,grouped),A(chain,N(joined),N(same_unit)))
                agree=A(evidence,N(echoed),N(A(root,divided,N(apply_money))),N(A(root,required)),N(A(aligned,joined)))
                signals=[1,N(joined),chain,distinct,O(paired,A(timed,during[k])),agree,A(paired,N(echoed))]
                neg=opposite
                currency=O(u.cash,v.cash)
                period=A(u.period,v.period)
                packs=A(u.count,v.count)
                price=A(N(tight),O(A(u.rate,N(v.count)),A(v.rate,N(u.count))))
                valid=A(N(A(u.cash,v.cash)),N(A(tight,same_unit,N(unit))))
            else:
                final=A(root,N(required),O(divided,A(scale,u.cash,v.cash),A(clockquery,N(v.period),v.rate)))
                role=O(distribute[k],before[k],echoed,final,A(tight,scale,priced,N(chain),N(joined)))
                evidence=role
                agree=A(role,N(A(root,total,N(divided))),N(A(paired,N(echoed),N(final))))
                signals=[0,distinct,priced,tight,O(distribute[k],before[k]),agree,O(echoed,final)]
                neg=opposite
                currency=priced
                period=A(timed,N(priced))
                packs=A(u.count,v.count)
                price=1
                valid=role
            score=sum2(sum2(u.score,v.score),bonus(signals))
            valid=A(valid,u.valid,v.valid,N(bad),O(evidence,N(tight)))
            yield Node(num,den,neg,valid,score,currency,period,packs,price,
                        O(int(op!=0),u.compound,v.compound),A(evidence,u.exact,v.exact))
    initial=c.params()
    cells=0
    for j in range(2,n+1):
        # A prefix of length j can only contribute if all j operands exist.
        idx=len(c.blocks)
        c.blocks.append([8,len(c.rows),len(c.rows)])
        for i in reversed(range(j-1)):
            channels=[[],[],[]]
            for k in range(i+1,j):
                for u in families[i,k]:
                    for v in families[k,j]:
                        for op,candidate in enumerate(transition(i,k,j,u,v)):
                            channels[op].append(candidate)
                            cells+=1
            families[i,j]=[choose(z) for z in channels]
        if hasattr(c,'guarded'):c.guarded.append((idx,permit[j-1]))
        c.blocks.append([8,len(c.rows),len(c.rows)])
    print('Three-state chart',cells,c.params()-initial,'at',c.params(),flush=True)
    candidates=[]
    for j in range(3,n+1):
        for op,state in enumerate(families[0,j]):
            # Don't reject both multiplication and division simply because
            # the strongest unconstrained parse gave a fractional answer.
            ans=Q(state.num)/Q(state.den)
            ok=A(card(j),state.valid,N(state.neg),N(ans.bad),O(N(apply_money),state.cash))
            candidates.append(state._replace(valid=ok))
    best=choose(candidates)
    result=Q(best.num)/Q(best.den)
    def proof(gate):
        witness.line(c,gate,'Grouped amount',best.num)
        witness.line(c,gate,'Divisor',best.den)
        witness.equation(c,gate,best.num,witness.op(c,3),best.den,result.bits)
    high=A(live,best.valid,best.exact,best.compound)
    offer(A(high,pairseq,total,N(compare),N(rest)),result,level=5,proof=proof)
    offer(A(high,O(apply_money,divided,scale,bunch),N(A(diff,N(compare))),count[3]),result,level=3,proof=proof)
    offer(A(high,O(total,sale,rest,divided,scale,compare)),result,level=2,proof=proof)
    offer(A(live,best.valid,best.compound),result,level=1,proof=proof)


"""Construct directed quantity relations in the recurrent threshold network.

A row opens on a numeral or a spoken scale. Its noun, subject, comparison
target and polarity have separate registers, so several verbal relations
can coexist between adjacent numerals. No text enters this compiler.
"""
from typing import NamedTuple
import witness as ar


class Relation(NamedTuple):
    amount: object
    subject: list
    noun: list
    reference: list
    multiply: int
    divide: int
    negative: int
    linked: int
    requested: int
    named: int
    compared: int
    implicit: int
    joined: int
    loss: int
    cash: int
    repeated: int
    duration: int


def read(E):
    c,t,L,Q,C=[E[k] for k in ('c','t','lex','Q','count')]
    A,O,N=c.all,c.any,c.inv
    last=lambda w:ar._delay(c,w)
    latch=lambda w:ar._sticky(c,w)
    W=lambda words:L.is_(*words.split())
    after=lambda words:t.is_(*words.split())
    with c.phase('read'):
        ask=c.bit()
        relative_what=A(W('what'),last(W('times double triple twice thrice quadruple half')))
        interrogative=O(W('how'),A(W('what'),N(relative_what)))
        c.set(ask,O(interrogative,A(ask,N(W('if assuming suppose given ?')))))
        def question(words):
            return latch(A(ask,W(words)))
        total=question('together total altogether sum combined overall collectively both all')
        difference=question('difference apart more fewer less longer shorter extra additional older younger greater farther')
        small=question('smaller smallest shortest shorter less younger youngest cheaper cheapest lower fewest least')
        large=question('largest larger greater greatest bigger biggest oldest older taller tallest longest most higher')
        rest=question('left remain remains remaining still leftover leftovers')
        collective=latch(A(N(ask),O(W('together altogether combined total sum overall collectively'),A(W('all'),last(W('in'))))))
        apart=latch(A(N(ask),W('difference apart')))
        two=W('twice double doubled doubles doubling twofold')
        three=W('triple tripled triples tripling thrice threefold')
        four=W('quadruple quadrupled quadruples fourfold')
        part=A(W('half third quarter fourth'),after('as the what of'))
        spoken=O(two,three,four,part)
        k=c.select([(O(two,A(part,W('half'))),c.const(2,3)),
                    (O(three,A(part,W('third'))),c.const(3,3)),
                    (O(four,A(part,W('quarter fourth'))),c.const(4,3))],3)
        scalar=A(L.number,N(A(W('one'),after('is was has had of day time'))))
        begin=O(scalar,spoken)
        times=A(scalar,after('times fold'))
        size=c.reg(6)
        ar._write(c,size,begin,[1]+size[:-1])
        limit=O(interrogative,W('. ! ? ; , and while but then however if'))
        current=c.bit()
        c.set(current,O(begin,A(current,N(limit))))
        before=O(W('than that what compared'),A(W('as'),N(after('many much old tall fast big high long wide large heavy far expensive few full short'))))
        less=W('less fewer shorter smaller younger lower cheaper lighter slower narrower')
        more=W('more greater longer larger older higher taller heavier faster bigger farther further wider extra')
        compare=O(less,more)
        subject=c.reg(16)
        previous=c.reg(16)
        # Predicate boundaries protect the actor against intervening units.
        predicate=('has have had is was were are owns owned keeps kept holds contains held '
                   'earned earns bought buys paid pays sold sells costs cost spends spent '
                   'grows grew picked collected collects made makes baked produced scored '
                   'found finds gets got took takes walked ran runs rode saved received '
                   'read reads wrote planted weighs weighed wants needs caught donated '
                   'gave gives lost ate painted drew saw brought gathered collected')
        verb=after(predicate)
        noise=W('the a an and when then but if in on at or with for of to here there among between as than many much '
                'number amount quantity total sum combined all together altogether both each every per '
                'this that those these what how it his her him he she them they their its my we us '
                'now only just also exactly nearly about already originally times fold double twice triple '
                'thrice half third quadruple old s does did do will would can could more fewer less '
                'extra many very quite so which who while plus minus another same many times')
        content=A(L.word,N(L.numeral),N(noise),N(compare),N(spoken),N(W(predicate)))
        # Fallback to the last content noun for verbless descriptions.
        ar._write(c,previous,content,L.id)
        actor=A(L.word,N(L.numeral),N(noise),O(verb,A(last(t.capital),content)))
        c.set(subject,c.pick(actor,L.id,c.pick(O(begin,limit),[0]*16,subject)))
        active_subject=c.pick(O(*subject),subject,previous)
        marker=c.bit()
        c.set(marker,A(N(begin),N(limit),O(before,marker)))
        reference_ok=A(current,marker,content)
        outgoing=c.bit()
        c.set(outgoing,A(N(O(limit,begin)),O(outgoing,W('lost loses gave gives gave donates donated spent sold sells ate eats used uses removed threw sent paid handed'))))
        rows=[]
        for i in range(5):
            store=A(begin,N(size[i]),size[i-1] if i else 1)
            live=A(size[i],N(size[i+1]),current,N(begin),N(limit))
            def field(val):
                dest=c.reg(len(val))
                ar._write(c,dest,store,val)
                return dest
            def note(test):return latch(A(live,test))
            def first(test):
                key=c.reg(16)
                ar._write(c,key,A(test,live,N(O(*key))),L.id)
                return key
            def wanted(key):
                return latch(A(ask,L.word,O(*key),c.same(L.id,key)))
            subj=field(active_subject)
            noun=first(A(content,N(marker)))
            ref=first(reference_ok)
            idx=field([A(scalar,N(C[j]),C[j-1] if j else 1) for j in range(6)])
            mul,div,lost,unnamed=field([O(spoken,times),part,outgoing,N(O(*subject))])
            verbal=field(k)
            neg,pos,than=note(less),note(more),note(W('than'))
            # "as many red beads as blue beads" owns red, then points to blue.
            rate=note(W('each every per apiece daily weekly monthly yearly hourly'))
            duration=note(A(last(L.numeral),W('day days night nights hour hours week weeks minute minutes year years month months')))
            other=c.bit()
            c.set(other,O(other,A(size[i],N(size[i+1]),W('combined together'),N(ask))))
            rows.append((idx,verbal,subj,noun,ref,mul,div,neg,pos,than,
                         wanted(subj),wanted(noun),wanted(ref),unnamed,other,lost,rate,duration))
    events=[]
    for idx,k,subj,noun,ref,mul,div,neg,pos,than,who,what,source,bare,both,lost,rate,duration in rows:
        amount=Q(c.select([(g,m.bits) for g,m in zip(idx,E['magnitudes'])]+[(O(*k),k+[0]*29)],32))
        link=O(mul,A(O(pos,neg),than),A(neg,N(mul)))
        money=O(*(A(bit,cash) for bit,cash in zip(idx,E['cash'])))
        events.append(Relation(amount,subj,noun,ref,mul,div,neg,link,who,what,source,bare,both,lost,money,rate,duration))
    return events,size,total,difference,small,large,rest,collective,apart


def extend(E):
    c,s,Q=[E[k] for k in ('c','s','Q')]
    A,O,N=c.all,c.any,c.inv
    has=s.has
    answer,propose=E['answer'],E['propose']
    events,count,qsum,difference,small,large,rest,aggregate,apart=read(E)
    x,y,z,w,u,v=E['magnitudes']
    one,two,three,four,five,six=[E[k] for k in 'one two three four five six'.split()]
    def equal(a,b):return A(O(*a),c.same(a,b))
    def gap(a,b):
        d=a-b
        return (b-a).pick(d.bad,d)
    def join(mask,a,b):
        return Relation(a.amount.pick(mask,b.amount),
                *(c.pick(mask,x,y) if isinstance(x,list) else c.mux(mask,x,y)
                  for x,y in zip(a[1:],b[1:])))
    def exactly(n):return A(count[n-1],N(count[n]))
    def transform(base,rel,reverse=0):
        add=base.plus(rel.amount,c.xor(reverse,rel.negative))
        scale=(base/rel.amount).pick(c.xor(reverse,rel.divide),base*rel.amount)
        return scale.pick(rel.multiply,add)
    def output(test,amt):answer(A(valid,test),amt)
    valid=A(E['ordinary'],O(E['query'],has('how high','how large','how fast','what age','how tall','how heavy')),
            N(E['percentage']),N(E['count'][6]),N(has('/','negative','mean/average/median','probability','overtime',
               'area/volume/perimeter','clockwise','calendar','how many times','how much time','how many letters',
               'ratio','percent/percentage','twice a','times a/an/per','times each/every','times daily/weekly/monthly',
               'half an','half a','half hour','a half','one half','third of','quarter of','double time',
               'first half','second half','second quarter','how many steps','how many ways','square root')))
    total=O(qsum,has('do they','did they','have they','between them','in all','are there altogether',
                     'does the group','are there in total'))
    more=difference
    # Explicit ratios and the equivalent noun-labelled "for every" relation.
    # The supplied magnitude may describe a single member, a total or a gap.
    ratio=has('ratio')
    paired=has('for every','for each')
    ratio_ok=A(E['ordinary'],E['query'],N(E['percentage']),N(has('/','average/mean')))
    first=s.after('ratio of','ratio between',n=1,exclude='the number of')[0]

    wanted=s.after('how many/much','number of',exclude='the total more less fewer are were is there',n=1)[0]
    a,b,d=E['relations']['first'][:3]
    with c.phase('read'):
        L,C=E['lex'],E['count']
        given_first=ar._sticky(c,A(C[0],N(C[1]),L.is_('ratio')))
        interval_first=ar._sticky(c,A(N(C[0]),L.is_('every','each')))
        first_period=ar._sticky(c,A(C[0],N(C[1]),ar._delay(c,L.number),L.is_('day','days','hours','hour','minute','minutes','years','year','week','weeks','months','month','seconds','second')))
    front=given_first
    a1=y.pick(front,x)
    a2=z.pick(front,y)
    given=x.pick(front,z)
    noun1=c.pick(ratio,first,a)
    noun2=c.pick(ratio,E['ratio_term'],b)
    supplied=c.pick(front,a,d)
    ask1=O(equal(wanted,noun1),has('first part/group/share','first one'))
    ask2=O(equal(wanted,noun2),has('second part/group/share','second one'))
    g1,g2=equal(supplied,noun1),equal(supplied,noun2)
    both=O(aggregate,front,N(O(g1,g2)))
    top=gap(a1,a2).pick(more,(a1+a2).pick(A(qsum,N(O(ask1,ask2))),a1.pick(ask1,a2)))
    bottom=gap(a1,a2).pick(apart,(a1+a2).pick(both,a1.pick(g1,a2)))
    answer(A(ratio_ok,three,O(ratio,A(paired,N(equal(a,b)),O(g1,g2,aggregate))),
             O(c.xor(ask1,ask2),A(more,ratio),A(qsum,ratio,N(both)))),given*top/bottom)
    thirds=O(has('third part/share/group'),equal(wanted,s.after('ratio of',n=5,breaks='is are was were')[4]))
    full3=O(has('in the ratio','in a ratio'),A(aggregate,has(':')))
    p1,p2,p3=y.pick(front,x),z.pick(front,y),w.pick(front,z)
    answer(A(ratio_ok,four,ratio,full3,O(ask1,ask2,thirds)),
        x.pick(front,w)*p3.pick(thirds,p1.pick(ask1,p2))/(p1+p2+p3))

    # Growth at fixed intervals, including a partial interval that has not
    # completed yet. Exponentiation by squaring takes only five stages.
    growth=has('doubles/doubled/doubling/triples/tripled/quadruples/quadrupled','double/triple every/each')
    elapsed=has('every/each','daily/hourly/weekly/yearly','after','times','per hour/day/year')
    interval=has('every','each')
    early=A(first_period,interval_first,three)
    span=x.pick(early,y)
    n,_,zero,error=ar._divide(c,z.bits,span.bits)
    rounds=type(x)(c,n,O(zero,error)).pick(three,y)
    initial=y.pick(early,x)
    # The nth item follows n-1 increases when a first item is specified.
    indexed=has('first day/week/month/year/round','day one','week one','first term')
    steps=(rounds-Q(1)).pick(indexed,rounds)
    scale=Q(4).pick(has('quadruples/quadrupled'),Q(3).pick(has('triples/tripled/triple'),Q(2)))
    current=initial
    power=scale
    for j in range(5):
        current=(current*power).pick(steps.bits[j],current)
        if j<4:power=power*power
    recurrent=A(growth,elapsed,O(two,A(three,interval)),N(O(steps.bad,*steps.bits[5:])),
                 N(has('as many/much','than','twice','per item')))
    gain=current-initial
    cumulative=(current*scale-initial)/(scale-Q(1))
    output(recurrent,cumulative.pick(A(indexed,qsum),gain.pick(more,current)))

    # Arrange a scalar anchor before the directed edges without disturbing
    # their textual order. If two edges form a chain, follow the known end.
    f,g,h,i,j=events
    def anchors(a,b):
        return O(equal(a.reference,b.subject),equal(a.reference,b.noun),A(N(O(*a.reference)),equal(a.noun,b.subject)))
    def same_actor(a,b):
        return O(equal(a.subject,b.subject),A(equal(a.noun,b.noun),O(*a.reference),
                   N(equal(a.reference,b.subject)),N(equal(a.reference,b.noun))))
    known=[A(count[n],N(ev.linked)) for n,ev in enumerate(events)]
    single=A(O(*known),N(c.ge(2,*known)))
    root=f
    for mask,item in zip(known[1:],events[1:]):root=join(mask,item,root)
    left=join(known[0],g,f)
    right=join(O(*known[:2]),h,g)
    last=join(O(*known[:3]),i,h)
    swap=A(count[2],N(anchors(left,root)),O(anchors(right,root),A(anchors(left,right),N(anchors(right,left)))))
    r=join(swap,right,left)
    p=join(swap,left,right)
    base=root.amount
    age=has('how old','what age','age of','ages of')
    sharing=O(has('between them','between the two','add up to','sum to','split between','shared between'),
              A(has('shares/share/shared/divided/split'),has('with','among','between')))
    supplied_sum=O(aggregate,sharing,has('they have a total','sum of their'))
    reverse=A(N(anchors(r,root)),O(same_actor(r,root),A(r.implicit,r.compared,N(root.requested)),
                      A(r.compared,N(r.requested),N(r.named),N(root.requested),N(root.named))))
    target_root=A(O(root.requested,root.named),N(O(r.requested,r.named,r.compared)))
    first_result=transform(base,r,reverse)
    normal=A(single,N(apart),N(supplied_sum),N(has('per','apiece','split evenly','equally','each costs','each cost')))
    pair=A(exactly(2),single)
    explicit=O(has('than','twice','double/triple/quadruple','times as','times the','times what',
        'times more','times greater','half as','third as','quarter as','times that','times his/her/its/their'),
        A(r.multiply,O(*r.reference)))
    ordinary=A(normal,explicit)
    output(A(pair,ordinary),gap(base,first_result).pick(more,
               (base+first_result).pick(total,base.pick(target_root,first_result))))

    # Resolve x+y=T or |x-y|=D when one edge supplies the relationship.
    # An additive edge changes the intercept, a scale changes the slope.
    unit=Q(1)
    lower=O(r.divide,A(N(r.multiply),r.negative))
    bigger=O(A(r.requested,N(r.compared)),A(r.named,N(r.compared)))
    high=c.mux(O(small,large),large,c.xor(lower,bigger))
    share=(base-r.amount)/Q(2)
    factor=r.amount.plus(unit,apart)
    least=(base/factor).pick(r.multiply,share)
    most=(least*r.amount).pick(r.multiply,least+r.amount)
    bound=O(r.requested,r.compared,r.named,small,large)
    output(A(pair,explicit,O(supplied_sum,apart),O(bound,more,total),O(N(apart),r.multiply)),
           gap(most,least).pick(A(more,N(O(small,large))), (most+least).pick(A(total,N(bound)),most.pick(high,least))))
    # For a second independent comparison use the referenced entity.
    # Without an explicit antecedent the previous result is the default.
    shared=O(anchors(p,root),A(equal(p.reference,r.reference),N(reverse)))
    second_base=base.pick(shared,first_result)
    joined=A(p.joined,N(qsum))
    next_result=transform((base+first_result).pick(joined,second_base),p)
    ask_r=O(r.requested,A(r.named,N(p.named),N(root.named)))
    ask_p=O(p.requested,A(p.named,N(r.named),N(root.named)))
    ask_base=O(root.requested,A(root.named,N(r.named),N(p.named)))
    last_only=first_result.pick(A(ask_r,N(ask_p)),base.pick(A(ask_base,N(ask_p)),next_result))
    comparison=gap(base.pick(ask_base,first_result),first_result.pick(A(ask_r,N(ask_p)),next_result))
    combined=base+first_result+next_result
    triple=A(exactly(3),ordinary,N(A(age,O(left.multiply,right.multiply),has('in','ago','later','from now'))))
    # An offset on a multiplier is one composite edge, not a third entity.
    compound=A(N(left.multiply),right.multiply,N(O(*left.reference)),
               has('than twice/double/triple','than half','than','less than','more than'))
    composed=transform(base,right).plus(left.amount,left.negative)
    output(A(triple,compound),gap(base,composed).pick(more,(base+composed).pick(total,composed)))
    output(triple,comparison.pick(more,combined.pick(total,last_only)))
    # The final edge can point at any of three established vertices.
    parent=base.pick(anchors(last,root),first_result.pick(anchors(last,r),next_result))
    final=transform(parent,last)
    output(A(exactly(4),ordinary),gap(parent,final).pick(more,
           (combined+final).pick(total,last_only.pick(A(N(last.requested),O(ask_r,ask_p,ask_base)),final))))



    # With two related parts and one unknown reference, eliminate the
    # two edges algebraically. Scale all slopes to a common denominator
    # first so inverse halves and thirds do not round the unknown base.
    # u = m*v + b, w = n*(u or v) + d, u+v+w = T.
    from_u=O(anchors(right,left),equal(right.subject,left.subject))
    from_v=O(equal(right.reference,left.reference),equal(right.subject,left.reference))
    invert=A(N(O(anchors(right,left),equal(right.reference,left.reference))),
             O(equal(right.subject,left.reference),equal(right.subject,left.subject)))
    attach_u=O(from_u,N(from_v))
    zero=Q(0)
    def linear(edge,backward=0):
        down=c.xor(edge.divide,backward)
        num=edge.amount.pick(A(edge.multiply,N(down)),unit)
        den=edge.amount.pick(A(edge.multiply,down),unit)
        offset=edge.amount.pick(N(edge.multiply),zero)
        return num,den,offset,c.xor(edge.negative,backward)
    m1,d1,b1,neg1=linear(left)
    m2,d2,b2,neg2=linear(right,invert)
    common=d1*d2
    slope=common+m1*d2+m2*m1.pick(attach_u,d1)
    offset1=b1*(common+(m2*d1).pick(attach_u,zero))
    offset2=b2*common
    amount=base*common
    plus=offset1.pick(neg1,zero)+offset2.pick(neg2,zero)
    minus=offset1.pick(N(neg1),zero)+offset2.pick(N(neg2),zero)
    undetermined=(amount+plus-minus)/slope
    derived=transform(undetermined,left)
    remaining=base-undetermined-derived
    want_u=O(left.requested,A(left.named,N(right.named)))
    want_v=left.compared
    want_w=c.mux(invert,right.compared,O(right.requested,A(right.named,N(left.named))))
    chosen=derived.pick(want_u,undetermined.pick(want_v,remaining))
    def extreme(a,b,maximum):
        return a.pick(c.xor((a-b).bad,maximum),b)
    best=extreme(extreme(derived,undetermined,large),remaining,large)
    unresolved=A(exactly(3),single,supplied_sum,explicit)
    # A compound relation contributes just two vertices to the total.
    cm,cd,_,_=linear(right)
    compound_source=(base.plus(left.amount,N(left.negative))*cd)/(cd+cm)
    output(A(unresolved,compound),compound_source.pick(right.compared,base-compound_source))
    output(A(unresolved,O(from_u,from_v),O(want_u,want_v,want_w,small,large)),
           best.pick(O(small,large),chosen))
    # Four directed edges with one known anchor. A comparison may
    # return to an early vertex rather than the immediately previous one.
    edge=join(O(*known[:4]),j,i)
    earlier=base.pick(anchors(edge,root),first_result.pick(anchors(edge,r),
               next_result.pick(anchors(edge,p),final)))
    end=transform(earlier,edge)
    output(A(exactly(5),ordinary),gap(earlier,end).pick(more,(combined+final+end).pick(total,end)))

    # Two independent magnitudes and a link. The second magnitude can
    # be a duration, per-item price, transaction or independent actor.
    two_known=A(c.ge(2,*known),N(c.ge(3,*known)))
    sole=A(exactly(3),two_known,explicit)
    rel=join(f.linked,f,join(g.linked,g,h))
    a=join(f.linked,g,f)
    b=join(h.linked,g,h)
    ab=anchors(rel,b)
    aa=anchors(rel,a)
    self_a=equal(rel.subject,a.subject)
    self_b=equal(rel.subject,b.subject)
    inverted=A(N(O(ab,aa)),O(self_a,self_b))
    # If no name matches, prefer the number immediately before a
    # postposed edge. A trailing duration or charge is consumed later.
    use_b=O(ab,A(N(aa),O(A(self_b,N(self_a)),A(h.linked,N(inverted)))))
    source=b.amount.pick(use_b,a.amount)
    extra=a.amount.pick(use_b,b.amount)
    values=a.amount+b.amount
    together=O(rel.joined,has('as many as both','as much as both','as many as the other two',
                       'times their combined','as many as they','times the sum','as many as the two'))
    changed=transform(values.pick(together,source),rel,inverted)
    # "Both combined" modifies the operand. "They have in total"
    # modifies the question and thus requests a sum of the resulting parts.
    union=source+changed
    pending=A(O(rest,total),N(together))
    paid=has('each','apiece','per','a piece','a day/week/month/year','every','a pound')
    split=has('equally','evenly','shared among','split among','divided among','split into')
    allparts=has('both','together','altogether','in total','combined','all the','in all','they','each of them')
    group=O(A(allparts,N(rel.requested)),total)
    cash=O(*E['money'],has('dollars','costs/cost/price','pays/paid','worth','earn/earned/earnings'))
    rate=A(sole,paid,N(split),N(age),N(aggregate),N(together))
    requested=changed.pick(O(rel.requested,rel.named),source)
    subtotal=union.pick(group,requested.pick(O(rel.requested,rel.named,rel.compared),changed))
    # For a measured duration with a price or a count, multiply after
    # resolving the relation; the same applies to equal distribution.
    output(A(rate,O(cash,has('for','every','each day/week/month/year','per day/week/month/year'))),subtotal*extra)
    output(A(sole,split,N(age)),subtotal/extra)
    previous=has('ago','earlier','before','in the past')
    elapsed=has('in','from now','later','ago','before','after','earlier','will be')
    then=changed.plus(extra,previous)
    output(A(sole,age,elapsed,N(aggregate)),(union.plus(extra*Q(2),previous)).pick(total,
           gap(changed,source).pick(more,source.plus(extra,previous).pick(rel.compared,then))))
    movement=A(sole,h.loss,N(h.linked),N(age),N(paid),N(split),N(aggregate))
    output(A(movement,pending),union.pick(group,changed)-extra)
    change=has('then received/got/found/bought/gained','later received/got/bought/found','additional','another',
               'gave away','gave','donated','lost','used up','ate','sold')
    output(A(sole,N(h.linked),change,N(age),N(paid),N(split),N(aggregate),O(rest,has('now','after','then'))),
           union.pick(group,changed).plus(extra,h.loss))
    independent=A(sole,N(paid),N(split),N(age),N(rest),O(N(aggregate),together),N(change))

    request_other=c.mux(use_b,a.requested,b.requested)
    direct=changed.pick(O(rel.requested,rel.named),extra.pick(request_other,source))
    delta=gap(changed,extra.pick(request_other,source))
    output(A(independent,O(total,together,rel.requested,more)),
           delta.pick(more,(values+changed).pick(total,direct)))
    propose(A(valid,independent),changed)

    # Two age equations at different dates have a common difference.
    # k*v+t = m*(v+t), so (k-m)*v = (m-1)*t.
    age_shift=A(age,single,exactly(3),explicit,elapsed,N(aggregate))
    first_mult=left.amount
    later_mult=right.amount
    unknown_age=base*(later_mult-unit)/gap(first_mult,later_mult)
    old_age=unknown_age*first_mult
    younger=O(left.compared,small)
    output(A(age_shift,left.multiply,right.multiply),unknown_age.pick(younger,old_age))
    # For a fixed age gap and one ratio, the gap divided by the
    # difference in coefficients gives the younger age on the ratio date.
    age_diff=right.amount.pick(left.multiply,left.amount)
    age_factor=first_mult.pick(left.multiply,later_mult)
    ratio_age=age_diff/(age_factor-unit)
    taken=ratio_age.pick(younger,ratio_age+age_diff)
    output(A(age_shift,c.xor(left.multiply,right.multiply)),taken.plus(base,N(previous)))

    # Two prices or two ordered quantities connected by a multiplier.
    # A common rate is applied only after all related counts are known.
    paired_cost=A(exactly(4),c.ge(3,*known),explicit,cash,paid,N(aggregate),N(split))
    link=join(f.linked,f,join(g.linked,g,join(h.linked,h,i)))
    lead=join(f.linked,g,f)
    middle=join(O(f.linked,g.linked),h,g)
    tail=join(i.linked,h,i)
    money=[lead.cash,middle.cash,tail.cash]
    key=join(money[0],lead,tail)
    cost=key.amount
    first_count=middle.amount.pick(money[0],lead.amount)
    second_count=tail.amount.pick(money[0],middle.amount)
    price2=transform(cost,link)
    output(A(paired_cost,N(c.ge(2,*money)),O(money[0],money[2]),O(g.linked,f.linked,i.linked),N(lead.duration),N(middle.duration),N(tail.duration),N(middle.loss),N(tail.loss)),
           first_count*cost+second_count*price2)
    # One count belongs to each unit price. The changed count follows
    # its own source even if the second price is stated first.
    count_base=middle.amount.pick(money[0],lead.amount)
    price1=lead.amount.pick(money[0],middle.amount)
    count2=transform(count_base,link)
    two_prices=A(paired_cost,c.ge(2,*money),money[2],O(money[0],money[1]))
    charge_total=count_base*price1+count2*tail.amount
    # A marked scale is a count relationship, even when another
    # decoder could treat the multiplier itself as a second quantity.
    E['monetary'](A(valid,two_prices),charge_total*Q(100))
    output(two_prices,charge_total)

    # Two scalar roots and two derived quantities. Compacting the rows by
    # role lets an invoice precede the counts or follow them. Dependencies
    # still use name identities, including references to the first owner.
    two_edges=A(exactly(4),two_known,explicit,N(aggregate),N(age))
    def select_row(field,n):
        prior=0
        enough=0
        result=f
        for row,keep in zip(events[:4],field[:4]):
            fire=A(keep,prior,N(enough)) if n else A(keep,N(prior))
            result=join(fire,row,result)
            enough=O(enough,A(prior,keep))
            prior=O(prior,keep)
        return result
    links=[row.linked for row in events]
    ra=select_row(links,0)
    rb=select_row(links,1)
    ca=select_row(known,0)
    cb=select_row(known,1)
    rhs=O(anchors(ra,cb),A(cb.requested,N(anchors(ra,ca)),f.cash))
    independent_a=ca.amount
    independent_b=cb.amount
    use_first=O(anchors(ra,ca),A(N(rhs),N(O(ca.cash,ca.duration,ca.repeated))))
    value1=independent_a.pick(use_first,independent_b)
    value2=independent_b.pick(use_first,independent_a)
    scaled1=transform(value1,ra)
    back=O(anchors(rb,ca),anchors(rb,cb))
    pointer=independent_b.pick(anchors(rb,cb),independent_a)
    scaled2=transform(pointer.pick(back,scaled1),rb)
    sum3=value1+scaled1+scaled2
    result=scaled1.pick(A(ra.requested,N(rb.requested)),scaled2)
    subtotal=sum3.pick(group,result)
    unit_price=O(cash,ca.repeated,cb.repeated,ca.duration,cb.duration)
    output(A(two_edges,paid,unit_price,N(split)),subtotal*value2)
    output(A(two_edges,split),subtotal/value2)
    output(A(two_edges,i.loss,N(i.linked),N(paid),N(split)),subtotal-value2)
    output(A(two_edges,N(split),N(paid),N(i.loss),N(rest),total),sum3+value2)
    output(A(two_edges,N(split),N(paid),N(rest),more),gap(scaled2,scaled1.pick(ra.requested,value1)))
    propose(A(valid,two_edges,N(split),N(paid),N(rest),O(ra.requested,rb.requested)),result)

    # A derived count and a single transaction before a unit charge,
    # or a known rate and a duration. Honor the side owning the fee.
    charged=A(exactly(4),c.ge(3,*known),explicit,paid,N(split),N(aggregate),N(age))
    # Count, multiplier, adjustment or duration, charge. In the last
    # two positions, a monetary tag identifies the per-item charge.
    single_fee=A(N(c.ge(2,*money)),O(money[1],money[2]),N(money[0]))
    charge=middle.amount.pick(money[1],tail.amount)
    operand=tail.amount.pick(money[1],middle.amount)
    changed=transform(lead.amount,link)
    amount=(lead.amount+changed).pick(group,changed)
    duration=O(middle.duration,tail.duration)
    output(A(charged,single_fee,duration),amount*operand*charge)
    output(A(charged,single_fee,O(middle.loss,tail.loss),N(duration)),(amount-operand)*charge)

    # Two rates or amounts per period, each active for its own duration.
    distinct=A(charged,middle.duration,tail.duration,N(lead.duration),N(middle.cash),N(tail.cash))
    output(distinct,lead.amount*middle.amount+changed*tail.amount)
    # Apply a shared price and period to three related counts.
    bundle=A(exactly(5),c.ge(3,*known),N(c.ge(4,*known)),explicit,paid,cash,N(split),
             N(f.linked),g.linked,h.linked,i.cash,j.duration)
    left_amount=transform(f.amount,g)
    right_amount=transform(f.amount.pick(anchors(h,f),left_amount),h)
    output(bundle,(f.amount+left_amount+right_amount)*i.amount*j.amount)

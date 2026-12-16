"""Build threshold circuits for directed affine trees and two-rate mixtures.

No inference code. A comparison is an oriented edge child=m*parent/d+b.
The router follows entity IDs, so an unknown root can occur after its leaves.
Offsets use two unsigned rails and all slopes share a denominator. Only
solutions that reproduce the supplied total are eligible for arbitration.
"""
import factors
import witness as ar


def extend(E):
    c,s,Q = E['c'],E['s'],E['Q']
    A,O,N = c.all,c.any,c.inv
    h=s.has
    offer=E['offer']
    events,size,qsum,difference,small,large,rest,aggregate,apart=factors.read(E)
    zero,unit=Q(0),Q(1)
    def exactly(n):
        return A(size[n-1],N(size[n]))
    def equal(a,b):
        return A(O(*a),c.same(a,b))
    def gap(a,b):
        d=a-b
        return (b-a).pick(d.bad,d)
    def amount(flags,values):
        return Q(c.select([(m,v.bits) for m,v in zip(flags,values)],32))
    def word(flags,values):
        return c.select(list(zip(flags,values)),16)
    def which(flags,values):
        return O(*(A(m,b) for m,b in zip(flags,values)))
    clean=A(E['ordinary'],N(E['percentage']),N(h('ratio','/','mean/median/average',
            'times a/an/per','times each/every','twice a','half an','a half','half a',
            'probability','how many times','percent','interest','square root')))
    usable=A(clean,O(E['query'],h('how old','what age','how tall','how heavy','what are')))
    rows=events[:4]
    vals=[r.amount for r in rows]
    ids=[r.subject for r in rows]
    refs=[r.reference for r in rows]
    linked=[A(size[i],r.linked) for i,r in enumerate(rows)]
    stated=[A(size[i],N(r.linked)) for i,r in enumerate(rows)]
    total=amount(stated,vals)
    # A root is a referenced vertex without any incoming relation.
    seeds=[A(b,O(*ref),N(O(*(A(k,equal(ref,x)) for k,x in zip(linked,ids)))))
           for b,ref in zip(linked,refs)]
    def first(flags):
        return [A(b,N(O(*flags[:i]))) for i,b in enumerate(flags)]
    root=word(first(seeds),refs)
    want_root=which(seeds,[r.compared for r in rows])
    seen=[root]
    asked=[want_root]
    unused=linked
    edges=[]
    for _ in range(3):
        ready=[A(b,O(*(equal(ref,k) for k in seen)),O(*x),
                 N(O(*(equal(x,k) for k in seen)))) for b,x,ref in zip(unused,ids,refs)]
        take=first(ready)
        def attr(name):
            return which(take,[getattr(r,name) for r in rows])
        active=O(*take)
        slope=attr('multiply')
        down=attr('divide')
        q=amount(take,vals)
        gain=q.pick(A(slope,N(down)),unit)
        divisor=q.pick(down,unit)
        offset=zero.pick(slope,q)
        pointer=word(take,refs)
        edges.append((active,[equal(pointer,k) for k in seen],gain,divisor,offset,attr('negative')))
        seen.append(word(take,ids))
        asked.append(attr('requested'))
        unused=[A(b,N(m)) for b,m in zip(unused,take)]
    denominator=edges[0][3]*edges[1][3]*edges[2][3]
    cells=[(denominator,zero,zero)]
    for active,ptr,m,d,b,neg in edges:
        # Since d divides the common denominator, the unsigned rails
        # divide exactly even through a sequence of fractional edges.
        def propagate(values):
            v=zero
            for mask,x in zip(ptr,values):
                v=x.pick(mask,v)
            return (v*m)/d
        a,p,n=[propagate(values) for values in zip(*cells)]
        add=b*denominator
        cells.append((a,p+add.pick(N(neg),zero),n+add.pick(neg,zero)))
    slope,pos,neg=[sum(values,zero) for values in zip(*cells)]
    rhs=total*denominator+neg-pos
    base=rhs/slope
    values=[base]+[(a*base+p-n)/denominator for a,p,n in cells[1:]]
    check=sum(values,zero)
    verified=A(N(check.bad),c.same(check.bits,total.bits))
    tree=A(usable,O(exactly(3),exactly(4)),c.ge(1,*stated),N(c.ge(2,*stated)),
           N(O(*unused)),verified,N(apart),N(rest),N(h('ago','later','from now','each','per')))
    # A pair named in the question requests an absolute distance or a
    # subtotal. When a single vertex is named use that vertex directly.
    flags=first(asked)
    head=amount(flags,values)
    tail=amount(first([A(a,N(b)) for a,b in zip(asked,flags)]),values)
    two=A(c.ge(2,*asked),N(c.ge(3,*asked)))
    result=gap(head,tail).pick(difference,(head+tail).pick(two,head))
    bound=O(A(O(difference,qsum),two),A(O(*asked),N(c.ge(2,*asked)),N(difference)))
    def tree_proof(fire):
        ar.line(c,fire,'Common denominator',denominator.bits)
        ar.equation(c,fire,rhs.bits,ar.op(c,3),slope.bits,base.bits)
        for name,v in zip(seen,values):
            ar.line(c,A(fire,O(*name)),name,'=',v.bits)
        ar.line(c,fire,'Verified total',check.bits)
    offer(A(tree,bound,aggregate),result,4,proof=tree_proof)
    offer(A(tree,bound,N(aggregate),h('and'),N(qsum)),result,2,proof=tree_proof)

    # Two unknown counts, two known rates. Enumerate layouts at compile
    # time and route one set of operands into the shared elimination cell.
    # This works for weighted totals of money, legs, points or capacity.
    # Also capture the descriptor immediately before a price predicate. 
    # Keeping the previous two content IDs handles compound category labels.
    L,t,C=E['lex'],E['t'],E['count']
    with c.phase('read'):
        W=lambda words:L.is_(*words.split())
        predicate=t.is_(*'pay pays paid charges charge charged costs cost earn earns worth make makes carry carries'.split())
        ask=ar._sticky(c,W('what how'))
        previous=c.reg(16)
        content=A(L.word,N(L.numeral),N(W('a an the and each every per by is are was were at for to')))
        ar._write(c,previous,content,L.id)
        extra=[]
        for i in range(4):
            match=[]
            for key in (L.id,previous):
                name=c.reg(16)
                ar._write(c,name,A(predicate,N(C[i]),C[i-1] if i else 1,N(ask)),key)
                match.append(ar._sticky(c,A(ask,L.word,equal(name,L.id))))
            extra.append(O(*match))

    layouts=[]
    for i,j,k,l in ((0,1,2,3),(1,2,0,3),(2,3,0,1),(2,3,1,0),(1,2,3,0),(0,1,3,2)):
        a,b,count,goal=(rows[t] for t in (i,j,k,l))
        selected_a=O(A(extra[i],N(extra[j])),A(a.requested,N(b.requested)),A(a.named,N(b.named)))
        selected_b=O(A(extra[j],N(extra[i])),A(b.requested,N(a.requested)),A(b.named,N(a.named)))
        tagged=A(a.cash,b.cash,N(count.cash),goal.cash)
        rate=A(a.repeated,b.repeated,N(count.repeated),N(goal.repeated))
        ok=A(c.xor(selected_a,selected_b),O(tagged,rate),
             N((goal.amount-count.amount).bad))
        layouts.append((ok,a.amount.pick(selected_a,b.amount),b.amount.pick(selected_a,a.amount),
                        count.amount,goal.amount))
    masks=first([z[0] for z in layouts])
    rate,other,count,goal=[amount(masks,x) for x in list(zip(*layouts))[1:]]
    delta=gap(rate,other)
    residual=gap(goal,count*other)
    selected=residual/delta
    remaining=count-selected
    part_a,part_b=selected*rate,remaining*other
    check_mix=part_a+part_b
    fit=A(N(check_mix.bad),c.same(check_mix.bits,goal.bits))
    def mix_proof(fire):
        ar.equation(c,fire,residual.bits,ar.op(c,3),delta.bits,selected.bits)
        ar.equation(c,fire,count.bits,ar.op(c,1),selected.bits,remaining.bits)
        ar.equation(c,fire,part_a.bits,ar.op(c,0),part_b.bits,check_mix.bits)
    mixture=A(usable,exactly(4),N(O(*linked)),N(difference),N(rest),h('how many'),
              O(*masks),fit,O(aggregate,h('altogether','sold','bought','purchased','earned','paid')))
    offer(mixture,selected,4,proof=mix_proof)


    # Two ages at a common date. A shift by t years changes their sum
    # by 2t. If the question supplies t, apply it after solving the pair.
    # When t precedes the given sum, first translate that sum to today.
    f,g,k=rows[:3]
    age=A(usable,exactly(3),aggregate,h('years','year'),h('how old','what age'),
          h('ago','from now','will be','in','later'),N(difference),
          c.ge(1,*linked),N(c.ge(2,*linked)),N(k.linked))
    edge_val=f.amount.pick(f.linked,g.amount)
    scalar=which(linked,[r.multiply for r in rows])
    less=which(linked,[O(r.negative,r.divide) for r in rows])
    subject=which(linked,[r.requested for r in rows])
    source=which(linked,[r.compared for r in rows])
    with c.phase('read'):
        later=ar._sticky(c,A(ask,L.number))
    start=g.amount.pick(f.linked,f.amount)
    elapsed=k.amount.pick(later,start)
    pair=start.pick(later,k.amount)
    past=h('ago','earlier','before')
    current=pair.pick(later,pair.plus(elapsed*Q(2),N(past)))
    coeff=edge_val.pick(scalar,unit)+unit
    rhs_age=current-zero.pick(scalar,edge_val)
    young=rhs_age/coeff
    old=current-young
    pick_age=old.pick(c.xor(subject,less),young)
    answer=pick_age.plus(elapsed,past).pick(later,pick_age)
    def age_proof(fire):
        ar.line(c,fire,'Current age sum',current.bits)
        ar.equation(c,fire,rhs_age.bits,ar.op(c,3),coeff.bits,young.bits)
        ar.equation(c,fire,current.bits,ar.op(c,1),young.bits,old.bits)
        ar.line(c,fire,'Requested age',answer.bits)
    offer(A(age,c.xor(subject,source),N(old.bad)),answer,4,proof=age_proof)


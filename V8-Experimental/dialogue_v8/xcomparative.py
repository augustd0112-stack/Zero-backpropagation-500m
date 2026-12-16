"""Compile simultaneous equations for named quantities.

The field operations below construct threshold rows and packed integer
projections only. A full-rank modular solution is accepted only after
substitution into *every original integer equation*. Modular coincidence
therefore cannot turn a fractional/inconsistent problem into an answer.
"""
import arithmetic as ar
import graph
import witness

NAMES = 8
FACTS = 9
W = 19
P = (1 << W) - 1


def eliminate(c,mat):
    """Reduce a rectangular augmented matrix over the prime field F_524287."""
    A,O,N = c.all,c.any,c.inv
    def trim(z):
        # End-around carry: 2**19 = 1 in the field. The second fold has
        # a one-bit carry at most. Both encodings of zero normalize to 0.
        z = z+[0]*W
        u,carry = ar._addc(c,z[:W],z[W:2*W])
        v,_ = ar._addc(c,u,[0]*W,carry)
        finite = N(A(*v))
        return [A(finite,b) for b in v]
    def mul(a,b):
        # Cyclic convolution. At most W * P fits comfortably in int32.
        total = c.linear([(A(x,y),1<<((i+j)%W)) for i,x in enumerate(a) for j,y in enumerate(b)])
        return trim(ar._unpack_unsigned(c,total,W+5))
    def minus(a,b):
        v,carry = ar._addc(c,a,[N(bit) for bit in b])
        return trim(v+[carry])
    def inverse(x):
        # Fermat exponentiation by the compile-time constant P - 2.
        acc = x
        for bit in bin(P-2)[3:]:
            acc = mul(acc,acc)
            if bit == '1':
                acc = mul(acc,x)
        return acc
    n = len(mat[0])-1
    used = [0]*len(mat)
    pivots = []
    for j in range(n):
        pick = graph.first(c,[A(N(u),O(*row[j])) for row,u in zip(mat,used)])
        pivots.append(pick)
        used = [O(b,u) for b,u in zip(pick,used)]
        def fetch(i):
            return c.select([(a,r[i]) for a,r in zip(pick,mat)],W)
        inv = inverse(fetch(j))
        normalized = [mul(inv,fetch(k)) for k in range(j+1,n+1)]
        # Eliminate this column in all non-pivot rows, including earlier
        # pivots. Nothing will ever read the discarded columns again.
        for i,row in enumerate(mat):
            for k,v in enumerate(normalized,j+1):
                row[k] = c.pick(pick[i],v,minus(row[k],mul(row[j],v)))
    return [c.select(zip(pick,[r[-1] for r in mat]),W) for pick in pivots], [O(*p) for p in pivots]


def _read(E):
    c,s,t,L,r = (E[k] for k in ('c','s','t','lex','chart_roles7'))
    A,O,N = c.all,c.any,c.inv
    Wd = r['W']
    def nextword(forms):
        return t.is_(*forms.split())
    def lag(x): return ar._delay(c,x)
    def sticky(x): return ar._sticky(c,x)
    def put(reg,test,value): ar._write(c,reg,test,value)
    with c.phase('read'):
        ask = O(r['q'],r['question'])
        age_unit = nextword('years year')
        when = A(L.number,age_unit,O(lag(Wd('in after')),graph.lex(c,t,t.nextid,'ago later from hence'.split())))
        past = A(when,graph.lex(c,t,t.nextid,['ago']))
        mult = A(L.number,nextword('times'))
        two = Wd('twice double')
        three = Wd('thrice triple')
        four = Wd('quadruple')
        scale = O(two,three,four,mult)
        amount = A(L.number,N(when),N(mult))
        got,scaled,linked = c.reg(3)
        left,right = c.reg(NAMES),c.reg(NAMES)
        complete = A(O(got,scaled,linked),O(N(linked),O(*right)))
        paired_reference = A(linked,O(*right),Wd('and'),graph.lex(c,t,t.nextid,['combined','together']))
        split = A(complete,Wd('and but while whereas , then'),N(ask),N(paired_reference))
        stop = O(r['stop'],r['question'],split)
        def hold(x):
            bit = c.bit()
            c.set(bit,A(N(stop),O(bit,x)))
            return bit
        def field(on,x):
            reg = c.reg(len(x))
            c.set(reg,c.pick(stop,[0]*len(x),c.pick(on,x,reg)))
            return reg
        than = Wd('than')
        marker = O(than,A(Wd('as'),N(nextword('many much old long tall far heavy fast high wide'))))
        c.set(linked,A(N(stop),O(linked,marker)))
        c.set(got,A(N(stop),O(got,amount)))
        c.set(scaled,A(N(stop),O(scaled,scale)))
        less = hold(Wd('fewer less younger shorter smaller lower cheaper lighter slower'))
        more = hold(Wd('more greater older longer larger higher taller bigger heavier faster'))
        grouped = hold(Wd('they them their combined total altogether together both collectively sum overall all'))
        lhs = O(*left)
        # An actor can be declared by its predicate, by a coordinated
        # subject list, or by an explicit reference on the other side.
        verb = nextword('has have had is was are were will owns owned keeps kept holds contains held earned earns bought buys costs cost spends spent picked collected collects made makes baked scored found gets got took takes walked ran runs rode saved received read reads wrote planted weighs weighed caught painted drew brought gathered and together ,')
        skip = Wd('the a an in from to of at by after on with while but then as if when than and or that so many much old age ages years year times twice double thrice triple quadruple how what does do did is was were are will be had has have together both altogether all total combined sum number amount they them their he she his her it its more fewer less greater younger older now today ago later hence currently same exactly also just only')
        noun = A(L.word,N(L.numeral),N(skip))
        reference = A(linked,O(N(O(*right)),lag(paired_reference)),noun)
        name = A(N(ask),noun,O(reference,A(N(O(got,scaled,linked)),verb)))
        keys = [c.reg(16) for _ in range(NAMES)]
        used = [O(*x) for x in keys]
        matches = [A(u,c.same(L.id,x)) for u,x in zip(used,keys)]
        idx = c.pick(O(*matches),matches,graph.first(c,[N(u) for u in used]))
        for i,x in enumerate(keys):
            put(x,A(name,idx[i]),L.id)
            c.set(left[i],A(N(stop),O(left[i],A(name,N(linked),idx[i]))))
            c.set(right[i],A(N(stop),O(right[i],A(name,linked,idx[i]))))
        wanted = [sticky(A(ask,L.word,m)) for m in matches]
        factor = c.select([(mult,L.value[:6]),(two,c.const(2,6)),(three,c.const(3,6)),(four,c.const(4,6))],6)
        k = c.pick(scaled,field(scale,factor),c.const(1,6))
        size = field(amount,L.value[:W])
        time = field(when,L.value[:10])
        back = hold(past)
        qtime = c.reg(10)
        put(qtime,A(ask,when),L.value[:10])
        qpast = sticky(A(ask,past))
        qdiff = sticky(A(ask,Wd('difference more fewer less older younger apart greater longer shorter')))
        qsum = sticky(A(ask,Wd('total all sum together both altogether combined they their them and')))
        anon = A(N(lhs),grouped)
        legal = A(O(lhs,anon),O(got,linked),c.eq(linked,O(*right)),
                  O(N(linked),less,more,scaled,N(got)),O(N(O(scaled,less,more)),linked),
                  N(O(*(A(x,y) for x,y in zip(left,right)))))
        # The question starter flushes a preceding unpunctuated assertion.
        emit = A(stop,N(r['q']),O(got,scaled,linked))
        invalid = sticky(O(A(name,N(O(*idx))),A(emit,N(legal)),
                           A(amount,O(got,ask,*L.value[W:])),A(scale,O(scaled,ask,A(mult,O(*L.value[6:])))),
                           A(when,O(*L.value[10:])),A(emit,O(*right),c.ge(2,*left))))
        record = left+right+size+k+time+[back,less,anon,linked,1]
        rows = [c.reg(len(record)) for _ in range(FACTS)]
        for dest,src in zip(rows,[record]+rows):
            put(dest,emit,src)
        excessive = sticky(A(emit,rows[-1][-1]))
    return keys,used,wanted,qsum,qdiff,qtime,qpast,rows,O(invalid,excessive)


def extend(E):
    c,s,Q = (E[k] for k in ('c','s','Q'))
    A,O,N = c.all,c.any,c.inv
    h = s.has
    keys,used,wanted,qsum,qdiff,qtime,qpast,rows,bad = _read(E)
    few = N(c.ge(2,*wanted))
    age = h('old','age','ages','older','younger')
    blocked = h('per','each','every','%','percent','half','third','quarter','/','ratio','negative',
                'remaining','gave','gives','lost','left','sold','added','gave away','spent','ate','used',
                'average','mean','dozen','hundred','thousand','how many times','how much time','how long',
                'years until','after how many','how many years ago','how many years from now','in how many',
                'times more','times fewer','times less','not','different','first','another','originally')
    overlap = c.ge(2,*(c.ge(2,*r[:NAMES]) for r in rows))
    relevant = O(h('than','as many','as much','as old','as tall','times as','twice','double','triple'),
                 A(rows[2][-1],O(overlap,h('combined','total','together','altogether','ages'))))
    prompt = O(E['query'],h('how old','how many','how much','what is','what are','what was','what will'))
    target = c.mux(qdiff,A(N(few),N(c.ge(3,*wanted))),O(A(few,O(*wanted)),qsum))
    ready = A(prompt,relevant,used[1],rows[1][-1],target,N(bad),N(blocked),E['ordinary'],
              N(E['percentage']),N(E['count'][6]),O(age,N(O(*qtime))),
              *(O(N(u),r[-1]) for u,r in zip(used,rows)))
    with c.when(ready):
        original = []
        mat = []
        valid = []
        for row in rows:
            a,b = row[:NAMES],row[NAMES:2*NAMES]
            pos = 2*NAMES
            rhs = row[pos:pos+W]
            factor = row[pos+W:pos+W+6]
            time = row[-15:-5]
            past,neg,all_names,relation,present = row[-5:]
            a = c.pick(all_names,used,a)
            valid.append(O(N(present),A(O(*factor),O(age,N(O(*time))))))
            # At time t, sum(X + t) = k*(Y + t) +/- rhs. Move
            # all shifts into the constant and preserve the raw operands.
            ts = ar._pack_unsigned(c,time)
            same_year = [(ar._gated_digit(c,ts,u,1023),-1) for u in a]
            scale_year = [(ar._gated_digit(c,ts,A(u,v),1023),1<<j) for j,u in enumerate(factor) for v in b]
            # All inputs to gated-digit are non-negative. Add a constant
            # offset before switching the sign of the time adjustment.
            raw = ar._pack_unsigned(c,rhs)
            delta = c.linear(same_year+scale_year,bias=8192)
            value = c.linear([(raw,1),(ar._gated_digit(c,raw,neg,P),-2),(delta,1),
                              (ar._gated_digit(c,delta,past,524288),-2),(past,16384)],bias=-8192)
            # Even NAMES factors times the largest shift fit in P.
            # value is in (-2*P,2*P). Normalize the signed residue.
            positive = c.linear([(value,1)],bias=2*P)
            digits = ar._unpack_unsigned(c,positive,W+2)
            bits,carry = ar._addc(c,digits[:W],digits[W:]+[0]*(W-2))
            bits,_ = ar._addc(c,bits,[0]*W,carry)
            constant = c.pick(A(*bits),[0]*W,bits)
            opposite = [N(x) for x in factor]+[1]*(W-6)
            mat.append([c.pick(y,opposite,[x]+[0]*(W-1)) for x,y in zip(a,b)]+[constant])
            original.append((a,b,factor,value,present,ts,past))
        solution,pivots = eliminate(c,mat)
        valid.extend(O(N(u),p) for u,p in zip(used,pivots))
        # An exact signed dot product checks all equations, including
        # redundant ones. Even a 63-fold sum of all names fits in int32.
        scalars = [ar._pack_unsigned(c,x) for x in solution]
        for a,b,k,rhs,present,ts,past in original:
            target = c.linear([(ar._gated_digit(c,x,v,P),1) for x,v in zip(scalars,b)])
            err = c.linear([(ar._gated_digit(c,x,v,P),1) for x,v in zip(scalars,a)] +
                           [(ar._gated_digit(c,target,v,P*NAMES),-(1<<i)) for i,v in enumerate(k)]+[(rhs,-1)])
            valid.append(O(N(present),A(c.threshold([(err,1)],0),c.threshold([(err,-1)],0))))
            for x,u,v in zip(scalars,a,b):
                valid.append(O(N(A(present,past,O(u,v))),c.threshold([(x,1),(ts,-1)],0)))
        effective = c.pick(O(*wanted),wanted,used)
        at_query = [Q(x+[0]*(32-W)).plus(Q(qtime+[0]*22),qpast) for x in solution]
        total = Q(0)
        for test,x in zip(effective,at_query):
            total = total+x.pick(test,Q(0))
        first = Q(c.select(zip(graph.first(c,effective),[x.bits for x in at_query]),32))
        other = total-first
        delta = first-other
        result = (other-first).pick(delta.bad,delta).pick(qdiff,total)
        accepted = A(*valid,N(total.bad))
    def explain(fire):
        for u,name,x in zip(used,keys,solution):
            witness.line(c,A(fire,u),name,'=',x)
        witness.line(c,fire,'All supplied equations hold for these amounts.')
    E['offer'](A(ready,accepted),result,level=4,proof=explain)

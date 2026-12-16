"""Compile conditional comparisons of productive capacity.
A repeated unit changes the scale of an observed result. Distinct
dimensions can be revised simultaneously. Keys are neural word vectors.
"""
from netstory import UNITS
import arithmetic as ar
import witness

def extend(E):
    c,s,t,Q,L,R,amounts,C,offer=(E[k] for k in ('c','s','t','Q','lex','chart_roles7','magnitudes','count','offer'))
    A,O,N,h=c.all,c.any,c.inv,s.has
    W=R['W']
    def same(a,b):
        return A(O(*a),c.same(a,b))
    with c.phase('read'):
        mark=R['mark']
        prev=R['before']
        q=R['q']
        delay=lambda v:ar._delay(c,v)
        first=R['fst']
        def item(words):return R['item'](words)
        def flag(words):return mark(A(W(words),N(q)))
        acquired=flag('create creates make makes made completes complete completed manufactured produced produces produce pack packs prepare prepares prepared fills fill filled print prints printed build builds built paint paints painted assemble assembles assembled finish finishes finished collect collects collected earn earns earned grow grows grew harvest harvested bake bakes baked run runs ran go goes went travel travels traveled covers cover costs cost spent spend buy buys bought pay pays paid charges charge writes write wrote sells sell sold')
        names=R['snd']
        clock=R['clock']
        cash=[O(a,b) for a,b in zip(E['money'],R['cash'])]
        workers=item(UNITS['actor']+' printers machines pumps pipes trucks hoses teams crews cooks runners painters artists builders bakers engines factories volunteers farmers assistants adults employees')
        units=[item(UNITS[k]) for k in ('hour','minute','day','week','month','year','second','distance')]
        question=h('how many','how much','how far','how long','what distance','find the number','what will','what would')
    target=R['targets'][0]
    aimtime=h('how long','what amount of time','how much time','how many hours/minutes/days/months/seconds/weeks/years')
    aimmoney=O(R['value_ask'],h('how much money','how much will','how much would'))
    scalable=h('same rate','same speed','same pace','same price','same amount of time','same time','same number of','same cost','same distance','same work','same job','same ratio','same task','same efficiency','same amount of work','equally fast','identical','at this rate','at that rate','at this speed','at that speed','at this pace','at that pace','how many','how much would','how long','how far')
    steady=h('same job','same task','same amount of work','same work','same wall','same project','same building','same load','same house','same field','same order','same distance','same route','same pool','same number of','as much work','same size')
    contrast=h('more','additional','extra','fewer','less','difference','shorter','longer','further','farther')
    total=h('altogether','together','combined','in total','in all')
    unsafe=h('after that','remain','left over','rest of','another','increase','decrease','remaining','lost','spends','donated','gave','gives','gained','other than','without','not','ratio of','average','half','fourth','third','dozen','twice','triple','double','times as','at least','up to','at most','percent','%','hour and','rate changes','older','younger','years old','/','=','-','+')
    anchor=A(question,scalable,E['ordinary'],N(C[5]),N(E['fraction_word']),N(E['percentage']),N(unsafe))
    def eq(i,j):
        return O(same(first[i],first[j]),A(cash[i],cash[j]),*(A(f[i],f[j]) for f in units))
    def matches(i):
        return O(same(first[i],target),same(names[i],target),A(aimtime,clock[i]),A(aimmoney,cash[i]))
    rate_cue=h('at this rate','at that rate','same rate','same pace','same speed','same price')
    work_cue=h('to finish','to complete','to do the job','to finish the work','to fill the tank')
    def absolute(x,y):return (y-x).pick((x-y).bad,x-y)
    def proof(fields):
        def show(fire):
            for note,val in fields:witness.line(c,fire,note,val.bits)
        return show
    forms=E.setdefault('constraints9',[])
    def emit(gate,num,den,original,change,description):
        raw=num/den
        target_value=absolute(raw,original).pick(change,raw)
        # Reconstruct the original relation before offering a scalar.
        rebuilt=raw*den
        ok=A(gate,N(raw.bad),N(rebuilt.bad),c.same(rebuilt.bits,num.bits))
        forms.append((A(ok,N(change)),num.bits,den.bits))
        offer(ok,target_value,level=5,proof=proof([(description,num),('Scale divisor',den),('Scaled value',raw),('Requested quantity',target_value)]))
    with c.when(A(anchor,C[2])):
        for i,j in ((0,1),(1,0)):
            base,dependent,future=amounts[i],amounts[j],amounts[2]
            unique=A(eq(i,2),N(eq(j,2)))
            request=O(matches(j),A(aimtime,clock[j]),A(aimmoney,cash[j]),rate_cue)
            bound=A(anchor,C[2],N(C[3]),unique,request,N(total),N(matches(i)))
            inverse=A(O(steady,work_cue),
                    O(A(workers[i],clock[j]),A(workers[j],clock[i])))
            num=(dependent*base).pick(inverse,dependent*future)
            den= future.pick(inverse,base)
            emit(bound,num,den,dependent,contrast,'Proportion numerator')
        # An observation over two independent input dimensions, such as
        # workers and hours, can scale one output with both simultaneously.
        # Require an unambiguous bijection between old and new input units.
        for i in range(3):
            j,k=[m for m in range(3) if m!=i]
            y,x,w=amounts[i],amounts[j],amounts[k]
            paired=O(A(eq(j,3),eq(k,4)),A(eq(j,4),eq(k,3)))
            same_y3=eq(i,3)
            same_y4=eq(i,4)
            inverse=O(A(clock[i],O(workers[j],workers[k])),A(workers[i],O(clock[j],clock[k])))
            independent=A(N(eq(j,k)),N(eq(i,j)),N(eq(i,k)))
            evidence=O(matches(i),A(O(*acquired),N(O(matches(j),matches(k))),N(inverse)))
            gate=A(anchor,C[4],N(total),paired,independent,N(same_y3),N(same_y4),evidence)
            # Given production over an initial time and workforce, a query
            # for time or workforce inverts exactly one scale factor.
            one_out=A(inverse,O(clock[i],workers[i]))
            down=A(one_out,O(workers[j],clock[j]))
            second=A(one_out,O(workers[k],clock[k]))
            xp=amounts[3].pick(eq(j,3),amounts[4])
            wp=amounts[3].pick(eq(k,3),amounts[4])
            num=y*x.pick(down,xp)*w.pick(second,wp)
            den=xp.pick(down,x)*wp.pick(second,w)
            emit(gate,num,den,y,contrast,'Two-factor numerator')
    # A skipped relation cannot be active outside the guarded block.


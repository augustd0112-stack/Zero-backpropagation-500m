"""Per-dialogue numeric registers and operator routing for follow-up turns.

Values stored here are emitted by the network. They are never written into
coefficients. A new calculation may replace either operand of a verified
binary statement or continue the prior answer using a sequence of actions.
"""
import witness as ar


def extend(E):
    c,s,t,Q,C,M,prev,offer,L=[E[k] for k in ('c','s','t','Q','count','magnitudes','prev','offer','lex')]
    A,O,N,h,b=c.all,c.any,c.inv,s.has,s.start
    zero=Q(0)
    old=c.state(33)
    old2=c.state(33)
    frame=c.state(69)
    latest=Q(prev[:32])
    penult=Q(old[:32])
    allow=A(N(E['overflow']),N(E['numeric_separator']),N(E['percentage']),N(E['fraction_word']),
           N(h('money','price','cost','how old','yesterday','what time','name','degrees','days','weeks','hours','minutes','years','months','word','words','letters','which','item','items','list','option','move','people','times as','negative','remind me to','sentence','equation','in binary','calendar','every','percentage','story','paragraph','write','convert','repeat the word','recommendation','plan','task','suggestion')))
    # Index a short history using the prior answer and two older answers.
    rec=h('result','answer','number','calculation','value','total')
    before=h('previous','before','prior','earlier','second to last','one before','preceding')
    request=O(h('what was','what is','what did','remind me','repeat','give me','recall','go back','return to','show me'),b('undo','previous result','last answer'))
    clear=A(allow,N(C[0]),prev[-1],N(s.count[13]))
    undo=O(b('undo','go back','back up'),h('undo that','undo the last','undo my last'))
    rewind=A(clear,request,O(rec,undo),O(before,undo),old[-1])
    replay=A(clear,request,rec,N(before),N(undo),h('again','last','current','same','just','repeat'))
    def recall(gate):
        ar.line(c,gate,'Restored value',old[:32])
    offer(rewind,penult,4,proof=recall)
    offer(replay,latest,4)
    with c.phase('read'):
        idx=[A(N(C[j]),C[j-1] if j else 1) for j in range(7)]
        def action(forms):
            term=L.is_(*forms.split())
            return [ar._sticky(c,A(term,k)) for k in idx]
        add=action('plus add adds added adding increase increased raise sum +')
        sub=action('minus subtract subtracts subtracted take remove decrease decreased reduce deduct subtracting -')
        mul=action('times multiply multiplies multiplying multiplied product *')
        div=action('divide dividing divided quotient /')
        firsts=action('first original initial left')
        seconds=action('second right last')
        op=list(zip(add,sub,mul,div))
    def compute(x,y,flags):
        add,sub,mul,div=flags
        return (x*y).pick(mul,(x/y).pick(div,x.plus(y,sub)))
    def unique(flags):return A(O(*flags),N(c.ge(2,*flags)))
    # The previous result is the accumulator. A single request may
    # contain up to four ordered changes, independent of normal expression
    # precedence. Explicit temporal words are required between steps.
    marker=O(h('that','it','this','the result','the answer','my result','your result'),
             b('add','subtract','multiply','divide','now add','then add','now subtract','now multiply','now divide'))
    cmd=O(b('add','subtract','multiply','divide','plus','minus','take','increase','decrease','deduct','reduce','now','then','next','and','please','can you','could you','what is that','what is it','what about','do that','use that','from that'),h('the result','the answer','that plus','that minus','that divided','that times','add to that','subtract from that','to it','to that'))
    use=A(prev[-1],allow,marker,cmd,C[0],N(C[4]),N(h('instead','replace','of them','split','percent','if','square','twice','product of','sum of','how many','how much')))
    reverse=h('subtract that from','subtract it from','subtract the result from','minus that','minus the result','minus it')
    sequential=O(h('then','next','afterwards','after that','and finally','followed by'),N(C[1]))
    acc=latest
    ready=A(use,sequential,N(reverse))
    for j in range(4):
        ready=A(ready,unique(op[j]))
        acc=compute(acc,M[j],op[j])
        offer(A(ready,C[j],N(C[j+1]),N(O(*op[j+1]))),acc,4)
    offer(A(prev[-1],allow,reverse,E['one']),M[0]-latest,4)
    offer(A(clear,h('square it','square that','square the result','the answer squared','that squared')),latest*latest,4)
    offer(A(clear,h('triple that','triple it','triple the result','triple the answer')),latest*Q(3),4)
    # Change one argument without specifying the operator again. Only
    # an exact match to one of two unequal operands permits substitution.
    p,r=Q(frame[:32]),Q(frame[32:64])
    ops=frame[64:68]
    switch=h('instead of','change','replace','swap','instead','what if','what about','substitute','use')
    new_first=h('first','initial','left','numerator')
    new_last=h('second','last','right','denominator')
    from_first=h('instead of')  # "B instead of A" versus "replace A with B"
    prior=M[1].pick(from_first,M[0])
    change=M[0].pick(from_first,M[1])
    which0=c.same(p.bits,prior.bits)
    which1=c.same(r.bits,prior.bits)
    pos=A(E['one'],c.xor(new_first,new_last))
    matched=A(E['two'],c.xor(which0,which1),O(from_first,h('replace','change','substitute','swap')))
    revision=A(frame[-1],prev[-1],allow,switch,O(pos,matched),N(s.count[13]),N(O(*op[0],*op[1],*op[2])),N(h('how many','how much','more than','less than','costs','age','old')))
    left=c.mux(pos,new_first,which0)
    value=M[0].pick(pos,change)
    p2=value.pick(left,p)
    r2=r.pick(left,value)
    edited=compute(p2,r2,ops)
    offer(revision,edited,4)
    # Permit reuse only for a verified binary operation. The stored
    # operator must be explicit and exactly reproduce the emitted value.
    argops=[O(*col[:2]) for col in (add,sub,mul,div)]
    direct=A(allow,E['two'],unique(argops),N(O(*op[2])),N(h('how many','fewer','more than','in total','per','each','left','instead','replace','total of','now have')))
    inverse=A(sub[0],h('from'))
    x=M[1].pick(inverse,M[0])
    y=M[0].pick(inverse,M[1])
    check=compute(x,y,argops)
    def finish(valid,answer):
        saving=A(valid,N(answer[-1]))
        same=A(saving,c.same(answer,prev[:32]),prev[-1])
        roll=A(saving,prev[-1],N(O(replay,same)))
        c.write(old,c.pick(A(rewind,undo),old2,c.pick(roll,prev,old)))
        c.write(old2,c.pick(A(rewind,undo),[0]*33,c.pick(roll,old,old2)))
        simple=A(direct,saving,N(check.bad),c.same(answer,check.bits))
        revised=A(revision,saving,N(edited.bad),c.same(answer,edited.bits))
        c.write(frame,c.pick(revised,p2.bits+r2.bits+ops+[1],c.pick(replay,frame,x.bits+y.bits+argops+[simple])))
    E['save_history8']=finish


"""Compiled key/value registers with simultaneous transpositions and option binding."""
import arithmetic as ar
import graph
import witness
Z=[0]*16

def option(c,t,choice):
    return c.select([(c.same(choice,t.code(ch)),t.code('('+ch+')')) for ch in 'abcdefghijklmnop'])

def assignments(c,t,s,g):
    A,O,N=c.all,c.any,c.inv
    # Each row is an arbitrary pair of lexical pointers. Write updates are
    # content addressed. There is no codebook of possible participants.
    with c.phase('read'):
        def old(x):return ar._delay(c,x)
        def seen(x):return ar._sticky(c,x)
        def put(r,en,x):ar._write(c,r,en,x)
        def has(x,words):return graph.lex(c,t,x,words.split())
        h=s.history
        L=t.is_
        bound=O(t.end,L('.',';','!',',','?',':'))
        prev=old(t.id)
        marker=A(old(L('(')),t.word)
        options=seen(O(marker,L('options','choices','alternatives')))
        label=c.reg(16)
        put(label,marker,t.id)
        inquestion=c.bit()
        ask=L('who','whom','what','which','where','whose')
        c.set(inquestion,O(ask,A(inquestion,N(bound))))
        intro=O(L('has','had','holds','owns','wears','carries','gets','receives','takes','picks','brought','picked','chose','chooses','uses','likes','wants','buys','bought','reads','selects'),
                A(L('with'),has(h[0],'starts begins started begins started partners plays dances trades')))
        progressive=A(L('wearing','holding','carrying','reading','playing','eating','using','assigned','given','served','drinking','bringing','driving','taking','watching','buying','choosing'),
                      has(h[0],'is was gets started initially currently'))
        complement=O(L('with','to'),s.event('paired/assigned/matched to/with'))
        prep=A(complement,has(h[0],'dancing paired matched assigned partnered paired playing teamed associated'))
        key=c.pick(prep,h[2],c.pick(O(progressive,L('with')),h[1],h[0]))
        start=A(O(intro,progressive,prep),N(inquestion),N(options),O(*key),N(has(key,'who whom what where which how many the and at if it they we he she this that')))
        pending=c.bit()
        person=c.reg(16)
        put(person,start,key)
        skip=L('a','an','the','some','his','her','their','one','new','currently','now','at','to','this','with','of')
        value=A(pending,t.word,N(skip),N(bound),N(start),N(options),N(L('and','or','but','choices','options','alternatives')))
        c.set(pending,O(start,A(pending,N(value),N(bound),N(t.number),N(options))))
        # Distinct participants are selected before exchange. Only recognized
        # keys enter this two-place queue, so connective words are harmless.
        keys=[c.reg(16) for _ in range(16)]
        vals=[c.reg(16) for _ in keys]
        if hasattr(c,'keep'):
            for r in keys+vals:c.keep.extend(r)
        def lookup(query,entries=keys):
            return [A(O(*slot),c.same(slot,query)) for slot in entries]
        known=lookup(person)
        dest=c.pick(O(*known),known,graph.first(c,[N(O(*k)) for k in keys]))
        matched=lookup(t.id)
        recognized=A(N(options),O(*matched),s.lex)
        recent=c.reg(16)
        before=c.reg(16)
        put(recent,recognized,t.id)
        put(before,A(recognized,N(c.same(recent,t.id))),recent)
        transpose=L('swap','swaps','swapped','trade','trades','traded','switch','switches','switched','exchange','exchanges','exchanged','interchange','interchanged','switching','swapping','trading','exchanging')
        post=A(transpose,O(has(h[1],'and with for'),has(h[2],'and with'),has(h[3],'and with')),O(*before),N(options))
        waiting=c.bit()
        pre=A(waiting,recognized,N(c.same(t.id,recent)),O(*recent))
        c.set(waiting,O(A(transpose,N(post)),A(waiting,N(bound),N(pre))))
        swap=A(O(post,pre),N(inquestion),N(options))
        left=lookup(c.pick(pre,recent,before))
        right=lookup(c.pick(pre,t.id,recent))
        from_left=c.select(zip(left,vals))
        from_right=c.select(zip(right,vals))
        effective=A(swap,O(*from_left),O(*from_right))
        switched=c.bit()
        c.set(switched,O(effective,switched))
        if hasattr(c,'keep'):c.keep.append(switched)
        for i,(k,v) in enumerate(zip(keys,vals)):
            take=A(value,dest[i])
            put(k,take,person)
            exchanged=c.pick(left[i],from_right,c.pick(right[i],from_left,v))
            c.set(v,c.pick(take,t.id,c.pick(effective,exchanged,v)))
        # Resolve direct and inverse retrieval independent of the option order.
        who=lookup(t.id,vals)
        userkey=c.reg(16)
        userval=c.reg(16)
        put(userkey,recognized,t.id)
        put(userval,A(N(options),s.lex,O(*who)),t.id)
        inverse=O(s.event('who holds/has/owns/wears/gets/takes/received/carries/likes/wants/reads'),
                  s.event('who is holding/wearing/carrying/reading'),s.event('whose'))
        rev=seen(inverse)
        find=c.select(zip(lookup(userkey),vals))
        owner=c.select(zip(graph.first(c,lookup(userval,vals)),keys))
        answer=c.pick(rev,owner,find)
        at_end=seen(O(s.event('at/in the end'),s.event('after the/these swaps/trades/exchanges'),s.event('finally')))
        choice=c.reg(16)
        put(choice,A(options,O(*label),N(marker),s.lex,c.same(t.id,answer)),label)
        asked=seen(ask)
        queried=seen(A(ask,switched))
        multi=seen(A(value,O(*keys[0])))
    scope=A(O(*answer),O(switched,A(multi,asked)),O(asked,at_end,options),
            N(s.has('how many/much','older/taller/younger/shorter/longer','where','why','than','how far','cost/price')))
    chose=g.act(A(scope,options,O(*choice)),option(c,t,choice))
    mode=s.has('swap/swaps/swapped/trade/trades/traded/switch/switches/exchanged/exchange','who has/owns/holds/wears/likes/wants/reads','what does/did/is','which color/colour','what color/colour')
    showed=g.act(A(scope,N(options),O(mode,queried),N(s.has('your name','my name','favorite/favourite'))),answer)
    for k,v in zip(keys,vals):
        witness.line(c,A(O(chose,showed),O(*k),O(*v)),k,'→',v)


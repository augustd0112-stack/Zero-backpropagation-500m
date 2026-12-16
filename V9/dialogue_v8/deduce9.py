"""Bounded propositional inference for named events.

Build-time only. Clauses are compiled into up to two disjunctions of signed
atoms. A split truth table tests all assignments to the distinct atoms; the
query always occupies bit zero. No negation by failure or guessed defaults.
"""
import graph
import witness

ROWS = 18
ATOMS = 16
WIDTH = 48
LIT = WIDTH + 1


def _scan(c,t,s):
    A,O,N = c.all,c.any,c.inv
    def word(text):
        return t.is_(*text.split())
    def before(text):
        return graph.lex(c,t,s.history[0],text.split())
    def after(text):
        return graph.lex(c,t,t.nextid,text.split())
    end = O(t.end,word('. ? ! ;'))
    def latch(on,reset=end):
        bit = c.bit()
        c.set(bit,A(N(reset),O(bit,on)))
        return bit
    def hold(on,value):
        v = c.reg(len(value))
        witness._write(c,v,on,value)
        return v

    # An initial conditional demands a boundary before its conclusion.
    # A trailing "if" reverses the implication, except after "only".
    keys = [c.reg(16) for _ in range(3)]
    populated = [O(*k) for k in keys]
    full = populated[0]
    first,second = c.reg(LIT),c.reg(LIT)
    p,q = O(*first[:16]),O(*second[:16])
    lead = A(N(p),N(full))
    intro = word('if whenever when unless provided')
    prefix = latch(A(lead,intro))
    unless = latch(word('unless'))
    iff = latch(O(word('iff'),s.event('if and only if')))
    rule = latch(O(intro,word('implies imply entails requires means iff')))
    # Stop at the first comma or implication connective. The optional
    # "then" following a comma does not start an empty atom.
    link = O(word('then implies imply means entails requires iff'),
             A(intro,N(lead)),A(prefix,t.is_(',')))
    split = latch(A(link,full))
    reverse = latch(A(intro,N(lead),N(before('only'))))
    exclusion = latch(A(word('but'),after('not')))
    joint = A(word('and or but xor'),N(A(word('and'),after('only'))),
              N(A(word('but'),after('not'))))
    cut = O(end,link,joint)
    left_pair = latch(A(joint,N(split)))
    right_pair = latch(A(joint,split))
    disj = latch(word('or xor'))
    exclusive = latch(O(word('xor'),s.event('but not both')))
    inverted = word('is are was were does did do will would can could must have has')
    inquiry = latch(A(inverted,N(full),O(lead,split)))
    asking = O(inquiry,t.is_('?'))
    helper = O(inverted,word('be been being should shall always necessarily also still indeed actually therefore'),
               word('then and but either true false that only the an iff'),
               A(word('it'),after('true false follow')),
               A(word('a'),N(t.capital),t.nextword,N(after('is then implies or and if'))),
               A(word('t'),before('don doesn didn isn aren wasn weren won can')),
               A(word('we'),after('conclude infer deduce')),
               word('conclude deduce infer follow'))
    deny = A(N(exclusion),O(word('not never false isn aren wasn weren doesn don didn cannot won'),s.event('can t')))
    polarity = c.bit()
    c.set(polarity,A(N(cut),c.xor(polarity,deny)))
    # Quantified, numeric, elliptical and comparative questions belong to
    # other circuits. Do not silently weaken an unsupported premise.
    veto = word('all some each every everyone everybody anyone someone something anything everything no nothing nobody whoever whatever somebody any none why what where how which who whose than except maybe probably possibly after before earlier later might between follows more less options following consistent contradictory contradiction inconsistent sometimes')
    invalid = latch(O(veto,t.number,word('+ * / = > < %'),A(full,p,q,cut,N(end)),
                      A(link,full,split),A(word(','),N(O(prefix,A(disj,after('but'))))),
                      A(intro,N(lead),prefix)))
    token = A(t.word,N(O(helper,deny,veto,intro,cut,exclusion)))
    root = c.pick(O(*t.root),t.root,t.id)
    # Normalize common third-person verb forms. Keep the first (nominal)
    # address intact so independent actors never collapse by suffix.
    lemma = c.pick(word('goes'),t.code('go'),root)
    term = c.pick(full,lemma,t.id)
    for i,k in enumerate(keys):
        take = A(token,N(populated[i]),populated[i-1] if i else 1)
        c.set(k,c.pick(cut,[0]*16,c.pick(take,term,k)))
    long = latch(A(token,populated[-1]))
    # Bind a subject pronoun only within one simple rule.
    proxy = A(p,N(q),O(*first[16:32]),graph.lex(c,t,keys[0],['he','she','it','they']))
    last = c.pick(proxy,first[:16],keys[0])+keys[1]+keys[2]+[polarity]
    for target,take in ((first,N(p)),(second,p)):
        c.set(target,c.pick(end,[0]*LIT,c.pick(A(cut,full,take),last,target)))
    # Normal form is x, optional y, optional z, in reading order.
    x = c.pick(p,first,last)
    y = c.pick(p,c.pick(q,second,last),[0]*LIT)
    z = c.pick(q,last,[0]*LIT)
    well = O(A(rule,split,p,c.eq(q,O(left_pair,right_pair)),N(A(q,O(unless,reverse,iff)))),
             A(N(rule),N(q),c.eq(p,left_pair)))
    eligible = A(end,full,well,N(invalid),N(long),O(N(exclusion),exclusive),N(A(rule,exclusive)))
    hypothetical = A(asking,rule,O(prefix,reverse),N(q),N(unless),N(iff))
    ask = A(eligible,asking,O(N(p),hypothetical))
    query = hold(ask,c.pick(A(hypothetical,prefix),y,x))
    # An assumption in a question is local to this turn.
    assumption = hold(ask,c.pick(hypothetical,c.pick(prefix,x,y),[0]*LIT))
    # A rule with a disjunctive premise, or a conjunctive conclusion,
    # expands to two binary clauses. Otherwise produce one clause.
    split_pair = A(q,c.eq(left_pair,disj))
    two = O(split_pair,iff,A(N(rule),p,N(disj)),exclusive)
    # after sign conversion, x v y [v z]. A reverse implication or
    # exclusive disjunction adds !x v !y. Separate units use x, y.
    def polar(lit,flag):
        return lit[:-1]+[c.xor(lit[-1],flag)]
    sx = polar(x,A(rule,N(reverse),N(unless)))
    sy = polar(y,A(rule,O(reverse,left_pair),N(unless)))
    units = A(N(rule),p,N(disj))
    # Shared endpoint of split pairs is z for two premises, x otherwise.
    fields = sx+sy+z+[rule,disj,two,units,split_pair,left_pair]
    push = A(eligible,N(asking))
    rows = [c.reg(len(fields)) for _ in range(ROWS)]
    for dst,src in zip(rows,[fields]+rows):
        c.keep.extend(dst)
        witness._write(c,dst,push,src)
    sticky = lambda x: witness._sticky(c,x)
    bad = sticky(O(A(end,O(full,p),N(eligible)),A(push,O(*rows[-1][:16]))))
    return rows,query,assumption,bad


def _compile_clauses(c,rows,query,assumption):
    """Assign distinct atom addresses, sharing equal triples of token IDs."""
    A,O,N = c.all,c.any,c.inv
    reps,addresses,distinct = [],[],[]
    def index(lit):
        words = [lit[k:k+16] for k in range(0,WIDTH,16)]
        live = O(*words[0])
        known = [A(unique,*(c.same(a,b) for a,b in zip(words,prev)))
                 for prev,unique in zip(reps,distinct)]
        fresh = A(live,N(O(*known)))
        rank = [1]+[c.ge(i,*distinct) for i in range(1,ATOMS+1)]
        own = [A(fresh,a,N(b)) for a,b in zip(rank,rank[1:])]
        addr = [O(bit,*(A(hit,old[i]) for hit,old in zip(known,addresses)))
                for i,bit in enumerate(own)]
        reps.append(words)
        addresses.append(own)
        distinct.append(fresh)
        return addr,lit[-1],O(*known[:1])

    index(query)
    clauses = []
    def emit(options):
        signs = []
        for k in range(ATOMS):
            pair = []
            for flip in (N,lambda v:v):
                pair.append(O(*(A(gate,ids[k],flip(sign)) for gate,(ids,sign,_) in options)))
            # An assignment chooses the positive literal if the atom is true.
            signs.append(pair[::-1])
        clauses.append(signs)

    emit([(1,index(assumption))])
    seen = []
    for r in rows:
        x,y,z = [index(r[i:i+LIT]) for i in range(0,LIT*3,LIT)]
        two,units,split_pair,left_pair = r[LIT*3+2:]
        seen.extend([x[-1],y[-1],z[-1]])
        emit([(1,x),(N(O(units,A(split_pair,left_pair))),y),(N(A(split_pair,N(left_pair))),z)])
        invert = A(two,N(units),N(split_pair))
        def flip(lit):
            a,b,d = lit
            return a,c.xor(b,invert),d
        emit([(A(two,N(units),N(A(split_pair,left_pair))),flip(x)),
              (A(two,N(A(split_pair,N(left_pair)))),flip(y)),(split_pair,z)])
    return clauses,distinct,O(*seen)


def _support(c,clauses,ready,distinct):
    """Factor assignment satisfaction over two disjoint halves of the atoms."""
    A,O,N = c.all,c.any,c.inv
    half = ATOMS//2
    def partial(offset,world):
        return [O(*(clause[offset+i][(world>>i)&1] for i in range(half))) for clause in clauses]
    # Empty clauses are padding. Give them a true value on the low side.
    with c.when(ready):
        absent = [N(O(*(v for pair in clause for v in pair))) for clause in clauses]
        low = [[O(empty,sat) for empty,sat in zip(absent,partial(0,i))] for i in range(1<<half)]
    groups = []
    start = 0
    for bits in range(0,half+1,4):
        limit = 1<<bits
        use = A(ready,c.ge(half+bits-3,*distinct)) if bits else ready
        worlds = [[],[]]
        with c.when(use):
            for j in range(start,limit):
                high = partial(half,j)
                for i,left in enumerate(low):
                    worlds[i&1].append(A(*(O(a,b) for a,b in zip(left,high))))
            answers = [O(*column) for column in worlds]
        groups.append([A(use,answer) for answer in answers])
        start = limit
    return [O(*column) for column in zip(*groups)]


def add(c,t,s,g):
    A,O,N = c.all,c.any,c.inv
    with c.phase('read'):
        rows,query,assumption,bad = _scan(c,t,s)
    trigger = A(O(*query[:16]),N(bad),O(*(O(*row[LIT*3:LIT*3+2]) for row in rows)))
    with c.when(trigger):
        clauses,distinct,seen = _compile_clauses(c,rows,query,assumption)
        fits = N(c.ge(ATOMS+1,*distinct))
    ready = A(trigger,seen,fits)
    zero,one = _support(c,clauses,ready,distinct)
    yes,no = c.mux(query[-1],zero,one),c.mux(query[-1],one,zero)
    result = c.pick(yes,c.pick(no,t.code('unknown'),t.code('yes')),
                     c.pick(no,t.code('no'),t.code('contradiction')))
    fired = g.act(ready,result)
    witness.line(c,A(fired,yes),'A consistent assignment satisfies the query.')
    witness.line(c,A(fired,no),'A consistent assignment falsifies the query.')
    witness.line(c,A(fired,N(yes),N(no)),'No assignment satisfies all the premises.')

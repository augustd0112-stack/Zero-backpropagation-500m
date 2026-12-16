"""Compile typed, possibly non-strict comparisons between opaque names.

Each assertion occupies two endpoint slots. Equal mentions link the slots
of different clauses. A path carries a weak lower bound, becoming strict if
any step is strict. The readout operates on the requested dimension only.
Nothing here runs in the inference process.
"""
import graph
import witness


EDGES = 48
ZERO = [0] * 16

# Positive comparison, inverse, positive/negative extremes and equality
# vocabulary. The first word doubles as the canonical dimension address.
AXES = (
    ('taller', 'shorter', 'tallest', 'shortest', 'tall short height'),
    ('older elder', 'younger', 'oldest eldest', 'youngest', 'old young age'),
    ('heavier', 'lighter', 'heaviest', 'lightest', 'heavy light weight'),
    ('faster quicker', 'slower', 'fastest quickest', 'slowest', 'fast quick slow speed'),
    ('larger bigger', 'smaller tinier', 'largest biggest', 'smallest tiniest', 'big large small size'),
    ('longer', 'briefer', 'longest', 'briefest', 'long length duration'),
    ('stronger', 'weaker', 'strongest', 'weakest', 'strong weak strength'),
    ('hotter warmer', 'cooler colder', 'hottest warmest', 'coldest coolest', 'hot cold warm cool temperature'),
    ('richer wealthier', 'poorer', 'richest wealthiest', 'poorest', 'rich wealthy poor wealth'),
    ('costlier pricier dearer', 'cheaper', 'costliest priciest', 'cheapest', 'expensive cheap costly price cost'),
    ('higher above', 'lower below beneath', 'highest topmost', 'lowest bottommost', 'high low elevation level'),
    ('wider broader', 'narrower', 'widest broadest', 'narrowest', 'wide broad narrow width'),
    ('thicker', 'thinner', 'thickest', 'thinnest', 'thick thin thickness'),
    ('deeper', 'shallower', 'deepest', 'shallowest', 'deep shallow depth'),
    ('brighter', 'dimmer', 'brightest', 'dimmest', 'bright dim brightness'),
    ('louder', 'quieter', 'loudest', 'quietest', 'loud quiet loudness'),
    ('before earlier precedes precede preceded', 'after later follows follow followed', 'first earliest', 'last latest', 'early late time'),
    ('left', 'right', 'leftmost', 'rightmost', ''),
    ('east', 'west', 'easternmost', 'westernmost', ''),
    ('north', 'south', 'northernmost', 'southernmost', ''),
    ('ahead', 'behind', 'frontmost', 'backmost', ''),
    ('better', 'worse', 'best', 'worst', 'good bad'),
    ('closer nearer', 'farther further', 'nearest closest', 'farthest furthest', 'near close far distance'),
    ('outranks outrank outranked', '', '', '', 'rank'),
)


def _read(c,t,s):
    A,O,N = c.all,c.any,c.inv
    def word(words):
        return t.is_(*words.split())
    def following(words):
        return graph.lex(c,t,t.nextid,words.split())
    def prior(words):
        return graph.lex(c,t,s.history[0],words.split())
    def put(dst,on,value):
        witness._write(c,dst,on,value)
    def recent(on,value):
        reg = c.reg(len(value))
        put(reg,on,value)
        return reg

    # A comma can also introduce a list of choices. Keep such lists inside
    # the current question, splitting coordinated assertions at boundaries.
    first,second = c.reg(16),c.reg(16)
    got,full = O(*first),O(*second)
    kind = c.reg(16)
    relation = O(*kind)
    asking,which = c.reg(2)
    join = A(word('and but while whereas ,'),full,relation,N(asking))
    stop = O(join,t.end,word('. ; ? ! :'))
    def latch(v):
        r = c.bit()
        c.set(r,A(N(stop),O(r,v)))
        return r
    occupied = latch(t.word)
    wh = word('who which what')
    intro = word('is are was were did does do will has have isn wasn didn doesn')
    inv = A(N(occupied),intro)
    c.set(asking,A(N(stop),O(asking,wh,inv,word('whether'))))
    c.set(which,A(N(stop),O(which,wh)))
    query = O(asking,word('?'))
    negative = latch(word('not no never isn wasn didn doesn'))
    lower = latch(s.event('at least'))
    upper = latch(s.event('at most'))
    same = latch(word('same equally equal identical'))
    parity = O(same,prior('as equally'))
    less = prior('less')
    morecost = A(word('more less'),prior('costs cost priced'))
    moremass = A(word('more less'),prior('weighs weigh weighed'))
    verbmass = A(word('weigh weighs weighed'),following('as the more less'))
    verbcost = A(word('cost costs'),following('as the more less'))
    codes,flips,ties,ends = [],[],[],[]
    for pos,neg,top,low,neutral in AXES:
        f,b = word(pos),word(neg)
        highest,lowest = word(top),word(low)
        # "Left" is also a common verb. Require a comparative complement.
        if pos == 'left':
            f,b = A(f,following('of than')),A(b,following('of than'))
        eq = A(word(neutral),parity)
        if pos == 'heavier':
            eq = O(eq,A(verbmass,N(following('more less'))))
            f,b = O(f,A(moremass,word('more'))),O(b,A(moremass,word('less')))
        if pos == 'costlier pricier dearer':
            eq = O(eq,A(verbcost,N(following('more less'))))
            f = O(f,A(morecost,word('more')),s.event('more costly/expensive'))
            b = O(b,A(morecost,word('less')),s.event('less costly/expensive'))
        end = O(highest,lowest)
        matched = O(f,b,end,eq)
        codes.append((matched,t.code(pos.split()[0])))
        flips.append(O(b,lowest,A(eq,word('short young light slow small weak cold cool poor cheap low narrow thin shallow dim quiet late bad far'))))
        ties.append(eq)
        ends.append(end)

    # Preserve the address of an unseen comparative. Repeated assertions
    # using it can participate in closure without adding lexical facts.
    known = O(*(flag for flag,_ in codes))
    unknown = A(t.word,following('than'),N(known),N(word('other rather more less different same')))
    addressed = O(known,unknown)
    code = c.pick(known,c.select(codes),t.id)
    reverse,tied,extreme = c.reg(3)
    c.set(kind,c.pick(stop,ZERO,c.pick(addressed,code,kind)))
    c.set(reverse,A(N(stop),c.mux(addressed,O(*flips,A(unknown,less)),reverse)))
    c.set(tied,A(N(stop),c.mux(addressed,O(*ties),tied)))
    c.set(extreme,A(N(stop),c.mux(addressed,O(*ends),extreme)))
    mismatch = A(addressed,relation,N(c.same(kind,code)))
    article = A(word('a'),N(t.capital),t.nextword,N(following('is was did does will has than or and')))
    suffix = A(graph.lex(c,t,s.history[0],graph.COLORS),
               word('ball box car jar cube block circle book bottle bag object pen hat house'))
    filler = word('the an than as to of in on at by from and but while whereas or between among all both either also still just much slightly far very even clearly certainly definitely necessarily really actually now then true that whether given assume assuming please tell me there one two them these those is are was were be been being has have had did do does will would can could no not never isn wasn didn doesn t either same equally identical equal least most more less sits sit sat stands stand stood located lies lie positioned happens happened happen occurs occurred occur came comes come arrived arrives arrive finished finishes finish ended ends end went goes go walked walks walk runs ran run travels traveled travel moves moved move got ranked ranks placed weighs weigh weighed costs cost')
    content = A(t.word,N(O(wh,addressed,article,suffix,filler)))
    c.set(first,c.pick(stop,ZERO,c.pick(A(content,N(got)),t.id,first)))
    c.set(second,c.pick(stop,ZERO,c.pick(A(content,got,N(full)),t.id,second)))
    rejected = latch(O(mismatch,A(full,content),t.number,
                       word('if unless immediately directly exactly next prior previous adjacent consecutive possibly maybe sometimes might could how where why because')))
    # "X is not greater than Y" is Y >= X. "X is not as great as Y"
    # is the strict reverse. An unconstrained equality stores both arcs.
    bounds = O(lower,upper)
    eq = A(tied,N(bounds),N(negative))
    weak = c.mux(tied,O(eq,A(bounds,N(negative))),negative)
    backward = c.xor(reverse,c.xor(negative,upper))
    valid = A(stop,relation,N(rejected),N(A(negative,same)))
    fact = A(valid,N(query),full,N(extreme))
    ask = A(valid,query,O(full,A(which,extreme,N(got))))
    a,b = c.pick(backward,second,first),c.pick(backward,first,second)
    statement = a+b+kind+[weak,eq]
    rows = [c.reg(len(statement)) for _ in range(EDGES)]
    for dst,src in zip(rows,[statement]+rows):
        c.keep.extend(dst)
        put(dst,fact,src)
    question = recent(ask,statement+[which,extreme,backward])
    overflow = witness._sticky(c,A(fact,O(*rows[-1][:16])))
    return rows,question,witness._sticky(c,fact),overflow


def _closure(c,names,active,rows):
    """Floyd-Warshall on ordered pairs of weak/strict support bits."""
    A,O = c.all,c.any
    n = len(names)
    weak = [[0]*n for _ in names]
    strict = [[0]*n for _ in names]
    for i in range(n):
        weak[i][i] = active[i]
        for j in range(i):
            same = A(active[i],active[j],c.same(names[i],names[j]))
            weak[i][j] = weak[j][i] = same
    for k,row in enumerate(rows):
        i = k*2
        weak[i][i+1] = active[i]
        weak[i+1][i] = O(weak[i+1][i],A(active[i],row[49]))
        strict[i][i+1] = A(active[i],c.inv(row[48]))
    for k in range(n):
        # Snapshot the pivot column and row. A strict cycle can then be
        # diagnosed without propagating arbitrary order on later updates.
        w = list(weak[k])
        d = list(strict[k])
        for i in range(n):
            if i == k: continue
            a,b = weak[i][k],strict[i][k]
            for j in range(n):
                if j == k: continue
                weak[i][j] = O(weak[i][j],A(a,w[j]))
                strict[i][j] = O(strict[i][j],A(b,w[j]),A(a,d[j]))
    return weak,strict


def add(c,t,s,g):
    A,O,N = c.all,c.any,c.inv
    with c.phase('read'):
        rows,q,local,overflow = _read(c,t,s)
    names = [row[p:p+16] for row in rows for p in (0,16)]
    subject,other,axis = q[:16],q[16:32],q[32:48]
    weak_q,equal_q,choice,extreme,reverse = q[48:]
    dims = [A(O(*r[:16]),c.same(axis,r[32:48])) for r in rows]
    active = [a for d in dims for a in (d,d)]
    left = [A(a,c.same(x,subject)) for x,a in zip(names,active)]
    right = [A(a,c.same(x,other)) for x,a in zip(names,active)]
    pair = O(*subject)
    safe = N(O(overflow,s.has('options','choices','following statements','immediately','directly','adjacent',
                              'how many','how much','how long','how far','which statement','which statements')))
    ready = A(O(*axis),safe,O(*dims),O(local,A(pair,O(*left,*right))))
    with c.when(ready):
        weak,strict = _closure(c,names,active,rows)
        def project(matrix,mask):
            return [O(*(A(hit,col) for hit,col in zip(mask,column))) for column in zip(*matrix)]
        def any_hit(mask,values):
            return O(*(A(hit,v) for hit,v in zip(mask,values)))
        from_subject = project(weak,left)
        from_other = project(weak,right)
        ab,ba = any_hit(right,from_subject),any_hit(left,from_other)
        gt = any_hit(right,project(strict,left))
        lt = any_hit(left,project(strict,right))
        yes = c.mux(equal_q,A(ab,ba),c.mux(weak_q,ab,gt))
        no = c.mux(equal_q,O(gt,lt),c.mux(weak_q,lt,ba))
        cycle = O(*(A(strict[i][i],O(from_subject[i],from_other[i])) for i in range(len(names))))
        answer = c.pick(cycle,t.code('contradiction'),
                 c.pick(yes,t.code('yes'),c.pick(no,t.code('no'),t.code('unknown'))))
        winner = c.pick(gt,subject,c.pick(lt,other,t.code('unknown')))
        # A name is a unique extremum iff it strictly dominates every
        # different active name. Repeated mentions vote for the same ID.
        peaks = []
        for i,x in enumerate(names):
            conditions = [O(N(a),c.same(x,y),c.mux(reverse,strict[j][i],strict[i][j]))
                          for j,(a,y) in enumerate(zip(active,names)) if i != j]
            peaks.append(A(active[i],N(strict[i][i]),*conditions))
        top = c.select(zip(graph.first(c,peaks),names))
        conflict = O(*(strict[i][i] for i in range(len(names))))
        to_subject = project(list(zip(*weak)),left)
        to_other = project(list(zip(*weak)),right)
        evidence = [A(a,O(A(from_subject[i],to_other[i+1]),A(from_other[i],to_subject[i+1]),
                          A(rows[i//2][49],O(A(from_subject[i+1],to_other[i]),A(from_other[i+1],to_subject[i])))))
                    for i,a in enumerate(active) if i%2==0]
    result = g.act(A(ready,pair,N(choice)),answer)
    picked = g.act(A(ready,pair,choice,N(equal_q),N(weak_q),N(cycle)),winner)
    g.act(A(ready,choice,extreme,N(pair),N(conflict),O(*top)),top)
    for row,used in zip(rows,evidence):
        witness.line(c,A(O(result,picked),used),row[:16],
                     c.pick(row[49],t.code('='),c.pick(row[48],t.code('>='),t.code('>'))),
                     row[16:32],'on the',axis,'axis.')

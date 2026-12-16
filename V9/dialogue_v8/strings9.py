"""A guarded sequence transducer. All matching and reindexing are compiled.

The vocabulary addresses are opaque. A colon separates the instruction from
its sequence, so an operand may itself be a word like 'reverse' or 'stop'.
An explicit follow-up acts on the last output. A separate snapshot supports
reset, one-step undo and non-destructive indexing.
"""
import graph
import witness

WIDTH=256
ZERO=[0]*16

def _scan(c,t,s):
    A,O,I=c.all,c.any,c.inv
    colon=t.is_(':')
    seen=witness._sticky(c,colon)
    double=witness._sticky(c,A(colon,seen))
    # Header length excludes commas and terminal punctuation. Everything
    # lexical after the colon belongs to the payload, never to the command.
    head=c.reg(9)
    c.set(head,c.pick(A(s.lex,I(seen)),[1]+head[:-1],head))
    filled=c.reg(WIDTH)
    take=A(s.lex,seen)
    c.set(filled,c.pick(take,[1]+filled[:-1],filled))
    overflow=witness._sticky(c,A(take,filled[-1]))
    words=[c.reg(16) for _ in filled]
    for i,r in enumerate(words):
        witness._write(c,r,A(take,I(filled[i]),filled[i-1] if i else 1),t.id)
    return seen,head,words,A(I(double),I(overflow),O(I(seen),filled[0]))

def _commands(c,t,s,head,source):
    A,O,I=c.all,c.any,c.inv
    grammar={
      'save':['words','word list','sequence','remember words','remember this list','remember these words','remember this sequence'],
      'show':['repeat them','repeat the words','show the list','show the sequence','repeat that sequence'],
      'reset':['restore original words','restore the original sequence','restore the original list','reset the list','original sequence'],
      'undo':['undo last edit','undo that edit','undo the last edit','undo last change'],
      'reverse':['reverse','reverse words','reverse the words','reverse the word order','reverse the order of these words','reverse these words','reverse them','reverse it','reverse the list','reverse the sequence'],
      'distinct':['deduplicate','deduplicate the list','remove duplicates','remove duplicate words','keep distinct words','remove duplicates from the list'],
      'collapse':['collapse repeats','remove consecutive duplicates','collapse consecutive duplicates'],
      'single':['keep unique words','keep only unique words','remove repeated words','keep words occurring once'],
      'repeated':['keep repeated words','keep only repeated words'],
      'frequency':['sort by frequency','sort words by frequency','order by frequency','sort by decreasing frequency'],
      'group':['group equal words','group identical words','group by first appearance','group words by first appearance'],
      'front':['move @ to front','move @ to the front','put @ first'],
      'back':['move @ to back','move @ to the back','put @ last'],
      'stride':['take every @ word','keep every @ word','every @ word'],
      'omit':['remove every @ word','drop every @ word'],
      'range':['words @ through @','words @ to @','keep positions @ through @','keep words @ through @'],
      'pairs':['swap pairs','swap adjacent words','reverse each pair'],
      'odd':['odd positions','keep odd positions','keep odd words','take odd positions'],
      'even':['even positions','keep even positions','keep even words','take even positions'],
      'before':['before @','words before @','keep words before @'],
      'after':['after @','words after @','keep words after @'],
      'drop':['remove @','delete @','remove every @','remove all @'],
      'replace':['replace @ with @','replace every @ with @','change @ to @'],
      'swap':['swap @ and @','exchange @ and @'],
      'between':['between @ and @','words between @ and @','keep words between @ and @'],
      'segment':['reverse between @ and @','reverse from @ to @'],
      'left':['rotate left','rotate left @','rotate left by @','rotate the list left by @'],
      'right':['rotate right','rotate right @','rotate right by @','rotate the list right by @'],
      'first':['first @ words','take first @','keep first @ words','keep the first @ words'],
      'last':['last @ words','take last @','keep last @ words','keep the last @ words'],
      'index':['word @','word number @','give me word @','what is word @','what is the @ word'],
      'count':['count words','count the words','how many words','how many words are there'],
      'occurs':['count @','count occurrences of @','how many times does @ occur'],
      'position':['position of @','first position of @','where is @ in the list'],
    }
    # Resolve lexical operators before wildcard forms such as 'remove @'.
    tests=[];params=[];ops=[]
    for op,frames in grammar.items():
        for frame in frames:
            parts=frame.split()
            valid=[head[len(parts)-1],I(head[len(parts)])]
            args=[]
            for j,p in enumerate(parts):
                if p=='@':args.append(s.plain[j])
                else:valid.append(c.same(s.plain[j],t.code(p)))
            if op=='save' or len(parts)==1 or frame in ('before @','after @','between @ and @'):
                valid.append(source)
            if op in ('show','undo','reset'):valid.append(I(source))
            tests.append(A(*valid))
            params.append((args+[ZERO,ZERO])[:2])
            ops.append(op)
    winners=graph.first(c,tests)
    mode={k:O(*(hit for hit,op in zip(winners,ops) if op==k)) for k in grammar}
    args=[c.select(zip(winners,col)) for col in zip(*params)]
    return mode,args

def _flat(words):return [v for row in words for v in row]

def _network(c,t,s,g,words,mode,arg1,arg2):
    A,O,I=c.all,c.any,c.inv
    M=WIDTH
    def k(*ops):return O(*(mode[x] for x in ops))
    def ge(v,n):return c.threshold([(v,1)],n)
    def eq(v,n):return A(ge(v,n),I(ge(v,n+1)))
    def difference(u,v,n):return c.threshold([(u,1),(v,-1)],n)
    def total(flags):return c.linear([(x,1) for x in flags])
    def read(v):return c.select([(eq(v,n),t.code(str(n))) for n in range(M+1)])
    alive=[O(*row) for row in words]
    size=total(alive)
    a=[A(on,c.same(row,arg1)) for on,row in zip(alive,words)]
    b=[A(on,c.same(row,arg2)) for on,row in zip(alive,words)]
    first_a=graph.first(c,a)
    # A span closes at the first matching end marker strictly after its start.
    prior=[O(*a[:i]) for i in range(M)]
    end=graph.first(c,[A(p,h) for p,h in zip(prior,b)])
    x=c.linear([(h,i+1) for i,h in enumerate(first_a)])
    y=c.linear([(h,i+1) for i,h in enumerate(end)])
    number='zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split()
    ordinal='zeroth first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth thirteenth fourteenth fifteenth sixteenth seventeenth eighteenth nineteenth twentieth'.split()
    numeric=[];upper=[]
    for n in range(M+1):
        lex=[str(n)]
        if n<len(number):lex.extend([number[n],ordinal[n]])
        numeric.append(graph.lex(c,t,arg1,lex))
        upper.append(graph.lex(c,t,arg2,lex))
    unit=A(k('left','right'),I(O(*arg1)))
    count=c.linear([(hit,n) for n,hit in enumerate(numeric)]+[(unit,1)])
    high=c.linear([(hit,n) for n,hit in enumerate(upper)])
    needs=k('index','first','last','range')
    spin=k('left','right')
    valid=A(O(I(needs),A(O(*numeric),difference(size,count,0))),
            O(I(spin),A(O(unit,*numeric),ge(size,1))),
            O(I(k('range')),A(difference(high,count,0),difference(size,high,0))),
            O(I(k('stride','omit','index','range')),ge(count,1)),O(I(k('before','after','position')),O(*a)),
            O(I(k('between','segment')),O(*end)))
    same=[[c.same(u,v) if i<j else 0 for j,v in enumerate(words)] for i,u in enumerate(words)]
    for i in range(M):
        same[i][i]=1
        for j in range(i):same[i][j]=same[j][i]
    # Occupied IDs are nonzero. Thus equality with empty padding never
    # inflates the frequency of an actual word.
    frequency=[total(row) for row in same]
    heads=[I(O(*row[:i])) for i,row in enumerate(same)]
    groups=[c.linear([(A(hit,head),j+1) for j,(hit,head) in enumerate(zip(row,heads))]) for row in same]
    higher=[[0]*M for _ in words]
    for i in range(M):
        for j in range(i):
            # Stable descending frequency order. Equal counts retain the
            # original order even when equal IDs are nonconsecutive.
            ahead=c.mux(k('group'),difference(groups[j],groups[i],1),difference(frequency[i],frequency[j],1))
            higher[i][j]=I(ahead)
            higher[j][i]=A(ahead,alive[i])
    selected=[];source=[];positions=[]
    # Subtract one full cycle for each positive multiple of the length
    # reached by the supplied rotation count. Every turn is exact.
    cycles=[c.threshold([(count,1),(size,-j)],0) for j in range(1,M+1)]
    shift=c.linear([(count,1)]+[(c.relu([(size,1),(f,M)],-M),-1) for f in cycles])
    delta=c.linear([(size,1),(count,-1)])
    tail=c.linear([(size,1),(shift,-1)])
    hits=total(a)
    for i,row in enumerate(words):
        j=i+1
        prefix=A(prior[i],ge(y,j+1))
        single=eq(frequency[i],1)
        multiple=O(*(numeric[d] for d in range(1,j+1) if j%d==0))
        erase=O(A(k('stride'),I(multiple)),A(k('omit'),multiple),
                A(k('range'),O(ge(count,j+1),I(ge(high,j)))),
                A(k('distinct'),I(heads[i])),A(k('collapse'),same[i][i-1] if i else 0),
                A(k('single'),I(single)),A(k('repeated'),single),A(k('drop'),a[i]),
                A(k('odd') if j%2==0 else k('even'),1),
                A(k('before'),I(ge(x,j+1))),A(k('after'),I(prior[i])),
                A(k('between'),I(prefix)),A(k('first'),I(ge(count,j))),
                A(k('last'),ge(delta,j)),A(k('index'),I(eq(count,j))))
        keep=A(alive[i],I(erase))
        selected.append(keep)
        token=c.pick(A(k('swap','replace'),a[i]),arg2,c.pick(A(k('swap'),b[i]),arg1,row))
        source.append(token)
        # Masking a bounded linear value v with h uses ReLU(v+M*h-M).
        # Destinations in each surviving permutation are pairwise distinct.
        def mask(bit,v):return c.relu([(v,1),(bit,M)],-M)
        def offset(*terms,bias=0):return c.linear(terms,bias)
        straight=total(selected)
        reverse=offset((size,1),bias=-i)
        left=offset((shift,-1),(mask(ge(shift,j),size),1),bias=j)
        right=offset((shift,1),(mask(I(ge(tail,j)),size),-1),bias=j)
        copies=total(a[:j])
        rest=offset((copies,-1),bias=j)
        front=offset((mask(a[i],copies),1),(mask(I(a[i]),rest),1),(mask(I(a[i]),hits),1))
        back=offset((mask(a[i],copies),1),(mask(a[i],size),1),(mask(a[i],hits),-1),(mask(I(a[i]),rest),1))
        rank=offset(*[(v,1) for v in higher[i]],bias=1)
        pair=offset((alive[j] if j<M else 0,1),bias=j) if j%2 else offset(bias=j-1)
        span=offset((x,1),(y,1),bias=-j)
        flip=A(k('segment'),ge(y,j),I(ge(x,j+1)))
        special=[(k('reverse'),reverse),(k('left'),left),(k('right'),right),
                 (k('front'),front),(k('back'),back),(k('frequency','group'),rank),(k('pairs'),pair),(flip,span)]
        regular=I(O(*(hit for hit,_ in special)))
        # Mask both the base and the individual terms. Inactive out-of-
        # range proposals (e.g. a span sum) must contribute exactly zero.
        positions.append(offset(*[(c.relu([(v,1),(h,2*M)],-2*M),1)
                                    for h,v in special+[(regular,straight)]]))
    permutation=[[A(flag,eq(pos,j+1)) for flag,pos in zip(selected,positions)] for j in range(M)]
    out=[c.select(zip(row,source)) for row in permutation]
    diagnostic=k('count','occurs','position')
    value=c.pick(k('count'),read(size),c.pick(k('occurs'),read(total(a)),read(x)))
    return valid,out,diagnostic,value

def add(c,t,s,g):
    A,O,I=c.all,c.any,c.inv
    with c.phase('read'):
        supplied,head,payload,clean=_scan(c,t,s)
    modes,(u,v)=_commands(c,t,s,head,supplied)
    active=c.state(1)
    original,stored,undo=[c.state(16*WIDTH) for _ in range(3)]
    def rows(bits):return [bits[i:i+16] for i in range(0,len(bits),16)]
    source=c.pick(supplied,_flat(payload),stored)
    chosen=c.pick(modes['undo'],undo,c.pick(modes['reset'],original,source))
    gate=A(clean,O(*modes.values()),O(supplied,active[0]))
    with c.when(gate):
        valid,out,diagnostic,value=_network(c,t,s,g,rows(chosen),modes,u,v)
    ready=A(gate,valid)
    report=g.act(A(ready,diagnostic),value)
    emit=g.act(A(ready,I(diagnostic)),c.pick(O(*out[0]),out[0],t.code('empty')),out[1:])
    # A question leaves the sequence intact. A newly supplied list starts
    # a new editing session and makes its source available to reset.
    accept=O(report,emit)
    # An unrelated turn ends the edit context; generic chat is unaffected.
    c.write(active,[accept])
    c.write(original,c.pick(A(accept,supplied),source,original))
    c.write(undo,c.pick(O(emit,A(report,supplied)),source,undo))
    c.write(stored,c.pick(emit,_flat(out),c.pick(A(report,supplied),source,stored)))
    witness.line(c,A(ready,diagnostic),'Sequence measurement',value)


"""Compiler for grounded, signed implications and quantified witnesses.

A slot is a clause, not a stored question. All recognition, binding, routing,
fixed-round logical propagation and proof selection become threshold rows.
An atom is identified by a word address and a sign. Both polarities may
be supported. Absence of one polarity never supplies its complement.
"""
from collections import namedtuple
import graph
import witness as ar

ROWS = 29
ROUNDS = 27
WORLDS = 27
PROBE_ROUNDS = 22
Z = [0]*16
EMPTY = Z+[0]
Clause = namedtuple('Clause','subject body head valid rule exists alternative choice rich paired')


def scan(c,t,s):
    A,O,N=c.all,c.any,c.inv
    def W(words): return t.is_(*words.split())
    def follows(words): return graph.lex(c,t,t.nextid,words.split())
    def before(words): return graph.lex(c,t,s.history[0],words.split())
    coordinated=A(W('and'),follows('all every each no some if whenever'))
    stop=O(t.end,W('. ; ! ?'),coordinated)
    def latch(trigger):
        p=c.bit()
        c.set(p,A(N(stop),O(trigger,p)))
        return p
    def sticky(trigger): return ar._sticky(c,trigger)
    def key(x): return x[:16]
    def occupied(x): return O(*key(x))
    def choose(flags,values,width=17):
        return c.select(zip(graph.first(c,flags),values),width)
    def match(x,y): return A(occupied(x),c.same(key(x),key(y)))

    # The normalizer drops function words but preserves a symbol A.
    # It also retains an uninflected address for unknown regular plurals.
    present=latch(t.word)
    lead=A(N(present),t.word)
    letter=A(t.capital,O(before('some all any every no are is if then only either or not'),follows('then or and implies imply if means entails true false')))
    article=O(W('the an'),A(W('a'),N(letter),t.nextword,
        N(follows('is are was were has can cannot will does do implies means requires or and then if must true false also never always')))
    )
    cop=W('is are was were isn aren wasn weren has have can cannot must could will should would does do did doesn don')
    # Bind a simple personal pronoun to the last unambiguous subject in
    # recent fact/question clauses. Generic rule owners never bind here.
    focus=c.reg(16)
    lease=c.reg(3)
    c.keep.extend(focus+lease)
    question=latch(A(lead,O(cop,W('who which why whether'))))
    who=latch(A(lead,W('who')))
    iff=latch(W('if whenever when provided unless'))
    only=latch(A(lead,W('only')))
    # With a trailing "if", the consequent appears first. A leading
    # "only" likewise reverses the direction of a category inclusion.
    suffix=latch(A(W('if'),present,N(before('only even know ask think tell'))))

    unless=latch(W('unless'))
    not_all=latch(O(s.event('not all'),s.event('not every')))
    nor=W('neither nor')
    then=W('then implies imply entails entail means mean')
    conjunction=W('and but')
    relative=W('that who which')
    quantified=W('all every each any everyone anyone everybody whatever whoever anything everything nothing nobody no someone someone some')
    broad=W('everyone everybody anyone anything everything whatever whoever nobody nothing')
    universal=latch(W('all every each everyone anyone everybody whatever whoever anything everything nothing nobody no'))
    unbound=latch(O(broad,W('something someone somebody')))
    negated=latch(W('no nothing nobody'))
    existence=latch(O(W('some'),A(W('any'),question),s.event('at least one'),s.event('there is'),s.event('there are'),s.event('not all'),s.event('not every')))
    condition=latch(then)
    generic=latch(A(iff,W('something someone somebody one it they he she')))
    denied=O(W('not never cannot isn aren doesn don wasn weren'),s.event("can t"),s.event("won t"))
    definite=latch(W('implies imply means mean entails entail'))
    reserved=W('also necessarily true false always ever indeed already really definitely therefore necessarily then still actually now both either neither either too exactly certainly usually generally please that who which when whenever if only as must be being been eventually too hence thus possible follow conclude deduce derive infer implies imply means mean entails entail anything somebody someone something something everyone anyone everything everybody whatever whoever one sometimes no nothing nobody they he she it we you i them him her themselves itself there such can in given whether assume assuming suppose supposing')
    # Keep "it is true that ..." and generic carriers out of the keys.
    generics=A(O(iff,only,unbound,universal,existence),W('things thing'),
               N(before('all some every no an a the any if whenever')))
    typed_subject=latch(A(iff,before('a an'),t.word))
    badword=O(t.number,W('than before after above below next instead between from where what how whom my your our their during prior previous previously earlier actually unless except probably sometimes might maybe possibly iffy first last around more less opposite about options following right left north south west east thereupon contradiction inconsistent consistent contradict conflict incompatible correct incorrect years year better worse farther precedes follows under over smaller bigger heavier taller older younger older faster lying truth lie lies liar said says tells says claims turn turns initially finally to compared behind front near alongside along'))
    ignore=O(article,cop,conjunction,relative,quantified,reserved,denied,generics,nor,W('or each and then of unless provided necessarily follows deducible inferred'),
             A(W('t'),before('isn aren wasn weren doesn don won can')),A(W('least at'),O(before('at'),follows('least'))))
    pronoun=A(W('he she they it'),O(*lease),N(O(iff,universal,unbound,existence)),
              N(follows('true false follow possible')),N(s.event('it is true')))
    token=A(t.word,O(pronoun,N(ignore)),N(badword))
    no_content=N(token)
    seen=c.reg(7)
    c.set(seen,c.pick(stop,[0]*len(seen),c.pick(token,[1]+seen[:-1],seen)))
    blank=N(seen[0])
    one=A(seen[0],N(seen[1]))
    invalid=latch(O(A(badword,N(W('unless'))),A(token,seen[-1])))
    neg=c.bit()
    c.set(neg,A(N(stop),no_content,c.xor(neg,O(nor,A(denied,N(follows('all every')))))))
    # The first copula following an explicit subject marks a named
    # conditional. A second copula or a comma can mark its conclusion.
    helper=latch(A(cop,O(unbound,iff)))
    intermediate=A(O(relative,before('who that which')),universal)
    split_word=O(then,A(W('if'),seen[0]),A(iff,t.is_(',')),
                 A(iff,helper,cop,seen[0],before('he she they it')),
                 A(N(iff),cop,seen[0],N(intermediate),O(N(unbound),helper)))
    after=latch(split_word)
    named=latch(A(iff,one,N(after),cop,N(generic),N(unbound),N(typed_subject)))
    plural=latch(A(W('are'),one,N(iff),N(condition)))
    pred=latch(cop)
    joined=latch(conjunction)
    or_left=latch(A(W('or'),N(after)))
    or_right=latch(A(W('or'),after))
    connective=latch(W('and or but both either'))
    misleading=latch(A(lead,W('why')))
    mode=A(O(question,t.is_('?')),N(misleading))
    root=getattr(t,'root',Z)
    irregular=graph.lemma(c,t,t.id)
    stem=c.pick(c.same(irregular,t.id),c.pick(O(*root),root,t.id),irregular)

    # The input's regular-plural channel deliberately leaves -us and
    # -is endings intact. A small character-addressed cache can recover
    # those alternations for invented nouns. Only bridge a plural class
    # form and a singular form with exactly the same short spelling.
    if hasattr(t,'letters'):
        chars=t.letters
        singular=[]
        plural_s=[]
        for j in range(1,10):
            within=O(c.match(chars[j],9),c.match(chars[j],21),int(j==1))
            singular.append(A(within,O(*chars[j]),N(O(*chars[j+1]))))
            plural_s.append(A(within,c.match(chars[j+1],19),N(O(*chars[j+2]))))
        possible=A(token,N(t.unrepresentable),N(O(*root)),c.same(t.id,irregular))
        plural_token=A(possible,O(*plural_s),O(universal,existence,plural,question,follows('are')))
        singular_token=A(possible,O(*singular))
        accepted=O(singular_token,plural_token)
        canonical=[b for ch in chars[:2] for b in ch]
        for i in range(2,10):
            canonical.extend(A(b,N(plural_s[i-2])) for b in chars[i])
        aliases=[c.reg(66) for _ in range(10)]
        matches=graph.first(c,[A(O(*r[:16]),c.same(r[16:],canonical)) for r in aliases])
        bound=O(*matches)
        stem=c.pick(A(accepted,bound),c.select(zip(matches,[r[:16] for r in aliases])),stem)
        for dst,src in zip(aliases,[stem+canonical]+aliases):
            c.keep.extend(dst)
            ar._write(c,dst,A(accepted,N(bound)),src)

    # Capture at most seven normalized content words. Each word carries
    # its scoped polarity, position relative to the connective and raw ID.
    fields=[]
    for i,en in enumerate(seen):
        addr=A(token,N(en),seen[i-1] if i else 1)
        row=c.reg(34)
        ar._write(c,row,addr,c.pick(pronoun,focus,stem)+[neg,after]+c.pick(pronoun,focus,t.id))
        fields.append(row)
    symbols=[r[:17] for r in fields]
    first=symbols[0]
    def countmask(flags,n):
        return A(c.ge(n,*flags),N(c.ge(n+1,*flags)))
    # Exclude repeated copies of a conditional subject before packing
    # premises and conclusions into thermometer-addressed registers.
    active=[A(p,N(A(named,match(first,x)))) for x,p in zip(symbols,seen)]
    explicit=O(*(A(p,r[17]) for p,r in zip(active,fields)))
    # An inverted, quantified query without a conjunction takes the
    # final property as its predicate (Are any small birds noisy?).
    tail=A(mode,O(universal,existence),N(connective))
    membership=[c.mux(explicit,r[17],c.mux(tail,N(seen[i+1]) if i+1<len(seen) else 1,int(i>0)))
                for i,r in enumerate(fields)]
    left=[A(p,N(u)) for p,u in zip(active,membership)]
    right=[A(p,u) for p,u in zip(active,membership)]
    def slot(flags,n):
        hits=[A(p,countmask(flags[:i],n)) for i,p in enumerate(flags)]
        return choose(hits,symbols)
    reverse=A(O(only,suffix),countmask(left,1),countmask(right,1))
    left,right=c.pick(reverse,right,left),c.pick(reverse,left,right)
    p0,p1,p2=[slot(left,i) for i in range(3)]
    h0,h1=[slot(right,i) for i in range(2)]
    # "Unless A, B" is the clause A or B. This applies only to
    # unary antecedents. Unrecognized structures defer to the base.
    p0=key(p0)+[c.xor(p0[16],unless)]
    # A subjectless propositional atom has a shared neutral referent.
    # Conditions without an explicit subject apply to every referent.
    single=A(one,N(iff),N(universal),N(existence))
    rule=A(N(existence),O(iff,only,universal,definite,A(plural,N(joined),N(mode)),A(unbound,N(mode))))
    propositional=A(N(rule),N(existence),N(pred),or_left,countmask(active,2))
    # Class questions with "Are any ..." use separate existential
    # witnesses. A no-quantifier negates the outcome of each rule.
    actor=c.pick(O(single,propositional),t.code('proposition'),c.pick(O(A(rule,N(named)),existence),Z,key(first)))
    sign_flip=O(negated,not_all,latch(W('false')))
    head0=c.pick(O(single,propositional),first,h0)
    h1=c.pick(propositional,symbols[1],h1)
    head0=key(head0)+[c.xor(head0[16],sign_flip)]
    head1=key(h1)+[c.xor(h1[16],sign_flip)]
    # Repeated proposition connectors are distinct from a statement
    # about an individual who has two properties.
    subj2=A(N(rule),N(existence),N(mode),joined,countmask(left,2),countmask(right,1),N(or_left))
    valid=A(stop,N(misleading),N(invalid),seen[0],N(c.ge(4,*left)),N(c.ge(3,*right)),
            O(N(unless),countmask(left,1)),
            O(single,propositional,A(O(pred,iff,definite,universal,existence,unbound),O(*left),O(*right),N(A(iff,N(explicit))))),
            O(rule,existence,subj2,single,countmask(left,1)),
            N(A(or_left,N(rule),N(existence),N(propositional))),N(A(or_right,N(occupied(h1)))))
    alt=A(rule,or_left)
    choice=O(or_right,propositional,A(mode,or_left))
    rich=O(iff,existence,universal,definite,unbound,connective,plural)
    # Assertion slots store subject, three signed premises and two
    # signed outcomes. No prompt or answer strings are stored.
    row=actor+p0+p1+p2+head0+head1+[1,rule,existence,alt,choice,rich,subj2]
    put=A(valid,N(mode))
    asked=A(valid,mode)
    bind=A(valid,N(O(rule,existence,single,subj2,propositional,who)),occupied(actor))
    c.set(focus,c.pick(bind,actor,focus))
    c.set(lease,c.pick(bind,[1]*len(lease),c.pick(t.end,lease[1:]+[0],lease)))
    queue=[c.reg(len(row)) for _ in range(ROWS)]
    for dst,src in zip(queue,[row]+queue):
        c.keep.extend(dst)
        ar._write(c,dst,put,src)
    query=c.reg(len(row))
    ar._write(c,query,asked,row)
    what=c.bit()
    ar._write(c,[what],asked,[who])
    # A separate display channel remembers original spelling of the
    # first name in each premise for identity questions.
    raw=[c.reg(16) for _ in queue]
    for dst,src in zip(raw,[fields[0][-16:]]+raw):
        c.keep.extend(dst)
        ar._write(c,dst,put,src)
    local=sticky(put)
    block=sticky(O(t.number,t.is_('+','*','/','%','=','>','<')))
    def unpack(r):
        terms=[r[i:i+17] for i in range(16,16+85,17)]
        return Clause(r[:16],terms[:3],terms[3:],*r[101:])
    return [unpack(r) for r in queue],unpack(query),raw,what,local,block


def add(c,t,s,g):
    A,O,N=c.all,c.any,c.inv
    with c.phase('read'):
        rows,q,spelling,who,local,blocked=scan(c,t,s)
    def live(x): return O(*x[:16])
    def eq(x,y): return A(live(x),c.same(x[:16],y[:16]))
    def polar(x,flip):return x[:16]+[c.xor(x[16],flip)]
    def and_some(bits,mask):
        return A(*(O(N(m),b) for b,m in zip(bits,mask)))
    def or_some(bits,mask):
        return O(*(A(m,b) for b,m in zip(bits,mask)))
    def read_any(bits,hits):
        return O(*(A(b,h) for b,h in zip(bits,hits)))
    def has(*phrases):return s.has(*phrases)
    # In an immediate elliptical follow-up, hold the tested property
    # constant while selecting a new known subject. Require an ordinary
    # person, a short turn and a successful preceding logic question.
    prior=c.state(34)
    repeat=c.state(1)
    scoped=A(s.start('what about','how about','and what about','and'),N(s.count[4]))
    named_later=[]
    for r in rows:
        occurrence=O(*(eq(r.subject,w) for w in s.plain[:4]))
        named_later.append(A(r.valid,N(r.rule),N(r.exists),occurrence))
    new_actor=c.select(zip(graph.first(c,named_later),[r.subject for r in rows]))
    inherit=A(scoped,repeat[0],live(new_actor))
    q=Clause(c.pick(inherit,new_actor,q.subject),
             [c.pick(inherit,new_actor+[0],q.body[0])]+[c.pick(inherit,EMPTY,y) for y in q.body[1:]],
             [c.pick(inherit,prior[i*17:i*17+17],y) for i,y in enumerate(q.head)],
             O(inherit,q.valid),A(N(inherit),q.rule),A(N(inherit),q.exists),q.alternative,q.choice,q.rich,q.paired)
    # For an implication A and B -> D, store the three literals
    # (!A,!B,D). Unit propagation produces one of them if all others
    # are contradicted. Changing and to or splits this into (!A,D)
    # and (!B,D), and changing D to D or E makes a longer clause.
    terms=[]
    presence=[]
    for r in rows:
        terms.extend([polar(x,r.rule) for x in r.body]+r.head)
        presence.append(([live(x) for x in r.body],[live(x) for x in r.head]))
    assumption=len(terms)
    terms.extend(q.body)
    terms.extend([q.head[0],polar(q.head[0],1)])
    n=len(terms)
    # Shared pairwise address comparators. The same incidence matrix is
    # reused at every depth and for each independent witness world.
    opposite=[[0]*n for _ in terms]
    for i,x in enumerate(terms):
        for j in range(i):
            y=terms[j]
            match=eq(x,y)
            opposite[i][j]=opposite[j][i]=A(match,c.xor(x[16],y[16]))
    # Each query requests the truth of a signed literal and the truth
    # of its opposite independently. A conjunction is refuted by one
    # counterexample, while a disjunction requires two refutations.
    targets=q.body+q.head
    matches=[[],[]]
    for x in targets:
        aligned=[eq(x,y) for y in terms]
        same=[c.eq(x[16],y[16]) for y in terms]
        matches[0].append([A(m,b) for m,b in zip(aligned,same)])
        matches[1].append([A(m,N(b)) for m,b in zip(aligned,same)])
    body_used=[live(x) for x in q.body]
    head_used=[live(x) for x in q.head]
    def truth(sent):
        pos,neg=[[read_any(sent,row) for row in m] for m in matches]
        antecedent=and_some(pos[:3],body_used)
        supports=c.mux(q.choice,or_some(pos[3:],head_used),and_some(pos[3:],head_used))
        denies=c.mux(q.choice,and_some(neg[3:],head_used),or_some(neg[3:],head_used))
        return antecedent,supports,denies
    actor=q.subject
    def identifies(r,x):
        return O(eq(r.subject,x),A(r.paired,eq(r.body[1],x)))
    ordinary=[A(r.valid,N(r.rule),N(r.exists)) for r in rows]
    named=O(*(A(f,identifies(r,actor)) for f,r in zip(ordinary,rows)))
    classkey=O(*(A(r.valid,r.rule,N(live(r.subject)),O(*(eq(actor,v) for v in r.body+r.head))) for r in rows))
    assumption_query=O(q.rule,q.exists,A(classkey,N(named)))
    def solve(actor,assume,witness,keep=False,probe=None):
        # Explicit existential witnesses do not share their properties.
        # An implication has no truth value for an unrelated named actor.
        cond=[]
        fact=[]
        exist=[]
        sent=[]
        for i,r in enumerate(rows):
            specific=live(r.subject)
            cond.append(A(r.valid,r.rule,O(N(specific),A(N(assume),eq(actor,r.subject)))))
            individual=A(N(assume),ordinary[i],identifies(r,actor))
            particular=A(r.valid,r.exists,witness[i])
            fact.append(O(individual,particular))
            exist.append(particular)
            b,d=presence[i]
            sent+=[A(particular,l) for l in b]+[A(fact[-1],N(r.choice),l) for l in d]
        sent.extend(A(assume,l) for l in body_used)
        # Two extra hypothesis rails implement bounded refutation. They
        # are live in separate worlds, and never enter saved story facts.
        sent.extend([int(probe==0),int(probe==1)])
        start=list(sent)
        waves=[]
        for step in range(ROUNDS if probe is None else PROBE_ROUNDS):
            satisfied=[read_any(sent,e) for e in opposite[:assumption]]
            new=[]
            for i,r in enumerate(rows):
                guards,heads=presence[i]
                demands=satisfied[5*i:5*i+3]
                rejects=satisfied[5*i+3:5*i+5]
                atomic=c.mux(r.alternative,or_some(demands,guards),and_some(demands,guards))
                forward=O(A(cond[i],atomic),fact[i])
                back=A(cond[i],c.mux(r.choice,and_some(rejects,heads),or_some(rejects,heads)))
                for j in range(3):
                    enough=O(r.alternative,
                        A(*(O(N(guards[k]),demands[k]) for k in range(3) if k!=j)))
                    new.append(O(sent[5*i+j],A(guards[j],back,enough)))
                for j in range(2):
                    allowed=O(N(r.choice),rejects[1-j])
                    new.append(O(sent[5*i+3+j],A(heads[j],forward,allowed)))
            new+=sent[assumption:]
            if keep:
                waves.append([A(v,N(old)) for v,old in zip(new,sent)])
            sent=new
        contradictory=O(*(A(sent[i],read_any(sent[:i],opposite[i][:i])) for i in range(1,n)))
        pre,pos,neg=truth(sent)
        return pre,pos,neg,contradictory,start,waves,sent

    required,yes,no,conflict,givens,waves,sent=solve(actor,assumption_query,[0]*ROWS,True)
    # If neither sign follows directly, check whether one possible
    # value of a single literal yields an inconsistent closure. Do not
    # use this escape hatch in a world already known to conflict.
    clash_pos,clash_neg=[solve(actor,assumption_query,[0]*ROWS,probe=b)[3] for b in (0,1)]
    probe=A(N(O(yes,no,conflict,q.exists,live(q.head[1]))),live(q.head[0]),c.xor(clash_pos,clash_neg))
    yes,no=O(yes,A(probe,clash_neg)),O(no,A(probe,clash_pos))
    # Deduplicate the same person across sentences, but assign a private
    # address to every existential. Reusing them can create false proofs.
    choices=[]
    for i,r in enumerate(rows):
        for pair in (False,True):
            addr=r.body[1][:16] if pair else r.subject
            typed=r.body[1][:16] if pair else spelling[i]
            fresh=A(live(addr),N(O(*(A(valid,eq(name,addr)) for valid,name,_,_ in choices))))
            normal=A(ordinary[i],r.paired if pair else 1,fresh)
            some=A(r.valid,r.exists,int(not pair))
            valid=O(normal,some)
            choices.append((valid,addr,c.pick(some,Z,typed),[some if i==k else 0 for k in range(ROWS)]))
    selectors=[]
    available=[x[0] for x in choices]
    for _ in range(WORLDS):
        bits=graph.first(c,available)
        selectors.append(bits)
        available=[A(v,N(b)) for v,b in zip(available,bits)]
    overflow=O(*available)
    support=[]
    counter=[]
    inconsistent=[]
    persons=[]
    names=[]
    for pick in selectors:
        x=c.select(zip(pick,[entry[1] for entry in choices]))
        ids=c.select(zip(pick,[entry[2] for entry in choices]))
        e=c.select(zip(pick,[entry[3] for entry in choices]),ROWS)
        active=O(*pick)
        with c.when(active):
            pre,pos,neg,bad,*_=solve(x,0,e)
        support.append(A(active,pre,pos))
        counter.append(A(active,pre,neg))
        inconsistent.append(A(active,bad))
        persons.append(A(active,pos,N(neg),live(ids)))
        names.append(ids)
    refutation=O(*counter)
    some=O(*support)
    disputed=O(*inconsistent)
    proven=c.mux(q.exists,some,yes)
    refuted=O(no,A(q.rule,refutation))
    both=A(proven,refuted)
    consistent=has('is this consistent','are these consistent','is that consistent','are they consistent',
                   'are these statements consistent','are the statements consistent','are these facts consistent',
                   'can all of these be true','can all of these statements be true','can all these statements be true','can these statements all be true','are the premises consistent')
    clashes=has('is this contradictory','is there a contradiction','is this a contradiction','do these contradict',
        'are these contradictory','are these statements contradictory','are these facts contradictory',
        'does this contradict','are these inconsistent','is this inconsistent','is there any contradiction')
    context=O(*(A(r.valid,r.rich) for r in rows))
    multi=c.ge(2,*(r.valid for r in rows))
    anyrule=O(*(A(r.valid,r.rule) for r in rows))
    named_context=O(*(A(r.valid,r.rule,eq(r.subject,actor)) for r in rows))
    safe=A(N(blocked),N(has('where','whose','how many','how much','what number','how long','why','show why','explain why',
        'how do you know','how do we know','following statements','options','choose one','select the','which answer','at what time',
        'lying','tells the truth','told the truth','what color','what colour','who owns','in the box','who is the owner','where is')))
    # Do not intercept unrestricted conversation or relational tasks. The
    # older network receives the query unless a scoped proof is relevant.
    ask=A(safe,q.valid,N(who),live(q.head[0]),
          O(A(context,O(named,q.rule,q.exists,classkey,named_context,A(local,anyrule))),
            A(named,both),A(named,live(q.head[1]))))
    verdict=c.pick(both,t.code('contradiction'),
            c.pick(proven,t.code('yes'),c.pick(refuted,t.code('no'),t.code('unknown'))))
    active=A(safe,multi,O(consistent,clashes))
    resolved=c.pick(A(overflow,N(disputed)),t.code('unknown'),
               c.pick(c.eq(disputed,clashes),t.code('yes'),t.code('no')))
    check=g.act(active,resolved)
    unique=A(O(*persons),N(c.ge(2,*persons)))
    identity=A(safe,q.valid,who,context,anyrule,N(overflow),unique,live(q.head[0]))
    g.act(identity,c.select(zip(persons,names)))
    show=g.act(ask,verdict)
    c.write(repeat,[A(show,N(q.exists),N(q.rule),N(q.choice),named)])
    c.write(prior,c.pick(show,q.head[0]+q.head[1],[0]*34))
    # Report only active literals in a query world. Traces describe
    # supported signs in each wave, not a proof of a unique interpretation.
    explain=A(show,N(q.exists),O(yes,no))
    def lit(term):
        return [c.pick(term[16],t.code('not'),Z),term[:16]]
    for i,term in enumerate(terms):
        if i<assumption:
            ar.line(c,A(explain,givens[i]),'Given',actor,*lit(term))
        else:
            ar.line(c,A(explain,givens[i]),'Assume',*lit(term))
    for step,fired in enumerate(waves,1):
        # Only the first occurrence of a derived literal is relevant.
        for i,p in enumerate(fired[:assumption]):
            ar.line(c,A(explain,p),f'Round {step}',*lit(terms[i]))
    ar.line(c,A(explain,probe),'In a separate world, assuming',*lit(polar(q.head[0],clash_neg)),'gives conflicting signs.')
    ar.line(c,A(show,q.exists,some),'A common witness satisfies the requested properties.')
    ar.line(c,A(show,q.rule,refutation),'A witness contradicts the universal claim.')
    ar.line(c,A(check,disputed),'Opposite signs reached the same property for one witness.')


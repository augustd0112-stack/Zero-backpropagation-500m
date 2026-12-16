"""Persistent relation registers and directed path circuits for V9.
All Python below emits coefficients at compile time. No query is evaluated here.
"""
import graph
import witness

NFACT=176
DEPTH=10
ZERO=[0]*16
# Relations are attached to their first argument: mother(Mia, Isa).
KIN={
 'parent':'mother father parent', 'child':'daughter son child',
 'grandparent':'grandmother grandfather grandparent',
 'grandchild':'granddaughter grandson grandchild',
 'sibling':'sister brother sibling','spouse':'wife husband spouse',
 'aunt':'aunt uncle','niece':'niece nephew','cousin':'cousin',
 'ancestor':'ancestor','descendant':'descendant'}
FEMALE='mother daughter grandmother granddaughter sister wife aunt niece'
MALE='father son grandfather grandson brother husband uncle nephew'
VERBS={
 'likes':'likes like enjoys enjoy', 'loves':'loves love adores adore',
 'dislikes':'dislikes dislike hates hate', 'owns':'owns own owned',
 'plays':'plays play played','speaks':'speaks speak spoke',
 'reads':'reads read','uses':'uses use','eats':'eat eats ate',
 'wears':'wears wear wore','wants':'wants want','studies':'study studies',
 'lives':'lives live lived moved moves move resides reside located',
 'works':'works work worked','teaches':'teaches teach taught',
 'visits':'visits visit visited','drives':'drive drives drove',
 'makes':'makes make made','knows':'knows know knew','needs':'need needs',
 'prefers':'prefers prefer','collects':'collect collects',
 'carries':'carries carry','watches':'watch watches','sings':'sing sings',
 'writes':'write writes wrote','has':'has have had','can':'can cannot'}
SINGLE='lives works drives prefers wears husband wife'
def _read(c,t,s,returned):
    A,O,I=c.all,c.any,c.inv
    def w(b):return t.is_(*b.split())
    def prev(b):return graph.lex(c,t,s.history[0],b.split())
    def persistent(n):
        r=c.reg(n)
        c.keep.extend(r)
        return r
    x,y,rel=(c.reg(16) for _ in range(3))
    focus,last,asked=(persistent(16) for _ in range(3))
    first,full,known=O(*x),O(*y),O(*rel)
    stop=O(w('. ! ; ?'),t.end,A(full,w('and but ,')))
    def seen(signal):
        r=c.bit()
        c.set(r,A(I(stop),O(r,signal)))
        return r
    # A prior response can bind the subject at the start of this turn.
    referent=c.pick(A(O(*returned),I(witness._sticky(c,stop))),returned,focus)
    started=seen(t.word)
    who=seen(w('who whom whose'))
    what=seen(w('what which where'))
    where=seen(w('where city'))
    aux=seen(w('do does did'))
    cop=w('is are was were am')
    yesno=seen(A(I(started),w('is are was were did do does has have can')))
    ask=O(who,what,yesno,w('?'),seen(w('how')))
    actual=seen(w('actually instead correction now rather changed'))
    prior=seen(w('previously before originally formerly earlier prior previous'))
    neg=seen(w('not never no doesn didn isn cannot'))
    allclass=seen(w('all every each'))
    pred=seen(cop)
    poss=A(w('s'),I(t.capital))
    tick=seen(O(A(poss,I(full)),A(w('my his her their its'),I(first))))
    relation=seen(w('related relationship relation'))
    domain=O(*(w(words) for words in KIN.values()))
    aliases={'mother':'mom mum mommy','father':'dad daddy','grandmother':'grandma granny','grandfather':'grandpa granddad','spouse':'married spouses','sibling':'siblings'}
    named=[(w(words),t.code(label)) for label,words in aliases.items()]
    alias=O(*(a for a,_ in named))
    kin=O(domain,alias)
    verb=[(w(words),t.code(label)) for label,words in VERBS.items()]
    verbhit=O(*(a for a,_ in verb))
    attribute=A(prev('favorite favourite'),t.word,I(kin))
    # Open vocabulary for regular transitive predicates. The shared
    # morphology channel supplies the potential singular address.
    novel=A(t.word,I(full),I(known),I(pred),I(O(verbhit,kin,attribute)),
            I(w('i my him them he she his her its their the a an at in on or and of from about currently really only very actually still not never now before after where which does do did is are was were how many favorite favourite what whose who city sister mother')),
            O(A(first,O(O(*t.root),aux,allclass)),A(who,O(*t.root))))
    spec=O(verbhit,kin,attribute,novel)
    key=c.pick(alias,c.select(named),c.pick(verbhit,c.select(verb),t.id))
    key=c.pick(A(novel,O(*t.root)),t.root,key)
    c.set(rel,c.pick(stop,ZERO,c.pick(spec,key,rel)))
    has=seen(w('has have had'))
    backwards=seen(A(kin,O(tick,has)))
    noted=seen(kin)
    # Unknown words keep their original session IDs. Singularize only
    # universal class names, never opaque personal names or locations.
    pron=w('he she they it him them his her their its')
    speaker=w('me i my myself')
    personal=seen(speaker)
    other=w('you we us your our if except unless either both several could might would should will must howmany why because')
    article=O(w('the an'),A(w('a'),I(t.capital)))
    skip=w('all every each who which whom what where whose how does do did was were is are am about to of in at on from with as named called also just still only currently here now before prior previously formerly originally previous earlier then lately these days really very always anymore never actually instead correction rather changed favorite favourite related relationship relation between no not any doesn didn isn t')
    content=A(t.word,I(O(spec,article,skip,poss,other,w('and'),A(what,w('city')))))
    value=c.pick(speaker,t.code('you'),c.pick(pron,referent,c.pick(A(allclass,O(*t.root),O(I(first),A(pred,I(known)))),t.root,t.id)))
    c.set(x,c.pick(stop,ZERO,c.pick(A(content,I(first)),value,x)))
    c.set(y,c.pick(stop,ZERO,c.pick(A(content,first,I(full)),value,y)))
    block=seen(O(other,t.number,A(content,full),A(kin,noted),A(content,pron,I(O(*referent))),w('or many much long far more less than')))
    shorthand=seen(w('about'))
    implicit=A(actual,first,I(full),I(known),O(*last),O(*focus))
    prevrel=A(ask,shorthand,I(known),I(pred),O(*asked))
    defined=O(known,implicit,prevrel,relation,pred)
    valid=A(stop,defined,I(block),first,O(I(personal),noted,relation))
    fact=A(valid,I(ask),O(full,implicit),I(relation))
    locate=A(where,pred,I(known),I(full))
    lookup=A(valid,ask,O(full,known,prevrel,relation,locate))
    axis=c.pick(implicit,last,c.pick(prevrel,asked,c.pick(known,rel,c.pick(locate,t.code('lives'),t.code('is')))))
    subj=c.pick(implicit,focus,c.pick(A(backwards,full),y,x))
    obj=c.pick(implicit,x,c.pick(A(backwards,full),x,y))
    witness._write(c,focus,O(fact,lookup),subj)
    witness._write(c,last,fact,axis)
    witness._write(c,asked,lookup,axis)
    state=subj+obj+axis+[neg,actual,allclass]
    rows=[persistent(len(state)) for _ in range(NFACT)]
    for dst,src in zip(rows,[state]+rows):witness._write(c,dst,fact,src)
    inverse=A(who,I(noted),I(full),I(tick))
    repeated_kin=A(prevrel,graph.lex(c,t,asked,' '.join(KIN.values()).split()))
    question=subj+obj+axis+[neg,prior,relation,O(noted,repeated_kin),inverse]
    q=c.reg(len(question))
    witness._write(c,q,lookup,question)
    return rows,q

def _pick(c,flags,words):
    return c.select(zip(graph.first(c,flags),words))

def _paths(c,t,xs,ys,rel,live,subj,obj,key,describe):
    A,O,I=c.all,c.any,c.inv
    def isword(r,words):return graph.lex(c,t,r,words.split())
    # Every stored role is an arc in both orientations. Starting at a
    # named person, u reaches parents, d children, b siblings, m spouses.
    n=len(xs)
    src,dst=ys+xs,xs+ys
    def role(r):return [A(on,isword(k,KIN[r])) for on,k in zip(live,rel)]
    up=role('parent')+role('child')
    down=up[n:]+up[:n]
    sibling=role('sibling')*2
    spouse=role('spouse')*2
    anchor=c.pick(O(*obj),obj,subj)
    starts=[c.same(anchor,v) for v in src]
    ends=[c.same(subj,v) for v in dst]
    other=[I(c.same(anchor,v)) for v in dst]
    join=[[c.same(a,b) for b in dst] for a in src]
    def intersect(x,y):return [A(a,b) for a,b in zip(x,y)]
    def union(*sets):return [O(*z) for z in zip(*sets)]
    def project(a):
        return [O(*(A(bit,link) for bit,link in zip(a,row))) for row in join]
    def at_dst(a):
        b=project(a)
        return b[n:]+b[:n]
    def step(a,kind):return intersect(project(a),kind)
    def apart(x,y):return intersect(x,[I(v) for v in at_dst(y)])
    p=intersect(starts,up)
    d=intersect(starts,down)
    b=intersect(starts,sibling)
    gp=role('grandparent')+role('grandchild')
    gc=gp[n:]+gp[:n]
    pp,dd=union(step(p,up),intersect(starts,gp)),union(step(d,down),intersect(starts,gc))
    sib=intersect(union(b,step(p,down)),other)
    av=role('aunt')+role('niece')
    aunt=apart(union(step(p,sibling),step(pp,down),intersect(starts,av)),p)
    niece=step(sib,down)
    cousin=apart(intersect(step(aunt,down),other),sib)
    family={'parent':p,'child':d,'grandparent':pp,'grandchild':dd,
            'sibling':sib,'spouse':intersect(starts,spouse),
            'aunt':aunt,'niece':niece,'cousin':cousin}
    anc=role('ancestor')+role('descendant')
    des=anc[n:]+anc[:n]
    for k,arcs in [('ancestor',union(up,gp,anc)),('descendant',union(down,gc,des))]:
        reached=intersect(starts,arcs)
        for depth in range(DEPTH-1):
            reached=union(reached,step(reached,arcs))
        family[k]=reached
    female=at_dst([A(on,isword(r,FEMALE)) for on,r in zip(live,rel)]+[0]*n)
    male=at_dst([A(on,isword(r,MALE)) for on,r in zip(live,rel)]+[0]*n)
    need_f,need_m=isword(key,FEMALE),isword(key,MALE)
    options=[]
    labels=[]
    inverse={'parent':'child','grandparent':'grandchild','ancestor':'descendant','aunt':'niece'}
    inverse.update({v:k for k,v in inverse.items()})
    for k,links in family.items():
        direct=intersect(starts,role(k)+role(inverse.get(k,k)))
        links=union(links,direct)
        hit=isword(key,KIN[k])
        options.append([A(hit,v) for v in links])
        names=KIN[k].split()
        found=intersect(links,ends)
        if len(names)>1:
            label=c.pick(O(*intersect(found,female)),t.code(names[0]),
                         c.pick(O(*intersect(found,male)),t.code(names[1]),t.code(k)))
        else:label=t.code(k)
        informed=O(*intersect(found,union(female,male))) if k in ('aunt','niece') else 1
        labels.append((A(O(*found),informed),label))
    accept=[A(v,O(I(need_f),f),O(I(need_m),m)) for v,f,m in zip(union(*options),female,male)]
    answer=_pick(c,accept,dst)
    kind=_pick(c,[a for a,_ in labels],[r for _,r in labels])
    positive=O(*intersect(accept,ends))
    return c.pick(describe,kind,c.pick(O(*obj),c.pick(positive,t.code('yes'),ZERO),answer))

def _attributes(c,t,xs,ys,rel,live,rows,q):
    A,O,I=c.all,c.any,c.inv
    subj,obj,key=q[:16],q[16:32],q[32:48]
    neg,past,describe,kin,inverse=q[48:]
    flag=[r[48] for r in rows]
    rule=[r[50] for r in rows]
    isa=[c.same(r,t.code('is')) for r in rel]
    same=[c.same(key,r) for r in rel]
    left=[c.same(subj,x) for x in xs]
    right=[c.same(obj,y) for y in ys]
    # Forward chaining admits only universally quantified class edges.
    # This prevents an ordinary individual's possessions from propagating
    # to an unrelated individual with the same descriptor.
    matches=[[c.same(name,y) for y in ys] for name in xs]
    current=[A(a,l) for a,l in zip(left,live)]
    start=current
    def project(matrix,source):
        return [O(*(A(on,e) for on,e in zip(source,line))) for line in matrix]
    for _ in range(DEPTH):
        propagate=[A(on,edge,I(sign)) for on,edge,sign in zip(current,isa,flag)]
        linked=project(matches,propagate)
        current=[O(d,A(v,r,h)) for d,v,r,h in zip(start,live,rule,linked)]
    # Traverse the transpose for inverse queries ("who likes figs?").
    rev=[A(c.same(subj,y),s,on,c.eq(neg,sign)) for y,s,on,sign in zip(ys,same,live,flag)]
    back=rev
    transposed=list(zip(*matches))
    for _ in range(DEPTH):
        linked=project(transposed,[A(on,r) for on,r in zip(back,rule)])
        back=[O(d,A(h,v,e,I(sign))) for d,h,v,e,sign in zip(rev,linked,live,isa,flag)]
    # For a reverse query there may be several valid owners. Use the
    # earliest live assertion after removing corrections and negations.
    inv_answer=_pick(c,[A(b,I(r)) for b,r in zip(back,rule)][::-1],xs[::-1])
    hasobj=O(*obj)
    direct=[A(on,k,O(I(hasobj),b)) for on,k,b in zip(start,same,right)]
    allow=I(O(*direct))
    found=[O(d,A(allow,on,k,O(I(hasobj),b))) for d,on,k,b in zip(direct,current,same,right)]
    # A previous-value request reads the preceding distinct slot even if
    # it was superseded by a later correction.
    values=[A(a,b,I(sign)) for a,b,sign in zip(left,same,flag)]
    recent=_pick(c,values,ys)
    old=_pick(c,[A(z,I(c.same(y,recent))) for z,y in zip(values,ys)],ys)
    pos=[A(f,c.eq(neg,sign)) for f,sign in zip(found,flag)]
    yes=O(*pos)
    no=O(*(A(f,c.xor(neg,sign)) for f,sign in zip(found,flag)))
    binary=c.pick(c.xor(yes,no),c.pick(yes,t.code('yes'),t.code('no')),ZERO)
    answer=c.pick(hasobj,binary,c.pick(past,old,_pick(c,pos,ys)))
    return c.pick(inverse,inv_answer,answer)

def add(c,t,s,g):
    A,O,I=c.all,c.any,c.inv
    returned=c.state(16)
    with c.phase('read'):
        rows,q=_read(c,t,s,returned)
    subj,obj,key=q[:16],q[16:32],q[32:48]
    neg,past,describe,kin,inverse=q[48:]
    xs=[r[:16] for r in rows]
    ys=[r[16:32] for r in rows]
    rel=[r[32:48] for r in rows]
    valid=[O(*x) for x in xs]
    ready=A(O(*subj),O(*valid),I(s.has('options','choices','how many','how much','which statement','whether','if')))
    family=A(ready,O(describe,kin),I(neg),I(past))
    attribute=A(ready,I(describe),I(kin))
    with c.when(ready):
        # Newer clauses suppress obsolete values and signed duplicates.
        single=[O(r[49],A(I(r[48]),graph.lex(c,t,k,SINGLE.split()))) for r,k in zip(rows,rel)]
        live=[]
        for i,(x,y,k) in enumerate(zip(xs,ys,rel)):
            replaced=[A(c.same(x,xs[j]),c.same(k,rel[j]),O(single[j],c.same(y,ys[j]))) for j in range(i)]
            live.append(A(valid[i],I(O(*replaced))))
    with c.when(family):
        related=_paths(c,t,xs,ys,rel,[A(v,I(r[48])) for r,v in zip(rows,live)],subj,obj,key,describe)
    with c.when(attribute):
        answer=_attributes(c,t,xs,ys,rel,live,rows,q)
    chosen=c.pick(family,related,answer)
    gate=g.act(A(O(family,attribute),O(*chosen)),chosen)
    # Preserve the individual supplied by a reverse lookup for pronouns
    # in the next user turn. Never bind a boolean or a role label.
    c.write(returned,c.pick(A(gate,I(O(*obj)),I(describe),O(kin,inverse)),chosen,ZERO))
    witness.line(c,gate,'Relation lookup',subj,key,obj,'=',chosen)


"""V8 conversational circuits. Compiler only, with no access to chat transcripts.

The same keys survive across turns. Packet state belongs to one Dialogue
instance and is cleared by reset. All arbitration is through grammar gates.
"""
import graph
import witness


PEOPLE = 52
PAYLOAD = 8
TASKS = 10


def flat(words):
    return [bit for word in words for bit in word]


def chunks(bits):
    return [bits[i:i+16] for i in range(0,len(bits),16)]


def add(c,t,s,g,v=None):
    if not getattr(c,'people8_registered',False):people(c,t,s,g)
    tasks(c,t,s,g)
    projects(c,t,s,g)


def people(c,t,s,g):
    """Associative rows keyed by (speaker-supplied subject, relation).

    One-hot retrieval in both directions, versioned writes, recency promotion
    on updates, and a second address for following the previous relation to a
    new person. The mention history is separate from the actual fact rows.
    """
    c.people8_registered=True
    A,O,N=c.all,c.any,c.inv
    code=t.code
    h,beg=s.has,s.start
    E,P=g.either,g.phrase
    def isword(tok,words):
        return graph.lex(c,t,tok,words.split())
    def test(x,y):
        return A(O(*x),c.same(x,y))
    def choose(rows,flags):
        return c.select(zip(graph.first(c,flags),rows),len(rows[0]))
    # The first column names a relation, the second inflects its verb,
    # and the third gives its bare and inflected forms for questions.
    kinds=[
        ('likes','likes','like likes love loves enjoy enjoys prefer prefers'),
        ('plays','plays','play plays'),
        ('lives','lives in','live lives resides reside'),
        ('learns','is learning','learn learns studying studies study learning'),
        ('owns','owns','owns own'),
        ('collects','collects','collects collect'),
        ('reads','reads','reads read'),
        ('builds','is building','build builds building making creating'),
        ('teaches','teaches','teaches teach teaching'),
        ('works','works at','works work'),
        ('wants','wants','want wants'),
        ('avoids','dislikes','hates hate dislikes dislike'),
        ('keeps','keeps','keep keeps'),
        ('drives','drives','drive drives'),
        ('visits','visits','visit visits'),
        ('speaks','speaks','speak speaks'),
        ('wears','wears','wear wears'),
        ('manages','manages','manage manages'),
        ('practices','practices','practice practices practise practises'),
        ('carries','carries','carry carries')
    ]
    Z=[0]*16
    n=PAYLOAD
    width=16*n
    focus=c.state(16)
    relation=c.state(16)
    lease=c.state(4)
    valid_context=A(O(*lease),N(h('forget that','new subject','new topic','change topic','start over','something else')))
    pronouns='he she they him her his hers their theirs'
    junk=('my i me we us our you your the a an this that it there these those one two someone some people '
          'they he she her him his how when whether which what who whom why where then any if no yes everyone '
          'anyone every some all nobody everything something somebody everyone neither either know who what '
          'do does did can would to of for when are is was were lives like likes on in at about one ones '
          'and s or but an both other each named called friend friends because also now currently apparently')
    with c.phase('read'):
        prev,prev2,prev3,prev4=s.history[:4]
        at=t.is_
        tag=[
            at('likes','loves','enjoys','prefers'),at('plays'),at('lives','resides'),
            at('studies','learns','learning','studying'),at('owns'),at('collects'),at('reads'),
            at('builds','building','making','creating'),at('teaches','teaching'),at('works'),
            at('wants'),at('dislikes','hates'),at('keeps'),at('drives'),at('visits'),at('speaks'),at('wears'),at('manages'),at('practices','practises'),at('carries')]
        marker=isword(prev,'also really now currently usually always especially is was are actually still recently often')
        participle=at('learning','studying','building','making','creating','teaching')
        verb=A(O(*tag),O(N(participle),isword(prev,'is was are')))
        vsub=c.pick(marker,prev2,prev)
        vkey=c.select([(flag,code(name)) for flag,(name,_,_) in zip(tag,kinds)])
        modifier=isword(prev2,'favorite favourite best current preferred new old original secret')
        possessive=A(at('is','was'),c.mux(modifier,isword(prev3,'s'),isword(prev2,'s')))
        pname=c.pick(modifier,prev4,prev3)
        subject=c.pick(possessive,pname,vsub)
        pron=isword(subject,pronouns)
        # Permit free names in lowercase, but don't resolve a pronoun
        # after an unrelated turn or treat the speaker as a third person.
        candidate=A(O(verb,possessive),O(*subject),O(A(pron,O(*focus)),A(N(pron),N(isword(subject,junk)))))
        heard=c.bit()
        owner,role=[c.reg(16) for _ in range(2)]
        c.set(heard,O(heard,candidate))
        take=A(candidate,N(heard))
        c.set(owner,c.pick(take,subject,owner))
        c.set(role,c.pick(take,c.pick(possessive,prev,vkey),role))
        slots=[c.reg(16) for _ in range(n)]
        bits=c.reg(n)
        stop=O(s.wordstop,at('but','because','and','although','instead','now','yet','whereas','while','please','too','also'))
        before=A(bits[0],O(at('actually','really','currently','usually','mostly','often'),
                      A(isword(role,'lives'),at('in','near')),A(isword(role,'works'),at('at','in','for'))))
        copying=A(s.lex,N(stop),N(before))
        c.set(bits,c.pick(take,[1]+[0]*(n-1),c.pick(stop,[0]*n,c.pick(copying,[0]+bits[:-1],bits))))
        for f,row in zip(bits,slots):
            c.set(row,c.pick(A(copying,f),t.id,row))

    data=flat(slots)
    query=O(h('?'),beg('what/where/which/why/when/who/whom/does/do/did/how/is/was/are/were/tell/recall/remind/show/list/compare/describe','and what','and how','could you','can you','and where'))
    undo=h('undo that','undo the change','restore the previous','go back to the old')
    past=h('formerly/earlier/before/previously/originally/previous/old','used to','at first','the original')
    revise=O(h('i meant','i mean','make that','it is now','change that to','that should be','i meant to say','actually it is','actually it s','no it s','correction'),beg('actually','correction'))
    replacement=flat(s.after('i meant','i mean','make that','it is now','change that to','that should be','i meant to say','actually it is','actually it s','no it s','correction','actually',
                             n=n,exclude='actually now',breaks='but because and instead not now'))
    realize=A(revise,O(*replacement),N(heard),N(isword(replacement[:16],'my i we he she it they the this is no that you his her their')))
    refer=isword(owner,pronouns)
    event=A(heard,O(*data),O(N(refer),valid_context),N(query),N(h('if','then','suppose','imagine','or','than','not','never','everyone','how many','there are','at least','either','more','less','twice','every','what','which','where','as much')) ,
            N(O(*s.numeral)),N(s.count[13]),N(isword(slots[0],'there what who where when')),N(h('my goal','working on','i want to','because','trying to','my plan','my tasks','my list','in order to','if i','depends on')))
    # Queries use the most recent matching slot. A new subject with no
    # explicit verb can inherit the last relation ("what about Ren?").
    rows=[c.state(32+2*width) for _ in range(PEOPLE)]
    actors=[r[:16] for r in rows]
    keys=[r[16:32] for r in rows]
    current=[r[32:32+width] for r in rows]
    old=[r[32+width:] for r in rows]
    named=[A(O(*name),O(*(c.same(tok,name) for tok in s.plain))) for name in actors]
    addressed=O(*named)
    latest=choose(actors,named)
    token=c.pick(addressed,latest,focus)
    explicit_keys=[h('/'.join(words.split())) for _,_,words in kinds]
    request=c.select([(f,code(name)) for f,(name,*_) in zip(graph.first(c,explicit_keys),kinds)])
    property_hits=[A(O(*key),O(*(c.same(tok,key) for tok in s.plain))) for key in keys]
    asked=O(*explicit_keys,*property_hits)
    keep_role=h('what about','how about','and what about','the other one','and her','and him','and them')
    follow=O(keep_role,beg('and','what about','how about','their','his','hers','before','which one','what else','tell me more','undo'))
    ref=A(valid_context,O(follow,h('/'.join(pronouns.split())),A(past,N(s.count[4])),h('that person','that name','that fact','that detail')))
    request=c.pick(O(*explicit_keys),request,c.pick(O(*property_hits),choose(keys,property_hits),relation))
    fmatches=[test(k,request) for k in keys]
    # Erased cells retain their address with a zero payload, inhibiting
    # stale answers from the older graph when that property is queried.
    erased=[A(test(name,token),N(O(*value))) for name,value in zip(actors,current)]
    actor_hit=[A(test(name,token),O(*value)) for name,value in zip(actors,current)]
    find=[A(x,O(y,N(O(asked,keep_role)))) for x,y in zip(actor_hit,fmatches)]
    hit=O(*find)
    selection=graph.first(c,find)
    selected=c.select(zip(selection,current),width)
    earlier=c.select(zip(selection,old),width)
    rel=c.select(zip(selection,keys))
    # If the question names a property value, retrieve the owner rather
    # than confusing that value with a name. Check the entire lexical span.
    raw=flat(s.after(*(name for name,_,_ in kinds),'loves','prefers','enjoys','lives in','works at','works for','studies','studying','learning','building','teaching','hates','dislikes',
                     n=n,breaks='now please again'))
    reverse=[A(test(raw,cell),m) for cell,m in zip(current,fmatches)]
    inverse=A(beg('who','which person','tell me who','do you remember who'),O(*explicit_keys))
    inverse_hit=A(inverse,O(*reverse))
    reverse_person=choose(actors,reverse)
    erase=O(h('forget/erase/delete/remove/clear'),beg('stop remembering'))
    forget=A(erase,O(addressed,A(valid_context,h('that fact','that detail','about them','about her','about him'))),N(h('don t','never','do not','did you','did i')))
    clear=[A(forget,who,O(N(asked),same)) for who,same in zip(actor_hit,fmatches)]
    flip=A(undo,valid_context,O(*earlier))
    replace=A(realize,valid_context,O(*focus),O(*relation),N(query))
    update=A(O(event,replace,flip),N(forget))
    newactor=c.pick(event,c.pick(refer,focus,owner),focus)
    newkey=c.pick(event,role,c.pick(flip,rel,relation))
    newvalue=c.pick(flip,earlier,c.pick(replace,replacement,data))
    hits=[A(test(newactor,x),test(newkey,y)) for x,y in zip(actors,keys)]
    existing=O(*hits)
    previous=choose(current,hits)
    different=A(existing,N(c.same(previous,newvalue)))
    prior=c.pick(different,previous,choose(old,hits))
    insert=newactor+newkey+newvalue+prior
    seen=0
    for row,matched,remove in zip(rows,hits,clear):
        next_row=c.pick(A(update,N(seen)),insert,row)
        c.write(row,c.pick(remove,row[:32]+[0]*(2*width),next_row))
        seen=O(seen,matched)
        insert=row

    # Grammar inserts a copula only for open-class attributes. Verb
    # agreement and past-tense projections are shared across all names.
    def clause(person,key,words):
        isverb=[c.same(key,code(name)) for name,_,_ in kinds]
        pred=g.choose([(flag,verb) for flag,(_,verb,_) in zip(isverb,kinds)])
        return P('^',person,E(O(*isverb),pred,P("'",'s',key,'is')),chunks(words))
    fact=clause(newactor,newkey,newvalue)
    use=A(N(update),N(forget),O(addressed,ref),hit,N(inverse),N(h('how old','how far','how long','how often','how much','how many','when was','in what year','is older','is younger','is taller','is shorter')),
          O(query,follow),N(h('if','would','should','what if','could','why','better','more than','thoughts on','how many','my name','my favorite','my favourite')))
    allfacts=A(use,O(h('know about','remember about','tell me about','told you about','recap','tell me everything','what else'),beg('describe')),N(asked))
    g.act(A(forget,O(*clear)),'i cleared',E(asked,P('that detail about'),P('the details about')),'^',token,'.')
    stale=A(query,N(update),N(hit),O(addressed,ref),N(inverse),O(*(A(flag,O(matches,N(asked))) for flag,matches in zip(erased,fmatches))))
    g.act(stale,'i cleared that detail about','^',token,'.')
    # Join a relative clause to its answer property. The first key
    # identifies exactly one person. A second masked equality sweep
    # then projects that person's other property, independent of order.
    relative=A(query,h('person who','one who','friend who','person that','one that'),
               c.ge(2,*explicit_keys),N(h('before','after','not','ever','or','if','why')))
    with c.phase('read'):
        inside=c.bit()
        c.set(inside,O(inside,s.event('person who'),s.event('one who'),s.event('friend who'),
                       s.event('person that'),s.event('one that')))
        objkeys=[w for _,_,words in kinds for w in words.split()]
        relverb=A(inside,O(*tag))
        which=c.reg(16)
        c.set(which,c.pick(relverb,vkey,which))
        span=c.reg(n)
        skip=A(isword(which,'lives works'),at('at','in','on'),span[0])
        keep=A(s.lex,N(skip),N(at(*objkeys)),N(at('now','also','still','please')))
        c.set(span,c.pick(relverb,[1]+[0]*(n-1),c.pick(O(s.wordstop,at(*objkeys)),[0]*n,
                   c.pick(keep,[0]+span[:-1],span))))
        value=[c.reg(16) for _ in range(n)]
        for index,dst in enumerate(value):
            c.set(dst,c.pick(relverb,Z,c.pick(A(span[index],keep),t.id,dst)))
    targets=[A(bit,N(test(which,code(name)))) for bit,(name,*_) in zip(explicit_keys,kinds)]
    key=c.select([(f,code(name)) for f,(name,*_) in zip(graph.first(c,targets),kinds)])
    matches=[A(test(k,which),test(x,flat(value))) for k,x in zip(keys,current)]
    person=choose(actors,matches)
    outputs=[A(test(w,person),test(key,k),O(*v)) for w,k,v in zip(actors,keys,current)]
    linked=A(relative,O(*matches),N(c.ge(2,*matches)),O(*outputs))
    g.act(linked,clause(person,key,choose(current,outputs)),'.')
    g.act(A(relative,c.ge(2,*matches)),'more than one person matches that description.')
    # Equality on both a relation key and an entire object phrase
    # distinguishes the same person playing a game from owning it.
    same_as=A(query,addressed,asked,hit,h('same','else','like them','like him','like her'),
              O(beg('who','which person','does','do','are','is'),h('same as')),N(h('why','if','before','used to')))
    matches=[A(test(key,rel),test(v,selected),N(test(name,token))) for key,v,name in zip(keys,current,actors)]
    pair=O(*(A(x,N(test(name,token))) for name,x in zip(actors,named)))
    other=choose(actors,[A(x,N(test(name,token))) for name,x in zip(actors,named)])
    other_keys=[A(test(name,other),test(k,rel),O(*value)) for name,k,value in zip(actors,keys,current)]
    partner=choose(current,other_keys)
    both=A(same_as,pair,O(*other_keys))
    same=c.same(selected,partner)
    g.act(both,E(same,'yes .','no .'),clause(token,rel,selected),'.',clause(other,rel,partner),'.')
    g.act(A(same_as,N(pair),O(*matches)),clause(choose(actors,matches),rel,selected),'.')
    g.act(A(same_as,N(pair),N(O(*matches))),"i don't know anyone else with that detail.")
    # A reverse lookup may have multiple owners. Report a bounded list
    # without implying uniqueness or silently selecting only one answer.
    more=c.ge(2,*reverse)
    listing=[]
    pool=reverse
    for index in range(5):
        mask=graph.first(c,pool)
        pool=[A(x,N(selected)) for x,selected in zip(pool,mask)]
        separator=E(O(*pool),',','and') if index else ''
        listing+=E(O(*mask),P(separator,'^',c.select(zip(mask,actors))))
    g.act(A(inverse_hit,more),listing,E(O(*pool),', among others'),'.')
    g.act(inverse_hit,'^',reverse_person,'.')
    g.act(A(inverse,N(inverse_hit),O(*(A(valid_context,z) for z in fmatches))),"i don't have a matching name for that.")
    g.act(A(update,different),E(flip,'restored','updated'),'.',fact,'.')
    # A follow-up question is about the specific relation and occurs
    # on the first mention only. No personal facts are supplied here.
    followups=[
        ('plays','what got them started ?'),('collects','do they have a favorite piece ?'),
        ('learns','what are they working on first ?'),('builds','what part are they working on ?'),
        ('likes','what do they enjoy about it ?'),('reads','what would they recommend ?')]
    question=g.choose([(c.same(newkey,code(key)),text) for key,text in followups])
    g.act(update,fact,'.',E(N(O(existing,h('remember/note','no questions','just listen','do not ask','don t ask'))),question))
    list_rows=[]
    remaining=actor_hit
    for _ in range(5):
        take=graph.first(c,remaining)
        list_rows+=E(O(*take),P(clause(token,c.select(zip(take,keys)),c.select(zip(take,current),width)),'.'))
        remaining=[A(a,N(b)) for a,b in zip(remaining,take)]
    g.act(allfacts,list_rows)
    g.act(A(use,past,O(*earlier)),'before the change ,',chunks(earlier),'.')
    g.act(A(use,past,N(O(*earlier))),"i only have one value for that.",clause(token,rel,selected),'.')
    # Answer affirmative questions only on a complete object match.
    check=flat(s.after('like','love','prefer','enjoy','play','live in','own','collect','teach','keep','read','study','work at','build','want','drive','visit','speak','wear','manage','practice','carry',n=n,breaks='now still too also'))
    confirmed=A(use,N(past),beg('does','do'),test(selected,check))
    g.act(confirmed,'yes ,',clause(token,rel,selected),'.')
    g.act(A(use,N(past)),clause(token,rel,selected),'.')
    g.act(A(O(addressed,ref),asked,query,N(hit),N(inverse),N(h('why','would','should','how many','if','could','can','do you think'))),
          "you haven't told me that about",' ^',token,'yet.')
    active=O(use,update,inverse_hit)
    c.write(focus,c.pick(forget,Z,c.pick(update,newactor,c.pick(use,token,c.pick(inverse_hit,reverse_person,focus)))))
    c.write(relation,c.pick(forget,Z,c.pick(update,newkey,c.pick(use,rel,c.pick(inverse_hit,request,relation)))))
    c.write(lease,c.pick(active,[1]*len(lease),c.pick(O(forget,N(valid_context),A(N(active),N(s.count[0]))),[0]*len(lease),lease[1:]+[0])))
    witness.line(c,A(use,past,O(*earlier)),'Earlier value for',token,rel,chunks(earlier))
    witness.line(c,A(inverse_hit),'Matched value',chunks(raw),'to',reverse_person)


def tasks(c,t,s,g):
    """A bounded precedence graph for the user's own chores or project steps.

    A prerequisite u -> v excludes v from the frontier while u is still
    pending. Stable Kahn reduction projects an order. A new edge is only
    committed if the reachability closure has no self-loop.
    """
    h,beg=s.has,s.start
    A,O,N=c.all,c.any,c.inv
    E,P=g.either,g.phrase
    n,w=TASKS,5
    U=range(n)
    blank=[0]*(16*w)
    def one(x):
        return A(O(*x),N(c.ge(2,*x)))
    def sum_words(bits):
        tags=[c.ge(i,*bits) for i in range(n+2)]
        return c.select([(A(tags[i],N(tags[i+1])),t.code(str(i))) for i in range(n+1)])
    def emit(flags,items):
        return chunks(c.select(zip(graph.first(c,flags),items),16*w))
    def nth(mask,rank):
        count=[c.ge(rank,*mask[:i]) for i in U]
        return [A(b,count[i],N(c.ge(rank+1,*mask[:i]))) for i,b in enumerate(mask)]
    tasks=[c.state(16*w) for _ in U]
    finished=c.state(n)
    restore=c.state(n)
    deps=[c.state(n) for i in U]
    lease=c.state(6)
    present=[O(*task) for task in tasks]
    active=O(*present)
    current=O(*lease)
    explicit=h('my tasks are','my chores are','my steps are','my list is','my checklist is','my to do list is','my todo list is','my tasks include','i have to do','tasks are','to do list','my tasks','my todo','my checklist','my chores')
    loose=h('i need to','i have to','i must','i want to','we need to','my plan is to','i plan to')
    linked=h('then','after that','and finally','and later')
    with c.phase('read'):
        marker=O(*(s.event(q) for q in ('my tasks are','my chores are','my steps are','my list is','my checklist is','my to do list is','my todo list is',
                'my tasks include','i have to do','tasks are','to do list','my tasks','my todo','my checklist','my chores',
                'i need to','i have to','i must','i want to','we need to','my plan is to','i plan to')))
        enabled=c.bit()
        sep=t.is_(',',';','then','and','finally','next')
        c.set(enabled,O(marker,A(enabled,N(t.is_('.','!','?')))))
        slot=c.reg(n)
        word=c.reg(w)
        empty=N(O(*word))
        change=A(enabled,sep,N(empty))
        take=A(enabled,s.lex,N(sep),N(t.is_('first','finally','after','that','then','please','now','are','need','i','we','must','have','to','can','list','is','do')))
        c.set(slot,c.pick(marker,[1]+[0]*(n-1),c.pick(change,[0]+slot[:-1],slot)))
        c.set(word,c.pick(O(change,marker),[0]*w,c.pick(take,[1]+word[:-1],word)))
        fresh=[]
        for flag in slot:
            words=[c.reg(16) for j in range(w)]
            for j,row in enumerate(words):
                put=A(take,flag,N(word[j]),word[j-1] if j else 1)
                c.set(row,c.pick(marker,[0]*16,c.pick(put,t.id,row)))
            fresh.append(flat(words))
        # Left/right mentions are latched relative to the ordering cue.
        boundary=c.bit()
        edgeword=t.is_('before','after','until','depends','requires','precedes')
        c.set(boundary,O(boundary,edgeword))
        def latch(z):
            b=c.bit()
            c.set(b,O(b,z))
            return b
        # The first two content words can each serve as handles.
        def mention(item):
            return A(s.lex,N(t.is_('the','this','that','a','an','i','my','our','to','task','and','on','it','for','me','next','step','first')),
                     O(c.same(t.id,item[:16]),c.same(t.id,item[16:32])))
        left=[latch(A(N(boundary),mention(x))) for x in tasks]
        right=[latch(A(boundary,mention(x))) for x in tasks]
    mentions=[O(a,b) for a,b in zip(left,right)]
    ask=O(h('?'),beg('what/which/how/when/can/could/do/does/is/are/should/why'))
    yes_or_no=beg('can i','should i','could i','can we','may i','is it time')
    addition=flat(s.after('add','also add','put',n=w,breaks='to onto on at before after instead please in',exclude='the'))
    any_add=O(*addition)
    new=[O(*item) for item in fresh]
    begin=A(O(explicit,A(loose,linked)),new[1],N(ask),N(h('how many','before','after i','if','or')),N(O(*s.numeral)))
    taskwords=h('tasks/task/chores/chore/steps/checklist/todo','to do list','on my list','on the list','my list','my plan','our plan','the list','my schedule','my progress')
    scope=A(active,N(begin),O(taskwords,current),N(h('new topic','switch topics','another subject','different topic','unrelated','other news')))
    remove=A(scope,taskwords,h('clear/erase/forget/cancel/delete','start over'),N(ask),N(h('don t','do not')))
    append=A(scope,any_add,O(A(taskwords,h('add/put')),beg('add','also add')),N(O(*mentions)),N(h('plus','minus','times','divide','multiply')),N(O(*s.numeral)),N(remove))
    address=graph.first(c,[N(f) for f in present])
    freshflags=[A(append,mask) for mask in address]
    nonempty=[O(a,b) for a,b in zip(present,freshflags)]
    labels=[c.pick(begin,item,c.pick(flag,addition,old)) for item,flag,old in zip(fresh,freshflags,tasks)]
    islive=c.pick(begin,new,nonempty)
    reverse=h('after/until/depends/requires')
    order=A(scope,O(reverse,h('before/precedes')),one(left),one(right),N(ask),N(remove),
            N(h('not','don t','never','won t','do not')),N(O(*(A(a,b) for a,b in zip(left,right)))))
    src=c.pick(reverse,right,left)
    dst=c.pick(reverse,left,right)
    tentative=[[O(deps[i][j],A(order,src[i],dst[j])) for j in U] for i in U]
    connected=tentative
    for k in U:
        connected=[[O(connected[i][j],A(connected[i][k],connected[k][j])) for j in U] for i in U]
    cycle=A(order,O(*(connected[i][i] for i in U)))
    accepted=A(order,N(cycle),N(O(*(A(x,f) for x,f in zip(dst,finished)))))
    edges=[c.pick(begin,[0]*n,c.pick(accepted,row,old)) for row,old in zip(tentative,deps)]
    def eligible(live):
        return [A(live[j],N(O(*(A(live[i],edges[i][j]) for i in U)))) for j in U]
    pending=[A(p,N(x)) for p,x in zip(islive,finished)]
    ready=eligible(pending)
    first=graph.first(c,ready)
    order_words='first second third fourth fifth sixth seventh eighth ninth tenth'.split()[:n]
    assert len(order_words)==n
    named=A(one(mentions),N(h('/'.join(order_words))))
    ordinals=graph.first(c,[h(w,'number '+str(i+1)) for i,w in enumerate(order_words)])
    chosen=c.pick(named,mentions,c.pick(O(*ordinals),ordinals,first))
    specific=O(named,O(*ordinals))
    willing=A(scope,O(beg('done','finished','complete','completed','i did it','that s done','all done','mark','checked off','that is done'),
                        h('i finished','i did that','i have finished','i completed','i m done','just finished','is done','task complete','step complete','finished with')),
              N(h('not','haven t','never','couldn t','nothing','what s next','next step','next task','next one','what next','still','next up')),N(ask),N(order),N(remove))
    blocked=[A(x,p,N(r)) for x,p,r in zip(chosen,pending,ready)]
    can=[A(x,r) for x,r in zip(chosen,ready)]
    request=A(scope,yes_or_no,specific,N(order),N(append),N(remove))
    do=A(willing,O(*can))
    undo=A(scope,beg('undo','reopen','go back one','actually not done'),O(*restore),N(remove))
    done=c.pick(begin,[0]*n,c.pick(undo,[A(f,N(x)) for f,x in zip(finished,restore)],
                                     [O(f,A(do,x)) for f,x in zip(finished,can)]))
    c.write(restore,c.pick(O(begin,remove,undo),[0]*n,c.pick(do,can,restore)))
    c.write(finished,c.pick(remove,[0]*n,done))
    remaining=[A(p,N(f)) for p,f in zip(islive,done)]
    ranks=[]
    unplaced=remaining
    for step in U:
        usable=eligible(unplaced)
        take=graph.first(c,usable)
        ranks.append(take)
        unplaced=[A(x,N(y)) for x,y in zip(unplaced,take)]
    leftcount=sum_words(remaining)
    any_left=O(*remaining)
    following=emit(ranks[0],labels)
    all_left=[]
    for pos,rank in enumerate(ranks):
        all_left+=E(O(*rank),P('then' if pos else '',emit(rank,labels),'.'))
    prerequisite=[A(remaining[i],O(*(A(choose,edges[i][j]) for j,choose in enumerate(blocked)))) for i in U]
    getlist=A(scope,O(h('on my list','on the list','my tasks','what remains','what s left','what is left','still need to do',
                      'remind me','my progress','my plan','the order','my checklist','left to do','my schedule','task list','my steps'),
                      beg('show my','list them','list the','recap the','how many tasks','how many steps','review our','what s still','read it back')),
              N(h('why','should i','do first')),N(order),N(remove),N(willing))
    getnext=A(scope,O(h('what s next','what next','what is next','do next','do first','start with','should i start','first step','next task','next step','which one first','what should i do','where should i start'),beg('next','what now','what then','then what')),N(order),N(willing))
    related=O(do,undo,willing,order,begin,request,append,getlist,getnext)
    c.write(lease,c.pick(remove,[0]*6,c.pick(related,[1]*6,c.pick(scope,lease[1:]+[0],[0]*6))))
    for i in U:
        c.write(tasks[i],c.pick(remove,blank,labels[i]))
        c.write(deps[i],c.pick(remove,[0]*n,edges[i]))
    g.act(remove,'i cleared your list.')
    g.act(begin,'here is the order.',all_left)
    g.act(cycle,'that would create a loop.',emit(dst,labels),'already has to come before',emit(src,labels),'.')
    g.act(A(order,N(accepted)),'that step is already complete.')
    g.act(accepted,emit(src,labels),'comes before',emit(dst,labels),'.',E(any_left,P('up next ,',following,'.')))
    g.act(A(append,N(O(*address))),'the list has room for',t.code(str(n)),'tasks. i could not add',chunks(addition),'.')
    g.act(append,'added',chunks(addition),'.',leftcount,'remaining.')
    ancestors=[A(ready[i],O(*(A(y,connected[i][j]) for j,y in enumerate(blocked)))) for i in U]
    g.act(A(O(willing,request),O(*blocked)),emit(blocked,labels),'has to wait for',emit(prerequisite,labels),'. first ,',emit(ancestors,labels),'.')
    g.act(A(request,O(*can)),'yes , you can',emit(can,labels),'now.')
    g.act(A(willing,N(do),any_left),'that step is already done or missing. next ,',following,'.')
    result=g.act(O(do,undo),E(undo,P('reopened',emit(restore,labels)),P('checked off',emit(can,labels))),'.',
                 E(any_left,P('next ,',following,'.'),'that completes the list.'))
    g.act(A(O(willing,request,getlist,getnext),N(any_left)),'all the tasks are complete.')
    g.act(getnext,'next ,',following,'.')
    g.act(getlist,leftcount,'left.',all_left)
    witness.line(c,A(result,any_left),'Remaining tasks',leftcount)




def projects(c,t,s,g):
    """Ground short turns in a project, available resources and motivation.

    Constraints can arrive on different turns and survive edits to other
    fields. A progress register selects a phase, not a canned dialogue.
    """
    h,beg=s.has,s.start
    A,O,N=c.all,c.any,c.inv
    E,P=g.either,g.phrase
    def filled(data):return O(*data)
    def remembers(width):return c.state(16*width)
    def read(*cues,n=5,exclude='',breaks='but and then because now actually so for since although with before instead by'):
        return flat(s.after(*cues,n=n,exclude=exclude,breaks=breaks))
    def shift(x):
        pairs=[('my','your'),('i','you'),('we','you'),('me','you'),('our','your'),('am','are'),('myself','yourself'),('mine','yours')]
        out=[]
        for word in chunks(x):
            marks=[c.same(t.code(k),word) for k,_ in pairs]
            out+=c.pick(O(*marks),c.select([(bit,t.code(k)) for bit,(_,k) in zip(marks,pairs)]),word)
        return out
    def contains(word,forms):return graph.lex(c,t,word,forms.split())
    target=remembers(8)
    motive=remembers(7)
    deadline=remembers(3)
    timer=remembers(2)
    material=remembers(6)
    avoid=remembers(5)
    allowance=remembers(2)
    stage=c.state(3)
    lease=c.state(8)
    history=filled(target)
    question=O(h('?'),beg('what/which/how/when/why/should/do/did/can/could/would/will/where/does/are/is/remind/tell/give/show/recap/repeat'))
    transfer=h('forget this project','forget the project','forget my goal','clear my goal','clear my project','clear my plan','drop this project','cancel my goal','forget our project')
    reset=O(h('switch topics','change topic','new subject','something else','unrelated','different question'),beg('anyway/anyways','new topic'))
    formal=h('my goal','my project','my deadline','my constraints','my budget','my materials','my plan','our plan','our project','my progress','my limits','my motivation','my reason')
    named=shift(read('i want to','i need to','we want to','my goal is','my plan is','i hope to','i plan to','i would like to','i d like to','i am trying to','i m trying to','i m planning to','we plan to','i want to start','i m going to','my project is to','new goal is','i aim to','i really want to','i wish to',
                     n=8,exclude='to actually really only just start'))
    object_=shift(read('i am working on','i m working on','my project is','i started working on','i m making','i m building','i am making','i am building',n=6,exclude='actually now'))
    describe=A(filled(object_),N(filled(named)))
    action=c.pick(describe,t.code('make')+object_+[0]*16,named)
    recognized=contains(action[:16],'create make design paint draw sketch write draft find practice practise play learn master study improve work train build program code test fix start finish organize organise read complete review revise prepare clean understand edit plan explore photograph design animate invent develop construct compose decorate memorize memorise record research')
    stated=A(filled(action),N(question),N(h('if','then','after that','but not','i don t','i do not','i wish i could')),O(recognized,h('my goal is','my project is','my plan is')))
    revise=A(stated,history,c.same(target,action))
    change=A(stated,N(revise))
    goal=c.pick(stated,action,target)
    access=A(O(O(*lease),formal),history,N(reset))
    ready=O(stated,access)
    topic=chunks(goal)
    motive_now=shift(read('my reason is','my motivation is','because','i chose it because','so that','the reason is','my motivation is that',n=7,breaks='but and then actually instead'))
    title=read('my deadline is','by','due on','due','the deadline is','until','deadline is now','due date is','before',n=3,exclude='on now')
    resources=shift(read('all i have is','i only have','i have only','i can use','i have access to','my supplies are','my materials are','i have got','all we have is','with just','all i can use is',n=6,breaks='but because instead so for now'))
    restricted=shift(read('without','can t use','cannot use','can not use','don t have','do not have','no access to','can t afford','no more','not allowed to use',n=5))
    with c.phase('read'):
        prev=s.history[0]
        def pair(key):
            slot=c.reg(32)
            c.set(slot,c.pick(key,prev+t.id,slot))
            return slot
        # Time and cost have different types despite identical word counts.
        quantity=O(contains(prev,'one two three four five six seven eight nine ten fifteen twenty thirty forty sixty ninety half few several couple an a'),c.same(s.numeral,prev))
        units=t.is_('minutes','minute','hours','hour','days','day','weeks','week','months','month')
        time=pair(A(units,quantity))
        funds=pair(A(t.is_('dollars','dollar','euros','euro','pounds'),quantity))
        dollar=c.bit()
        c.set(dollar,t.is_('$'))
        cost=c.reg(16)
        c.set(cost,c.pick(A(t.number,dollar),t.id,cost))
    free=h('no money','no budget','spend nothing','for free','no spending','nothing to spend','without spending','keep it free','zero budget')
    budget=c.pick(free,t.code('zero')+t.code('cost'),c.pick(filled(cost),cost+t.code('dollars'),funds))
    timeword=h('minute/minutes/hour/hours/day/days/week/weeks/month/months')
    limits=O(h('only','just','now','time','available','i have','i ve got','with','make that','all i have','no more than','limit','at most','left','instead','i can spend','i get','a day','per day','each day','every day'),N(s.count[4]))
    setting=A(ready,N(question),N(transfer))
    end=A(setting,filled(title),N(h('step by step','by hand','before i','by myself','how to','with my')))
    times=A(setting,filled(time),O(limits,stated),N(h('ago','yesterday')))
    spend=A(setting,filled(budget),O(free,limits,h('budget','spend')))
    supplies=A(setting,filled(resources),N(O(spend,times,timeword,free,filled(budget))),N(h('before','after','day','week','time')))
    banned=A(setting,filled(restricted),N(O(timeword,free)),N(h('ideas','motivation','a clue','time','plans','questions','advice')))
    why=A(setting,filled(motive_now))
    def remember(slot,flag,now,clear=0):
        word=c.pick(flag,now,c.pick(O(clear,change),[0]*len(slot),slot))
        c.write(slot,c.pick(transfer,[0]*len(slot),word))
        return word
    due=remember(deadline,end,title,h('no deadline','deadline is gone'))
    available=remember(timer,times,time,h('no time limit','as long as i want'))
    equipment=remember(material,supplies,resources,h('forget the supplies','no materials'))
    restriction=remember(avoid,banned,restricted,h('remove the restriction','no restrictions'))
    budget_now=remember(allowance,spend,budget,h('no spending limit','unlimited budget'))
    motivation=remember(motive,why,motive_now,h('forget my reason'))
    c.write(target,c.pick(transfer,[0]*len(target),goal))
    edit=O(end,times,spend,supplies,banned,why)
    meaningful=O(filled(available),filled(due),filled(equipment),filled(restriction),filled(budget_now))
    ask_reason=O(h('my motivation','my reason','why am i','why did i','why do i','why was i','why i want','why i started','my purpose','why was that','why did we'),A(beg('why'),N(s.count[3])))
    recap=O(h('recap','summarize','summarise','the plan','my goal','my plan','my project','my limits','my constraints','my deadline','my budget','my materials','what am i working on','what am i trying','what did i say','how much time do i have','what limits','can i use','what do i have','remind me','what am i doing','what did we decide','what did i want'),beg('what were we','what s our plan','what was i'))
    lead=O(h('where should i start','what do i do first','where do i begin','where should i begin','how should i begin','first step','help me start','how do i start','give me a plan','help me plan','break that down','break it down','make a plan','make it easier','make it simpler','first move','begin again','restart the plan','how should i start','help me get started','one small step','first thing','what should i do','where to start'),beg('how do i begin','help me','plan it','start over','what now'))
    more=O(h('what next','what s next','what is next','what do i do next','then what','and then','what about tomorrow','what should i do next','next step','what comes next'),beg('next','go on','keep going','done','did that','i did it','i did that','finished that'))
    stuck=O(h('i m stuck','i am stuck','i got stuck','i feel stuck','if i get stuck','if that fails','what if i fail','too hard','too difficult','i need help','not working','that didn t work','doesn t work','too much'),beg('stuck'))
    # Action classes define a shared first step, progress step and check.
    policy=[
        ('write draft compose record','write one line that captures the main idea','add an example or a surprising detail','read it aloud and cut anything that sounds awkward','say the idea aloud and write down just the first few words'),
        ('build make create construct design develop code program invent animate','choose one small part that can work on its own','make a rough version and try it once','compare what happened with what you expected and change one thing','strip it down to the smallest part that still has the problem'),
        ('study learn master research explore read understand memorize memorise review revise','pick one question you want to be able to answer','try explaining it from memory and check the part you missed','come back later and explain it again without looking','work through one example and name the first step that feels unclear'),
        ('draw paint sketch photograph decorate','pick one subject and block in its largest shapes','add one area of light and one area of shadow','step back and check whether the main shape still stands out','ignore the details for now and trace the outline with your eyes'),
        ('practice practise play improve train prepare','choose one short section that usually trips you up','slow it down and try it twice in a row','try it at the usual speed and notice what still feels difficult','start with the last part you can do comfortably and add one small change'),
        ('clean organize organise plan','pick a single area you can finish at once','sort what belongs there from what needs a different place','check what is still in the way and choose a place for it','clear one small surface first'),
        ('fix test','write down what should happen and what actually happens','repeat the problem while changing just one condition','restore that condition and check whether the problem returns','look for the smallest example that still goes wrong'),
        ('','pick the smallest part you could finish today','try it once and note any obstacle','check what is done and what still needs attention','reduce the task until you can name one action you can do right now')]
    # Prefer a concrete domain over a generic construction verb.
    def topic_kind(words):
        return O(*(contains(token,words) for token in topic[1:5]))
    writing=topic_kind('story novel letter essay book mystery article poem speech script screenplay dialogue paper report')
    music=topic_kind('piano guitar drums music violin scales chord ukulele flute saxophone trumpet keyboard cello song bass tennis basketball soccer chess')
    art=topic_kind('mural cartoon portrait sketch drawing landscape photo painting watercolor')
    domain=[writing,0,0,art,music,0,0,0]
    family=graph.first(c,[O(d,A(N(O(*domain)),contains(goal[:16],k))) if k else 1
                          for d,(k,*_) in zip(domain,policy)])
    def output(idx):return g.choose([(f,p[idx]) for f,p in zip(family,policy)])
    intro,next_,check,help_=[output(i) for i in range(1,5)]
    progress=c.pick(O(change,lead),[1,0,0],c.pick(more,[N(O(*stage)),stage[0],O(stage[1],stage[2])],stage))
    explanation=E(filled(motivation),P('you said',chunks(motivation),'.'))
    qualifiers=P(E(filled(available),P('time available ,',chunks(available),'.')),
                 E(filled(due),P('due',chunks(due),'.')),E(filled(budget_now),P('budget ,',chunks(budget_now),'.')),
                 E(filled(equipment),P('available materials ,',chunks(equipment),'.')),
                 E(filled(restriction),P('avoid using',chunks(restriction),'.')))
    intent=A(access,N(g.previous),O(lead,more,stuck),N(h('new topic','for dinner','new idea','fun','gift','another one','different idea','instead of','that story','poem','next number','how many')))
    first=g.act(A(history,transfer),'i cleared the project details.')
    reason=g.act(A(access,question,ask_reason,filled(motivation)),explanation)
    fact=g.act(A(access,O(question,beg('recap','summarize','summarise','repeat')),recap,N(lead),N(more)),
               'your goal is to',topic,'.',qualifiers,explanation)
    edits=P(E(times,P('you have',chunks(available),'for this.')),
            E(end,P('your deadline is',chunks(due),'.')),
            E(spend,P('we can keep the cost to',chunks(budget_now),'.')),
            E(supplies,P('we can work with',chunks(equipment),'.')),
            E(banned,P('we can leave out',chunks(restriction),'.')),
            E(why,explanation))
    state=g.act(A(ready,edit,N(h('just listen','no advice','just venting','no suggestions'))),
                E(stated,P('you want to',topic,'.')),edits,
                E(O(times,A(supplies,N(filled(available)))),P('start here.',intro,'.')))
    coaching=g.act(intent,E(stuck,help_,E(progress[2],check,E(progress[1],next_,intro))),'.',
                   E(A(filled(available),N(more)),P('keep the session within',chunks(available),'.')),
                   E(A(filled(restriction),N(more)),P('leave out',chunks(restriction),'.')),
                   E(A(filled(equipment),N(more)),P('use what you have ,',chunks(equipment),'.')))
    responding=O(first,reason,fact,state,coaching,stated)
    c.write(stage,c.pick(transfer,[0]*3,c.pick(coaching,progress,c.pick(stated,[0]*3,stage))))
    c.write(lease,c.pick(O(transfer,reset),[0]*len(lease),c.pick(responding,[1]*len(lease),lease[1:]+[0])))
    witness.line(c,A(coaching,meaningful),'Project goal',topic)
    witness.line(c,A(coaching,filled(available)),'Time available',chunks(available))



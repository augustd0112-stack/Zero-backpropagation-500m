"""Compile a streaming clause encoder, associative binding memory and parallel graph dynamics."""
from collections import defaultdict
from knowledge import relations

COLORS='red green blue yellow orange purple white black pink cyan teal silver gold brown gray grey violet crimson turquoise amber magenta indigo maroon scarlet beige lime navy coral lavender'.split()
COMPARE={'taller':'shorter','older':'younger','faster':'slower','heavier':'lighter','larger':'smaller','longer':'briefer','hotter':'colder','stronger':'weaker','above':'below','before':'after','left':'right','north':'south','east':'west','higher':'lower','richer':'poorer','cheaper':'pricier','brighter':'dimmer','wider':'narrower'}
EXTREMA={'larger':('largest/biggest','smallest/tiniest'),'above':('top/topmost','bottom/bottommost'),
         'before':('first/earliest','last/latest'),'left':('leftmost','rightmost'),
         'north':('northernmost','southernmost'),'east':('easternmost','westernmost'),
         'cheaper':('cheapest','priciest'),'longer':('longest','briefest')}
RELS=['isa','neg','in','has','path','parent','like','love','know','friend','color','name','home','job']+list(COMPARE)
ZERO=[0]*16

def first(c,signals):
    # Parallel exclusive prefix with logarithmic depth.
    prefix=list(signals)
    step=1
    while step<len(signals):
        prefix=[x if i<step else c.any(x,prefix[i-step]) for i,x in enumerate(prefix)]
        step*=2
    return [c.all(x,c.inv(prefix[i-1])) if i else x for i,x in enumerate(signals)]

def lex(c,t,x,words):
    return c.any(*(c.same(x,t.code(w)) for w in words))

def lemma(c,t,token):
    words='dog cat bird animal mammal reptile whale dolphin shark human person student teacher doctor artist poet scientist runner athlete swimmer engineer pilot robot machine object vehicle car truck fruit apple orange banana plant tree flower rose oak elm pine metal mineral stone rock crystal thing creature being pet mouse rabbit lion tiger bear fox wolf horse duck cow sheep frog eagle penguin sparrow robin lizard insect ant bee bug beetle butterfly snake dragon wizard knight hero king queen farmer musician writer player child adult brother sister parent friend book box ball block circle square triangle shape polygon rectangle cube sphere number integer prime bachelor man woman citizen voter member worker employee baker dancer singer musician flier flyer glider planet star comet satellite planet rock mineral tool device computer toy bird seed herbivore carnivore predator fish tortoise turtle owl hawk parrot chicken hen goose bat kitten puppy feline canine elephant monkey giraffe cow spider deer snail swimmer reptile vertebrate shark salmon'.split()
    exceptions=dict(mouse='mice',person='people',child='children',man='men',woman='women',wolf='wolves',goose='geese',hero='heroes',fish='fish',deer='deer',sheep='sheep')
    opts=[]
    for w in sorted(set(words)):
        pl=exceptions.get(w,w[:-1]+'ies' if w.endswith('y') and w[-2] not in 'aeiou' else w+'es' if w.endswith(('s','x','ch','sh')) else w+'s')
        if pl!=w: opts.append((c.same(token,t.code(pl)),t.code(w)))
    return c.pick(c.any(*(s for s,v in opts)),c.select(opts),token)

def parse(c,t):
    # Each slot is a 16-bit copy vector. Only content tokens enter the shift bank.
    h=[c.reg(16) for _ in range(13)]
    sizes=c.reg(len(h)+1)
    stop=c.any(t.end,t.is_('.','?','!',';'))
    skip=t.is_('the','an',',','please')
    skip=c.any(skip,t.is_(':'))
    if hasattr(t,'nextid'):
        # The lookahead is a token wire. Preserve names in "Is A red?",
        # "A precedes B", "A or B" and "A implies B", even after a boundary.
        subject=c.all(sizes[1],lex(c,t,h[0],'is are was does can did has if when all every each no'.split()))
        connector=lex(c,t,t.nextid,('or and than is are was has before after to in of implies precedes follows '
            'connects leads links points moves went travels moved goes owns carries bought took holds gives gave '
            'likes knows loves lives enters entered comes came happens happened occurs occurred starts started '
            'finishes finished arrives arrived ends ended runs ran walks walked got contains picked can cannot means '
            'above below left right north south west east put puts handed passed received now then').split())
        article=c.all(t.is_('a'),t.nextword,c.inv(subject),c.inv(connector))
        conditional=c.any(*(c.all(sizes[i+1],lex(c,t,v,['if','when','whenever'])) for i,v in enumerate(h)))
        split=c.all(t.is_('and','but','then',','),c.any(*sizes[3:]),c.inv(conditional),
                    c.inv(lex(c,t,h[0],['than','of','before','after'])),
                    c.inv(lex(c,t,h[1],['who','which','what'])),
                    c.inv(c.any(*(c.all(sizes[i+1],lex(c,t,v,['who','which','what','is','does'])) for i,v in enumerate(h)))))
        stop=c.any(stop,split)
    else:
        article=c.all(t.is_('a'),c.inv(sizes[0]),c.inv(t.first),c.inv(sizes[1]))
    skip=c.any(skip,article,c.all(c.any(t.first,sizes[0]),t.is_('then','and','but','now','later','next','finally','suppose','assume','given')))
    ingest=c.all(c.inv(skip),c.inv(stop))
    cur=lemma(c,t,t.id)
    for i,a in enumerate(h): c.set(a,c.pick(ingest,cur if i==0 else h[i-1],a))
    c.set(sizes[0],c.any(stop,c.all(skip,c.any(sizes[0],t.first))))
    for i in range(1,len(sizes)):
        prev=c.any(sizes[0],t.first) if i==1 else sizes[i-1]
        c.set(sizes[i],c.all(c.inv(stop),c.mux(skip,sizes[i],prev)))
    # A trailing 'a' before a boundary is a label, not an article.
    dropped=c.bit()
    c.set(dropped,c.all(t.is_('a'),skip))
    restore=c.all(dropped,stop)
    h=[c.pick(restore,prev,now) for prev,now in zip([t.code('a')]+h,h)]
    sizes=c.pick(restore,[0]+sizes[:-1],sizes)
    patterns=[]
    topic=c.reg(16)
    def rule(label,s,flip=False):
        atoms=s.split()
        test=[stop,sizes[len(atoms)]]
        slots={'x':ZERO,'y':ZERO,'z':ZERO}
        for i,w in enumerate(reversed(atoms)):
            if w in ('$x','$y','$z'):
                slots[w[1]]=h[i]
            else:
                test.append(lex(c,t,h[i],w.split('/')))
        x,y,z=slots.values()
        if flip: x,y=y,x
        patterns.append((label,c.all(*test),x,y,z))
    def many(label,*patterns):
        for p in patterns: rule(label,p)
    # More specific forms precede permissive productions.
    for rel,key in [('capital','capital'),('symbol','symbol'),('symbol','chemical symbol'),('continent','continent'),('atomic','atomic number')]:
        many('k'+rel,'what/which is '+key+' of/for $x',key+' of/for $x','what/which '+key+' is used for $x')
        many('v'+rel,'is $y '+key+' of/for $x','is '+key+' of/for $x $y')
    many('kcontinent','on what/which continent is $x')
    many('kcitycontinent','what/which continent is $x in','what/which continent is capital of $x in','what/which continent is city of $x in','what/which continent is $x located in')
    many('kcountry','what/which country has capital $x','$x is capital of what/which country','what/which country has $x as capital','what/which country has $x as its capital','what/which country is $x capital of')
    many('kelement','what/which element has symbol $x','what/which element is $x','what/which element has chemical symbol $x')
    many('katomname','what/which element has atomic number $x','element $x')
    many('kplanet','what/which is planet number $x','planet $x')
    many('korder','what/which planet number is $x')
    many('why','why is $x $y','explain why $x is $y','prove $x is $y')
    many('followwhy','why','why so','how do you know','can you explain why')
    many('ownedcolor','what/which color/colour is object/item/thing that $x owns/has/carries','what/which color/colour is object/item/thing $x owns/has/carries')
    many('colorowner','who has/owns/carries $x object/item/thing')
    many('heldbyparent','who is parent of owner of $x')
    many('ownerloc','where is owner of $x','where is person who owns/has/carries $x')
    many('loccap','what is capital of country where $x lives','what is capital of country $x lives in','what is capital of country that $x lives in')
    many('loccontinent','which/what continent does $x live in','which/what continent does $x live on')
    many('likecolor','what/which color/colour is object/item/thing that $x likes','what/which color/colour is object/item/thing $x likes')
    many('likeowner','who has/owns/carries object/item/thing that $x likes','who has/owns/carries object/item/thing $x likes')
    many('likesof','what does owner of $x like','what does person who owns/has $x like')
    many('qlikeslikes','what does person $x likes like','what does person who $x likes like')
    many('qpath','path/route from $x to $y','find/plan path/route from $x to $y','shortest path/route from $x to $y','what is shortest path/route from $x to $y','how do i get from $x to $y','path $x $y')
    many('breach','can $x reach $y','is there path from $x to $y')
    many('path','$x connects/leads/links to $y','$x - > $y','$x points to $y','$x connects $y','from $x to $y','road from $x to $y')
    many('loc','where is/are/was $x','where did $x go','where does $x live','what/which contains $x','where is $x now/currently','where is $x located','where can i find $x','find $x',
         'where is $x right now','where is $x located now','where is $x currently/now located','where is now/currently $x','what/which room/city/country is $x in','where did $x end up')
    motion='went/moved/traveled/travelled/walked/goes/moves/returned/ran/runs/walks/heads/headed/journeyed/came/flew/drove'
    many('in','$x is/was/lives/stays/remains in/inside/at/on/within $y','$x is inside of $y','$x is/was located/stored/hidden/placed/kept in/at/inside/on $y',
         '$x '+motion+' to/into $y','$x enters/entered/visits/visited $y','$x lives in $y','$y contains $x',
         '$x is now/currently/still in/inside/at/on $y','$x now/then '+motion+' to/into $y','$x '+motion+' from $z to $y',
         '$z put/puts/placed/places/left/dropped/hid $x in/into/inside/on/at $y','$z moved/took/carried/brought $x to/into $y')
    many('bin','is $x in/inside/at/on/within $y','does $y contain $x','is $x located/now/currently in/inside/at/on $y','is $x in/at $y now','is $x inside of $y')
    many('owner','who has/owns/carries $x','who is owner of $x','who is holding/carrying $x','whose is $x')
    many('owner','who has/owns/carries/holds $x now','who now has/owns/carries/holds $x','who holds $x','who is holding/carrying $x now','who does $x belong to')
    many('has','$y has/owns/carries/bought/took/grabbed/found/holds/received/gets/got $x','$y is carrying/holding $x','$y picked/picks up $x','$x belongs to $y','$x is owned/held/carried by $y',
         '$z gave/gives/handed/passed/hands/passes/sold/lent $x to $y','$z gave/gives/handed/hands/passed/passes/lent $y $x',
         '$y received/took/got/borrowed $x from $z','$x was/is handed/given/passed/sold to $y','$y now has/holds/owns/carries $x')
    many('bhas','does $y have/own/carry $x','is $x owned by $y')
    many('item','what does $x have/own/carry','what is $x carrying/holding')
    many('hue','what/which color/colour is $x','what is color/colour of $x','what color/colour is $x now')
    many('color','color/colour of $x is $y','$x has color/colour $y','$x is painted/colored/coloured $y','$z painted $x $y')
    for noun,rel in [('name','name'),('job','job'),('home','home'),('favorite color/colour','color')]:
        many(rel,"$x ' s "+noun+" is $y",'$x '+noun+' is $y')
        many('get'+rel,"what is $x ' s "+noun,'what is $x '+noun)
    for verb,singular,plural in [('like','likes','like'),('love','loves','love'),('know','knows','know')]:
        many(verb,'$x '+singular+'/'+plural+' $y')
        many('b'+verb,'does $x '+plural+' $y')
        many('get'+verb,'what/who does $x '+plural)
        many('by'+verb,'who '+singular+' $x')
    many('parent','$x is parent/mother/father of $y',"$x is $y ' s parent/mother/father",'$y is child/son/daughter of $x',"$y is $x ' s son/daughter/child")
    many('bancestor','is $x ancestor of $y','is $y descendant of $x')
    many('byparent','who is parent/mother/father of $x',"who is $x ' s parent/mother/father")
    many('getparent','who is child of $x')
    many('grand','who is grandparent of $x',"who is $x ' s grandparent")
    for rel,other in COMPARE.items():
        mid=' of' if rel in ('left','north','east') else '' if rel in ('above','before') else ' than'
        supers=EXTREMA.get(rel,(rel[:-2]+'est',other[:-2]+'est'))
        for flip,w in enumerate((rel,other)):
            word={'larger':'larger/bigger','smaller':'smaller/tinier','above':'above/over','below':'below/under/beneath'}.get(w,w)
            rule(rel,'$x is/was '+word+mid+' $y',flip)
            rule('b'+rel,'is/was $x '+word+mid+' $y',flip)
            many(('min' if flip else 'max')+rel,'who/which/what is '+word+' $x or $y','who/which/what is '+word+' $x $y','between $x and $y who/which/what is '+word)
            extreme=('bottom' if flip else 'top')+rel
            many(extreme,'who/which/what is/was '+supers[flip],'which person/one/object/item/animal is '+supers[flip],'who/which/what is '+supers[flip]+' of all')
            if rel=='before':
                timing='comes/came/happens/happened/occurs/occurred/starts/started/finishes/finished/arrives/arrived/ends/ended/runs/goes/went'
                rule(rel,'$x '+timing+' '+word+' $y',flip)
                rule(rel,'$x is/was '+('later' if flip else 'earlier')+' than $y',flip)
                rule(rel,'$x '+('follows/followed/succeeds' if flip else 'precedes/preceded')+' $y',flip)
                rule('b'+rel,'does/did/will $x come/happen/occur/start/finish/arrive/end/run/go '+word+' $y',flip)
                rule('b'+rel,'is/was $x '+('later' if flip else 'earlier')+' than $y',flip)
                many(extreme,'who/what/which '+timing+' '+supers[flip],'which event/task '+timing+' '+supers[flip])
                many(('min' if flip else 'max')+rel,'who/which/what '+timing+' '+supers[flip]+' $x or $y')
            if rel=='left':
                rule(rel,'$x is to '+word+' of $y',flip)
                rule('b'+rel,'is $x to '+word+' of $y',flip)
            if not mid:
                rule(rel,'$x '+word+' $y',flip)
    many('getisa','what/who is $x')
    many('bisa','is/are/was $x $y','is/was a $x $y','are all $x $y','is every $x $y','does $x imply $y','is it true that $x is $y',
         'is $x also/therefore/necessarily $y','must $x be $y','can we conclude/infer that $x is $y','does it follow that $x is $y','can $x $y','does $x $y')
    many('neg','$x is/are/was not $y','no $x is/are $y','no $x thing is/are $y','if something/it is $x then it is not $y','if someone is $x then they are not $y')
    many('and','if something/someone/it is $x and $z then it is $y','if someone is $x and $z then they are $y','if $x and $z then $y')
    many('neg',"$x isn ' t $y","$x aren ' t $y",'no $x can $y','all/every $x are/is not $y','if $x then not $y','$x cannot $y')
    many('isa','$x is/are also/now/always $y','$x can $y','all/every/each $x can $y','any $x is $y',
         'all/every/each $x is/are also/always $y','all/every $x are/is $y thing','$x means/implies $y',
         '$x is type/kind/sort of $y','$x are type/kind of $y')
    for prefix in ['if/when/whenever something/someone/it/one is','anything/everything/anyone/everyone who/that is']:
        tail=' then it/they/he/she/one is/are' if prefix.startswith('if') else ' is'
        for outcome in ([tail,' it/they/he/she/one is/are'] if prefix.startswith('if') else [tail]):
            many('isa',prefix+' $x'+outcome+' $y',prefix+' $x'+outcome+' also $y')
            many('neg',prefix+' $x'+outcome+' not $y')
            many('and',prefix+' $x and $z'+outcome+' $y',prefix+' both $x and $z'+outcome+' $y')
            many('andneg',prefix+' $x and $z'+outcome+' not $y')
    many('andneg','if $x and $z then not $y')
    many('isa','$x is/are/was $y','all/every/each $x are/is $y','all $x are also $y','$x implies $y','if $x then $y','if something/someone/it is $x then it is $y','if someone is $x then they are $y','if something/someone/it is $x it is $y','if $x is true then $y is true','all $x thing are $y','every $x thing is $y','everything that is $x is $y')
    many('bnot','is $x not $y','is it true that $x is not $y','are no $x $y')
    many('byisa','who/what is $x here')
    # Select a single production before binding fields, including low specificity fallbacks.
    fires=first(c,[a[1] for a in patterns])
    groups=defaultdict(list)
    for fire,p in zip(fires,patterns): groups[p[0]].append(fire)
    sig={name:c.any(*flags) for name,flags in groups.items()}
    args=[c.select(zip(fires,[p[i] for p in patterns])) for i in [2,3,4]]
    raw,y,z=args
    x=c.pick(lex(c,t,raw,['he','she','it','they','him','her','them']),topic,raw)
    y=c.pick(c.all(sig['has'],lex(c,t,y,['he','she','they','him','her','them'])),topic,y)
    c.set(topic,c.pick(c.any(*fires),c.pick(sig['has'],y,x),topic))
    joined=c.any(sig['and'],sig['andneg'])
    iscolor=c.all(c.any(sig['isa'],sig['and']),lex(c,t,y,COLORS))
    sig['color']=c.any(sig['color'],iscolor)
    sig['isa']=c.any(sig['isa'],sig['and'])
    sig['neg']=c.any(sig['neg'],sig['andneg'])
    # A query latch is overwritten by later clauses (a trailing empty delimiter is inert).
    query={k:flag for k,flag in sig.items() if k not in RELS and k not in ('and','andneg')}
    new=c.any(*(sizes[1:]))
    close=c.all(stop,new)
    def latch(a):
        r=c.reg(len(a))
        c.set(r,c.pick(close,a,r))
        return r
    previous=c.reg(33)
    if hasattr(c,'keep'): c.keep.extend(previous)
    c.set(previous,c.pick(close,[query['bisa']]+x+y,previous))
    follow=c.all(query.pop('followwhy'),previous[0])
    query['why']=c.any(query['why'],follow)
    q=dict(zip(query,latch(list(query.values()))))
    qx,qy=latch(c.pick(follow,previous[1:17],x)),latch(c.pick(follow,previous[17:],y))
    return [sig.get(k,0) for k in RELS],x,y,c.pick(joined,z,ZERO),q,qx,qy

def store(c,record,n):
    # Rows are newest first. A new location or possession cancels the old
    # endpoint, even if that endpoint was previously used by another chain.
    fields,x,y,z=record
    width=len(fields)
    rows=[c.reg(width+48) for _ in range(n)]
    new=c.any(*fields)
    prev=fields+x+y+z
    rot=[]
    def conflict(a,b):
        def on(r,*kinds): return c.any(*(r[RELS.index(k)] for k in kinds))
        cats=[('in','has'),('color',),('home',),('name',),('job',)]
        return c.any(*(c.all(on(a,*ks),on(b,*ks)) for ks in cats))
    for i,row in enumerate(rows):
        if i:
            erase=c.all(conflict(fields,prev),c.same(prev[width:width+16],x),c.inv(c.any(*z,*prev[-16:])))
            val=[c.all(c.inv(erase),v) for v in prev[:width]]+prev[width:]
        else: val=prev
        c.set(row,c.pick(new,val,row))
        prev=row
        rot.append((dict(zip(RELS,row[:width])),row[width:width+16],row[width+16:width+32],row[-16:]))
    return zip(*rot)

def factual(c,t,q,x,y):
    # Each row contains a pair of lexemes. Both projection directions and
    # verification use the same pair. Inverse ties resolve by row order.
    out=[]
    for rel,pairs in relations().items():
        rev={'symbol':'kelement','atomic':'katomname','planet':'korder','capital':'kcountry'}.get(rel)
        a=[c.same(x,t.code(u)) for u,v in pairs]
        b=[c.same(x,t.code(v)) for u,v in pairs]
        output=c.select([(h,t.code(v)) for h,(u,v) in zip(a,pairs)])
        out.append((q['k'+rel],output))
        if rev:
            backward=c.select([(h,t.code(u)) for h,(u,v) in zip(first(c,b),pairs)])
            out.append((q[rev],backward))
        if 'v'+rel in q:
            ok=c.any(*(c.all(h,c.same(y,t.code(v))) for h,(u,v) in zip(a,pairs)))
            out.append((c.all(q['v'+rel],c.any(*a)),c.pick(ok,t.code('yes'),t.code('no'))))
        if rel=='capital': country=backward
        if rel=='continent':
            via=c.select([(c.same(country,t.code(u)),t.code(v)) for u,v in pairs])
            out.append((q['kcitycontinent'],c.pick(c.any(*output),output,via)))
    return c.select(out)

def build(c,t,n=48,path_len=18):
    with c.phase('read'):
        with c.section('clause_encoder'):
            r,x,y,z,q,qx,qy=parse(c,t)
        with c.section('edge_memory'):
            rows,src,dst,extra=store(c,(r,x,y,z),n)
    def asked(*ks): return c.any(*(q.get(k,0) for k in ks))
    def groups(row,*ks): return c.any(*(row[k] for k in ks))
    with c.phase('prepare'),c.section('associative_attention'):
        logic=asked('bisa','bnot','why','hue')
        travel=asked('loc','bin','ownerloc','loccap','loccontinent')
        route=asked('qpath','breach')
        comp={k:asked('b'+k,'min'+k,'max'+k,'top'+k,'bottom'+k) for k in COMPARE}
        comparison=c.any(*comp.values())
        top=asked(*('top'+k for k in COMPARE))
        bottom=asked(*('bottom'+k for k in COMPARE))
        track=asked('qpath','why')
        active=[]
        for ix,a in enumerate(rows):
            active.append(c.any(c.all(logic,groups(a,'isa','color','neg'),c.inv(c.all(q['why'],c.any(*extra[ix])))),
                                c.all(travel,groups(a,'in','has')),c.all(route,a['path']),
                                c.all(q['bancestor'],a['parent']),
                                *(c.all(comp[k],a[k]) for k in COMPARE)))
        begin=[c.same(s,qx) for s in src]
        finish=[c.same(d,qy) for d in dst]
        from_y=[c.same(s,qy) for s in src]
        to_x=[c.same(d,qx) for d in dst]
        # Precompute pairwise addressing once after all input has been bound.
        adj=[[c.all(active[j],c.inv(rows[j]['neg']),active[i],c.same(s,d)) for j,d in enumerate(dst)] for i,s in enumerate(src)]
        conjunction=[c.any(*a) for a in extra]
        # Reuse the auxiliary key matrix for a second antecedent or the
        # complementary side of a unary exclusion. Neither adds a third matrix.
        exclusions=[c.all(a['neg'],c.inv(j)) for a,j in zip(rows,conjunction)]
        aux=[c.pick(e,d,z) for e,d,z in zip(exclusions,dst,extra)]
        extra_adj=[[c.all(active[j],c.inv(rows[j]['neg']),c.any(conjunction[i],exclusions[i]),c.same(a,d)) for j,d in enumerate(dst)] for i,a in enumerate(aux)]
        terminals=[c.inv(c.any(*(col[i] for col in adj))) for i in range(n)]
        roots=[c.inv(c.any(*a)) for a in adj]
        samexy=c.same(qx,qy)
    with c.phase('think'),c.section('reachability_and_proof'):
        seen=c.reg(n)
        other=c.reg(n)
        predecessors=[c.reg(n) for i in range(n)]
        for i in range(n):
            incoming=[c.all(v,mask) for v,mask in zip(seen,adj[i])]
            joined=c.any(c.inv(conjunction[i]),c.same(extra[i],qx),*(c.all(v,m) for v,m in zip(seen,extra_adj[i])))
            discover=c.all(active[i],joined,c.any(begin[i],c.all(top,roots[i]),*incoming))
            c.set(seen[i],c.any(seen[i],discover))
            joined_y=c.any(c.inv(conjunction[i]),c.same(extra[i],qy),*(c.all(v,m) for v,m in zip(other,extra_adj[i])))
            forwards=c.all(c.any(comparison,logic),joined_y,c.any(from_y[i],*(c.all(v,m) for v,m in zip(other,adj[i]))))
            backwards=c.all(bottom,c.any(terminals[i],*(c.all(v,m[i]) for v,m in zip(other,adj))))
            c.set(other[i],c.any(other[i],c.all(active[i],c.any(forwards,backwards))))
            save=c.all(c.inv(seen[i]),c.inv(begin[i]),track,discover)
            # Store all valid parents in the first wave. Resolve ties only
            # when backtracking, so every recorded parent is one hop closer.
            c.set(predecessors[i],[c.any(old,c.all(save,k)) for old,k in zip(predecessors[i],incoming)])
        found=[c.all(a,b) for a,b in zip(seen,finish)]
        started=c.bit()
        back=c.reg(n)
        reach=c.all(track,c.any(*found))
        c.set(started,c.any(started,reach))
        cursor=first(c,c.pick(started,back,found))
        advance=c.all(track,c.any(*cursor))
        c.set(back,[c.any(*(c.all(cursor[i],predecessors[i][j]) for i in range(n))) for j in range(n)])
        done=c.bit()
        c.set(done,c.any(done,c.all(advance,c.any(*(c.all(h,b) for h,b in zip(cursor,begin))))))
        path=[c.reg(16) for _ in range(path_len)]
        overflow=c.bit()
        c.set(overflow,c.any(overflow,c.all(advance,c.any(*path[-1]))))
        previous=c.select(zip(cursor,dst))
        for a in path:
            c.set(a,c.pick(advance,previous,a))
            previous=a
    with c.phase('last'),c.section('relational_readout'):
        valid=c.any(*q.values())
        good=c.any(*(c.all(f,c.inv(a['neg'])) for f,a in zip(found,rows)))
        def excludes(i,left,right,direct):
            return c.all(exclusions[i],left[i],c.any(direct[i],*(c.all(v,m) for v,m in zip(right,extra_adj[i]))))
        bad=c.any(*(c.all(f,a['neg']) for f,a in zip(found,rows)),
                  *(c.all(logic,c.any(excludes(i,seen,other,finish),excludes(i,other,seen,to_x))) for i in range(n)))
        reverse=c.any(*(c.all(h,q) for h,q in zip(other,to_x)))
        same=c.all(samexy,asked('bisa','breach','bnot'))
        positive=c.any(good,same)
        negative=c.any(bad,c.all(comparison,reverse))
        known=c.xor(positive,negative)
        yn=c.pick(c.xor(positive,q['bnot']),t.code('yes'),t.code('no'))
        opts=[(c.all(known,asked('bisa','bnot','breach','bin','bancestor',*['b'+k for k in COMPARE])),yn)]
        for flag in ['min','max']:
            opts.append((c.all(known,asked(*(flag+k for k in COMPARE))),c.pick(positive if flag=='max' else reverse,qx,qy)))
        # Multiple edges can share an extreme. Require a single distinct
        # candidate and coverage of all compared edges from that endpoint.
        for flag,endpoints,values,covered in [(top,roots,src,seen),(bottom,terminals,dst,other)]:
            hits=[c.all(a,h) for a,h in zip(active,endpoints)]
            pick=c.select(zip(first(c,hits),values))
            ambiguous=c.any(*(c.all(h,c.inv(c.same(pick,v))) for h,v in zip(hits,values)),
                            *(c.all(a,c.inv(b)) for a,b in zip(active,covered)))
            opts.append((c.all(flag,c.inv(ambiguous)),pick))
        def lookup(key,masks,values):
            opts.append((key,c.select(zip(first(c,masks),values))))
        located=c.select(zip(first(c,[c.all(h,b) for h,b in zip(seen,terminals)]),dst))
        opts.append((q['loc'],located))
        # Nested bindings: project one content-addressed result to the next key.
        def attend(rel,key,reverse=False):
            keys,values=(dst,src) if reverse else (src,dst)
            tests=[c.all(row[rel],c.same(token,key)) for row,token in zip(rows,keys)]
            return c.select(zip(first(c,tests),values))
        owner=attend('has',qx)
        item=attend('has',qx,True)
        liked=attend('like',qx)
        red=attend('color',qx,True)
        opts.extend([(q['ownedcolor'],attend('color',item)),(q['colorowner'],attend('has',red)),
                     (q['likesof'],attend('like',owner)),(q['heldbyparent'],attend('parent',owner,True)),
                     (q['likecolor'],attend('color',liked)),(q['likeowner'],attend('has',liked)),
                     (q['qlikeslikes'],attend('like',liked)),
                     (c.all(q['ownerloc'],c.any(*owner),c.inv(c.same(owner,located))),located)])
        for attr,kind in [('loccap','capital'),('loccontinent','continent')]:
            opts.append((q[attr],c.select([(c.same(located,t.code(a)),t.code(b)) for a,b in relations()[kind]])))
        for rel in ['has','color','isa','parent','like','love','know','name','home','job']:
            direct=[c.all(b,a[rel]) for a,b in zip(rows,begin)]
            inverse=[c.all(b,a[rel]) for a,b in zip(rows,to_x)]
            if rel=='isa':
                direct=[c.all(b,groups(a,'isa','color')) for a,b in zip(rows,begin)]
            if rel=='has':
                lookup(q['owner'],direct,dst)
                lookup(q['item'],inverse,src)
            else:
                if rel=='color':
                    inferred=[c.all(r['color'],s) for r,s in zip(rows,seen)]
                    explicit=c.any(*direct)
                    lookup(q['hue'],c.pick(explicit,direct,inferred),dst)
                lookup(asked('get'+rel),direct,dst)
                lookup(asked('by'+rel),inverse,src)
            if rel in ('like','love','know','has'):
                opts.append((c.all(q['b'+rel],c.any(*(c.all(d,f) for d,f in zip(direct,finish)))),t.code('yes')))
        parent=c.select(zip(first(c,[c.all(a['parent'],b) for a,b in zip(rows,to_x)]),src))
        lookup(q['grand'],[c.all(a['parent'],c.same(d,parent)) for a,d in zip(rows,dst)],src)
        allow=c.all(q['qpath'],c.inv(overflow),done,c.inv(samexy))
        opts.append((c.all(q['qpath'],c.any(allow,samexy)),qx))
        f=factual(c,t,q,qx,qy)
        opts.append((c.any(*f),f))
        answer=c.select(opts)
        primary=c.pick(c.any(*answer),answer,t.code('unknown'))
        # Verbalize a witnessed positive derivation. Withhold an explanation
        # for contradictions, missing endpoints, joins or truncated traces.
        show=c.all(q['why'],done,good,c.inv(bad),c.inv(overflow),c.inv(c.any(*path[10])) if len(path)>10 else 1)
        proof=[]
        for i,to in enumerate(path[:10]):
            frm=qx if i==0 else path[i-1]
            segment=[frm,t.code('is' if i==0 else 'implies'),to,t.code('.')]
            proof.extend([c.pick(c.any(*to),x,ZERO) for x in segment])
        proof.extend([c.pick(c.any(*path[1]),x,ZERO) for x in [t.code('therefore'),qx,t.code('is'),qy,t.code('.')]])
        out=[primary]+[c.pick(allow,a,ZERO) for a in path]
        width=max(len(out),len(proof))
        return valid,[c.pick(show,a,b) for a,b in zip(proof+[ZERO]*(width-len(proof)),out+[ZERO]*(width-len(out)))]

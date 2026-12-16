"""Compile relation frames. Only the compiler imports these constructors."""
KIN = {
    'parent':'parent', 'child':'child/kid', 'mother':'mother/mom/mum/mama',
    'father':'father/dad/papa','son':'son','daughter':'daughter',
    'sibling':'sibling','brother':'brother','sister':'sister','partner':'partner/spouse/wife/husband',
    'friend':'friend/buddy/pal'
}


def family(many):
    for kind,w in KIN.items():
        x,y=('$y','$x') if kind in ('child','son','daughter') else ('$x','$y')
        label='parent' if kind=='child' else kind
        many(label,x+' is/was '+w+' of/to '+y,x+' is/was '+y+" ' s "+w,
             y+" ' s "+w+' is/was '+x,w+' of '+y+' is '+x,y+' has '+w+' named/called '+x)
        many('kin/'+kind,'who is/was '+w+' of '+ '$x',"who is/was $x ' s "+w,
             "what is name of $x ' s "+w,'who is '+w+' to $x')
        many('verify/'+kind,'is '+x+' '+w+' of '+y,'is '+x+' '+y+" ' s "+w)
        for outer,rel in KIN.items():
            many('kin/'+kind+'/'+outer,"who is $x ' s "+w+" ' s "+rel,
                 'who is '+rel+' of '+w+' of $x','who is '+rel+" of $x ' s "+w)
    for label,word in [('sibling','sibling'),('brother','brother'),('sister','sister'),
                       ('friend','friend'),('partner','married/partner/spouse')]:
        many(label,'$x and $y are '+word)
    many('partner','$x married $y','$x is married to $y')
    many('friend','$x is friend with $y')
    for k,w in [('parent/parent','grandparent'),('child/child','grandchild'),
                ('parent/mother','grandmother/grandma/gran'),('parent/father','grandfather/grandpa'),
                ('parent/brother','uncle'),('parent/sister','aunt'),('sibling/son','nephew'),
                ('sibling/daughter','niece'),('child/son','grandson'),('child/daughter','granddaughter')]:
        many('kin/'+k,'who is '+w+' of $x',"who is $x ' s "+w)
    many('relation','how is $x related to $y','what is $x to $y')
    many('bgrand','is $x grandparent of $y',"is $x $y ' s grandparent",'is $y grandchild of $x')
    many('bancestor','is $x ancestor of $y','is $y descendant of $x')


def custody(many):
    carry='carries/holds/owns/has/buys/bought/picked/grabbed/grabs/found/fetched/fetches/took/takes/received/receives/got/gets/keeps/kept/collected/collects/obtained/acquired/borrowed/borrows'
    give='gives/gave/gifted/lent/lends/loaned/hands/handed/passed/passes/sold/sells/tossed/sent/sends/delivered/transferred/returned/returns/mailed/offered'
    motion='went/moved/traveled/travelled/walked/goes/moves/returned/ran/runs/walks/heads/headed/journeyed/came/flew/drove/relocated/returned/strolled/jogged/marched/rode/sailed/wandered/hurried/travels/dashed/rushed'
    place='put/puts/placed/places/left/leaves/dropped/drops/hid/hides/kept/keeps/put/stashed/slid/stored/stores/packed/packs/set/sets/laid/lay/tucked/moved/moves/threw/locked/tossed/inserted/put/carried'
    situated='is/was/lives/lived/resides/stays/remains/sits/sat/lies/stands/stood/sleeps/waits/belongs/works/arrived/emerged/appeared'
    containment='in/inside/at/on/within/into/onto/under/behind'
    many('in','$x '+motion+' to/into/towards/toward/inside/through $y','$x '+motion+' back/over/out/home to/into $y',
         '$x '+motion+' from $z to/into $y','$x '+situated+' '+containment+' $y',
         '$x '+situated+' now/currently/still/also '+containment+' $y',
         '$x is/was placed/kept/located/put/hidden/left/found/stored/sitting/standing/resting/lying '+containment+' $y',
         '$x is/was '+containment+' of $y','in/inside/within $y is/sits/lies $x',
         '$x visits/visited/enters/entered/reaches/reached $y','$x ends/ended up '+containment+' $y',
         '$x now/then/later '+motion+' to/into $y','$y contains/contained/encloses/includes $x',
         '$z '+place+' $x '+containment+' $y','$z '+place+' $x from $w to/into $y',
         '$z brought/brings/took/takes/transported/moved $x to/into $y',
         '$x was/is taken/carried/brought/moved/transported to/into $y',
         '$x was/is moved from $z to $y','$x '+motion+' to $y with $z')
    many('has','$y '+carry+' $x','$y picked/picks up $x','$y picked/picks $x up',
         '$x now/currently belongs to $y','$x belongs/belonged to $y',
         '$x is/was now/currently owned/held/carried by $y','$x is/was with $y',
         '$y is/was holding/carrying/keeping $x','$y has/had taken/received/bought/collected $x',
         '$y has/had picked up $x','$y now/still/currently '+carry+' $x',
         '$z '+give+' $x to $y','$z '+give+' $y $x','$z '+give+' $x over/back to $y',
         '$y got/received/borrowed/took/bought/grabbed/acquired/gets/receives/takes/collected $x from $z',
         '$x was/is given/handed/passed/sold/lent/sent/returned to $y by $z',
         '$x was/is taken/collected/bought by $y','$x was/is picked up by $y',
         '$x was/is given/handed/passed to $y','$y was/is given/handed/passed $x','$y had $x')
    many('release','$y dropped/drops/discarded/left/abandoned $x','$y put/puts $x down',
         '$y put/puts down $x','$y let go of $x')
    many('owner','who '+carry+' $x now/currently/last','who now/currently/still '+carry+' $x',
         'who is/was holding/carrying/keeping $x now/currently','who is/was now/currently carrying/holding $x',
         'who has/holds/owns/carries $x right now','who is/was in possession of $x',
         "whose $x is it/this",'who ended/ends up with $x','who is $x with',
         'who is $x held/owned/carried by','who does $x now/currently belong to',
         'who received/got/took $x','who is carrying $x right now','who was given/handed $x',
         'who did $z give/hand/pass/sell/lend $x to','to whom did $z give/hand/pass/sell/lend $x',
         'who did $z give/hand/pass/sell/lend $x','who has possession of $x')
    many('item','what is $x now/currently holding/carrying','what does $x now/currently have/hold/own/carry',
         'what does $x have/hold/own/carry now/currently','what did $x pick up','which/what item/object does $x have/hold/own/carry')
    many('bhas','does $y have/own/hold/carry $x now','does $y now/still have/hold/carry/own $x',
         'is $y holding/carrying $x','is $x with $y','does $x belong to $y')
    many('loc','where is/was $x at','where did $x move/go/walk/travel/head to',
         'where is/was $x kept/stored/hidden/held/found','where did $z leave/put/place/store/drop/hide $x',
         'where can $x be found','where would $x be','where does $x end up',
         'where is $x going','what/which is location of $x',"what is $x ' s location",
         'in/at what/which room/place/city/country is $x','what/which room/place/city/country is $x in now',
         'where is $x at moment','where can we find $x','where is/are $x today')
    many('container','what/which box/container/bag is $x in/inside','what is $x inside/in',
         'what contains $x directly','where did $z put $x into')
    many('contents','what is in/inside/within $x','what does $x contain','what is inside of $x')
    many('bin','is $x now/still/currently in/at/inside/within $y','is $x in/at/inside $y now/currently',
         'can $x be found in/inside $y')
    many('qprior_in','where was $x before/previously/earlier','where was $x before that','where was $x before $y',
         'where was $x before moving/going to $y','where did $x come from',
         'where was $x right before $y','where did $x live before')
    many('qprior_has','who had/held/owned/carried $x before/earlier/previously','who had/held/owned/carried $x before that',
         'who had/held/owned/carried $x before $y','who used to have $x',
         'who gave/handed/passed/sold/lent $x to $y','who gave/handed/passed/sold/lent $y $x',
         'who did $y get/receive/take/borrow $x from')
    many('first_in','where was $x initially/originally/first','where did $x start','where did $x start out',
         'where was $x at first','where was $x at start','where was $x in beginning')
    many('first_has','who had/owned/held $x first/initially/originally','who first had/owned/held $x',
         'who originally/initially had/owned/held $x','who was original owner of $x')
    many('first_color','what/which color/colour was $x originally/initially/first','what was original color/colour of $x')
    many('qprior_color','what/which color/colour was $x before/previously/earlier')
    many('isa','$x changed/turned/became $y','$x is now/currently $y','actually $x is $y',
         '$x is now painted $y','$x has become $y')
    many('hue','what/which is color/colour of $x now','what/which color/colour is $x currently',
         'what/which color/colour is $x right now','what/which color/colour is $x painted',
         "what is $x ' s color/colour")


def logical(many):
    who='something/it/someone/one/anyone/somebody/person/thing'
    many('isa','if/when $w is $x then it is $y','if/when $w is $x it is $y',
         'all/every $x tend to be $y','all/any $x must also be $y',
         '$x are always/usually/also $y thing','anyone/everyone who is $x is $y')
    many('bisa','is/are $x therefore $y','is/are $x also $y','are/is $x necessarily $y',
         'does it follow that $x is $y','does it follow that all $x are $y',
         'are all $x necessarily $y','could we conclude that $x is $y')
    many('neg','all/every/each $x thing/person is/are not $y','no $x person is/are $y',
         'no $x is/are ever $y','nothing $x is $y','no $x can be $y',
         '$x never is/are $y','$x is/are never $y','if $x then never $y',
         'all/every $x cannot $y','$x does/do not $y',"$x doesn ' t $y","$x can ' t $y")
    many('isa','each/every/any/all $x person/thing/one is/are $y',
         'each/every/any/all $x person/thing/one is/are also $y','each/every/all $x must be $y',
         'any/all $x are $y','all $x will be $y',
         '$x is/was both $y','$x is/was still $y','$x implies/means being $y',
         'being $x implies/means being $y','being $x implies/means $y')
    left='if/when/whenever '+who+' is $x'
    for right in ['then it/they/he/she/one is/are','it/they/he/she/one is/are','then it/they will be']:
        many('isa',left+' '+right+' $y',left+' '+right+' also $y')
        many('neg',left+' '+right+' not/never $y')
    many('bisa','does that/this mean $x is $y','can we say/deduce that $x is $y',
         'does this/that imply that $x is $y','would $x be $y','should $x be $y',
         'is/are $x definitely/always/still/indeed $y','must $x also be $y',
         'is/are $x $y too/also','is/are $x $y or not','are all $x also $y',
         'can you conclude/infer that $x is $y','is it possible that $x is $y',
         'can we conclude/infer $x is $y','is it true $x is $y',
         'can $x be $y','is/are every/each $x also $y','would $x also be $y')
    many('bnot',"isn ' t $x $y","is/are $x never $y",'can we conclude that $x is not $y')
    many('why','why is/was $x also $y','how do we/you know $x is $y','show why $x is $y')
    many('followwhy','how do we know','how so','explain that','can you explain','why is that','how did you get that')


def comparisons(rule,many,compare,extrema):
    """Each direction reuses the same canonical orientation independent of syntax."""
    aliases={'larger':'larger/bigger/greater','smaller':'smaller/tinier',
             'above':'above/over','below':'below/under/beneath',
             'before':'before/ahead','after':'after/behind',
             'pricier':'pricier/costlier','cheaper':'cheaper',
             'faster':'faster/quicker','slower':'slower',
             'stronger':'stronger/tougher','hotter':'hotter/warmer','colder':'colder/cooler'}
    timeword='comes/came/happens/happened/occurs/occurred/starts/started/finishes/finished/arrives/arrived/ends/ended/runs/goes/went/takes/took/falls/fell'
    plural='who/which/what'
    noun='one/person/thing/object/item/animal/runner/student/candidate/option/event/task/child/city/box'
    for rel,other in compare.items():
        supers=extrema.get(rel,(rel[:-2]+'est',other[:-2]+'est'))
        for flip,side in enumerate((rel,other)):
            direction=rel in ('north','east','left')
            position=direction or rel in ('above','before')
            word=aliases.get(side,side)
            adj=word if rel!='before' else ('later' if flip else 'earlier')
            mid=' of' if direction else '' if rel in ('above','before') else ' than'
            cmp=word+mid
            choice=('min' if flip else 'max')+rel
            extreme=('bottom' if flip else 'top')+rel
            neighbor=('after/' if flip else 'before/')+rel
            sup=supers[flip]
            if not position:
                many(extreme,'who/what/which is/was '+adj,'which/what '+noun+' is/was '+adj,
                     'who/what/which of two is/was '+adj)
            if side=='pricier': sup+='/costliest'
            if side=='faster': sup+='/quickest'
            if side=='hotter': sup+='/warmest'
            if side=='colder': sup+='/coolest'
            verb='is/was/comes/came/goes/went/happens/happened/occurs/occurred/arrives/arrived/finishes/finished' if rel=='before' else 'is/was'
            # Read a binary predicate with an unbound subject before the
            # optional-comma variant of a choice between two named arguments.
            many(neighbor,'who/what/which '+verb+' '+cmp+' $x','which/what '+noun+' '+verb+' '+cmp+' $x')
            many(choice,'who/which/what is/was '+adj+' $x or/and/vs/versus $y',
                 'who/which/what is/was '+adj+' $x $y',
                 'which/who of $x and/or $y is/was '+adj,
                 'who/which/what of two is '+adj+' $x or $y',
                 'who/which/what is '+adj+' of $x and $y',
                 'between/among $x and/or $y who/what/which is/was '+adj,
                 'of $x and/or $y who/what/which is/was '+adj,
                 'of/between $x and/or $y which/who '+noun+' is/was '+adj,
                 'which/what '+noun+' is/was '+adj+' $x or/and $y',
                 '$x or/and/vs $y who/which/what is/was '+adj,
                 'who/which/what is/was '+adj+' between $x and/or $y',
                 'who/which/what is/was '+adj+' one $x or $y',
                 'who/which/what is/was '+adj+' of two $x or $y',
                 'who/which/what is '+adj+' among $x and/or $y',
                 'is/was $x or $y '+adj,
                 'which/who is '+adj+' $x or is it $y')
            many(extreme,'who/which/what '+verb+' '+sup,'which/what '+noun+' '+verb+' '+sup,
                 'who/which/what '+verb+' '+sup+' of all/them',
                 'who/which/what '+verb+' '+sup+' of them/all three/two/all',
                 'who/what is/was '+sup+' '+noun,
                 'who/what is/was '+sup+' in group',
                 'who/what is/was '+sup+' overall',
                 'who/which/what '+verb+' '+sup+' one',
                 'which '+noun+' '+verb+' '+sup+' of all')
            comparisons=[cmp]
            if rel=='before':
                comparisons.extend([adj+' than','behind' if flip else 'ahead of'])
                many(choice,plural+' '+timeword+' '+sup+'/'+adj+' $x or/and $y',
                     'between $x and $y who/which/what '+timeword+' '+sup+'/'+adj,
                     'which/what '+noun+' '+timeword+' '+sup+'/'+adj+' $x or $y',
                     'which of $x and/or $y '+timeword+' '+sup+'/'+adj)
                many(extreme,plural+' '+timeword+' '+sup,'which/what '+noun+' '+timeword+' '+sup,
                     'what/which '+noun+' do i do '+sup, 'what/which '+noun+' should i do '+sup)
                rule(rel,'$x '+('follows/followed/succeeds' if flip else 'precedes/preceded')+' $y',flip)
                rule('b'+rel,'does/did $x '+('follow/succeed' if flip else 'precede')+' $y',flip)
                rule(rel,'$x must/should/has/needs be '+cmp+' $y',flip)
                rule(rel,'$x has/needs to be '+cmp+' $y',flip)
                rule(rel,'$x must/should come/happen/go/occur/start/finish '+cmp+' $y',flip)
                rule(rel,'do $x '+cmp+' $y',flip)
                rule(rel,'$x must/should be done/completed '+cmp+' $y',flip)
                rule(rel,'$x is/was scheduled/planned '+cmp+' $y',flip)
            if direction:
                comparisons.extend(['to '+cmp,word])
                if rel=='left': comparisons+=['on '+cmp,'on/at '+word+' side of']
            if rel=='cheaper':
                comparisons+=['more expensive than','less affordable than'] if flip else ['less expensive than','more affordable than']
                rule(rel,'$x costs/cost '+('more' if flip else 'less')+' than $y',flip)
                many(choice,'which/what is '+('more' if flip else 'less')+' expensive $x or $y',
                     'which/what costs '+('more' if flip else 'less')+' $x or $y')
                many(extreme,'which/what is '+('most' if flip else 'least')+' expensive')
            if rel=='heavier':
                rule(rel,'$x weighs/weighed '+('less' if flip else 'more')+' than $y',flip)
                many(choice,'who/which/what weighs '+('less' if flip else 'more')+' $x or/and $y')
                many(extreme,'who/what weighs '+('least' if flip else 'most'))
            if rel=='faster':
                rule(rel,'$x runs/ran/swims/moves/walks/drives '+cmp+' $y',flip)
                many(choice,'who runs/swims/moves/walks '+word+' $x or $y')
                many(extreme,'who runs/moves/swims/walks '+sup)
            for unit in comparisons:
                action='is/was/sits/sat/lies/stands/stood/stays/appears/remains/lives' if position else 'is/was/looks/seems/appears/remains'
                rule(rel,'$x '+action+' '+unit+' $y',flip)
                rule(rel,'$x '+unit+' $y',flip)
                rule('b'+rel,'is/was $x '+unit+' $y',flip)
                rule('b'+rel,'is/was it true that $x is/was '+unit+' $y',flip)
                rule('b'+rel,'does/did $x sit/stand/lie/come/happen/occur/start/finish/arrive/end/run/go '+unit+' $y',flip)
                rule('b'+rel,'will/would $x be/come/happen/occur/start/finish/arrive/end/run/go '+unit+' $y',flip)
                rule('b'+rel,'can we conclude/infer that $x is '+unit+' $y',flip)
                if rel=='before':
                    rule(rel,'$x '+timeword+' '+unit+' $y',flip)
                if not position:
                    base={'larger':'large','wider':'wide','heavier':'heavy','pricier':'pricey'}.get(side,side[:-2])
                    rule(rel,'$x is/was not as '+base+' as $y',not flip)


def bind_relations(c,t,rows,src,dst,extra,begin,to_x,finish,from_y,q,qx,qy,opts,first,compare):
    """Two typed hops use a selected relation mask at each step.
    All typed and untyped family questions share these two content memories.
    """
    A,O,N=c.all,c.any,c.inv
    def lookup(tests,values): return c.select(zip(first(c,tests),values))
    def test(rows_i,relation):
        return rows_i['parent' if relation=='child' else relation]
    def masks(step):
        channels={k:[] for k in KIN}
        for tag,signal in q.items():
            parts=tag.split('/')
            if parts[0]=='kin' and step<len(parts):
                channels[parts[step]].append(signal)
        return {k:O(*signals) for k,signals in channels.items()}
    forward=['child','son','daughter','sibling','friend','partner']
    reverse=['parent','mother','father','brother','sister','sibling','friend','partner']
    def step(mask,left,right):
        def active(r,keys): return O(*(A(mask[k],test(r,k)) for k in keys))
        fwd=[A(a,active(r,forward)) for r,a in zip(rows,left)]
        rev=[A(b,active(r,reverse)) for r,b in zip(rows,right)]
        return lookup(fwd+rev,list(dst)+list(src))
    m1,m2=masks(1),masks(2)
    first_key=step(m1,begin,to_x)
    second_key=step(m2,[c.same(v,first_key) for v in src],[c.same(v,first_key) for v in dst])
    def match(r,k,direct,reverse):
        return A(test(r,k),O(direct,reverse) if k in ('partner','friend','sibling') else direct)
    direct=[A(b,e) for b,e in zip(begin,finish)]
    inverse=[A(b,e) for b,e in zip(to_x,from_y)]
    for k in KIN:
        verify=O(*(match(r,k,d,e) for r,d,e in zip(rows,direct,inverse)))
        opts.append((A(q['verify/'+k],verify),t.code('yes')))
    # Common-parent projection supplies a missing sibling fact. Directly
    # asserted sibling links take precedence over the inferred candidate.
    parent=lookup([A(r['parent'],b) for r,b in zip(rows,to_x)],src)
    parent2=lookup([A(r['parent'],b) for r,b in zip(rows,finish)],src)
    sibling=lookup([A(r['parent'],N(b),c.same(v,parent)) for r,b,v in zip(rows,to_x,src)],dst)
    related=O(*(A(r['parent'],e,c.same(v,parent)) for r,e,v in zip(rows,finish,src)))
    opts.append((A(q['verify/sibling'],related,N(c.same(qx,qy))),t.code('yes')))
    has_nested=O(*m2.values())
    one=c.pick(A(m1['sibling'],N(O(*first_key))),sibling,first_key)
    opts.append((O(*m1.values()),c.pick(has_nested,second_key,one)))
    # The parent-to-child direction is invariant even for inverse grammar.
    present={k:O(*(A(r[k],f) for r,f in zip(rows,direct))) for k in ('parent','mother','father','brother','sister','partner','friend','sibling')}
    reverse_rel={k:O(*(A(r[k],f) for r,f in zip(rows,inverse))) for k in ('parent','son','daughter','partner','friend','sibling')}
    grandchild=O(*(A(r['parent'],f,c.same(v,parent)) for r,f,v in zip(rows,from_y,dst)))
    grandparent=O(*(A(r['parent'],f,c.same(v,parent2)) for r,f,v in zip(rows,begin,dst)))
    # Intersect the two parent and sibling neighborhoods rather than guessing gender.
    def relative(role):
        return O(*(A(r[role],f,c.same(v,parent2)) for r,f,v in zip(rows,begin,dst)))
    def parent_sibling(p,srcmask,dstmask):
        return O(*(A(r['sibling'],O(A(b,c.same(v,p)),A(e,c.same(u,p))))
                   for r,b,e,u,v in zip(rows,srcmask,dstmask,src,dst)))
    inverse_collateral=parent_sibling(parent,from_y,finish)
    cousin=parent_sibling(parent,[c.same(u,parent2) for u in src],[c.same(v,parent2) for v in dst])
    opts.append((A(q['bgrand'],grandparent),t.code('yes')))
    labels=['mother','father','parent','son','daughter','child','brother','sister','sibling','partner','friend','grandparent','grandchild']
    hits=[present['mother'],present['father'],present['parent'],reverse_rel['son'],reverse_rel['daughter'],reverse_rel['parent'],
          present['brother'],present['sister'],O(present['sibling'],reverse_rel['sibling'],A(related,N(c.same(qx,qy)))),
          O(present['partner'],reverse_rel['partner']),O(present['friend'],reverse_rel['friend']),grandparent,grandchild]
    labels+=['aunt','uncle','cousin']
    hits+=[relative('sister'),relative('brother'),A(cousin,O(*parent),O(*parent2))]
    # For an unspecified sibling's gender only a known child role supplies a label.
    for role,title in [('daughter','niece'),('son','nephew')]:
        labels.append(title)
        hits.append(A(inverse_collateral,O(*(A(r[role],f) for r,f in zip(rows,to_x)))))
    opts.append((q['relation'],c.select(zip(first(c,hits),[t.code(w) for w in labels]))))
    for prefix,which,tokens in [('before/',to_x,src),('after/',begin,dst)]:
        gate={k:q[prefix+k] for k in compare}
        candidates=[A(b,O(*(A(r[k],gate[k]) for k in compare))) for b,r in zip(which,rows)]
        opts.append((O(*gate.values()),lookup(candidates,tokens)))
    opts.append((q['container'],lookup([A(r['in'],b) for r,b in zip(rows,begin)],dst)))
    opts.append((q['contents'],lookup([A(r['in'],b) for r,b in zip(rows,to_x)],src)))
    # Mark overwrite events instead of discarding them. If an anchor
    # destination is given, skip through its latest occurrence first.
    for kind in ('in','has','color'):
        label='prior_'+kind
        crossed=N(O(*qy))
        tests=[]
        all_events=[]
        for row,b,e in zip(rows,begin,finish):
            tests.append(A(b,row[label],crossed))
            all_events.append(A(b,O(row[label],row[kind])))
            crossed=O(crossed,A(b,e,O(row[label],row[kind])))
        history=lookup(tests,dst)
        oldest=lookup(all_events[::-1],dst[::-1])
        if kind=='has':
            before=[A(h,O(e,N(O(*qy)))) for h,e in zip(all_events,finish)]
            sender=lookup(before,extra)
            history=c.pick(O(*sender),sender,history)
            first_sender=lookup(all_events[::-1],extra[::-1])
            oldest=c.pick(O(*first_sender),first_sender,oldest)
        opts.append((q['q'+label],history))
        opts.append((q['first_'+kind],oldest))


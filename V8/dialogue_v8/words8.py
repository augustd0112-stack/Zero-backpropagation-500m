"""Compiler-only semantic joins and productive lexical transformations.

A relation R is a partial function from a source word to another lexical
coordinate. R(u)=v and R(w) defined enables the analogy u:v :: w:R(w).
The same projections serve direct transforms, pair verification and
follow-ups. Tables are compiled away. The executor receives threshold rows.
"""
import language
import knowledge
import enrich6
import graph
import witness

# Productive adjective subclasses. The suffix rules are shared.
_BASE_DEGREES = """
bright brown clean clear cold cool dark deep fast firm fresh full green hard
high kind light long loud low near new old quiet rich rough sharp short slow
small smart smooth soft strong sweet tall thick thin warm weak wild young
cheap great sweet quick bold proud plain sharp black short loud calm tight
"""
_DOUBLE = 'big hot fat wet red sad fit slim flat thin glad mad dim'
_FINAL_E = 'nice large white fine wide safe close brave rare wise strange late blue pale simple cute pure'
_Y = 'happy lazy busy sunny dry heavy early pretty easy funny hungry angry lucky silly dirty noisy healthy tidy cloudy tasty tiny scary friendly empty wealthy sleepy windy'
_ANALYTIC = """
beautiful difficult useful important intelligent interesting comfortable
expensive popular dangerous exciting reliable careful honest peaceful
patient powerful famous common modern creative effective efficient
complicated attractive elegant enjoyable colorful helpful successful
"""
# Source, offspring, voice, group and shelter slots. A dash means unknown.
ANIMALS = """
dog puppy bark pack kennel
cat kitten meow clowder -
cow calf moo herd barn
horse foal neigh herd stable
sheep lamb bleat flock pen
goat kid bleat herd pen
lion cub roar pride den
tiger cub roar - den
wolf pup howl pack den
elephant calf trumpet herd -
bear cub growl - den
pig piglet oink herd sty
chicken chick cluck flock coop
duck duckling quack flock nest
goose gosling honk flock nest
swan cygnet hiss flock nest
owl owlet hoot - nest
eagle eaglet screech - nest
bird chick chirp flock nest
frog tadpole croak - -
deer fawn - herd -
fox kit bark - den
bee larva buzz swarm hive
fish fry - school -
whale calf - pod -
dolphin calf - pod -
kangaroo joey - mob -
rabbit kit - colony burrow
mouse pup squeak - nest
donkey foal bray herd stable
snake hatchling hiss - -
monkey infant chatter troop -
giraffe calf - herd -
bat pup - colony cave
camel calf - herd -
zebra foal - herd -
"""
# Verbs and roles. Ambiguous inverse labels are left unbound.
WORK = """
teach teacher read reader write writer sing singer dance dancer paint painter
draw artist bake baker cook cook sew tailor build builder drive driver fly pilot
act actor direct director compose composer play player swim swimmer run runner
ride rider photograph photographer invent inventor edit editor sell seller
buy buyer design designer work worker manage manager farm farmer
program programmer observe observer report reporter explore explorer
investigate investigator translate translator lead leader research researcher
speak speaker study student visit visitor travel traveler produce producer
listen listener collect collector train trainer garden gardener coach coach
perform performer race racer climb climber score scorer help helper
win winner lose loser create creator conduct conductor ski skier
"""
# Agent and work product, tool and function.
PRODUCT = """
author book poet poem sculptor sculpture composer music painter painting
photographer photograph architect blueprint baker bread tailor clothing
carpenter furniture farmer crops gardener flowers musician music
journalist article programmer software potter pottery filmmaker film
writer book artist art inventor invention chef meal playwright play
"""
TOOLS = """
pen write pencil write brush paint broom sweep saw cut scissors cut
knife cut shovel dig spade dig eraser erase ruler measure scale weigh
camera photograph microphone record oven bake refrigerator cool
spoon eat fork eat needle sew key unlock glue stick clock tell
"""
def pairs(source):
    words=source.split()
    assert len(words)%2==0
    return dict(zip(words[::2],words[1::2]))


def inverse(data):
    seen={}
    for k,v in data.items():
        if v in seen and seen[v]!=k:seen[v]=None
        else:seen[v]=k
    return {k:v for k,v in seen.items() if v}


def degrees():
    rows={}
    for stem in _BASE_DEGREES.split():rows[stem]=(stem+'er',stem+'est')
    for stem in _DOUBLE.split():rows[stem]=(stem+stem[-1]+'er',stem+stem[-1]+'est')
    for stem in _FINAL_E.split():rows[stem]=(stem+'r',stem+'st')
    for stem in _Y.split():rows[stem]=(stem[:-1]+'ier',stem[:-1]+'iest')
    rows.update(good=('better','best'),bad=('worse','worst'),far=('farther','farthest'),
                many=('more','most'),much=('more','most'),little=('less','least'))
    return rows


def dictionary():
    result={}
    _,nouns,_,_=enrich6.data()
    plural={n:enrich6.pl(n) for n in nouns if n not in enrich6.MASS|enrich6.PROPER}
    plural.update(language.nouns())
    plural.update(pairs('''goose geese mouse mice person people man men woman women
        child children tooth teeth foot feet ox oxen deer deer sheep sheep moose moose
        goose geese fish fish aircraft aircraft knife knives wolf wolves wife wives
        leaf leaves roof roofs hero heroes piano pianos photo photos shelf shelves
        life lives half halves scarf scarves hoof hooves elf elves thief thieves
        analysis analyses crisis crises axis axes basis bases thesis theses
        diagnosis diagnoses hypothesis hypotheses oasis oases parenthesis parentheses
        criterion criteria phenomenon phenomena datum data bacterium bacteria
        fungus fungi cactus cacti nucleus nuclei matrix matrices appendix appendices
        series series species species equipment equipment quiz quizzes church churches
        city cities story stories toy toys potato potatoes tomato tomatoes
        echo echoes mosquito mosquitoes sheep sheep octopus octopuses'''))
    result['plural']=plural
    result['singular']=inverse(plural)
    paradigms=language.paradigms()
    extra=[('lie','lies','lay','lain','lying'),('tie','ties','tied','tied','tying'),('die','dies','died','died','dying')]
    paradigms.extend(r for r in extra if r[0] not in {p[0] for p in paradigms})
    for i,key in enumerate(('lemma','third','past','participle','progressive')):
        result[key]={row[0]:row[i] for row in paradigms} if i else {
            word:row[0] for row in paradigms for word in row[1:] if word!=row[0]}
    result['lemma'].update(are='be',were='be',am='be')
    d=degrees()
    result['comparative']={k:v[0] for k,v in d.items()}
    result['superlative']={k:v[1] for k,v in d.items()}
    result['positive']={**inverse(result['comparative']),**inverse(result['superlative'])}
    result['adverb']={w:w+'ly' for w in (_ANALYTIC+' '+_BASE_DEGREES+' '+_FINAL_E).split()
        if w not in 'fast long hard near high low late blue white brown new green old small black tall simple close wide'.split()}
    result['adverb'].update({w:w[:-1]+'ily' for w in _Y.split() if w not in 'friendly early'.split()})
    result['adverb'].update(good='well',bad='badly',late='late',fast='fast',hard='hard',early='early',simple='simply',gentle='gently',
                            true='truly',possible='possibly',terrible='terribly',automatic='automatically',basic='basically')
    result['adjective']=inverse(result['adverb'])
    animals=[row.split() for row in ANIMALS.splitlines() if row.strip()]
    for idx,label in enumerate(('young','sound','group','home'),1):
        result[label]={row[0]:row[idx] for row in animals if row[idx]!='-'}
    result['parent']=inverse(result['young'])
    result['agent']=pairs(WORK)
    result['action']=inverse(result['agent'])
    result['product']=pairs(PRODUCT)
    result['tool']=pairs(TOOLS)
    result['maker']=inverse(result['product'])
    return result


def lexical(c,t,s,g):
    A,O,N=c.all,c.any,c.inv
    h,b=s.has,s.start
    # Keep a small queue of content words. It is independent of whether
    # the words are in the dictionary, so unknown operands cannot vanish.
    with c.phase('read'):
        drop=t.is_(*'''a an the of for from to what how which when where who as is are that this
            called give me tell please find write transform convert form words word
            conjugate conjugation tense voice in into it and or about than with
            now then its does do did you would could can change another like name
            singular singularize singularise plural pluralize pluralise verb noun adjective
            comparative superlative adverb adverbial third person simple continuous perfect
            present past positive progressive participle infinitive gerund base lemma
            young baby offspring animal group collective make sound makes sounds call
            also say saying version example english spell these their kind her his'''.split())
        prev=graph.lex(c,t,s.history[0],'of for to about and from than as'.split())
        ambiguous=t.is_(*'do did does write make baby person say sound call example name spell form word change give young English'.lower().split())
        write=A(t.word,O(N(drop),A(ambiguous,prev)))
        bits=c.reg(4)
        c.set(bits,c.pick(write,[1]+bits[:-1],bits))
        queue=[]
        for i in range(3):
            row=c.reg(16)
            take=A(write,N(bits[i]),bits[i-1] if i else 1)
            c.set(row,c.pick(take,t.id,row))
            queue.append(row)
        last=c.reg(16)
        c.set(last,c.pick(t.word,t.id,last))
    first,second,third=queue
    safe=A(N(O(*s.numeral)),N(s.count[-1]),
           N(h('story','poem about','sentence','explain','why','example of','compare','my','your','if','than','more than','imaginary','meaning','not','never','letter/letters')))
    one=A(bits[0],N(bits[1]))
    two=A(bits[1],N(bits[2]))
    three=A(bits[2],N(bits[3]))
    analogy=A(safe,three,O(h('is to','analogy'),A(h(':'),h('::','as',': :'))))
    check=A(two,b('is/are','would','can','do/does'),N(h('what','how','who','which')))
    dictionary_rows=dictionary()
    # Last noun is another route into the inflection table for words
    # that are homographs of instruction tokens, such as "person".
    arg=c.pick(O(one,two,three),first,last)
    cache={}
    def match(w,token):
        key=(w,tuple(token))
        if key not in cache:
            t.code(w)
            cache[key]=c.match(token,t.lex[w])
        return cache[key]
    def project(data,w):
        return c.select([(match(x,w),t.code(y)) for x,y in sorted(data.items())])
    triggers={
        'young':O(h('a baby','baby animal','young of','offspring','young one','baby of'),A(h('baby'),N(h('plural','singular','form','of baby','and baby')))),
        'sound':h('what sound','which sound','sounds','noise','say'),
        'group':h('collective noun','group of','group called'),
        'plural':h('plural','pluralize','pluralise'),
        'singular':h('singular','singularize','singularise'),
        'participle':h('past participle','perfect form'),
        'progressive':h('present participle','gerund','progressive','continuous','ing form'),
        'third':h('third person','singular present'),
        'past':A(h('past','past tense'),N(h('past midnight','half past','quarter past'))),
        'lemma':h('base form','infinitive','lemma','base verb'),
        'comparative':h('comparative'),
        'superlative':h('superlative'),
        'positive':h('positive form','base adjective'),
        'adverb':h('adverb','adverbial'),
        'adjective':h('adjective of','adjective for','adjective form'),
        'agent':h('person who','agent noun'),
    }
    # Word order in the instruction should not decide between "past"
    # and "past participle". More specific grammatical features prevail.
    priority='participle progressive third lemma comparative superlative positive adverb adjective agent group young sound past plural singular'.split()
    masks=graph.first(c,[triggers[key] for key in priority])
    enabled=dict(zip(priority,masks))
    requested=O(*masks)
    last_mode=c.state(len(dictionary_rows))
    last_word=c.state(16)
    refer=A(O(*last_mode),h('its','of it','that word','the same word'),N(bits[0]))
    follow=A(O(*last_mode),N(requested),one,b('what/how about','and','now','then'),N(s.count[5]))
    arg=c.pick(refer,last_word,arg)
    base_lemma=project(dictionary_rows['lemma'],arg)
    past_arg=c.pick(O(*base_lemma),base_lemma,arg)
    to_single=project(dictionary_rows['singular'],arg)
    normalized=c.pick(O(*to_single),to_single,arg)
    queries=[]
    candidates=[]
    tested=[]
    verbkeys={'past','third','progressive','participle'}
    for i,(relation,table) in enumerate(dictionary_rows.items()):
        left=arg
        if relation in verbkeys:left=past_arg
        if relation in {'young','sound','group','home'}:left=normalized
        x=project(table,left)
        y=project(table,third)
        if relation in ('comparative','superlative'):
            # More/most is a separate token for long adjectives.
            multi=graph.lex(c,t,arg,_ANALYTIC.split())
            x=c.pick(multi,arg,x)
        offered=A(O(*x),O(enabled.get(relation,0),A(follow,last_mode[i])))
        if relation=='sound':
            offered=A(offered,h('sound','noise','what does','what do'))
        queries.append((offered,x))
        direct=A(O(*x),c.same(x,second))
        reverse=A(O(*arg),c.same(arg,project(table,second))) if relation in priority else 0
        tested.append(A(enabled.get(relation,0),O(direct,reverse)))
        candidates.append((A(direct,O(*y),N(c.same(first,second))),y))
    binding=graph.first(c,[v for v,_ in candidates])
    transfer=c.select([(gate,y) for gate,(_,y) in zip(binding,candidates)])
    selected=[flag for flag,_ in queries]
    result=c.select(queries)
    instruction=O(b('what/which/how/who','give/tell/write/name/convert/change/find/please','pluralize/pluralise/singularize/singularise','plural/singular/comparative/superlative','past/present/gerund/base/lemma/infinitive/adverb'),h('?'))
    trigger=A(safe,O(follow,A(requested,instruction,O(one,refer,N(bits[0])))),N(analogy),O(*result))
    multi=graph.lex(c,t,arg,_ANALYTIC.split())
    lkeys=list(dictionary_rows)
    prefix=A(multi,O(selected[lkeys.index('comparative')],selected[lkeys.index('superlative')]))
    answer=g.act(trigger,g.either(prefix,g.either(selected[lkeys.index('comparative')],'more','most')),result)
    quiz=g.act(A(analogy,O(*transfer)),transfer)
    g.act(A(safe,requested,check,O(*selected)),g.either(O(*tested),'yes','no'))
    witness.line(c,quiz,first,'→',second,'and',third,'→',transfer)
    c.write(last_mode,[O(A(answer,a),A(quiz,d)) for a,d in zip(selected,binding)])
    c.write(last_word,c.pick(quiz,third,c.pick(answer,arg,[0]*16)))





# Geography is a join through a country key. No string is parsed by
# software at inference. Existing country coordinates and additional
# unambiguous identities are available in either direction.
EXTRA='''
belarus minsk europe
moldova chisinau europe
luxembourg luxembourg europe
malta valletta europe
montenegro podgorica europe
armenia yerevan asia
india delhi asia
taiwan taipei asia
afghanistan kabul asia
cambodia phnom+penh asia
maldives male asia
laos vientiane asia
bhutan thimphu asia
oman muscat asia
kuwait kuwait+city asia
bahrain manama asia
yemen sanaa asia
syria damascus asia
kyrgyzstan bishkek asia
tajikistan dushanbe asia
uzbekistan tashkent asia
thailand bangkok asia
botswana gaborone africa
ethiopia addis+ababa africa
cameroon yaounde africa
mali bamako africa
namibia windhoek africa
libya tripoli africa
angola luanda africa
tanzania dodoma africa
zambia lusaka africa
mozambique maputo africa
somalia mogadishu africa
madagascar antananarivo africa
malawi lilongwe africa
liberia monrovia africa
gabon libreville africa
togo lome africa
burundi gitega africa
mexico mexico+city america
argentina buenos+aires america
suriname paramaribo america
guyana georgetown america
belize belmopan america
honduras tegucigalpa america
nicaragua managua america
haiti port+au+prince america
bahamas nassau america
barbados bridgetown america
dominica roseau america
samoa apia oceania
tonga nukualofa oceania
vanuatu port+vila oceania
south+korea seoul asia
new+zealand wellington oceania
costa+rica san+jose america
saudi+arabia riyadh asia
united+arab+emirates abu+dhabi asia
'''
def geography(c,t,s,g):
    A,O,N=c.all,c.any,c.inv
    h,b=s.has,s.start
    P,E,act=g.phrase,g.either,g.act
    raw={}
    southern=set('argentina brazil chile venezuela ecuador peru paraguay uruguay colombia suriname guyana'.split())
    for line in (knowledge.COUNTRIES+'\n'+EXTRA).splitlines():
        if not line.strip():continue
        country,city,region=line.split()
        if country=='england':continue
        if region=='america':
            region='south+america' if country in southern else 'north+america'
        if country=='india':city='new+delhi'
        if country=='uk':country='united+kingdom'
        if country=='usa':country='united+states'
        raw[country]=(city,region)
    rows=sorted((a,b0,d) for a,(b0,d) in raw.items())
    regions=sorted(set(d for _,_,d in rows))
    aliases={'united+kingdom':['uk','britain','great britain'],'united+states':['usa'],
             'new+delhi':['delhi'],'united+arab+emirates':['uae'],'washington':['washington dc'],
             'brasilia':['brasília'],'bogota':['bogotá'],'lome':['lomé'],'yaounde':['yaoundé']}
    width=len(rows).bit_length()
    def address(i):return c.const(i,width)
    def geographic_name(word):
        return ' '.join('^ '+x for x in word.split('+'))
    with c.phase('read'):
        def match(word):
            return O(*(s.event(p) for p in [word.replace('+',' ')]+aliases.get(word,[])))
        cities=[match(r[1]) for r in rows]
        # A country name that is also a prefix of its capital is
        # suppressed before "city", preventing double insertion.
        countries=[A(match(r[0]),N(graph.lex(c,t,t.nextid,['city'])) if r[0] in ('mexico','kuwait') else 1)
                   for r in rows]
        city=O(*cities)
        node=c.select([(O(a,d),address(i)) for i,(a,d) in enumerate(zip(countries,cities),1)],width)
        occ=c.reg(4)
        changed=O(*node)
        c.set(occ,c.pick(changed,[1]+occ[:-1],occ))
        registry=[]
        for i in range(3):
            code=c.reg(width+1)
            c.set(code,c.pick(A(changed,N(occ[i]),occ[i-1] if i else 1),node+[city],code))
            registry.append((code[:-1],code[-1]))
    (first,city0),(next_,city1),(last,city2)=registry
    save=c.state(width)
    mode=c.state(3)
    follow=A(O(*mode),b('and','what/how about','then','now','also','what/which is its'),N(s.count[7]))
    use=A(O(*save),N(occ[0]),O(follow,h('its','it','that country','that city','there')))
    subject=c.pick(use,save,first)
    def info(k):
        flags=[c.match(k,i) for i in range(1,len(rows)+1)]
        def field(col):
            return g.choose([(hit,geographic_name(row[col])) for hit,row in zip(flags,rows)])
        reg=c.select([(hit,c.const(regions.index(row[2])+1,3)) for hit,row in zip(flags,rows)],3)
        return field(0),field(1),field(2),reg
    name,capital,region,key=info(subject)
    name2,capital2,region2,key2=info(next_)
    name3,capital3,_,_=info(last)
    allowed=A(N(s.count[-1]),N(O(*s.numeral)),N(h('population','largest','biggest','smallest','distance','time','same time','how long','how far','flight','river','west','east','nearest','farther','closer','north of','south of','war','historical','former','old','not','before','when','named','if','then what','between','why','currency','language','weather','president','called after','visit','food','travel','i','my','your','tell me about','history','which one','either','or','name a','country in','countries in')))
    ask=O(b('what/which/where','give/name/tell','capital/continent/country','find/identify','is/are','does/do'),h('?'),follow)
    ok=A(allowed,ask)
    one=A(O(occ[0],use),N(occ[1]))
    two=A(occ[1],N(occ[2]))
    three=A(occ[2],N(occ[3]))
    cont=h('continent','continents')
    land=h('country','countries','nation')
    cap=h('capital','capitals')
    where=b('where','in what/which','what/which part')
    direct=A(ok,N(b('is/are','does/do')),O(one,two))
    implicit=A(follow,N(O(cont,land,cap,where)))
    query_region=O(cont,A(where,N(city0),N(use),N(cap)),A(implicit,mode[2]))
    query_country=A(N(query_region),O(A(city0,O(land,cap,where)),A(use,land,N(cap)),A(implicit,mode[0])))
    query_city=A(N(O(query_region,query_country)),O(A(cap,N(city0)),A(implicit,mode[1])))
    plain=A(one,direct,N(h('same','also the','other','another','what is the country','what is the city','political','states in')))
    found_region=act(A(plain,query_region),region)
    found_country=act(A(plain,query_country),name)
    found_city=act(A(plain,query_city),capital)
    common=A(two,ok,h('same continent','same country','have in common','both in','share a continent'))
    membership=[h(label.replace('+',' ')) for label in regions]
    belongs=O(*(A(hit,c.match(key,k)) for k,hit in enumerate(membership,1)))
    same_region=c.same(key,key2)
    anything=O(*membership)
    act(A(common,h('have in common'),same_region),P('both are in',region,'.'))
    act(A(common,b('do/does','is/are')),E(c.mux(h('same country'),c.same(first,next_),A(same_region,O(N(anything),belongs))),'yes','no'))
    yesno=A(ok,b('is/are','does/do'),N(h('same','both','share','also','other','older','a country','the country of','a continent','a city','near','part of the')))
    act(A(yesno,one,anything,h('in','part of','on')),E(belongs,'yes','no'))
    act(A(yesno,two,c.xor(city0,city1),O(cap,h('in','located in','belong to'))),E(c.same(first,next_),'yes','no'))
    paired=A(direct,two,N(common),h('and','respectively'),N(h('same','both','compare','difference')))
    act(A(paired,cap,N(city0),N(city1)),P(capital,'and',capital2))
    act(A(paired,land,city0,city1),P(name,'and',name2))
    act(A(paired,cont),E(same_region,region,P(region,'and',region2)))
    # Transfer the city / country relation across an analogy by
    # matching the source key and reversing the slot when requested.
    transfer=A(allowed,three,h('is to','as',': :'),c.same(first,next_),c.xor(city0,city1),c.eq(city0,city2))
    response=act(transfer,E(city2,name3,capital3))
    c.write(save,c.pick(response,last,c.pick(O(found_region,found_country,found_city),subject,[0]*width)))
    c.write(mode,[O(found_country,A(response,city2)),O(found_city,A(response,N(city2))),found_region])


def add(c,t,s,g):
    geography(c,t,s,g)
    ordering(c,t,s,g)
    categories(c,t,s,g)
    lexical(c,t,s,g)



# A common rank algebra supplies comparisons and projections for both
# linear and cyclic scales. Rank zero represents "not mentioned".
def ordering(c,t,s,g):
    if getattr(c,'_ordinal8_compiled',False):return
    c._ordinal8_compiled=True
    import arithmetic as ar
    A,O,N=c.all,c.any,c.inv
    h,b=s.has,s.start
    act,E=g.act,g.either
    numbers='zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split()
    ordinals='zeroth first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth thirteenth fourteenth fifteenth sixteenth seventeenth eighteenth nineteenth twentieth'.split()
    months='january february march april may june july august september october november december'.split()
    days='monday tuesday wednesday thursday friday saturday sunday'.split()
    planets='mercury venus earth mars jupiter saturn uranus neptune'.split()
    elements=knowledge.ELEMENTS.lower().split()[::2]
    alphabet=list('abcdefghijklmnopqrstuvwxyz')
    order_eligible=A(N(h('if','unless','year','years','ago','weekend','holiday','christmas','business days','starting on','working','workdays','months and','more than','less than','i','my','we','not','never','date','eats','walk','from today','plus','minus','second to last','left','right','+','-','*','/')),N(s.count[-1]))
    direct=O(b('what/which','how many','give/name/find','where'),h('?'))
    verify=b('is/are','does/do')
    before=h('before','prior to','precedes','preceding','previous','earlier','back','backward','backwards','behind')
    after=h('after','next','following','follows','forward','later','ahead','past')
    step=O(before,after)
    closer=h('closer','nearer','lower','first','earlier','smaller','comes before','precedes')
    farther=h('later','farther','further','higher','bigger','greater','larger','comes after','follows')
    gaps=h('between')
    questions=A(order_eligible,direct,N(verify))
    def const(n):return c.const(n,10)
    def val(k):return c.select([(c.match(k,i),t.code(str(i))) for i in range(119)])
    def shift(a,b,sub=0):return ar._sum(c,a,b,sub)[0]
    with c.phase('read'):
        def record(bit):
            v=c.bit()
            c.set(v,O(v,bit))
            return v
        number=O(t.number,t.is_(*numbers))
        ordinal=t.is_(*ordinals)
        # Ignore a leading ordinal in "which comes first".
        seq=O(number,A(ordinal,N(graph.lex(c,t,s.history[0],['comes','came','is','was']))))
        slot=c.reg(10)
        logic=c.select([(t.is_(word),const(j)) for names in (numbers,ordinals) for j,word in enumerate(names)],10)
        idx=c.select([(t.is_(str(n)),const(n)) for n in range(256)],10)
        seen=c.bit()
        c.set(seen,O(seq,seen))
        extra=record(A(seen,seq))
        c.set(slot,c.pick(seq,c.pick(t.number,idx,logic),slot))
        invalid=record(A(t.number,N(O(*idx)),N(t.is_('0'))))
        raw=record(number)
    count=c.pick(seen,slot,const(1))
    once=A(N(extra),N(invalid))
    def rank(series,label,cyclic=False):
        size=len(series)
        with c.phase('read'):
            concept=c.select([(t.is_(*([x]+({'aluminium':['aluminum'],'caesium':['cesium'],'sulfur':['sulphur']}.get(x,[])))),const(i)) for i,x in enumerate(series,1)],10)
            take=O(*concept)
            present=c.reg(3)
            c.set(present,c.pick(take,[1]+present[:-1],present))
            x,y=[c.reg(10) for i in range(2)]
            c.set(x,c.pick(A(take,N(present[0])),concept,x))
            c.set(y,c.pick(A(take,present[0],N(present[1])),concept,y))
        def word(n):
            return c.select([(c.match(n,i),t.code(w)) for i,w in enumerate(series,1)])
        zero=N(present[0])
        one=A(present[0],N(present[1]))
        two=A(present[1],N(present[2]))
        planet=label=='planet'
        elementary=label=='element'
        first=h('first','nearest','closest','smallest atomic number')
        final=h('last','furthest','farthest','highest atomic number')
        attribute=h('periodic table','atomic number','atomic numbers','element','elements') if elementary else h(label,label+'s')
        if label=='day':attribute=h('day','days','weekday','weekdays','day of the week')
        if label=='letter':attribute=h('letter','letters','alphabet','alphabetical')
        if planet:attribute=O(attribute,h('from the sun','to the sun','solar system'))
        if label in ('day','month','planet'):
            # An ordered pair already determines the domain. To avoid
            # confusing animal/currency homographs with planets, require
            # the solar reference for planetary comparisons.
            if not planet:attribute=O(attribute,A(two,O(step,h('comes first','comes earlier','comes later','came first'))))
        if elementary:
            closer_here=h('lower','smaller','first','earlier','comes before','precedes')
            farther_here=h('higher','greater','later','comes after','follows')
        else:
            closer_here=closer
            farther_here=farther
        enabled=A(questions,attribute,once)
        ask_rank=h('position','number','rank','order of','what place','ordinal','which place','how many protons')
        ask_end=O(first,final)
        # A shared addressing operation translates a 1-based rank back
        # into the represented concept. Undefined positions never fire.
        answer=word(c.pick(final,const(size),c.pick(first,const(1),slot)))
        named_slot=A(enabled,zero,O(seen,ask_end),N(step),N(gaps),O(*answer),N(h('how many','how far','difference')))
        if label=='day':act(named_slot,answer,', with ^ monday as day one .')
        else:act(named_slot,answer)
        act(A(enabled,one,N(step),N(gaps),N(seen),ask_rank,N(h('difference'))),val(x))
        offset=count
        if cyclic:
            offset=c.select([(c.match(count,i),const(i%size)) for i in range(256)],10)
        index=shift(x,offset,before)
        if cyclic:
            lower=O(index[-1],N(O(*index)))
            higher=N(shift(index,const(size+1),1)[-1])
            index=c.pick(lower,shift(index,const(size)),c.pick(higher,shift(index,const(size),1),index))
        moved=word(index)
        act(A(enabled,one,step,N(gaps),N(h('how many','next to')),O(*moved)),moved)
        dx=shift(x,y,1)
        first_smaller=dx[-1]
        same=c.same(x,y)
        low=c.pick(first_smaller,x,y)
        high=c.pick(first_smaller,y,x)
        distance=shift(high,low,1)
        between=shift(distance,const(1),1)
        gap_ask=h('how many','how much','difference','apart','how far')
        act(A(enabled,two,N(same),gap_ask,O(gaps,h('difference','apart')),N(seen)),val(c.pick(A(gaps,N(h('difference'))),between,distance)))
        act(A(enabled,two,gaps,N(gap_ask),c.match(distance,2)),word(shift(low,const(1))))
        act(A(enabled,two,N(same),N(raw),N(gaps),N(gap_ask),c.xor(closer_here,farther_here)),word(c.pick(closer_here,low,high)))
        predicate=A(order_eligible,verify,attribute,two,c.xor(closer_here,farther_here),N(raw),N(h('immediately','next','right','just','directly','one')))
        act(predicate,E(A(N(same),c.mux(closer_here,first_smaller,N(first_smaller))),'yes','no'))
    rank(planets,'planet')
    rank(months,'month',True)
    rank(days,'day',True)
    rank(elements,'element')
    rank(alphabet,'letter')



def categories(c,t,s,g):
    """Intersect a typed set with up to eight ordered noun mentions.

    A cue identifies the filter's position independently of the members.
    The circuit emits either a count, a truth value, or a compacted list.
    Unknown content nouns inhibit the whole operation.
    """
    A,O,N=c.all,c.any,c.inv
    h,b=s.has,s.start
    up,nouns,forms,paths=enrich6.data()
    # A geometric label may also name a projecting attribute.
    ancestors=sorted(set(up.values()))
    feat={
        'bird':h('have feathers','has feathers','with feathers'),
        'vertebrate':h('have backbones','have a backbone','with backbones','has a backbone'),
        'invertebrate':h('without backbones','without a backbone','lack a backbone','lack backbones'),
        'insect':h('have six legs','has six legs','with six legs'),
        'mammal':h('nurse their young','feed their young milk'),
    }
    nbits=len(nouns).bit_length()
    quality=O(*feat.values())
    frame='''which what where how many number of these following below above from list
             among given this that a an or the here and select choose show pick all
             only some none any every each both either those identify find name count
             tell me please out items ones things one examples are is in do does
             has have with without lack lacks feathers backbones backbone legs six
             not don doesn t non except categories category members kinds these many
             their feed nurse young contain includes group following belongs belonging to
             classify as be can on following yes no correct true false'''.split()
    with c.phase('read'):
        signals=[t.is_(*forms[n]) for n in nouns]
        recognized=O(*signals)
        index=c.select([(gate,c.const(i+1,nbits)) for i,gate in enumerate(signals)],nbits)
        invalid=c.bit()
        c.set(invalid,O(invalid,A(t.word,N(recognized),N(t.is_(*frame)))))
        # Insert one slot per recognized concept. The compact rank is
        # decoded once in the final phase for each occupied position.
        size=c.reg(10)
        c.set(size,c.pick(recognized,[1]+size[:-1],size))
        cells=[]
        for i in range(9):
            row=c.reg(nbits+16)
            write=A(recognized,N(size[i]),size[i-1] if i else 1)
            c.set(row,c.pick(write,index+t.id,row))
            cells.append((row[:nbits],row[nbits:]))
        last=c.reg(nbits)
        c.set(last,c.pick(recognized,index,last))
        # Capture target headers, allowing the list to be placed first.
        header=c.bit()
        lead=t.is_('which','count','many','what','number','select','list','pick','find','identify','choose','all','both','any','none','every')
        c.set(header,O(lead,A(header,N(recognized))))
        target_last=c.bit()
        c.set(target_last,O(target_last,A(header,recognized,size[1])))
    # "of the following" can occur before a list that ends in the
    # filter word. The header after the list takes priority.
    last_filter=O(target_last,h('of them','are all','are both','are any','are not all','are they','are these all'))
    last_filter=A(last_filter,N(b('are all of','are any of','are both of','are these all','how many','which','select','list','pick','find')))
    heading=c.pick(last_filter,last,cells[0][0])
    known={}
    for group in ancestors:
        explicit=c.match(heading,nouns.index(group)+1)
        known[group]=c.mux(quality,feat.get(group,0),explicit)
    ok=A(N(invalid),size[1],N(size[9]),N(O(*s.numeral)),O(*known.values()),
         N(h('odd','different','same','or not','why','how many legs','are there','difference','total number of legs','following are not true')))
    ask_number=O(b('how many','count','what number','what is the number','find the number'),h('how many of'))
    ask_list=O(b('which','select','list','identify','find','name','pick','choose','show me','what are','of the following','among'),h('which of','which are','which ones','which have','which is'))
    yes_no=A(b('are','is','do','does'),h('both','all','every','any','none'))
    all_of=O(h('all','both','every'),N(h('none','any')))
    excluded=h('not','don t','doesn t','non','except')
    desc={k:[i+1 for i,n in enumerate(nouns) if k in paths[n]] for k in ancestors}
    selected=[]
    considered=[]
    for j,(index,text) in enumerate(cells):
        head=A(N(quality),c.mux(last_filter,N(size[j+1]),int(j==0)))
        member=A(size[j],N(head))
        codes=[0]+[c.match(index,k+1) for k in range(len(nouns))]
        in_scope=O(*(A(known[k],O(*(codes[rank] for rank in desc[k]))) for k in ancestors))
        selected.append(A(member,c.xor(excluded,in_scope)))
        considered.append(member)
    enabled=A(ok,c.ge(2,*considered))
    total=[1]+[c.ge(i,*selected) for i in range(1,10)]+[0]
    count=c.select([(A(bit,N(total[i+1])),t.code(str(i))) for i,bit in enumerate(total[:-1])])
    g.act(A(enabled,ask_number),count)
    all_true=A(*(O(N(v),u) for v,u in zip(considered,selected)))
    truth=c.mux(all_of,all_true,c.mux(h('none'),N(total[1]),total[1]))
    g.act(A(enabled,yes_no),g.either(truth,'yes','no'))
    # Preserve the user's ordering. Zero tokens render as empty slots.
    result=[]
    for j,(flag,(_,word)) in enumerate(zip(selected,cells)):
        prefix=O(*selected[:j])
        suffix=O(*selected[j+1:])
        result+=g.either(A(prefix,flag),g.either(suffix,',','and'))
        result+=g.either(flag,word)
    g.act(A(enabled,ask_list,N(yes_no),N(ask_number)),g.either(total[1],result,'none'))


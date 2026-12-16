"""Compile a small semantic hierarchy and reversible lexical relations.

The tables describe concepts, parent links, predicates and lexical alternatives.
There are no prompt strings in the knowledge base. Read-phase gates collect
mentions. Last-phase gates bind variables, intersect ancestor sets and choose
the relevant relation or grammatical rendering.
"""
import graph
import witness

# One conventional sense per noun. Deliberately disjoint branches within
# each domain. Cross-domain exclusions are not generally valid.
TREE = """
organism animal plant fungus bacterium
animal vertebrate invertebrate
vertebrate mammal bird reptile amphibian fish
mammal dog cat bear rabbit horse cow wolf fox deer dolphin whale seal otter bat lion tiger leopard cheetah jaguar giraffe elephant rhino rhinoceros zebra human monkey gorilla chimpanzee orangutan squirrel kangaroo koala panda goat sheep camel pig llama alpaca donkey moose elk beaver mouse rat hamster hedgehog porcupine sloth armadillo platypus walrus raccoon hippo hippopotamus skunk weasel badger lemur ferret lynx opossum buffalo bison gazelle antelope
bird eagle owl sparrow robin pigeon parrot penguin ostrich emu goose duck chicken turkey hawk falcon peacock swan crow raven kingfisher woodpecker pelican flamingo vulture hummingbird toucan puffin seagull finch canary stork albatross quail
reptile snake lizard turtle tortoise crocodile alligator gecko iguana chameleon python cobra viper rattlesnake
amphibian frog toad newt salamander axolotl
fish salmon trout tuna shark goldfish carp herring sardine eel cod clownfish seahorse swordfish stingray guppy
invertebrate arthropod mollusk jellyfish worm earthworm starfish coral
arthropod insect arachnid crustacean
insect bee ant butterfly beetle mosquito fly dragonfly wasp moth ladybug cricket cockroach grasshopper termite cicada
arachnid spider scorpion tick mite tarantula
crustacean crab shrimp lobster krill barnacle
mollusk snail slug octopus squid oyster clam mussel
invertebrate sponge
plant tree flower fern moss grass shrub cactus bamboo
tree oak maple pine birch spruce elm cedar willow redwood palm cypress fir acacia
flower rose tulip daisy lily daffodil orchid sunflower violet poppy lavender marigold iris
fungus mushroom yeast mold
food fruit vegetable grain dairy bread pasta sandwich soup pizza cake cookie chocolate salad
beverage tea coffee juice lemonade milkshake soda smoothie
clothing shirt sweater jacket coat sock glove skirt dress trousers pants scarf hat cap suit shoe boot sandal sneaker
fruit apple banana pear orange grape peach pineapple plum mango strawberry blueberry raspberry blackberry melon watermelon kiwi apricot lemon lime grapefruit cherry fig avocado coconut papaya
vegetable carrot potato onion broccoli cabbage lettuce celery radish beet cauliflower spinach asparagus garlic leek turnip kale
grain rice wheat barley oat corn rye millet
dairy cheese milk yogurt butter cream
vehicle aircraft watercraft automobile train bicycle scooter motorcycle truck bus tram subway van skateboard
aircraft airplane helicopter glider jet airship
watercraft boat ship submarine kayak canoe yacht ferry raft sailboat
automobile sedan coupe hatchback convertible minivan
instrument percussion woodwind brass string
percussion drum cymbal tambourine xylophone marimba gong
woodwind flute clarinet oboe bassoon saxophone piccolo recorder
brass trumpet tuba trombone cornet
string guitar violin cello viola harp ukulele banjo mandolin
shape polygon circle ellipse oval solid
polygon triangle quadrilateral pentagon hexagon heptagon octagon nonagon decagon hendecagon dodecagon
quadrilateral parallelogram
parallelogram rectangle
rectangle square
solid cube sphere cone cylinder pyramid prism
device computer phone camera printer keyboard mousepad router monitor microphone speaker tablet television smartphone projector calculator
furniture chair table sofa bookshelf desk cupboard dresser stool couch wardrobe bed cabinet
sport soccer basketball tennis baseball hockey volleyball swimming cycling football rugby badminton gymnastics skiing
language french spanish german japanese italian english korean dutch arabic hindi russian portuguese greek latin mandarin bengali polish swedish norwegian
computer laptop desktop workstation
metal gold silver iron copper aluminum platinum nickel titanium zinc tin cobalt chromium
rock sedimentary metamorphic igneous
sedimentary limestone sandstone shale
metamorphic marble slate gneiss
igneous granite basalt obsidian
object planet star asteroid comet moon
planet mercury venus earth mars jupiter saturn uranus neptune
star sun

continent africa asia europe antarctica australia

"""
# Singular mass and collective nouns keep their own determiner and agreement.
MASS = set("bread pasta soup chocolate coffee tea juice lemonade soda clothing trousers pants furniture soccer basketball tennis baseball hockey volleyball swimming cycling football rugby badminton gymnastics skiing french spanish german japanese italian english korean dutch arabic hindi russian portuguese greek latin mandarin bengali polish swedish norwegian food dairy rice wheat barley corn rye millet broccoli lettuce celery spinach asparagus garlic kale milk cheese butter cream yogurt lavender bamboo moss grass yeast mold brass percussion gold silver iron copper aluminum platinum nickel titanium zinc tin cobalt chromium limestone sandstone shale marble slate gneiss granite basalt obsidian".split())
PROPER = set("mercury venus earth mars jupiter saturn uranus neptune africa asia europe antarctica australia french spanish german japanese italian english korean dutch arabic hindi russian portuguese greek latin mandarin bengali polish swedish norwegian".split())
PLURALS = dict(mouse='mice', wolf='wolves', goose='geese', sheep='sheep', fish='fish',
               deer='deer', moose='moose', salmon='salmon', trout='trout', tuna='tuna', cod='cod',
               shrimp='shrimp', goldfish='goldfish', clownfish='clownfish', swordfish='swordfish',
               species='species', cactus='cacti', fungus='fungi', bacterium='bacteria',
               potato='potatoes', buffalo='buffalo', knife='knives', buffaloes='buffaloes',
               bison='bison', carp='carp', mango='mangoes', octopus='octopuses',bus='buses',
               kiwi='kiwis', turkey='turkeys')
ALIASES = dict(automobile='car cars auto autos',airplane='aeroplane aeroplanes',
               dog='puppy puppies',cat='kitten kittens',cow='calf calves',horse='foal foals',
               bird='chick chicks',chicken='rooster roosters hen hens',mollusk='mollusc molluscs',
               aluminum='aluminium',human='person people humans',fungus='funguses',
               instrument='instruments',mouse='mouses',cactus='cactuses')
def pl(word):
    return PLURALS.get(word,word[:-1]+'ies' if word.endswith('y') and word[-2] not in 'aeiou'
                       else word+('es' if word.endswith(('s','x','ch','sh','z')) else 's'))
# Predicates agree with plural subjects. More specific descriptions have priority.
TRAITS = {
    'organism':'are living things',
    'animal':'obtain energy by consuming other organisms',
    'plant':'typically use sunlight to make sugars',
    'fungus':'absorb nutrients from their surroundings',
    'vertebrate':'have backbones',
    'invertebrate':'lack backbones',
    'mammal':'feed their young with milk',
    'bird':'have feathers',
    'fish':'use gills to get oxygen from water',
    'reptile':'have skin covered in scales or scutes',
    'amphibian':'often start life in water and undergo metamorphosis',
    'arthropod':'have jointed limbs and an external skeleton',
    'insect':'have six legs in their adult body plan',
    'arachnid':'typically have eight legs as adults',
    'crustacean':'usually have two pairs of antennae',
    'tree':'have a woody trunk',
    'flower':'contain reproductive structures of flowering plants',
    'fruit':'develop from flowers',
    'vehicle':'carry people or goods',
    'aircraft':'travel through the air',
    'watercraft':'travel on or under water',
    'instrument':'make musical sounds when played',
    'polygon':'have straight sides and a closed boundary',
    'triangle':'have three sides',
    'quadrilateral':'have four sides',
    'parallelogram':'have two pairs of parallel sides',
    'rectangle':'have four right angles',
    'square':'have four equal sides and four right angles',
    'pentagon':'have five sides',
    'hexagon':'have six sides',
    'octagon':'have eight sides',
    'metal':'typically conduct heat and electricity',
    'planet':'orbit stars in systems like ours',
    'vegetable':'are edible plant parts',
    'grain':'are seeds of cereal crops',
    'mollusk':'have soft bodies and often a shell',
    'computer':'process information by following instructions',
    'rock':'are naturally occurring aggregates of minerals or similar material',
    'beverage':'are liquids people drink',
    'sport':'involve physical skill and often competition',
    'language':'use patterns of words or signs to communicate',
    'shape':'describe the form of an object',
    'solid':'occupy three dimensions',
    'device':'perform particular tasks',
    'star':'release energy through nuclear fusion during their main sequence',
    'moon':'orbit a larger body such as a planet',
    'continent':'are large divisions of land',
}
# Paired near-synonyms on either side of a contrast. A single compiled
# permutation gives an inverse, another maps across the contrast.
CONTRAST = """
big large small little
fast quick slow sluggish
happy joyful sad unhappy
strong powerful weak feeble
bright luminous dark dim
beautiful pretty ugly unattractive
clever smart foolish silly
quiet silent loud noisy
easy simple hard difficult
rich wealthy poor impoverished
begin start end finish
near close far distant
hot warm cold cool
old ancient new modern
right correct wrong incorrect
true accurate false untrue
kind caring cruel mean
clean spotless dirty filthy
brave courageous scared afraid
safe secure dangerous risky
high elevated low lowered
calm peaceful agitated upset
empty vacant full filled
thin slim thick bulky
wide broad narrow tight
wet damp dry arid
expensive costly cheap inexpensive
love adore hate dislike
accept approve reject refuse
arrive come leave depart
build construct destroy demolish
buy purchase sell vend
increase grow decrease shrink
win succeed lose fail
remember recall forget overlook
above over below under
inside within outside beyond

early prompt late tardy
allowed permitted forbidden prohibited
honest truthful dishonest deceitful
generous giving selfish greedy
help assist hinder obstruct
connect join separate divide
include contain exclude omit
rapidly quickly slowly gradually
push shove pull tug

friendly welcoming hostile unfriendly
light lightweight heavy weighty
smooth even rough coarse
common usual rare uncommon
real genuine fake artificial
healthy fit sick ill
visible apparent invisible unseen
open unseal shut close
"""
def data():
    up={}
    for line in TREE.strip().splitlines():
        if not line.strip():continue
        parent,*children=line.split()
        for k in children:
            assert k not in up or up[k]==parent
            up[k]=parent
    nouns=sorted(set(up)|set(up.values()))
    forms={}
    paths={}
    for w in nouns:
        forms[w]=sorted({w,*ALIASES.get(w,'').split(),*([pl(w)] if w not in MASS|PROPER else [])})
        path=[w]
        while path[-1] in up:
            path.append(up[path[-1]])
        paths[w]=path
    return up,nouns,forms,paths



def mentions(c,t,forms,n):
    """Serialize recognized noun coordinates and surface tokens together."""
    A,O,N=c.all,c.any,c.inv
    k=len(forms).bit_length()
    with c.phase('read'):
        seen=set()
        codes=[]
        for i,aliases in enumerate(forms,1):
            assert not seen.intersection(aliases),aliases
            seen.update(aliases)
            codes.append((t.is_(*aliases),c.const(i,k)))
        code=c.select(codes,k)
        write=O(*code)
        occ=c.reg(n+1)
        c.set(occ,c.pick(write,[1]+occ[:-1],occ))
        values=[]
        for i,bit in enumerate(occ[:-1]):
            r=c.reg(k+16)
            load=A(write,N(bit),occ[i-1] if i else 1)
            c.set(r,c.pick(load,code+t.id,r))
            values.append((r[:k],r[k:]))
    return occ,values

def lexicon(c,t,s,g):
    A,O,N=c.all,c.any,c.inv
    has,beg=s.has,s.start
    rows=[row.split() for row in CONTRAST.splitlines() if row.strip()]
    by_word={}
    for row in rows:
        for pos,word in enumerate(row):
            if word not in by_word:
                by_word[word]=[row[pos^1],row[pos^2],row[pos^3]]
    # Exact singleton opposites avoid inventing synonym relations.
    for pair in ('yes no','up down','left right','before after','first last','top bottom',
                 'north south','east west','day night','black white','front back','more less',
                 'positive negative','maximum minimum','forward backward','tall short','love hate',
                 'old young','early late','start stop','always never','all none','northwest southeast',
                 'northeast southwest','long short','alive dead','wet dry','wide narrow',
                 'push pull','inside outside','in out','on off','open closed','hot cold',
                 'big small','win lose','light dark','hard soft','left right','deep shallow',
                 'high low','loud quiet','fast slow','good bad','happy sad','wrong right',
                 'smooth rough','buy sell','new old','upstairs downstairs','thick thin',
                 'begin end','start finish','empty full','strong weak','close open'):
        a,b=pair.split()
        # Preserve a word's first sense on ambiguous inverse requests.
        for u,v in [(a,b),(b,a)]:
            if u not in by_word:
                by_word[u]=[None,v,None]
            elif v!=by_word[u][1] and v!=by_word[u][2]:
                by_word[u].append(v)
    synonyms = {}
    for group in (
        'happy joyful glad cheerful', 'fast quick rapid speedy swift', 'smart bright intelligent clever',
        'large big huge enormous gigantic', 'small little tiny miniature', 'sad unhappy sorrowful gloomy',
        'beautiful pretty attractive lovely', 'hard difficult challenging tough', 'start begin commence',
        'end finish conclude', 'speak talk converse', 'reply respond answer', 'silent quiet hushed',
        'home house residence', 'honest truthful sincere', 'angry furious mad', 'tired sleepy weary',
        'view see observe', 'assist help aid', 'create make produce', 'brave courageous bold',
        'cold chilly cool', 'hot warm', 'wealthy rich affluent', 'purchase buy acquire',
        'smart intelligent clever', 'choose pick select', 'idea thought notion', 'jump leap hop',
        'find discover locate', 'strong powerful mighty', 'far distant remote', 'pleasant nice enjoyable',
        'real true genuine', 'false untrue fake', 'friend companion pal', 'strange odd unusual',
        'run sprint dash', 'damp wet moist', 'hard solid firm', 'slow sluggish leisurely',
        'easy simple straightforward', 'tall high lofty', 'shout yell scream', 'often frequently',
    ):
        words=group.split()
        for w in words:
            if w not in by_word:by_word[w]=[next(v for v in words if v!=w),None,None]
            synonyms.setdefault(w,set()).update(v for v in words if v!=w)
    ordered=sorted(by_word)
    occ,items=mentions(c,t,[[w] for w in ordered],3)
    (x,wx),(y,wy),(z,wz)=items
    saved=c.state(len(x))
    savedmode=c.state(2)
    asks=has('synonym/synonyms','another word','same meaning','similar in meaning','another way to say','means the same','similar word')
    opposite=has('antonym/antonyms/opposite/opposites','reverse meaning')
    single=A(occ[0],N(occ[1]))
    pair=A(occ[1],N(occ[2]))
    follow=A(O(*savedmode),beg('what/how about','and','now','then','what about the word'),N(s.count[5]))
    pronoun=A(O(*saved),N(occ[0]),has('its/it/that/this','of that word','of it','of this word'))
    used=c.pick(pronoun,saved,x)
    def transforms(word):
        flags=[c.match(word,i+1) for i in range(len(ordered))]
        return [[(f,t.code(by_word[w][n])) for w,f in zip(ordered,flags)
                 if len(by_word[w])>n and by_word[w][n]] for n in range(5)]
    tables=transforms(used)
    same,inv,*rest=[c.select(ops) for ops in tables]
    mode=c.mux(O(asks,opposite),opposite,savedmode[1])
    answer=c.pick(mode,inv,same)
    eligible=A(N(s.count[13]),N(O(*s.numeral)),N(has('if','not','i said','of my','position',
              'side/sides','between','facing','door','where','seated','direction of','word length','spell')))
    # Separate requests to produce a word from checks of two words.
    standard=A(eligible,O(asks,opposite),O(single,pronoun),N(has('example sentence','write','sentence','or','and')),
               N(beg('are/is','do/does','would','tell me if','check if')))
    chosen=g.act(A(O(standard,A(follow,single)),O(*answer)),answer)
    query=A(eligible,pair,O(asks,opposite),beg('are/is','do/does','would','can','tell me if','check if'))
    def equals(a,b):
        return A(O(*a),c.same(a,b))
    related=O(equals(wy,same),*(A(c.match(x,i+1),graph.lex(c,t,wy,sorted(synonyms[w]))) for i,w in enumerate(ordered) if w in synonyms))
    match=c.mux(mode,O(*(equals(wy,b) for b in [inv]+rest)),related)
    respond=g.act(A(query,O(*answer)),g.either(match,'yes','no'))
    # Infer the operation from the first pair, then map an unseen
    # second pair via the same semantic relation.
    analog=A(eligible,occ[2],N(occ[3]),has('is to','as','::'),has('what/which/as','?'))
    flip=O(*(equals(wy,b) for b in [inv]+rest))
    aligned=related
    trans=transforms(z)
    projected=c.pick(flip,c.select(trans[1]),c.select(trans[0]))
    analogy=g.act(A(analog,O(flip,aligned),O(*projected)),projected)
    witness.line(c,analogy,wx,'→',wy,'and',wz,'→',projected)
    witness.line(c,respond,wx,'→',answer)
    c.write(saved,c.pick(analogy,z,c.pick(chosen,used,[0]*len(x))))
    c.write(savedmode,[O(analogy,chosen),O(A(analogy,flip),A(chosen,mode))])
    return O(analogy,chosen,respond)


def taxonomy(c,t,s,g):
    A,O,N=c.all,c.any,c.inv
    P,E,act=g.phrase,g.either,g.act
    has,beg=s.has,s.start
    up,nouns,forms,paths=data()
    # 'strings' inside a count request identifies a measured property.
    forms['string']=['string']
    occ,items=mentions(c,t,[forms[w] for w in nouns],5)
    ids={w:i+1 for i,w in enumerate(nouns)}
    width=len(nouns).bit_length()
    concepts=[item[0] for item in items]
    surfaces=[item[1] for item in items]
    groups=sorted(set(up.values()),key=lambda w:(-len(paths[w]),w))
    def level(word):
        return c.const(ids[word],width)
    # The compact concept code has more than eight bits, so these
    # predicates need an explicit local cache to share identical rows.
    tests={}
    def test(choice,word):
        key=(tuple(choice),word)
        if key not in tests:tests[key]=c.match(choice,ids[word])
        return tests[key]
    def table(field,fn):
        return c.select([(test(field,k),t.code(fn(k))) for k in nouns if fn(k)])
    def member(field,collection):
        return O(*(test(field,w) for w in sorted(collection)))
    def describe(field):
        # The grammatical determiner is computed from the selected noun.
        key=table(field,lambda w:w)
        article=E(member(field,PROPER),'^',E(N(member(field,MASS)),E(
            member(field,[w for w in nouns if w[0] in 'aeiou']),'an','a')))
        modified=member(field,'string brass percussion woodwind'.split())
        geology=member(field,'sedimentary metamorphic igneous'.split())
        return E(modified,P('a',key,'instrument'),
                 E(geology,P(article,key,'rock'),E(test(field,'object'),'a celestial object',
                 E(test(field,'sun'),'the ^ sun',P(article,key)))))
    def parent(field):
        return c.select([(test(field,k),level(v)) for k,v in up.items()],width)
    def relatives(field):
        return {group:member(field,[w for w in nouns if group in paths[w]]) for group in groups}
    def contains(field,parent_field,rel=None):
        if rel is None:rel=relatives(field)
        return O(c.same(field,parent_field),*(A(test(parent_field,k),v) for k,v in rel.items()))
    def pick_ancestor(mask):
        enabled=graph.first(c,[mask[k] for k in groups])
        return c.select([(f,level(w)) for f,w in zip(enabled,groups)],width)
    def standalone(field):
        modified=member(field,'string brass percussion woodwind'.split())
        geology=member(field,'sedimentary metamorphic igneous'.split())
        return E(modified,P(table(field,lambda w:w),'instruments'),
                 E(geology,P(table(field,lambda w:w),'rocks'),
                 table(field,lambda w:w if w in MASS|PROPER else pl(w))))
    def property_sentence(field):
        # A predicate can be inherited only from a true ancestor.
        props=[w for w in sorted(TRAITS,key=lambda w:(-len(paths[w]),w))
               if w not in MASS|PROPER]
        flags=graph.first(c,[member(field,[n for n in nouns if w in paths[n]]) for w in props])
        actor=c.select([(f,t.code(pl(w))) for f,w in zip(flags,props)])
        predicate=g.choose([(f,TRAITS[w]) for f,w in zip(flags,props)])
        return O(*actor),E(O(*actor),P(actor,predicate,'.'))
    def term(i,words):
        return graph.lex(c,t,s.plain[i],words.split())
    # A user can give a name to an individual, even one outside the fixed
    # vocabulary. Keep two recent name-to-kind bindings, newest takes priority.
    key=s.plain[0]
    banned=term(0,'i it a an the he she you we they that this there who what which where how why my your his her their every all some no if')
    has_determiner=term(2,'a an')
    detector=A(N(banned),term(1,'is'),O(
        A(has_determiner,c.same(s.plain[3],surfaces[0])),
        A(N(has_determiner),c.same(s.plain[2],surfaces[0]))))
    one=A(occ[0],N(occ[1]))
    two=A(occ[1],N(occ[2]))
    three=A(occ[2],N(occ[3]))
    define=A(detector,one,N(has('?','if','not','never')),N(s.count[4]))
    slots=[c.state(16+width) for i in range(2)]
    symbol=key+concepts[0]
    for i,row in enumerate(slots):
        updated=symbol if not i else c.pick(c.same(key,slots[0][:16]),row,slots[0])
        c.write(row,c.pick(define,updated,row))
    named=O(beg('is/are','does/do'),beg('what/who is'))
    subject=c.pick(beg('who/what'),s.plain[2],s.plain[1])
    matches=graph.first(c,[A(named,O(*r[:16]),c.same(r[:16],subject)) for r in slots])
    lookup=c.select([(f,r[16:]) for f,r in zip(matches,slots)],width)
    referenced=O(*matches)
    # Deictic followups apply only immediately after a successful reply.
    saved=c.state(width)
    saved_target=c.state(width)
    has_saved=O(*saved)
    pronoun=A(has_saved,has('it/they/that/these/those','them'),N(has('what is that called')))
    follow=A(has_saved,beg('what/how about','and','but what/how about','and what/how about','what about a/an'),N(s.count[6]))
    explain=A(has_saved,beg('why','how so','explain','tell me more','how come'),N(s.count[4]),N(occ[0]))
    # The question must refer to the same named subject and occur
    # after the declaration, preventing unrelated clauses from binding.
    can_link=A(detector,two,O(has('is it','is this'),
               A(c.same(s.history[2],key),graph.lex(c,t,s.history[3],['is'])),
               A(c.same(s.history[1],key),graph.lex(c,t,s.history[2],['is']))))
    simple=A(N(s.count[13]),N(O(*s.numeral)),N(has('if/when/never/because/unless','or else','which word','spelled/spell','word for','word that','dream','imagine','pretend','my/our/your','named','own','inside','outside','under','above','near','next','behind','before','after','of mine','except','but','than','with','without','and then','belongs to me','taller','shorter','bigger','smaller','best','weigh','color/colour','eat/eats','live/lives','sound/sounds','some','can','usually','usually are','fly','run','also does')))
    clean=A(simple,N(has('or/and','not','neither','have','has','does','could','able','made','from','between','used','name of the','which','where','why','go','like','more','called','on','for','to','in')))
    generic=O(beg('is/are','is it true that','would','do all','do you know if/whether'),has('considered','classified as'))
    # A closed membership claim needs all substantive words accounted for.
    # Keep other discourse, attributes and premises available to V5.
    with c.phase('read'):
        unused=c.bit()
        literal=t.is_(*(w for aliases in forms.values() for w in aliases))
        ignored=t.is_(*('is are it a an all every the true that they this those these would be also actually really considered classified as kind sort type of always belonging class group category member yes no please what whats s do does called how to belong same animals both and or these').split())
        c.set(unused,O(unused,A(t.word,N(literal),N(ignored))))
    fresh=c.pick(referenced,lookup,c.pick(pronoun,saved,concepts[0]))
    x=c.pick(O(follow,can_link),concepts[0],fresh)
    y=c.pick(follow,saved_target,c.pick(O(referenced,pronoun),concepts[0],concepts[1]))
    ancestors=relatives(x)
    is_member=contains(x,y,ancestors)
    defined=A(O(*x),O(*y))
    classification=O(
        A(clean,generic,two,N(unused),N(pronoun),N(referenced)),
        A(clean,one,O(pronoun,referenced),beg('is/are'),N(s.count[6])),
        A(simple,can_link,N(has('not')),N(occ[2])),
        A(follow,one,O(*saved_target)))
    fire=act(A(defined,classification),E(is_member,'yes','no'))
    chain=[x]
    for _ in range(5):chain.append(parent(chain[-1]))
    route=[table(q,lambda w:w) for q in chain]
    witness.line(c,A(fire,O(referenced,can_link)),c.pick(referenced,subject,key),'→',route[0])
    witness.line(c,fire,'Class path',route)
    # Class-based option selection, in either direction. The noun on the
    # left of 'or' is a candidate, independent of its position in the list.
    relation=[relatives(k) for k in concepts]
    option=A(simple,three,has('or'),O(beg('which/what','is'),has('choose/pick','one of these')))

    first_fit=[contains(concepts[i],concepts[0],relation[i]) for i in (1,2)]
    last_fit=[contains(concepts[i],concepts[2],relation[i]) for i in (0,1)]
    first_class=member(concepts[0],groups)
    last_class=member(concepts[2],groups)
    # If both are categories and both could be targets, abstain.
    use_first=A(first_class,O(N(last_class),A(c.xor(*first_fit),N(c.xor(*last_fit)))))
    use_last=A(last_class,N(use_first))
    inverse=has('not','isn t','aren t')
    selection=c.mux(use_first,first_fit[0],last_fit[0])
    left=c.pick(use_first,surfaces[1],surfaces[0])
    right=c.pick(use_first,surfaces[2],surfaces[1])
    item=act(A(option,O(A(use_first,c.xor(*first_fit)),A(use_last,c.xor(*last_fit)))),
             c.pick(c.xor(selection,inverse),left,right))
    # A category analogy asks for the parent at the same depth.
    generalizes=A(three,has('is to','as'),has('what/which/as','?'),c.same(parent(concepts[0]),concepts[1]))
    projected=parent(concepts[2])
    analogy=act(A(simple,generalizes,O(*projected)),table(projected,lambda w:w))
    witness.line(c,analogy,surfaces[0],'→',surfaces[1],'and',surfaces[2],'→',table(projected,lambda w:w))
    # For 3–5 items, seek the most specific concept including exactly n−1.
    # If several equally specific explanations disagree, abstain.
    max_n=5
    lists=O(has('odd one','odd item','odd word','odd out','different from the rest','does not belong','doesn t belong','outlier','not like the others','does not fit','doesn t fit'),beg('which is different','which one is different'))
    with c.phase('read'):
        # Unknown list members must not silently disappear and leave a
        # smaller, potentially misleading classification problem.
        foreign=c.bit()
        frame=t.is_(*('odd item out one word which what find identify of these the a an and or is are does not don doesn t'
                     ' belong to group others from rest different pick choose select following please list member exception outlier fit like here').split())
        c.set(foreign,O(foreign,A(t.word,N(literal),N(frame))))
    eligible=A(simple,lists,occ[2],N(occ[5]),N(foreign))
    counts=[A(occ[n-1],N(occ[n])) for n in range(3,max_n+1)]
    levels=sorted({len(paths[w]) for w in groups},reverse=True)
    candidates={w:[] for w in groups}
    for w in groups:
        mask=[d[w] for d in relation]
        for n,en in enumerate(counts,3):
            candidates[w].append(A(en,c.ge(n-1,*mask[:n]),N(A(*mask[:n]))))
    matches={w:O(*hits) for w,hits in candidates.items()}
    levels_active=graph.first(c,[O(*(matches[k] for k in groups if len(paths[k])==n)) for n in levels])
    winners={k:A(matches[k],levels_active[levels.index(len(paths[k]))]) for k in groups}
    outlier=[A(occ[i],O(*(A(win,N(rel[k])) for k,win in winners.items()))) for i,rel in enumerate(relation)]
    chosen=c.select(zip(outlier,surfaces))
    odd=act(A(eligible,O(*outlier),N(c.ge(2,*outlier))),chosen)
    witness.line(c,odd,'All other items belong to',standalone(pick_ancestor(winners)))
    # Intersect all active ancestor vectors. Prefer maximal depth in the
    # shared path, selecting the least general category both words imply.
    shared=pick_ancestor({k:A(*(O(N(occ[i]),rel[k]) for i,rel in enumerate(relation))) for k in groups})
    commons=A(simple,occ[1],N(occ[5]),O(has('in common','alike','similar','shared category','both','same group','same category'),beg('what category/class/group','how are')),N(has('not','different','difference','many','or','examples')))
    shared_predicate=O(beg('are/is','do/does'),has('yes or no'))
    common=act(A(O(commons,A(simple,beg('what are'),has('and'),two,N(unused))),O(*shared),N(shared_predicate)),standalone(shared))
    pair_claim=A(simple,three,beg('is/are'),has('both','and'),last_class,N(has('or','not','which')),N(unused))
    both=act(pair_claim,E(A(*last_fit),'yes','no'))
    witness.line(c,common,'Shared class',table(shared,lambda w:w))
    # Generate contrasts from immediate categories when they actually differ.
    x0,x1=concepts[:2]
    p0,p1=parent(x0),parent(x1)
    contrast=A(simple,two,has('compare','difference between','how do','how are','different','differ','vs/versus'),
               O(has('different','differ','difference','compare','vs/versus')),N(has('in common','how many','or','which','not')),
               O(*p0),O(*p1),N(c.same(p0,p1)))
    trait0,desc0=property_sentence(x0)
    trait1,desc1=property_sentence(x1)
    differ=A(simple,two,O(has('different','differ','difference','compare','vs/versus')),N(has('in common','how many','or','which','not')),N(c.same(x0,x1)),c.same(p0,p1),trait0,trait1,member(x0,TRAITS),member(x1,TRAITS))
    compared=act(differ,desc0,desc1)
    contrasted=act(contrast,describe(x0),'is',describe(p0),'.',describe(x1),'is',describe(p1),'.',
                   E(O(*shared),P('both are',standalone(shared),'.')))
    # Inherit a property down a path. An explicit incompatible property
    # supplies the negative direction, so unknown attributes can abstain.
    shape_sides={'triangle':3,'quadrilateral':4,'pentagon':5,'hexagon':6,
                 'heptagon':7,'octagon':8,'nonagon':9,'decagon':10,'hendecagon':11,'dodecagon':12}
    counts_by_type=[
        (has('legs/leg'),{'insect':6,'arachnid':8,'bird':2,'dog':4,'cat':4,'horse':4,
                          'cow':4,'lion':4,'tiger':4,'rabbit':4,'sheep':4,'goat':4,
                          'snake':0,'whale':0,'dolphin':0,'human':2,'elephant':4,'wolf':4}),
        (has('sides/corners/angles'),shape_sides),
        (has('vertices/vertex'),dict(shape_sides,cube=8,sphere=0)),
        (has('faces/face'),dict(cube=6)),
        (has('edges/edge'),dict(shape_sides,cube=12,sphere=0)),
        (has('strings'),dict(violin=4,viola=4,cello=4,ukulele=4,guitar=6)),
        (has('wheels'),dict(bicycle=2,motorcycle=2)),
    ]
    count_names='zero one two three four five six seven eight nine ten eleven twelve'.split()
    unary=O(one,A(N(occ[0]),O(referenced,pronoun)))
    count_query=O(has('how many','number of','count of'),beg('count'))
    bool_query=beg('is/are','do/does','has/have')
    allowed=A(unary,N(s.count[12]),N(has('all together','in total','together','in all','each','more','less',
                'fewer','extra','total','then','if','or','except','not','and','missing','lost','different','other','minus','plus')))
    dimensions=[]
    for cue,lookup_table in counts_by_type:
        for k,num in lookup_table.items():
            gate=A(cue,ancestors.get(k,test(x,k)))
            dimensions.append((gate,num))
    values=c.select([(b,t.code(str(n))) for b,n in dimensions])
    available=O(*(b for b,n in dimensions))
    single_dimension=N(c.ge(2,*(b for b,n in dimensions)))
    cardinal=act(A(allowed,single_dimension,count_query,available,N(O(*s.numeral)),N(has('two/three/four/five/six/seven/eight/nine/ten'))),values)
    checks=[has(str(n),name) for n,name in enumerate(count_names)]
    verified=O(*(A(b,checks[n]) for b,n in dimensions))
    cardinal_check=act(A(allowed,single_dimension,bool_query,available,O(*checks),N(c.ge(2,*checks))),E(verified,'yes','no'))
    witness.line(c,O(cardinal,cardinal_check),route[0],'→',values)
    traits=[
        (has('backbone/backbones/spine/spines'),['vertebrate'],['invertebrate']),
        (has('feathers/feather'),['bird'],['mammal','fish','reptile','insect','amphibian']),
        (has('warm blooded','warmblooded'),['mammal','bird'],['reptile','amphibian']),
        (has('cold blooded','coldblooded'),['reptile','amphibian'],['mammal','bird']),
        (has('exoskeleton/exoskeletons'),['arthropod'],['mammal','bird']),
        (has('fur/hair'),['dog','cat','rabbit','horse','wolf','tiger','lion'],['bird','fish','reptile','amphibian']),
        (has('gills'),['fish'],['mammal','bird','reptile']),
        (has('right angle/angles'),['rectangle'],['circle']),
        (has('straight sides/edges'),['polygon'],['circle','ellipse']),
    ]
    def supports(rel,field,words):
        return O(*(rel.get(w,test(field,w)) for w in words))
    active=O(*(cue for cue,_,_ in traits))
    positive=O(*(A(cue,supports(ancestors,x,allowed_set)) for cue,allowed_set,_ in traits))
    negative=O(*(A(cue,supports(ancestors,x,denied)) for cue,_,denied in traits))
    trait_query=act(A(allowed,bool_query,c.xor(positive,negative),N(O(*s.numeral))),E(positive,'yes','no'))
    witness.line(c,trait_query,'Class path',route)
    pair_ok=A(simple,two,active,has('which/what'),has('or'))
    opts=[O(*(A(cue,supports(relation[i],concepts[i],keys)) for cue,keys,_ in traits)) for i in (0,1)]
    differs=[O(*(A(cue,supports(relation[i],concepts[i],keys)) for cue,_,keys in traits)) for i in (0,1)]
    choice=act(A(pair_ok,c.xor(*opts),c.xor(*differs)),c.pick(opts[0],surfaces[0],surfaces[1]))
    # A term can stand for a known name, a pronoun, or an explicitly
    # mentioned noun. Explanations come from the active path only.
    target=c.pick(O(explain,A(pronoun,N(occ[0]))),saved,c.pick(referenced,lookup,
             c.pick(A(two,has('what kind/type/sort/class/group of')),concepts[1],concepts[0])))
    general=parent(target)
    traitok,trait=property_sentence(target)
    # A topic recognized by the original discourse network already
    # carries a detailed explanation, including multiword concepts.
    topic_request=A(beg('tell me about'),O(*s.domain))
    describe_query=O(beg('what is/are','what s','whats','define','describe','explain','tell me about','what kind/type/sort/class/category/group','classify'),has('definition of','what exactly is'))
    kind=has('what kind/type/sort/class/category/group','classify','which category/class','what family')
    category=A(O(kind,A(beg('what is/are'),two,has('kind/type/sort of'))),O(one,A(two,contains(concepts[1],concepts[0],relation[1]))))
    ask_kind=act(A(simple,O(*target),O(*general),category,N(has('called','name of','example','difference'))),table(general,lambda w:w))
    references=A(N(occ[0]),O(pronoun,referenced),beg('what/who is','what are','tell me','describe'))
    named_detail=act(A(simple,N(occ[0]),referenced,beg('what/who is')),table(target,lambda w:w))
    direct=A(simple,one,N(unused),describe_query,N(has('kind/type/sort','not','example','examples','or','and','of','which','that','do','the same','for','have')))
    detailing=A(simple,one,describe_query,beg('define/describe/explain','tell me about'),N(s.count[5]))
    detail=act(A(N(topic_request),O(*target),O(*general,traitok),O(direct,detailing,explain,A(follow,N(O(*saved_target)),one),references)),
               E(O(*general),P(describe(target),'is',describe(general),'.')),trait)
    # A category can supply distinct examples by selecting descendants.
    examples=has('example/examples','name a/an','name two','name three','give me a/an','list a/an','list two/three','list some')

    requested3=has('three','3')
    requested2=O(has('two','2'),A(N(requested3),has('examples','some')))
    with c.phase('read'):
        outside=c.bit()
        frame=t.is_(*('example examples of name give me a an some the please i want could can will would you'
                  ' list show tell one two three another more different other what are is these those such'
                  ' this class category kind group them that in for and').split())
        c.set(outside,O(outside,A(t.word,N(literal),N(frame))))
    ask_examples=A(N(outside),O(one,A(has_saved,N(occ[0]),examples)),examples,N(has('not','except','if','used','an example sentence','like','explain','story','sentence','words','rhyme','mention','four','five')),N(s.count[11]))
    last_group=c.pick(O(*saved_target),saved_target,c.pick(member(saved,groups),saved,parent(saved)))
    list_target=c.pick(occ[0],concepts[0],last_group)
    # Use examples of the selected class. Rotate between disjoint triples
    # on consecutive example requests where enough members exist.
    rotation=c.state(1)
    changed=A(has_saved,c.same(last_group,list_target),O(has('other','another','different','more'),rotation[0]))
    choices=[(test(list_target,k),[word for word in nouns if up.get(word)==k]) for k in groups]
    items=[c.select([(flag,c.pick(changed,t.code(children[(i+min(3,len(children)-1))%len(children)]),t.code(children[i]))) for flag,children in choices if len(children)>i]) for i in range(3)]
    sampled=act(A(ask_examples,O(*items[0]),O(N(requested2),O(*items[1])),O(N(requested3),O(*items[2]))),
               items[0],E(requested3,P(',',items[1],',')),E(O(requested2,requested3),P('and',E(requested3,items[2],items[1]))))
    c.write(rotation,[A(sampled,N(changed))])
    retain=O(fire,detail,ask_kind,named_detail,sampled,cardinal,cardinal_check,trait_query)
    c.write(saved,c.pick(fire,x,c.pick(sampled,list_target,c.pick(retain,target,[0]*width))))
    c.write(saved_target,c.pick(fire,y,[0]*width))
    return O(retain,odd,common,both,compared,contrasted,item,analogy,choice)


def add(c,t,s,g):
    lexicon(c,t,s,g)
    taxonomy(c,t,s,g)


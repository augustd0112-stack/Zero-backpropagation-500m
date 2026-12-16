"""Propositional attribution and category-conditioned additive quantifiers."""
import graph
import arithmetic as ar
from build import decimal

def statements(c,t,s,g):
    A,O,N=c.all,c.any,c.inv
    with c.phase('read'):
        h=s.history
        def has(x,text): return graph.lex(c,t,x,text.split())
        # Align predicate immediately after a grounded subject. Resolve
        # nested "says" clauses through earlier positive/negative claims.
        yes=O(s.event('tells/tell the truth'),s.event('is truthful/honest'))
        no=O(t.is_('lies','lied'),s.event('is lying/dishonest'),s.event('is a liar'))
        short=t.is_('lies','lied')
        wide=O(s.event('tells/tell the truth'),s.event('is a liar'))
        def at(i):return c.pick(short,h[i],c.pick(wide,h[i+2],h[i+1]))
        ref,verb,person=at(0),at(1),at(2)
        nested=has(verb,'says said claims thinks claimed')
        subject=c.pick(nested,person,ref)
        test=O(has(verb,'does did is will'),s.event('does lie'),has(verb,'can'))
        asking=c.bit()
        c.set(asking,A(N(t.is_('.','?','!',';')),O(asking,t.is_('does','did','will','who','which'))))
        active=A(O(yes,no),O(*subject),N(test),N(asking))
        mem=[c.reg(18) for i in range(16)]
        if hasattr(c,'keep'):
            for row in mem: c.keep.extend(row)
        def retrieve(key):
            ready=graph.first(c,[A(row[0],c.same(row[2:],key)) for row in mem])
            return O(*ready),O(*(A(bit,row[1]) for bit,row in zip(ready,mem)))
        known,polarity=retrieve(ref)
        verdict=c.mux(nested,c.eq(polarity,yes),yes)
        incoming=[1,verdict]+subject
        put=A(active,O(N(nested),known))
        for row in mem:
            c.set(row,c.pick(put,incoming,row))
            incoming=row
        who=c.reg(16)
        query=O(s.event('does/did'),s.event('is'))
        latch=c.bit()
        c.set(latch,query)
        ar._write(c,who,A(latch,t.word),t.id)
    known,positive=retrieve(who)
    q=s.has('does/did/is')
    truth=s.has('tell/telling the truth','honest/truthful')
    lying=s.has('a liar','lie/lying/dishonest')
    ask_truth=O(s.has('tell/telling the truth'),A(truth,N(lying)))
    ask_lie=O(s.has('lie'),A(lying,N(truth)))
    g.act(A(q,known,c.xor(ask_truth,ask_lie),s.has('?')),c.pick(c.eq(positive,ask_truth),t.code('yes'),t.code('no')))

NOUNS=[
('fruit','apple orange mango banana pear raspberry strawberry blueberry watermelon grapefruit peach nectarine lemon lime coconut fig plum pineapple grape kiwi cherry apricot pomegranate melon blackberry cranberry tangerine papaya'),
('vegetable','carrot cucumber potato tomato onion pea pepper cauliflower broccoli cabbage lettuce celery garlic pumpkin radish yam beet zucchini eggplant sweetcorn squash'),
('animal','cat dog sheep cow pig puppy kitten goat duck rabbit mouse bird fish bear snake hamster turtle donkey horse chicken goat penguin frog crow deer elephant fox panda zebra giraffe tiger monkey lion dolphin whale snail piglet calf pony goose bat hen otter lamb bee ant butterfly parrot giraffe gorilla lizard'),
('instrument','piano flute violin guitar trombone trumpet clarinet harp drum cello saxophone oboe recorder accordion banjo ukulele keyboard bassoon viola synthesizer fiddle tuba harmonica'),
('vehicle','car truck train bus plane bicycle bike motorcycle scooter ship boat van airplane taxi skateboard helicopter motorbike'),
('toy','toy doll puzzle teddy kite marble ball top block balloon puppet yo-yo robot'),
('piece of furniture','chair desk sofa bed dresser nightstand couch bookshelf cupboard bench cabinet stool table wardrobe bookcase ottoman'),
('article of clothing','shirt dress skirt hat coat jacket sock sweater shoe hoodie glove scarf blouse boot cap vest tie suit belt uniform'),
('piece of silverware','fork knife spoon teaspoon tablespoon'),
('object','pen pencil marker eraser book notebook box bag bottle glass cup bowl plate mug pot jar oven towel key coin card button rock stone candle lamp mirror cushion pillow stamp shell bead medal ticket ring stool')
]

def counting(c,t,s,g):
    A,O,N=c.all,c.any,c.inv
    def plural(w):
        exceptions={'sheep':'sheep','knife':'knives','deer':'deer','fish':'fish','mouse':'mice','goose':'geese','calf':'calves','shelf':'shelves','bookshelf':'bookshelves','scarf':'scarves','potato':'potatoes','tomato':'tomatoes','mango':'mangoes','bus':'buses','fox':'foxes'}
        if w in exceptions: return exceptions[w]
        return w[:-1]+'ies' if w.endswith('y') and w[-2] not in 'aeiou' else w+'es' if w.endswith(('ch','s','sh','x')) else w+'s'
    with c.phase('read'):
        lex=ar._Lex(c,t)
        query=c.bit()
        c.set(query,O(A(query,N(t.is_('.','?','!'))),s.event('how many')))
        numeral=O(lex.number,lex.is_('a','an'))
        amount=c.reg(32)
        c.set(amount,c.pick(numeral,c.pick(lex.number,lex.value,c.const(1,32)),amount))
        age=c.reg(4)
        groups=[lex.is_(*(item for w in words.split() for item in (w,plural(w)))) for kind,words in NOUNS]
        accepted=A(O(*age),O(*groups),N(query))
        barrier=O(lex.is_('and','or','of','.',',','?','!','but','than','to'),accepted)
        c.set(age,c.pick(barrier,[0]*4,[numeral]+age[:-1]))
        totals=[]
        for hit in groups+[O(*groups)]:
            bank=c.reg(32)
            updated,overflow=ar._sum(c,bank,amount)
            ar._write(c,bank,A(hit,accepted),updated)
            totals.append(bank)
        multi=ar._sticky(c,A(accepted,O(*totals[-1])))
        invalid=ar._sticky(c,A(accepted,O(*amount[20:])))
    classes=['fruits/fruit','vegetables/veggies','animals/pets','instruments','vehicles','toys','furniture','clothing/clothes','silverware/utensils/cutlery','supplies','objects/items/things']
    requested=[]
    for tag in classes:
        requested.append(s.has('how many '+tag,'how many different '+tag,'how many pieces of '+tag,'how many musical '+tag,'how many articles of '+tag))
    which=graph.first(c,requested)
    result=c.select(zip(which,totals),32)
    valid=A(O(*which),multi,N(invalid),N(s.has('half/third/thirds/quarters/quarter/fourth/fourths/percent','%','/','twice','double/triple','times as many')),N(s.has('less/more/left/sold/remaining/each/per/gave/give/ate/lost/removed/lend/shared/gives','how many different')))
    g.act(valid,decimal(c,t,result,0))

def add(c,t,s,g):
    statements(c,t,s,g)
    counting(c,t,s,g)


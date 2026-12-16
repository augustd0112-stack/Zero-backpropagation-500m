"""Compile a small constraint satisfaction network for conversational planning.

A proposal is an action with affordances, an opening move, a second move and a
mechanistic reason. Selection, constraint updates, rejection history, ordinal
reference resolution and explanation projection all run in the threshold net.
"""
import graph, witness

# Reusable semantic dimensions. Negative constraints inhibit the opposite value.
# Each action declares what *can* be done, so both group and solo can be true.
DIMENSIONS = [
 ('inside','indoors','indoors/inside/indoor/raining/rainy/rain/snowing/home','bad weather','too hot','too cold','stay in','no outside','not outside'),
 ('outside','outdoors','outside/outdoors/outdoor/park/backyard/garden','fresh air','out of the house','not inside'),
 ('free','no spending','free/cheap/cheaper/budget/broke/inexpensive/affordable','no money','without spending','no cost','don t spend','not spend','zero dollars'),
 ('quick','little time','short/quick/fast/quicker/shorter/minute/minutes/brief','limited time','little time','not much time'),
 ('group','with others','together/group/friends/family/pair/team/partner/multiplayer/guests','with my','with someone','we can','for us','two people','of us'),
 ('alone','solo','alone/solo/myself/single','on my own','just me','without others'),
 ('quiet','quiet','quiet/quietly/peaceful/quietest/quieter/silent/relaxing/calming','low noise','no noise','without noise','without talking','can t make noise'),
 ('plain','no special supplies','nothing','no equipment','without equipment','no supplies','without supplies','no materials','without materials','empty handed','no props','nothing else','no tools','no setup','no prep'),
 ('offline','screen free','offline/analog/unplugged','no screens','screen free','without screens','no phone','without my phone','without a phone','no internet','no technology','without technology','no devices','without devices','off my phone','equipment or screens','no screen time'),
 ('creative','creative','creative/creativity/inventive/imaginative/artsy/artistic'),
 ('gentle','low effort','easy/easier/effortless/simple/simpler/tired/gentle','low effort','low energy','not hard','sit down','not active'),
 ('active','movement','active/moving/exercise/movement/physical','move around','get moving'),
 ('cold','no cooking','no cooking','no cook','without cooking','no heat','no stove','no oven','without an oven','no microwave'),
 ('plant','plant based','vegan/vegetarian','plant based','no meat','without meat','no dairy','without dairy','dairy free'),
 ('sweet','sweet','sweet/dessert/fruity','not savory'),
 ('savory','savory','savory/savoury/salty','not sweet'),
 ('coop','cooperative','cooperative/cooperation/collaborative','work together','without competing','no competition','not competitive'),
 ('play','a game','game/games/play/playing/playful'),
 ('small','limited space','small space','tiny space','little room','small room','my room','one room','small apartment'),
 ('paperless','no paper','no paper','without paper','no drawing','without drawing','don t have paper','do not have paper','no pencils'),
 ('narrative','storytelling','storytelling/stories','make up stories'),
 ('purpose','productive','useful/productive/practical','get something done'),
]
# Use word names for features. Entries describe actions, never prompt classes.
T='inside outside free quick group alone quiet offline gentle small'
G='inside outside free quick group plain offline paperless gentle play small'
DATA=[
 ('outing',T+' creative play coop','color hunt','pick a color and find five things in different shades of it','arrange the colors from light to dark in your mind','the color gives you a reason to notice overlooked details'),
 ('outing',G+' creative coop narrative','a shared story','choose a strange object and give it a secret','take turns adding one sentence until the secret comes out','everyone gets to change the ending'),
 ('outing',T+' creative purpose','a tiny comic','draw three boxes on scrap paper','put a problem in the first box and an unexpected solution in the last','limiting the space makes it easier to finish'),
 ('outing',G,'twenty questions','have one person silently pick an object','ask yes or no questions to narrow down the possibilities','one good question can rule out half the possibilities'),
 ('outing',T+' creative play coop narrative','a folded drawing','draw the top of a creature and fold the page to hide most of it','finish the next section using only the two lines showing','hiding the earlier sections makes the reveal a surprise'),
 ('outing',G+' quiet creative coop','mirror poses','face a partner and copy their slow movements','switch who leads without speaking','both of you have to notice very small changes'),
 ('outing',T+' paperless plain creative coop play narrative','a silent movie','watch a nearby object and imagine what it is trying to do','give the scene a title and a surprise ending','the same object can suggest very different stories'),
 ('outing',T+' active plain paperless play coop','a shadow walk','find three different shadows on a short walk','try to change one shadow with your hands','you get to move around while looking for shapes'),
 ('outing','outside free group alone quiet offline active plain paperless quick coop creative play','a sound map','walk a short loop and listen for three sounds','retrace the route and notice which sounds changed','looking for changes gives the walk a purpose'),
 ('outing','inside outside group alone free quick active quiet plain paperless small offline creative coop play','a slow motion challenge','choose a simple motion like waving','see how slowly you can repeat it without stopping','the slower you go the more control it takes'),
 ('outing',T+' plain paperless creative play coop','a memory challenge','look around for ten seconds and close your eyes','name five things you saw and open your eyes to check','you can make the game harder by remembering smaller details'),
 ('outing',T+' plain paperless purpose coop','a tiny reset','pick one cluttered spot within reach','put away five things and leave a clear space','you get a visible result quickly'),
 ('outing',T+' plain paperless purpose creative coop','a mental rehearsal','choose one thing you want to make easier tomorrow','picture the first three actions in order','you can spot what you will need before you start'),
 ('outing','inside outside free quick group alone quiet gentle small creative paperless coop','a photo puzzle','take a close photo of an ordinary object','see how little of the object you can show before it is impossible to recognize','changing the crop can turn something familiar into a puzzle'),
 ('gift',T+' creative narrative','a memory card','write down a moment you both still laugh about','add one detail only the two of you would remember','a shared memory makes the gift personal'),
 ('gift',T+' creative plain paperless purpose','a favor','think of one chore they always put off','offer to take care of it on a day that works for them','taking something off their plate gives them time back'),
 ('gift',T+' creative plain paperless narrative','a spoken tribute','choose a moment when they made your day better','tell them what you remember and why it mattered','a specific detail carries more weight than a general compliment'),
 ('gift','inside free quick group alone quiet creative gentle small paperless','a playlist','pick three songs that bring back memories of them','send the list with a sentence about each choice','the stories give each song a personal meaning'),
 ('gift',T+' creative purpose','a handmade bookmark','cut a strip of spare paper','draw a tiny scene from a book they like','they can use it every time they read'),
 ('meal',T+' paperless cold plant savory','a chickpea wrap','mash canned chickpeas with lemon juice and a pinch of salt','spread them on a tortilla and add sliced cucumber','chickpeas give the wrap texture without needing heat'),
 ('meal',T+' paperless cold plant sweet','a fruit cup','cut up two fruits you like','mix them with a squeeze of lime and a little cinnamon','the lime balances the sweetness'),
 ('meal',T+' paperless cold sweet','a yogurt bowl','spoon yogurt into a bowl and add berries','crumble cereal on top just before eating','adding the cereal last keeps it crunchy'),
 ('meal',T+' paperless savory cold plant','a tomato and bean salad','mix chopped tomatoes with drained canned beans','add olive oil and lemon juice and toss everything together','the beans soak up the tomato juice'),
 ('meal',T+' paperless sweet plant cold','a banana roll','mash a banana on a tortilla','sprinkle it with cinnamon and roll it up','the banana holds the roll together'),
 ('meal','inside quick group alone gentle small offline savory paperless','a cheese toastie','put sliced cheese between two slices of bread','toast the sandwich in a pan until the cheese melts','the crisp bread contrasts with the soft filling'),
 ('art',T+' creative','a contour drawing','pick a nearby object and trace its outline with your eyes','draw the outline in one continuous line without looking down','keeping your eyes on the object trains observation'),
 ('art',T+' creative','a shadow study','find an object with a strong shadow','draw only the dark shapes and leave the bright areas blank','you can see how light describes a shape'),
 ('art',T+' creative','a shape challenge','draw five circles of different sizes','turn each one into a different object','reusing one shape helps you find several ideas quickly'),
 ('art',T+' creative plain paperless','a framing exercise','use your fingers to frame part of the room','change the frame until the background looks simple','you can practice composition anywhere'),
]


def recommend(d):
    c,t,s,g,v=d.c,d.t,d.s,d.g,d.v
    A,O,N=c.all,c.any,c.inv
    P,E=g.phrase,g.either
    has,beg=s.has,s.start
    names='gift meal art outing'.split()
    kind=[has('gift/gifts/present/presents','birthday ideas'),
          has('meal/meals/recipe/recipes/dinner/lunch/breakfast/snack/snacks/dessert','something to eat','can i make with','to cook','should i eat'),
          has('draw/drawing/sketch/sketching/doodle','art exercise','drawing prompt'),
          O(has('activities/activity/bored/boredom/hangout/game/games','something to do','things to do','hang out','pass the time','have fun','do for fun','what should we do','what could we do','what can we do','something fun','day off','free time','something creative','entertain','fun ideas'),
            A(has('weekend/afternoon/evening/home/indoors/outdoors/inside/outside'),has('do/ideas/fun/plan/suggest')))]
    deny=O(v['addname'],v['goodbye'],v['social'],v['namequestion'],v['asking'],v['command'],d.silent,
           has('cancel/apologize/apology/fight/argument/decline/declining/vent/listen/text/write/story/poem/novel/console/computer/gaming/board','how much','how many','video game','make a game','design a game','build a game','create a game','my game','new game','rules for','play with me','play a game with','let s play','can we play','invite my','ask my','allergies/allergic/allergy','what happened','recipe for','how to make','i like','i love','your favorite','my favorite','i hate','why did','how does','we did','i tried','what if everyone','talk about','remind me'))
    old=c.state(len(kind))
    curr=graph.first(c,kind)
    new=O(*curr)
    same=O(*(A(x,y) for x,y in zip(old,curr)))
    carry=A(O(*old),O(N(new),same),N(has('start over','different topic','forget that','new topic','other news','unrelated')))
    # Detect negation before a positive trigger. Even if the trigger word
    # remains in the utterance, it must not turn its own constraint on.
    neg=lambda patterns: has(*[p+' '+patterns for p in ('not','no','avoid','without','not too','anything but','nothing','nothing too','instead of')])
    clear=has('anything is fine','no restrictions','any kind','doesn t matter')
    bits=c.state(len(DIMENSIONS))
    demands={}
    setbit,clearbit={},{}
    opposite={'inside':'outside','outside':'inside','group':'alone','alone':'group','sweet':'savory','savory':'sweet'}
    for k,label,*words in DIMENSIONS:
        setbit[k]=has(*words)
        clearbit[k]=neg(words[0]) if ' ' not in words[0] else 0
    clearbit['outside']=O(clearbit['outside'],has('can t go outside','cannot go outside','can t go out','rainy/raining'))
    setbit['inside']=O(setbit['inside'],clearbit['outside'])
    setbit['outside']=O(setbit['outside'],clearbit['inside'])
    clearbit['inside']=O(clearbit['inside'],has('outside instead','go outside','out of the house'))
    clearbit['group']=O(clearbit['group'],has('by myself','on my own','just me'))
    clearbit['plain']=0
    setbit['plain']=A(setbit['plain'],N(has('nothing too','nothing sweet','nothing active','nothing loud')))
    setbit['free']=A(setbit['free'],N(has('free time','hours free','hour free','minutes free')))
    setbit['alone']=O(setbit['alone'],A(N(carry),has('i/my'),N(O(setbit['group'],kind[0],has('we/us/friend/team/family')))))
    setbit['play']=A(setbit['play'],N(has('how do we play','how do i play','how to play')))
    clearbit['free']=O(clearbit['free'],has('i can spend','can pay','money is fine','money is no problem','budget doesn t matter'))
    clearbit['play']=O(clearbit['play'],has('not a game','no more games','don t want games'))
    clearbit['offline']=has('phone is fine','screens are fine','can use a phone')
    setbit['quiet']=O(setbit['quiet'],neg('loud/noisy'))
    setbit['gentle']=O(setbit['gentle'],clearbit['active'])
    setbit['savory']=O(setbit['savory'],clearbit['sweet'])
    setbit['sweet']=O(setbit['sweet'],clearbit['savory'])
    for j,(k,*_) in enumerate(DIMENSIONS):
        now=A(setbit[k],N(clearbit[k]))
        demands[k]=O(now,A(carry,bits[j],N(clear),N(clearbit[k]),N(setbit[opposite[k]]) if k in opposite else 1))
    activate=O(*setbit.values(),*clearbit.values())
    # Multiple alternatives and ordinal references are independent of intent.
    alternatives=has('else/other/more/another/alternatives/different','anything else','something else','instead','one more','no thanks','don t like','try again','not that')
    two=has('two/2/both/couple/few/several','a list')
    three=has('three/3')
    detail=O(beg('why','how','explain','expand','go on','then what','what next','tell me more'),
             has('details','can you explain','why that one','why this one','why did you','more detail','steps','step by step','instructions','how exactly','how do i','how would','do that','go with','first one','last one','second one','third one','sounds good','tell me about'))
    explicit=O(has('suggest/idea/ideas/recommend/suggestion/suggestions/recommendation/propose/plan/options','give me','i need','help me','i want','i d like','do you have','what could','what can','what should','what to','what about','how about','how can','what would','looking for','i could','we could','let s do','something fun','i m bored','im bored','i am bored'),beg('bored','need/want','any','can you','something','pick','a quick'))
    direct=A(new,O(explicit,has('something to do','nothing to do','to try','for fun'),A(beg('give/suggest','any','quick/easy/fun'),d.short)))
    recall=O(has('what was','which one','which of','the second','the first','the third'),beg('first/second/third/last','number one/two/three','option one/two/three/1/2/3'))
    eligible=A(N(deny),O(direct,A(carry,O(activate,detail,alternatives,d.refine,recall,beg('yes/yeah/sure/ok/okay','what if','what about','no'),explicit))))
    using=c.pick(carry,old,curr)
    with_release=[A(eligible,x,N(g.previous)) for x in using]
    # A short acknowledgement should not consume the choice list.
    pause=A(carry,N(eligible),v['thanks'],d.short)
    c.write(old,c.pick(pause,old,with_release))
    c.write(bits,c.pick(pause,bits,[A(O(*with_release),x) for x in demands.values()]))

    size=len(DATA)
    prev=[c.state(size) for _ in range(3)]
    seen=c.state(size)
    numbers=[has('first','number one','number 1','option one','option 1'),
             has('second','number two','number 2','option two','option 2'),
             has('third','number three','number 3','option three','option 3')]
    last=has('last one','the last','the other one')
    numbers[2]=O(numbers[2],A(last,O(*prev[2])))
    numbers[1]=O(numbers[1],A(last,N(O(*prev[2]))))
    # Choosing the third suggestion changes what a subsequent
    # 'why?' refers to, while retaining access to the first two.
    focus=c.state(3)
    addressed=O(*numbers,last)
    index=c.pick(A(carry,N(addressed),O(*focus)),focus,graph.first(c,[numbers[2],numbers[1],1])[::-1])
    chosen=[O(*(A(m,x) for m,x in zip(index,column))) for column in zip(*prev)]
    matched=O(*chosen)
    specific=O(*numbers,last)
    refine=O(activate,alternatives,d.refine,v['no'])
    stay=A(carry,O(detail,specific,recall,v['yes']),N(has('give me a','a second option','a third option','a second idea','a third idea')),N(A(alternatives,N(detail))),N(A(activate,N(specific),N(detail))))
    chosen_family=dict(zip(names,using))
    feasible=[]
    for fam,features,title,start,more,why in DATA:
        f=set(features.split())
        assert f<=demands.keys()
        # A negative prohibition removes any candidate bearing that property.
        blocked=O(*(demands[k] for k in demands if k not in f),
                  *(clearbit[k] for k in ('play','active','creative','sweet','savory') if k in f))
        feasible.append(A(chosen_family[fam],N(blocked)))
    viable=O(*feasible)
    remaining=[A(f,N(A(used,carry))) for f,used in zip(feasible,seen)]
    moreleft=O(*remaining)
    pool=c.pick(moreleft,remaining,feasible)
    plural=A(O(two,three),N(has('minutes/hours/people/friends/person/days','of us','my two','for two','for three','option two','option three','number two','number three')))
    options=[]
    for rank in range(3):
        row=graph.first(c,pool)
        options.append([A(x,(1,plural,A(plural,three))[rank]) for x in row])
        pool=[A(available,N(used)) for available,used in zip(pool,row)]
    primary=c.pick(stay,chosen,options[0])
    def emit(select,j):
        return g.choose([(fire,row[j]) for fire,row in zip(select,DATA)])
    valid=A(eligible,O(*primary))
    why=A(stay,has('why/reason','what makes','how come'))
    short=has('brief/shorter/briefly','just the names','just list','titles only','no details','keep it short')
    multi=A(N(stay),O(*options[1]))
    ask=O(has('another/more','what next','go on','what else','then what'),v['yes'])
    following=c.state(1)
    progression=A(stay,ask,N(specific),following[0])
    c.write(focus,c.pick(pause,focus,c.pick(A(stay,eligible,N(g.previous)),c.pick(matched,index,focus),[0]*3)))
    c.write(following,[c.mux(O(pause,A(why,stay)),following[0],A(valid,N(g.previous),O(stay,N(multi))))])
    # Successive utterances can use ordinals against the same list.
    for before,now in zip(prev,options):
        c.write(before,c.pick(pause,before,[A(eligible,N(g.previous),b) for b in c.pick(stay,before,now)]))
    c.write(seen,c.pick(pause,seen,[A(eligible,N(g.previous),O(A(carry,prior,O(stay,moreleft)),*column)) for prior,column in zip(seen,zip(*options))]))

    g.act(A(eligible,stay,N(matched)),"i didn't offer that many choices. would you like another option ?")
    g.act(A(eligible,N(stay),N(viable)), "i can't find a match for all of those limits.",E(N(d.silent),'which one could change ?'))
    label,start,next_,reason=[emit(primary,i) for i in range(2,6)]
    first=g.act(A(valid,why),reason,'.')
    listed=g.act(A(valid,multi),label,',',E(O(*options[2]),P(emit(options[1],2),',')),'or',E(O(*options[2]),emit(options[2],2),emit(options[1],2)),'.')
    advanced=g.act(A(valid,progression,N(why)),next_,'.',E(N(short),P(reason,'.')))
    action=g.act(valid,E(N(has('one sentence','one line')),P(label,'.')),E(N(short),P(start,'.',E(N(has('one sentence','one line')),P(next_,'.')))))
    record=O(first,listed,advanced,action)
    # Labels below project *applied* filters, before decoding. No extra solver.
    choose=O(first,advanced,action)
    witness.line(c,A(choose,N(multi)), 'Selected',label)
    for k,caption,*_ in DIMENSIONS:
        witness.line(c,A(record,demands[k],N(stay)),'Filter',caption)


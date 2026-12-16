"""Compile a miniature narrative grammar with persistent actors and motifs."""
import graph


def add(d):
    c,t,s,g,v=d.c,d.t,d.s,d.g,d.v
    A,O,N=c.all,c.any,c.inv
    P,E=g.phrase,g.either
    has,beg=s.has,s.start
    choose,live=d.choose,d.live
    # The same constrained grammar can offer premises, tell scenes and
    # explore what changes once a fictional rule is introduced.
    fiction=has('story/stories/novel/character/characters/plot/comic/fantasy/fiction/storyline/worldbuilding/book/scene/script/fairy',
                'tale','fairy tale','science fiction','short story','short film','sci fi')
    story=has('story/tale/poem/poetry/fable/verse/novel/stories/comic/chapter')
    medium=has('game/games/movie/poem/story/book/novel/comic/character/drawing/song/album/project/band/painting')
    build=has('writing/write/creating/painting/paint/create/inventing/working/design/making/drawing/building/designing/invented',
              'come up','make up','help me','idea for','my story','my book','my game','my character','i made','i drew','i painted','i wrote','i want to make')
    naming=A(has('name/title/names/titles/call'),N(has('called/remember','what is','what was','what did','my name','your name')),
             O(has('suggest/ideas/need/help/give/pick/choose/good/catchy/new/create/should/could/can/might/like','what would',
                   'what about','any title','any name','come up','need a'),beg('name/title','a title','a name')))
    subjunct=O(has('imagine','what if','let s say','imagine if','imagine a','pretend','suppose','would happen','what would change'),
                A(has('could','if'),has('everyone','anything','everything','world')))
    generate=has('tell/write/make/invent/create/share/generate/compose/draft','give me','can you','let s','lets')
    request=A(story,generate,N(has('want to write','i write','i am writing','writing my','how do i','read','what is','what was','my favorite','help me write','going to write')))
    idea=has('plot/idea/ideas/inspiration/imagine/prompts/prompt/brainstorm/conflict/twist/twists/concept/concepts','what happens','what should','any suggestions','how could','what if')
    line=has('first line','opening','start it','beginning','opening line','first sentence','first paragraph','how should it start')
    ending=has('ending/finish/end/ends/ended','wrap up','wrap it up','end it')
    after=O(has('another/continue/next/sequel/again/longer/shorter','then what','go on','keep going','make it','what about','what happens','more ideas','give me an example','for example','an example','show me'),d.refine)
    prior=c.state(6)
    written,titled,concept,created,poetic,playing=prior
    previous=A(O(*prior),N(d.fresh))
    related=A(previous,O(after,subjunct,idea,ending,line,naming,has('it/they/he/she/its/them/their/that/this/actually/also','in the story','sounds')))
    craft=A(medium,O(build,has('i have','i am making','i ve got','my novel','my character','i had an idea','i started')),N(has('reading','watching','playing','watch','saw','finished reading')))
    # Exclude noncreative instructions and personal accounts.
    eligible=A(N(has('how many','how much','which is','who is','more than','less than','each','altogether','implies','then it is','is taller','true or false','remember','my favorite','my favourite','who are you','your name','went wrong','ask me','my day','tell you','true story','sent me','text','message','thank you')),N(v['addname']))
    title=A(eligible,O(A(naming,O(related,medium,d.anything)),A(titled,related,after,N(O(story,line,ending,has('what happens'))))))
    poem=A(eligible,O(A(has('poem/verse/poetry'),generate),A(poetic,related,after,N(fiction))))
    author=A(eligible,O(request,A(written,related,O(after,ending,subjunct)),A(concept,related,has('example','show me')),A(fiction,line),A(related,line)))
    discussion=A(fiction,has('what makes','how to write','how do i write','good story','good character','how can i write','write better','good plot'))
    brainstorming=A(eligible,O(discussion,A(craft,fiction),A(fiction,idea),A(related,O(idea,subjunct,ending)),A(fiction,build,generate)))
    playing_now=A(eligible,O(A(has('game/games'),O(A(build,idea),has('make up','invent','design','make a game','game idea','play a game'))),A(playing,related,N(fiction))))
    # Agent and second object remain bound when a continuation changes style.
    concept_kind=O(craft,title,poem,author,brainstorming,playing_now)
    c.write(prior,[author,title,brainstorming,O(craft,related),poem,playing_now])
    with c.phase('read'):
        # The first determiner may head a medium ("a story") rather than
        # a narrative participant. Read the topic after "about" separately.
        wanted=c.bit()
        stop=t.is_('of','that','made','with','for','but','and','who','under','when','has','where','in','on','is','without','from')
        article=t.is_('a','an','the','his','her','that','my','our','little','tiny','small','big','young','old','new','one')
        c.set(wanted,O(t.is_('about','featuring','involving'),A(wanted,article)))
        subject=c.reg(16)
        c.set(subject,c.pick(A(wanted,t.word,N(article),N(stop),N(t.is_('him','her','them','me','i','you','it','us','what','how','this','something'))),t.id,subject))
    anchor=c.state(16)
    child=c.state(16)
    given=live(v['obj'])
    pronoun=A(has('about him/her/it/them/that','with him/her/it/them','featuring him/her/it/them'),N(live(subject)),N(related))
    prior_subject=c.pick(given,v['obj'],d.named)
    current=c.pick(pronoun,prior_subject,c.pick(live(subject),subject,d.person[-16:]))
    current=c.pick(A(related,N(live(subject)),has('set in','take place','takes place','in a forest','in the woods','in space')),anchor,current)
    secondary=c.pick(live(d.person2[-16:]),d.person2[-16:],d.person[-16:])
    persistent=A(related,live(anchor),N(has('instead of','replace','new story')))
    primary=c.pick(persistent,anchor,current)
    new_secondary=c.pick(A(live(secondary),N(c.same(primary,secondary))),secondary,[0]*16)
    other=c.pick(A(persistent,N(live(new_secondary))),child,new_secondary)
    c.write(anchor,c.pick(concept_kind,primary,c.pick(related,anchor,[0]*16)))
    c.write(child,c.pick(concept_kind,other,c.pick(related,child,[0]*16)))
    thing=A(live(primary),N(d.match(primary,'story tale storybook song book novel fantasy game thing project idea title topic funny cool word one two prompt catagory plot character ending poem magic time fantasy feeling writing science short problem')))
    side=A(live(other),N(d.match(other,'story fantasy novel book idea plot person character time game tale tag line song dream')))
    proper=c.state(1)
    named=O(A(pronoun,given),A(persistent,proper[0]))
    c.write(proper,[A(named,O(concept_kind,related))])
    lead=E(thing,P(E(named,'^','the'),primary),'the visitor')
    prop=E(side,P('the',other),'the window')
    funny=d.sticky(A(has('funny/silly/funnier/comedy/goofy/ridiculous/playful/humorous/cute/lighthearted'),N(has('less funny','not funny'))),clear=O(N(related),has('serious','darker','scary','less funny','not funny')))
    spooky=d.sticky(A(has('horror/mystery/scary/creepy/spooky/scarier/darker/dark/mysterious/eerie'),N(has('less scary','not scary','less dark'))),clear=O(N(related),has('happy/happier/less/cheerful/comforting')))
    happy=has('happy/happier/nicer/sweeter/hopeful/cheerful/positive/joyful/cozy')
    # Motifs provide vocabulary for multiple distinct narrative functions.
    patterns=[
      ('ocean/sea/beach/water/island/coast/whale/ship/boat/fish/waves/lighthouse/river/lake/underwater','the tide','washed ashore','beneath the waves','a shell','the shore'),
      ('moon/stars/planet/galaxy/comet/planet/universe/space/alien/astronaut/rocket/star/sun','starlight','fell from the sky','beyond the moon','a star chart','the sky'),
      ('music/sound/song/songs/singing/sing/listen/voice/noise/guitar/piano/violin/musician','the melody','rang out','behind the curtain','a music box','the last note'),
      ('clock/watch/future/past/time/travel/day/remember/memories/memory/forget/tomorrow/yesterday','the hour','came back','between two seconds','a broken watch','yesterday'),
      ('woods/forest/garden/tree/trees/mountain/flower/flowers/plant/mushroom','the forest','took root','under the leaves','a seed','the trees'),
      ('door/keys/lock/key/house/home/secret/window/wall/building/room/ghost/castle/haunted','the secret','slipped out','under the floorboards','a brass key','the door'),
      ('robot/robots/machine/machines/computer/invention/ai/city/cyberpunk/factory','the signal','came online','below the city','a tiny battery','the streetlights'),
      ('dream/dreams/sleep/night/bed/nightmare/magic/witch/wizard/fairy/dragon','the spell','faded','inside a dream','a silver feather','midnight'),
      ('bird/wings/birds/flight/sky/planes/fly/flying/clouds/air/wind','the wind','took flight','above the clouds','a paper plane','the clouds')]
    memory=c.state(len(patterns))
    now=[has(row[0]) for row in patterns]
    context=c.pick(O(*now),now,c.pick(related,memory,[0]*len(now)))
    c.write(memory,context)
    flags=graph.first(c,context+[1])
    patterns.append(('','the echo','appeared','at the end of the road','a sealed envelope','the horizon'))
    theme,event,place,object_,scene=[g.choose([(flag,row[k]) for flag,row in zip(flags,patterns)]) for k in range(1,6)]
    # Productive title grammar. Two independently retained entities can
    # participate in one title despite originating on different turns.
    time=d.vary('the lost','the first','the last','the silent','the missing')
    motif=E(thing,primary,E(side,other,'secret'))
    title0=choose((funny,P('please do not feed',lead)),(spooky,P('the shadow of',lead)),
                  (side,P(lead,'and',prop)),(1,P('the',motif,place)))
    title1=choose((funny,P('a very inconvenient',motif)),(spooky,P('no way back from',scene)),
                  (thing,P(time,motif)),(1,P('where',theme,'ends')))
    title2=choose((funny,P(lead,'was not invited')),(thing,P(lead,'beyond',scene)),(1,P('when',theme,event)))
    multiple=has('names/titles/ideas/options','a few','two','three')
    d.speak(title,E(A(titled,N(multiple)),E(v['alt'],title2,title1),title0),E(multiple,P(',',title1)),E(has('three','a few'),P(',',title2)))
    d.speak(poem,E(v['alt'],P('past',scene,',',lead,'waits,'),P('under a quiet sky,',lead,'listens.')),
            P(theme,E(spooky,'fades','returns'),','),E(side,P('and',prop,'keeps the secret.'),P('soft as a footstep',place,'.')))
    opening=choose((funny,P('by noon, everyone in town had blamed',lead,'for the missing cake.')),
                   (spooky,P('at midnight, somebody whispered my name from behind',prop,'.')),
                   (1,P('at dawn, i found',object_,place,'.')))
    middle=choose((funny,P('only',prop,'had crumbs on it.')),
                  (spooky,P('i was alone, apart from',lead,'.')),
                  (1,P('when i touched it,',lead,'began to glow',E(side,P('and',prop,'woke up')),'.')))
    turn=choose((funny,P('even',lead,'looked offended.')),
                (spooky,P('then i heard my own voice answer.')),
                (1,P('a tiny map appeared on',prop,'.')))
    finale=choose((happy,P('the map led us home, just in time for breakfast.')),
                  (funny,P('the town voted to investigate over dessert.')),
                  (spooky,P('in the morning,',prop,'was gone.')),
                  (1,P('its only label was my name.')))
    d.speak(A(author,O(line,beg('just the first'))),opening)
    d.speak(A(O(author,brainstorming),ending,funny),P('in the end,',lead,'had only come for the cake. nobody had told the cake, which was already halfway home.'))
    d.speak(A(O(author,brainstorming),ending),E(happy,P('i followed',lead,'home. all the lights were on, and someone had saved me a seat.'),
                P('when i looked back,',lead,'had vanished. all i had left was',object_,'.')))
    d.speak(A(written,related,subjunct,O(*now)),P('i followed',lead,place,'. instead of a path, we found',object_,'.'),
          P('when i picked it up,',theme,'began to whisper.'))
    d.speak(A(author,written,related,N(d.concise)),E(spooky,P('i touched',prop,'. the room fell silent.'),
       P('i followed',lead,'past',scene,'. someone was waiting there.')),E(funny,'it was the baker.',P('they held',object_,'and asked if i wanted to start again.')))
    d.speak(author,opening,middle,E(N(d.concise),P(turn,finale)))
    d.speak(playing_now,E(playing,P('add a cost. every time a player uses',E(d.topic_known,d.item,'a shortcut'),', a different path closes.'),
       P('give the players one shared goal',E(thing,P(', finding',lead),', getting home before dark'),'. each player can see only half the map.')),
       E(playing,'can they still get everyone home ?','they have to describe their half without showing it.'))
    d.speak(discussion,'give the main character a choice with a real cost.',E(thing,P('what would',lead,'give up to get home ?'),
        'for example, a lost traveler might have to give away the only map to help a stranger.'))
    d.speak(brainstorming,E(has('twist','secret'),P('what if',lead,'is the only clue everyone has been reading backwards ?'),
               P('let',E(thing,lead,'the main character'),'discover',object_,place,'.')),
            E(related,P('the catch is that taking it home changes one memory.'),P('who else wants it, and what would they trade for it ?')))
    # Transfer the consequences of a changed physical or social rule to a
    # different setting. Each consequence can support multiple premises.
    impossible=A(eligible,subjunct,N(fiction),N(d.direct),N(has('did/number/numbers/always/every/then/necessarily/false/true','is a','is an','not/doesn/isn/won/can','there','my','we')))
    premise=s.after('what if','imagine if','imagine that','suppose','if everyone',n=12,breaks='then')
    point=A(live(premise[0]),N(live(premise[-1])),N(has('m/t/re/ll/ve','if everyone')))
    perspective=[v['perspective_shift'](x) for x in premise[:-1]]
    opener=E(point,P('if',perspective,','),'in that world,')
    facets=[
      ('fly/flew/flying/wings/float/gravity','cities would need landing spots as much as sidewalks.','would roofs become front doors'),
      ('thoughts/minds/mind/telepathy/read/invisible/invisibility','privacy would have to become a skill people practice.','how would someone keep a surprise party secret'),
      ('time/rewind/past/future/yesterday/clock','people might remember different versions of the same day.','whose version would count'),
      ('speak/talk/talking/communicate/understand/talked','we might discover that our neighbors have very different priorities.','who would you want to hear from first'),
      ('money/free/buy/cost','time and space would still be limited.','how would people share the things everyone wanted'),
      ('memory/memories/forget/remember','an ordinary photo could become the only record of a friendship.','what would you write down first'),
      ('animals/dogs/cats','a home might need its own little set of house rules.','what rule would change first'),
      ('phone/phones/internet/computers/electricity/technology','making plans would take more trust and a little more patience.','how would friends find each other'),
      ('moon/sun/sky/night/day/light','our sense of time might change before anything else.','how would people decide when to sleep')]
    flags=graph.first(c,[has(r[0]) for r in facets])
    consequence,question=[g.choose([(flag,row[i]) for flag,row in zip(flags,facets)]) for i in [1,2]]
    d.speak(A(impossible,O(*flags)),opener,consequence,d.ask(question))


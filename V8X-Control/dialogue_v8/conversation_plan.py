"""A build-time vocabulary of activities, feasible actions and purpose clauses.

Rows contain infinitives and goals. No full questions or matched replies.
The activity head retains the selected row across anaphoric follow-ups.
Each constraint changes which part of the record can be proposed.
"""
import graph

DATA='''
piano/guitar/violin/drums/keyboard/song/songs/sing/singing/chord/chords/instrument|play a few bars slowly enough to get every note right|tap out the rhythm before adding the notes|use a metronome on your phone|hear where the timing slips|which part keeps catching you out
garden/gardening/plants/plant/grow/growing/seeds/flowers/vegetables/herbs/balcony|try one herb in a pot with drainage|mark where the sunlight falls at breakfast and lunch|start with a cutting from a friend|match the plant to the light you actually get|how many hours of sun does the spot get
paint/painting/draw/drawing/sketch/sketching/doodling/art/creative/artist|draw the nearest object without looking at the paper|sketch the same thing from three angles|try the back of an old envelope and one pen|notice shapes instead of worrying about the finished picture|what do you like to draw
photo/photos/camera/photography/pictures/photograph|take one picture from three different heights|shoot the same subject in light and shade|use a window and a phone camera|see how the background changes the mood|what are you hoping to capture
bake/baking/cook/cooking/bread/brownies/cookies/cake/recipe/kitchen|try a small batch before making enough for everyone|set out the ingredients in the order you need them|pick a recipe built around what you already have|catch anything missing before you start|what ingredients are on hand
meal/dinner/lunch/snack/food/eat/pasta/hungry|put together a simple bowl with rice, beans and a crunchy vegetable|set up a sandwich bar so everyone can choose their own fillings|make a pot of soup and save some for tomorrow|avoid making a separate meal for each person|is there anything you need to leave out
acting/lines/audition/play/theater/theatre/rehearsal/memorize/perform/performance|record the cues and leave a pause for each of your lines|ask someone to start you at a random scene|practice with a friend reading the other parts|make each cue trigger the right line|which bit feels hardest to remember
presentation/present/speech/slides/talk/presenting/interview|rehearse the opening out loud once without notes|record a short practice run and listen for where you rush|ask a friend to play the audience|find the point where a listener might get lost|who will be listening
exam/exams/study/studying/test/quiz/revise/revision/class/grades/finals|close your notes and write down what you can recall|explain one idea in your own words and then check it|make a few flash cards from your notes|find the gaps while there is still time to practice|which subject are you working on
paper/essay/report/homework/assignment/schoolwork/deadline/overdue|write the main point and one example that supports it|start with the easiest part and leave a gap for the hard bit|ask a classmate to read your outline|give yourself something concrete to revise|what does the assignment ask for
code/coding/programming/python/software/app/website/program/debugging/bug|make one tiny version with a single input and output|write down what should happen and compare it to what happens now|use a local text file and the tools already installed|pin down exactly where things start to go wrong|what should the first working version do
computer/laptop/pc/gpu/cpu/hardware/fps|check what is actually slowing down during your usual workload|change one setting and repeat the same task|measure the current setup before buying anything|see whether the upgrade would make a visible difference|what do you mostly run on it
model/models/ai/chatbot/robot/robots/invention/design/prototype|test the simplest behavior on a new example|change a single condition and compare the two results|prototype with materials you already have|see whether the design works outside the first example|which part needs to work first
build/building/make/making/project/craft/crafts/woodwork/woodworking/knit/crochet/sew|mock up one small section before committing to the whole thing|sketch the finished version and circle the trickiest part|make a rough version with scrap materials|find out what needs changing while it is easy to change|what would a successful first attempt look like
book/books/reading/read/novel/library|read the first page of three books and keep the one that pulls you in|pick one short chapter to read before bed|borrow a couple of different genres from the library|find out which writing style actually holds your attention|do you want something light or something absorbing
writing/write/story/stories/scene/poem|write one scene where two people want different things|start with a sound and describe the room around it|use the notes app on your phone|get a first draft moving without planning every detail|do you have a character in mind
gift/gifts/present/birthday/surprise|pick something that reminds you of a moment you shared|wrap up a handwritten invitation to spend an afternoon together|make a playlist with a short note about each song|show that you remember the little things|what is something they talk about a lot
party/celebrate/celebration/hosting/guests|pick one activity everyone can join and leave time to talk|let everyone bring a song for a shared playlist|make it a snack swap where everyone brings one thing|keep the focus on spending time together|how many people are coming
picnic/park/beach/outdoors/barbecue|pack easy finger food and a blanket|pick a spot near a covered area and agree on a meeting time|ask everyone to bring one snack from home|keep setup simple and leave time to relax|is there somewhere nearby to take cover if it rains
travel/trip/vacation/holiday/visit/visiting/city|choose one place you really want to see and plan the day around it|group nearby stops together and leave time to wander|look for a free walking route and pack lunch|avoid spending half the day getting between places|how much time will you have there
hiking/hike/bike/biking/cycling/walk/walking/ride/ride|pick a short familiar route and a turn around time|try the route in reverse and look for three new details|choose a nearby park you can get to without a car|let the outing fit the time you have|are you going alone or with friends
practice/practicing/soccer/football/basketball/tennis/volleyball/sport/sports/team/coach/training|pick one skill to focus on in the next practice|ask a teammate to watch one attempt and describe what they see|practice with a friend at a nearby park|get feedback you can actually use next time|what part of the game do you want to improve
mess/messy/room/clean/cleaning/organize/tidy/clutter|clear just one surface and put away what belongs elsewhere|set a short timer and collect only things that already have a home|reuse a box for things you still need to sort|make a visible difference without taking everything apart|which area would help the most to have clear
language/english/spanish/french/japanese/german/italian/vocabulary|learn a few phrases for a conversation you actually want to have|describe your day out loud in simple sentences|use short clips with captions and repeat one line at a time|practice finding the words when you need them|what would you like to be able to say
movie/movies/film/show/watch/watching|pick a short comedy and leave time to talk afterward|give everyone one pick and take a quick vote|choose something already available at home|make it easier to find something everyone wants to see|what sort of mood are you in
game/games/gaming/chess/boardgame|play one short round and focus on a single decision|review the first move you would change if you played again|try a cooperative game with paper and pencils|see which choices made the biggest difference|do you prefer playing together or competing
friends/family/friend/hang/weekend/saturday/sunday/fun/bored/boredom/ideas/activity/activities|try a photo scavenger hunt with three unusual things to find|make a shared playlist and trade the stories behind the songs|go for a walk and bring a snack from home|give everyone something to do without making conversation feel forced|would you rather get outside or stay in
skill/hobby/hobbies/learning/learn/beginner/trying|copy one simple example and then change one detail|try a tiny version today and repeat it tomorrow without looking|borrow the basics before spending money on new equipment|find out whether you enjoy the process itself|what made you want to try it
time/busy/schedule/procrastinating/procrastinate/overwhelmed/tasks/work/plan/planning/priority|pick one task that actually needs to happen today|put the nearest deadline on a calendar and work backward|use a sheet of paper to list the things that really cannot wait|see what can safely wait until tomorrow|what has to be finished first
'''


def add(d):
    c,t,s,g,v=d.c,d.t,d.s,d.g,d.v
    A,O,N=c.all,c.any,c.inv
    P,E=g.phrase,g.either
    has,beg=s.has,s.start
    ask,speak,live=d.ask,d.speak,d.live
    choose=d.choose
    rows=[row.split('|') for row in DATA.strip().splitlines()]
    assert all(len(r)==6 for r in rows)
    direct=O(has('how should i/we','can you help','what do i do','what would you do','where do i start','where should i','how do i/we','how can i/we','how would i','how to','advice/tips/suggest/recommend/ideas/suggestions/idea','any tips','any advice','help me','what now','what first','get started','can we','what next','should i try','what can we','what could we','what can i','what could i','how would you','what should i/we','a plan','help us','any thoughts','how about','what about','your advice'),
              A(v['planning'],d.question))
    forming=O(has('want to','need to','trying to','thinking of','thinking about','considering/consider/planning/hoping','decided to','going to','might try','always wanted','getting into','i wanna','i want','just started','started to','want a','want some','we should','would like to','should we','plan to','need a','i hope'),
              A(v['planning'],N(d.past)),v['bored'])
    # Constraints are retained independently and cleared on a new plan.
    budget=has('cheap/budget/inexpensive/afford/affordable/cheaper/broke/money/dollars','low cost','for free','no money','not spend','no budget','without buying','without spending','can t spend','low budget','too expensive','save money')
    inside=has('indoors/inside/rain/rains/rainy/raining/storm/stormy/apartment','stay in','at home','bad weather','stay home','too cold','can t go out')
    out=has('outside/outdoors/outdoor','get outside','fresh air','go out','get out','nice weather')
    timer=has('quick/fast/minutes/minute/hour/hours/seconds','short on time','not much time','in a hurry','a little time','no time','time limit')
    space=has('small/tiny/balcony/windowsill','no space','small space','little space')
    talk=has('talk/chat/catch up','a conversation','get to know','noisy','quiet','crowded','loud')
    group=has('everyone/friends/together/people/guests','of us','with my friend','with my family','as a group','for two','for four')
    alone=has('alone/solo','by myself','on my own','no one else')
    # A single exact activity survives an ambiguous follow-up. Generic
    # terms such as "time" cannot replace a specific hobby.
    hits=[has(row[0]) for row in rows]
    former=c.state(len(hits))
    prior=c.state(3)
    relevant,proposed,already=prior
    additional=O(d.more,d.related,d.refine,beg('it/that','yes/no','i only','what if','we only','how much','and/but/so/then/well/also'),budget,inside,out,timer,space,talk,alone,group,direct)
    carry=A(d.history,relevant,O(additional,N(O(*hits))),N(v['explicit']),N(has('different project','something new','another topic','new hobby')))
    avail=O(*hits)
    # Recent subject first for deictic continuation and added constraints.
    specific=O(*hits[:-3])
    refine=O(budget,inside,out,timer,space,talk,group,alone)
    preserve=A(carry,live(former),O(N(specific),A(N(forming),refine),A(d.refine,N(forming)),has('what if','should i practice','how can i practice','practice it')))
    now=c.pick(preserve,former,graph.first(c,hits))
    known=live(now)
    def concept(words):
        return O(*(flag for flag,row in zip(now,rows) if row[0].split('/')[0] in words.split()))
    def inflect(i):
        return g.choose([(flag,row[i]) for flag,row in zip(now,rows)])
    idea,nextidea,inexpensive,reason,clarify=[inflect(i) for i in range(1,6)]
    forming=O(forming,has('have to','need practice','need to practice','what if','can only','i only know'))
    relevant_now=A(known,O(forming,direct,carry,has('planning/practicing/learning/started'),v['bored']))
    relevant_now=A(relevant_now,N(has('cancel/canceled/cancelled/decline','don t want','dont want','do not want','can t go','cannot go','not going','just listen','feel guilty','feel bad')))
    c.write(former,c.pick(relevant_now,now,[0]*len(hits)))
    constraints=c.state(7)
    oldbudget,oldinside,oldout,oldtimer,oldgroup,oldalone,oldtalk=constraints
    def keep(bit,prev,clear=0):
        return O(bit,A(carry,prev,N(clear)))
    cheap=keep(budget,oldbudget,has('money is no problem','can spend more','budget is fine'))
    covered=keep(inside,oldinside,out)
    outside=keep(out,oldout,inside)
    fast=keep(timer,oldtimer)
    multiple=keep(group,oldgroup,alone)
    solo=keep(alone,oldalone,group)
    quiet=keep(talk,oldtalk)
    c.write(constraints,[A(relevant_now,x) for x in (cheap,covered,outside,fast,multiple,solo,quiet)])
    # The duration register also accepts number words.
    with c.phase('read'):
        quantity=c.reg(16)
        unit=c.reg(16)
        amount=graph.lex(c,t,s.history[0],'one two three four five six seven eight nine ten twelve fifteen twenty thirty forty sixty'.split())
        measurable=A(t.is_('minute','minutes','hour','hours','day','days'),O(amount,A(O(*s.firstnum),c.same(s.firstnum,s.history[0]))))
        c.set(quantity,c.pick(measurable,s.history[0],quantity))
        c.set(unit,c.pick(measurable,t.id,unit))
    known_time=live(quantity)
    invitation=has('what do you think','thoughts','good idea','what would you','what should','what can','how do','can you','could you','ideas','should we','should i','what if')
    further=A(carry,proposed,O(d.more,d.refine,beg('why','how','then','and','next'),refine,direct))
    veto=O(v['social'],v['recall_request'],v['correct'],v['greeting'],v['goodbye'],v['asking'],v['likesq'],v['pchoice'],
            has('the first','the second','first one','second one','what did','where did','your favorite','or/versus/vs','do you like','i wanted to tell','who is','explain what','what is','who was','how many','how much','name/named','just listen','no advice','something else entirely','why did','i want to talk','i need to talk','i want to tell','i just want to','what about you','how about you','your opinion','what do you know','i like','my favorite','i love','i hate','think about me','you know','tell me about','what happened','what does','would happen','i feel','feels','do you think i','say to','message/text/write to','you can help me','if you could','do you remember','i need a break','keep talking'),
            A(v['explicit'],N(direct)),A(v['negative'],N(invitation),N(direct),N(forming)),
            A(d.past,N(direct),N(invitation),N(refine),N(has('just started','just got into','i started','started to','i am learning','i have been trying'))),
            A(O(v['win'],d.pos),N(v['bored']),N(forming),N(direct),N(invitation),N(refine)))
    veto=O(veto,has('cancel/canceled/cancelled/decline/guilty/awkward/afraid/worried/nervous/stressed','don t want','dont want','do not want','can t go','cannot go','not going','i want to tell','a chance to talk','i want to say','i want to ask','want to talk','i want to know','just listen','missed it'),A(d.neg,N(direct)))
    ok=A(relevant_now,N(veto),N(d.silent),N(d.block),N(g.previous),O(direct,forming,further,v['bored'],A(carry,refine)))
    c.write(prior,[relevant_now,ok,A(ok,O(already,A(proposed,carry)))])
    social=concept('friends party movie picnic meal travel')
    outdoor=concept('picnic hiking travel')
    object_bound=concept('model build')
    changed=A(carry,O(d.refine,has('else/different/other/another/again','instead','any more','what next','next step','then what','sounds good','not that','anything else'),v['no']))
    useful=choose(
        (A(concept('garden'),has('shade/shady/shaded/dark','not much sun','little sun','no sun','much sun','light')), 'try mint in its own pot in the brightest spot you have'),
        (A(concept('picnic'),covered,cheap),'spread a blanket indoors and have everyone bring one snack from home'),
        (A(concept('piano'),has('only know','only learned')),'try playing one familiar song a little slower and listen to each transition'),
        (A(concept('piano'),fast,direct),'take the hardest two bars and repeat them slowly until they feel even'),
        (A(concept('garden'),space),'start with a single pot of herbs that fits the space'),
        (A(concept('garden'),cheap),'ask a friend for a mint cutting and root it in a glass of water'),
        (A(concept('picnic'),covered),E(already,'use a covered porch and bring a thermos','move the picnic indoors and spread a blanket on the floor')),
        (A(concept('acting'),fast),'practice just the first line after each cue'),
        (A(concept('piano'),fast),'spend half the time on a difficult section and finish with a song you enjoy'),
        (A(concept('gift'),cheap),'write down a favorite memory and tuck it inside a handmade card'),
        (A(social,covered,quiet),'set up a snack table at home and put on music low enough to talk over'),
        (A(social,quiet),'take a walk somewhere quiet so nobody has to talk over the noise'),
        (A(social,outside,cheap),'pick a nearby park and bring snacks from home'),
        (A(social,outside),'bring a camera on a short walk and look for unexpected colors'),
        (A(outdoor,covered),'have a backup indoors and agree on when to switch plans'),
        (A(social,solo),'make a tiny photo diary of things you usually overlook'),
        (A(social,covered),'try a drawing game where each person adds one detail and passes the page along'),
        (A(social,multiple,fast),'play a quick guessing game where everyone writes down one surprising fact'),
        (A(social,multiple,cheap),'have everyone bring one thing to share from home'),
        (A(object_bound,fast),'test just one part and write down the result before changing anything'),
        (A(changed,N(already)),nextidea),(cheap,inexpensive),(changed,idea),
        (1,idea))
    prefix=choose((known_time,P('with',quantity,unit,',')),(budget,'to keep costs down,'),(A(covered,outdoor),'if it rains,'),
                  (A(timer,N(known_time)),'to save time,'),(A(changed,v['no']),'fair enough.'),(1,''))
    intro=E(O(direct,forming),d.vary("i'd",'you could','i would','you might'),'you could')
    entail=choose((A(concept('picnic'),covered),'you still get the picnic without worrying about the weather.'),
                  (A(social,quiet),'that leaves room for a real conversation.'),
                  (A(concept('piano'),fast),'that gives you a little practice and something to look forward to.'),
                  (A(concept('garden'),space),'you can always add another pot later.'),
                  (A(cheap,N(budget)),'that keeps the cost down.'),
                  (A(changed,already),P('another option is to',nextidea,'.')),
                  (1,P('that can help you',reason,'.')))
    speak(A(ok,proposed,carry,beg('why'),v['short']),'the idea is to',reason,'.')
    speak(A(ok,O(direct,refine,changed,v['bored'],further)),prefix,intro,useful,'.',
          E(A(N(d.concise),N(has('just one','only one'))),E(A(direct,N(d.short)),entail,E(N(further),ask(clarify)))))
    speak(A(ok,forming),E(A(v['hasgoal'],N(v['gerund']),N(refine),v['setflags'][6]),P('one way to get started is to',useful,'.'),
                       P(intro,useful,'.')),ask(clarify))


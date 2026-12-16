"""Persistent speaker goals. Transition gates inhibit incongruent reactions."""
import graph


def add(d):
    c,t,s,g,v=d.c,d.t,d.s,d.g,d.v
    A,O,N=c.all,c.any,c.inv
    P,E=g.phrase,g.either
    has,beg=s.has,s.start
    choose,live=d.choose,d.live
    say=d.speak
    actor=E(d.actor_known,d.who,'someone close to you')
    writing=has('write/message/text/reply/draft/compose/wording/send/apology/apologize/suggest/phrase','should i say','could i say','can i say','do i say','talk to them','tell him/her/them','to tell','how to say','say to','what to say','can you say')
    personal=has('my/i/we/us/me/our/him/he/them/they/her/she/their/his/its/it','yesterday/today/tonight')
    physical=has('need to move','moving to','moving away','moved to','moved away','moving out','leaving town','moving across','leaving soon','going away','last day','changing schools','switching schools','live far','lives far','leaving for','leaving the','leaves tomorrow','next chapter','saying goodbye')
    new=has('new city','new school','new job','first day','first week','first time','new town','new class','new team','starting over','feel out of place','starting at')
    apart=has('moving/leaving/gone/away','say goodbye','will miss','going to miss','miss him/her/them','hard to say goodbye')
    low=has('alone/lonely/down/sad/unhappy/empty/miserable/hurt/upset/awful/terrible/hurts/crying/hopeless/disappointed/rough/drained/exhausted/isolated/overwhelmed','no one','nobody to','bad day','long day','hard day','not great','not doing well','not okay','left out','not invited','feeling off','feel off','far away','feeling low','feel low')
    low=A(low,N(has('down the','write down','sit down','went down','down to','cool down','upside down','turn down','alone time','not sad','not lonely','left out the','shut down','down a','down on','calm down','slow down')))
    detached=has('lonely/isolated','no friends','nobody to','no one to','left out','don t fit','not fitting','feel invisible','feel alone','felt alone','nobody understands','no one understands')
    mixed=has('mixed/bittersweet/conflicted','part of me','at the same time','mixed feelings','excited but','happy but','not sure how i feel','happy and sad','sad and happy')
    needs=has('advice/help/suggestions','what should i','how do i','what can i','what could i','how can i','what now','what would you do','what do i do','any tips','how should i','can we','can you help','what to do','where should i start')
    self=has('me/my/i/we/us/our','am i','i feel')
    routine=has('used to','we both','always','all the time','every week','every day','every weekend','back then','as kids','together')
    reg=c.state(5)
    oldfar,oldblue,oldnew,oldalone,oldquiet=[A(b,d.history) for b in reg]
    changing=A(O(physical,A(apart,d.actor_known)),O(d.actor_known,self),N(has('out of the way','game','puzzle','removed','speed','how far','work early','my turn','walked','driving','move it','nobody home','away from','i m away','away for','going for','gone wrong','gone to')))
    transit=O(changing,A(oldfar,O(d.related,d.short,routine,apart,low,mixed,needs,writing,has('miss','he/she/they','i m','i am'))))
    adjusting=O(A(new,self),A(oldnew,O(d.related,d.short,low,needs)))
    starts=A(personal,low,N(has('her feelings','his feelings','my phone','hurt my','hurts when','i like','i love','love it','give me','going down','feel better','no one knows','my favorite','in my story','joke','play a','went wrong','my eyes')))
    relevant=O(starts,A(oldblue,O(d.related,needs,d.short,v['negative'],d.noq,has('feel','just','even','still','because','since'))))
    quiet=O(d.silent,A(oldquiet,personal,N(needs)))
    imagining=has('if i were','if you','suppose','what if everyone','in a story','novel','imagine','fictional','poem','story','game','write','character','pretend')
    address=A(N(imagining),N(v['asking']),N(v['addname']),N(v['explicit']),N(v['namequestion']),N(v['requested']),N(v['command']),N(v['goodbye']),N(d.fresh))
    c.write(reg,[A(address,z) for z in (transit,relevant,adjusting,O(detached,A(oldalone,relevant)),quiet)])
    valid=A(address,N(writing),N(v['win']),N(has('thanks','thank you','happy birthday','passed away','died','my pet','lost my','my dog','my cat','can you tell me','no one else','i have to go','lost the','write','practice','moved the','moved a','suppose','game','quit')))

    def emit(test,*body):return say(A(valid,test),*body)
    emit(A(transit,d.actor_known,needs,N(quiet)), 'pick one small thing you and',actor,'can still do together.',
         E(routine,'you could keep the same day each week for it.',"a short call while you both do something familiar can be easier than planning a big catch up."))
    emit(A(transit,d.actor_known,routine), 'it sounds like what you shared with',actor,'was part of your routine.',
            d.ask('is there a way to keep one part of that going'))
    emit(A(transit,d.actor_known,apart,oldfar),P("it makes sense that you'll miss",actor,'.'),
            E(O(quiet,d.short),'the everyday things can leave a big gap.',d.ask('what do you think you will miss most')))
    emit(A(transit,d.actor_known,v['regular']),E(has('excited/proud/happy/glad'),'you can be happy for', 'having'),
          actor,E(has('excited/proud/happy/glad'),'and still wish you had more time together.','farther away could change a lot of little things.'),
          d.ask('how are you feeling about the change'))
    emit(A(adjusting,needs,N(quiet)),'give yourself one familiar thing to do each day.',
        E(O(oldalone,detached),'try sitting near the same person a few times and saying hello.',"it's easier to get comfortable one routine at a time."))
    emit(A(adjusting,v['regular'],O(d.neg,low,mixed)), 'starting somewhere new can be exciting and unsettling at the same time.',
        d.ask('is there one part that feels especially unfamiliar'))
    emit(A(mixed,O(low,d.neg,d.pos),personal,N(needs)),"both feelings can be real.",d.ask('which one is louder right now'))
    emit(A(oldblue,O(v['upbeat'],has('better','relieved','worked out','feel okay')),N(low)), "i'm glad it feels a little lighter.",d.ask('what changed'))
    emit(A(relevant,needs,O(oldalone,detached),N(quiet)),'is there one person you feel comfortable reaching out to ?',
          "a simple invitation to take a walk or talk for a few minutes could be enough to start.")
    emit(A(relevant,needs,N(quiet)),'start with the part you have some control over.',d.ask('what would make the next hour a little easier'))
    emit(A(relevant,quiet),choose((A(detached,N(oldalone)), "feeling left out can really sting."),
         (oldquiet,d.vary("take your time.","that sounds hard to carry.","i hear you.","you can keep going.")),
         (d.noq,"okay. i'll listen."),(1,"i'm sorry it's been so hard.")))
    emit(A(relevant,v['regular'],detached,N(d.anyone)),"feeling disconnected can hurt even when people are around.",
        d.ask('when do you notice it most'))
    emit(A(starts,v['regular'],N(O(d.anything,d.anyone,has('they/he/she','forgot/cancelled/missed/failed')))),
        E(oldblue,"that sounds exhausting.","i'm sorry today has been so hard."),
        d.ask(E(oldblue,"what part would you like to talk through first","do you want to talk about what happened or take your mind off it")))
    emit(A(v['pday'],has('okay/ok/fine/alright/good/decent/well','not bad','pretty good','so so'),N(v['negative']),N(s.count[6]),v['regular']),
        E(has('great/good/fine/well'),"glad to hear it.","i hear you."),d.ask('what have you been up to today'))

    # Discovery events put the thing found ahead of the incidental location.
    with c.phase('read'):
        what=c.reg(16)
        head=c.reg(6)
        cue=t.is_('found','saw','discovered','noticed','spotted')
        c.set(head,[cue]+[A(h,t.word,N(t.is_('and','but','with','in','on','at','under','by','behind','near','that','it'))) for h in head[:-1]])
        end=O(N(t.nextword),graph.lex(c,t,t.nextid,'by near with that which and but on in under at behind when inside outside'.split()))
        c.set(what,c.pick(A(O(*head),t.word,end,N(t.is_('a','my','me','i','it','you','there','something','them','what','who','her','him','the','an','that'))),t.id,what))
    found=c.state(16)
    prior=A(d.history,live(found),O(d.related,has('i can t','i tried','there was','inside','opened','i found','i looked','looks like','turns out')))
    update=A(valid,live(what),v['regular'],N(d.neg),N(d.direct),personal)
    c.write(found,c.pick(update,what,c.pick(prior,found,[0]*16)))
    emit(A(prior,v['regular'],N(quiet),has('inside/contained/held','it had','it has','there was')),
         P('what do you think it was doing inside the',found,'?'))
    emit(A(prior,v['regular'],N(quiet),has('looks like','looked like','seems like')),
         P('the',found,'is getting more interesting.'),d.ask('what makes you think so'))
    emit(A(prior,v['regular'],N(quiet),d.sense),P('so the',found,'might be a clue.'),d.ask('which detail makes you think of',d.sensory))
    emit(A(prior,v['regular'],N(quiet),has('i can t','can t read','cannot read','hard to','don t know')),d.ask('can you make out any details that might tell you more about the',found))
    emit(A(update,N(quiet),N(prior),d.shift),P('what caught your eye about the',what,'?'))


def open_topic(d):
    """Respond to open invitations with a topic and deliberately switch on rejection."""
    c,t,s,g,v=d.c,d.t,d.s,d.g,d.v
    A,O,N=c.all,c.any,c.inv
    P,E=g.phrase,g.either
    has,beg=s.has,s.start
    options=[
        ('design','imagine a town with no cars','the roads could become gardens','how would people move heavy things','i would keep a narrow path for small electric carts'),
        ('music','picture the soundtrack to your day','the first song sets the mood','what would the opening track sound like','i would start with a single instrument and add one sound for each person who shows up'),
        ('animals','imagine if the animals near you could leave reviews of your neighborhood','a bird and a squirrel might disagree about the best tree','which animal would have the funniest complaint','i would read the reviews from pigeons first'),
        ('space','imagine sending one ordinary object into space as a message','someone finding it might have to guess its purpose','what object would you send','i would send a key and let them wonder what it opens'),
        ('travel','imagine a train that could take you anywhere for one afternoon','the trip home is guaranteed','where would you go','i would choose a mountaintop just before sunset'),
        ('time','picture getting an extra hour each day while the rest of the world pauses','you could take as long as you liked over breakfast','how would you spend that time','i would try learning one new tune every week'),
    ]
    topics=c.state(len(options))
    linked=A(O(*topics),N(has('forget that','new question','different question')))
    invitation=O(has('pick a topic','choose a topic','surprise me','talk about anything','tell me something interesting','tell me something random','start a conversation','pick something','you pick the topic','give me a topic','talk about something','ask me something','random question','something to talk about','ask me a question'),
                 A(v['switch'],N(O(*s.domain)),N(s.count[5])),
                 A(has('chat/talk','conversation'),has('anything/random','no idea','you pick','you decide','whatever','just chat')))
    reject=O(v['switch'],invitation,A(linked,O(has('else/another/boring/different/nope','not interested','something new','change it'),v['no'])))
    turned=topics[-1:]+topics[:-1]
    fresh=c.pick(linked,turned,[O(*v['cycle'][j::len(topics)]) for j in range(len(topics))])
    remember=O(invitation,A(linked,reject))
    active=c.pick(remember,fresh,topics)
    personal=A(linked,O(v['reciprocal'],beg('you','why','tell me more'),has('give me an example','your answer','what would you','what do you think','i don t know','no idea','for example')))
    eligible=A(N(d.silent),N(v['asking']),N(v['addname']),N(v['command']),N(g.previous),N(has('write','story','about my','instead of','more about','question about','talk about the','about something specific')))
    first,more,prompt,opinion=[g.choose([(m,row[j]) for m,row in zip(active,options)]) for j in range(1,5)]
    chosen=g.act(A(eligible,remember),first,'.',E(N(d.concise),P(more,'.')),prompt,'?')
    answer=g.act(A(eligible,personal),opinion,'.')
    c.write(topics,[A(m,O(chosen,answer,A(linked,v['regular'],N(v['explicit']),N(v['command']),N(v['negative'])))) for m in active])

    # Build pet names by combining a motif with an independently controlled tone.
    theme=[
        ('space/moon/stars/star/planet/galaxy/sky/astronomy/comet','nova','pluto','orion','orbit','the night sky'),
        ('food/snacks/snack/bake/baking/sweet/cookie/dessert/cooking','mochi','pepper','waffle','pickles','a favorite snack'),
        ('ocean/blue/water/beach/sea/swim/island','coral','river','pearl','splash','the ocean'),
        ('nature/forest/garden/trees/flower/flowers/wood/outdoors','fern','willow','clover','twig','a quiet garden'),
        ('magic/story/fantasy/books/wizard/dragon','ember','rune','sage','goblin','a fantasy adventure'),
        ('red/orange/yellow/gold/sun/bright/fire','sunny','mango','goldie','cheddar','warm colors'),
        ('black/dark/gray/grey/night/shadow','ash','shadow','smokey','soot','soft shadows'),
        ('white/snow/ice/cloud/winter','snowy','misty','frost','marshmallow','a snowy day'),
        ('music/song/singing/guitar/piano','echo','melody','jazz','banjo','music'),
        ('','pip','ziggy','scout','noodle','a playful personality')]
    prior=c.state(len(theme))
    leads=O(*prior)
    kind=O(d.live(s.petkind),has('lizard/snake/puppy/kitten/bird/gecko/turtle/bunny/rabbit/pet/parrot/hamster/pets'))
    new=A(kind,has('name/names/naming/call','what should i call'),has('ideas/idea/need/want/help/suggest/new/can/should/give/choose/pick/could/looking/recommend'),N(has('what is','what was','called','named','do you remember')))
    follow=A(leads,N(d.fresh),O(d.refine,v['reciprocal'],has('names/which/favorite/favourite/why/pick/choose/two/three','i like','another one','how about','what about')))
    request=A(eligible,O(new,follow))
    flags=graph.first(c,[has(record[0]) for record in theme[:-1]])
    frame=c.pick(O(*flags),flags+[0],c.pick(follow,prior,[0]*(len(theme)-1)+[1]))
    c.write(prior,[A(request,m) for m in frame])
    first,second,third,joke,association=[g.choose([(m,row[j]) for m,row in zip(frame,theme)]) for j in range(1,6)]
    humor=has('funny/funnier/humorous/silly/sillier/goofy/ridiculous')
    choose=A(follow,O(v['reciprocal'],has('favorite/favourite/which/why/pick/choose')))
    g.act(A(request,choose),"i'd pick",' ^',first,'. it is short and makes me think of',association,'.')
    g.act(A(request,humor),'^','captain','^',joke,E(has('names/ideas/two/three'),P(',','^','doctor','^',second)),'.')
    g.act(request,'^',first,E(N(has('just one','one name')),P(',',E(N(has('two/2')),P('^',second,',')),'or','^',third)),'.')


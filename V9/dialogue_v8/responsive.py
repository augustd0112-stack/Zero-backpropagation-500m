"""Infer everyday speaker goals from event slots and competing affect cues."""
def add(d):
    c,t,s,g,v=d.c,d.t,d.s,d.g,d.v
    A,O,N=c.all,c.any,c.inv
    P,E=g.phrase,g.either
    has,beg=s.has,s.start
    choose,live,ask,vary=d.choose,d.live,d.ask,d.vary
    negative,positive=d.neg,d.pos
    social=d.actor_known
    actor=E(social,d.who,'them')
    actor_now=E(d.anyone,d.who,'they')
    thing=d.item
    want=O(has('help/advice/tips/suggestions/suggest/idea/ideas','what now','what should','what do i','what do we','how do','how can','what would','should i','any thoughts','how to','what could','what can','do you think','how would','how should','how could','where do'),A(d.direct,d.question))
    possible=O(v['regular'],want,has('can i vent','could i vent','listen','what if'))
    obvious=O(v['asking'],v['namequestion'],v['addname'],v['requested'],v['setflags'][1],v['setflags'][2],v['setflags'][3],v['setflags'][4],v['setflags'][5],v['setflags'][7],
               v['switch'],v['explicit'],v['back'],v['goodbye'],v['social'],v['pchoice'],v['reciprocal'],
               has('who/when/where is','tell me about','write/draft/compose','to text','ignore my','you remember','story/novel/poem','my name','call me','are you','what does','implies','all are','how many','how much','true or false','who is','why did','is my','what was','me to say','remember this','i prefer'))
    natural=A(possible,N(obvious),N(v['command']),N(v['addname']),N(has('if something','all the','everyone who','each of','per day','add up','each cost','are there','equals')))
    def say(test,*parts):
        return d.speak(A(natural,test),*parts)
    # Keep the active concern separate from an event that just happened.
    regret=has('regret/regretting/guilty/ashamed','feel bad','let them down','let him down','let her down','my fault','disappoint','disappointed in','messed up','let down')
    delay=has('cancel/canceled/cancelled/bailed/bail/flaked/flaking/postponed/ghosted','stood me up','didn t show','never came','did not show up','last minute','left out','never showed','left me out','wasn t invited','not invited','changed plans','without me','left on read')
    refuse=has('don t want to','dont want to','do not want to','can t go','can t make','rather not','say no','decline','turn down','not up for','need to cancel','have to cancel','want to cancel','i have to miss','can t come')
    missing=has('missing/miss/missed','moved away','moving away','passed away','used to','no longer','last time','long time','haven t seen','gone now','back home','old times','growing up','when i was','as a kid')
    loss=has('died','passed away','lost my','had to say goodbye','put down','gone forever')
    pet=O(live(s.petkind),live(v['animal']))
    issue=has('argument/fight/fighting/argued/disagreement/fell/mean/ignored/ignoring/insulted/annoyed','mad at','didn t mean','hurt their','hurt my','upset with','not speaking','won t talk','doesn t want','fallen out','not sure if','angry with','don t know if','keep arguing','got into','yelled at')
    dilemma=has('torn','can t decide','cant decide','i have to choose','deciding between','trying to pick','not sure whether','trying to decide','part of me','on the other hand')
    worry=O(v['worry'],has('terrified/worry/worrying/worried/dreading/nervous/panicking/anxious/uneasy','what if i','afraid of','scared of','might mess','can t stop thinking'))
    problem=O(issue,negative,delay,refuse,regret,loss,worry,has('disaster/rejected/hard/sad/embarrassing','had a bad','forgot','messed up','screwed up','let me down','didn t go','not going well'))
    adventure=has('saw/found/finding/notice/noticed/heard/discovered/spotted/stumbled/met/watched/seen','came across','ran into','turns out','just found','for some reason')
    victory=O(v['win'],has('accepted/selected/qualified/promoted/succeeded/qualified','got in','made it','got the part','nailed it','made the team','made my day','nailed','finally did','pulled it off','came first','got picked','got an','personal best','got the job','new record','made my first'))
    relief=has('better/relief/relieved/okay/fine/easier','worked out','went well','after all','turned out','was worth','fixed it','managed to','got through','it worked','not so bad','ended up','sorted it')
    endure=has('months/years/weeks/again/finally','after all','first time in','been trying','used to','kept trying','a while','took me','long time','at last','gave up','almost quit')
    fluster=has('embarrassing/embarrassed/awkward/cringe/awkwardly/silly/ridiculous/humiliating','felt dumb','feel dumb','so stupid','feel stupid','so dumb','an idiot','everyone laughed','wrong person','wrong name')
    visiting=has('visiting','coming over','coming to visit','staying with','in town','comes over','came over','visits','visiting me')
    ability=has('it can','it does','it works','that works','it moves','it takes','it even','its job','it makes','it lets')
    create=has('made/created/built/painted/drew/designed/wrote/making/building/drawing/started/tried','working on','working with','my project')
    prior=c.state(14)
    # Retain a short episode through fragments without misattributing a new
    # person or event to an earlier subject.
    now=[regret,delay,refuse,missing,loss,issue,dilemma,worry,problem,adventure,victory,create,fluster,pet]
    carry=A(d.history,O(d.related,N(d.anyone),want,d.short),N(v['explicit']))
    old=[A(carry,bit) for bit in prior]
    prior_regret,prior_delay,prior_refuse,prior_miss,prior_loss,prior_issue,prior_dilemma,prior_worry,prior_problem,prior_find,prior_win,prior_create,prior_shame,prior_pet=old
    c.write(prior,[O(bit,A(prev,N(O(victory,relief)))) for bit,prev in zip(now,old)])
    # Listener mode enforces "no advice" and "no questions" across turns.
    fallen=O(delay,prior_delay)
    away=O(missing,prior_miss,loss,prior_loss)
    dispute=O(issue,prior_issue)
    damage=O(problem,prior_problem)
    dramatic=O(has('crazy/weird/strange/unexpected/funny/surreal/bizarre/random','you won t believe','guess what','the weirdest','odd thing','something happened'))
    thought=O(worry,prior_worry)
    person=O(social,has('they/he/she/them/her/him/someone'))
    history=O(prior_problem,prior_issue,prior_find,prior_create,prior_win,d.was_object)
    detail=E(d.topic_known,P('about',thing))
    you=E(v['known_user'],P(',','^',v['user']))
    context=E(social,P('with',actor),detail)
    seen=has('again/always/before/usually/often/every','used to','every time','all the time')
    # Clausal argument composition retains a complete subordinate clause only.
    why=s.after('because/since','the reason is','part is','what happened was','what bothers me is',
              n=11,breaks='but and instead because though')
    exact=A(live(why[0]),N(live(why[-1])),N(has('i m','i ve','i d','i ll','we re','we ve','i was','don t','didn t','can t','it s','he s','she s','they re','haven t')))
    reason=[v['perspective_shift'](x) for x in why[:-1]]
    d.speak(A(d.noq,N(problem)),E(d.short,'okay.',E(d.actor_known,P('i hear you about',actor,'.'),'of course.')),E(prior_problem,'take your time.',"i'll listen."))
    say(A(d.silent,fallen),E(delay,'that sounds disappointing.',E(d.anything,P('and you already had',d.side,'.'),'that makes it sting even more.')),
        E(regret,'you were counting on them.'))
    say(A(d.silent,negative),E(worry,'that sounds like a lot to have on your mind.',E(v['weary'],'no wonder you feel worn out.',"i'm sorry it's been so rough.")),
        E(exact,P('especially since',reason,'.')))
    say(d.silent,E(positive,'that sounds like a bright spot.',E(d.shift,P('i hear you about',d.side,'.'),vary('go ahead.','i follow.','take your time.'))))
    # Support and suggestions can refer to a prior constraint even if the
    # user's new message contains only an interrogative.
    say(A(want,O(loss,prior_loss,A(away,O(negative,prior_problem)))),E(O(pet,prior_pet),
        'it can help to keep a favorite picture nearby and tell someone the story behind it.',
        'you could write down a favorite memory and share it with someone you trust.'),
        'you do not have to rush yourself into feeling better.')
    say(A(want,O(refuse,prior_refuse,regret,prior_regret),person),
        'i would tell',actor,'as soon as you can.',E(away,'say what the time together has meant to you.',
           E(O(refuse,prior_refuse),'keep the reason simple and offer another way to spend time together.',
             'say what you wish you had done differently and ask what would help now.')))
    say(A(want,fallen),E(social,P("i'd ask",actor,'what happened before deciding what it means.'),
         "i'd start by asking what happened."),'then explain how the change affected you.')
    say(A(want,dispute,person),'try telling',actor,'what you noticed and how it felt.',"leave room for their side of it.")
    say(A(want,thought),E(social,P('could you talk it through with',actor,'first ?'),
            'try writing down the part you can prepare for.'),'then pick one thing you can do about it today.')
    say(A(want,fluster),'a quick acknowledgement is usually enough.',"you don't have to keep explaining yourself.")
    say(A(want,O(v['weary'],negative),N(v['planning'])),'give yourself a moment before trying to solve it.',ask('is there someone you trust who could listen'))
    say(A(v['regular'],refuse,person),E(exact,P('it makes sense to hesitate if',reason,'.'),
        'saying no can feel awkward when you care about the person.'),
        ask(E(social,P('are you worried about disappointing',actor),'is the hard part deciding or telling them')))
    say(A(v['regular'],regret,prior_refuse),'you can care about',actor,'and still need to say no.',E(social,P('it sounds like you want',actor,'to know they matter to you.')))
    say(A(v['regular'],regret),'it sounds like you wish that had gone differently.',ask('what would you change if you could'))
    say(A(v['regular'],delay),E(social,P('that must have been disappointing, especially coming from',actor,'.'),
        'it hurts to feel left out.'),ask(E(seen,'has this happened more than once','did they say what happened')))
    say(A(v['regular'],loss),"i'm sorry",you,'.',E(O(pet,prior_pet),'it can be the little routines you miss the most.','that is a lot to take in.'))
    say(A(v['regular'],O(missing,prior_miss),O(d.has_sense,has('smell/smells/smelt/smelled/scent/sound/taste/tasted'))),
        E(d.has_sense,P('it is funny how',d.sensory,'can bring a whole memory back.'),'a familiar smell or sound can bring a whole moment back.'),
        ask(E(d.topic_known,P('what else comes to mind when you think about',thing),'what do you remember most clearly')))
    say(A(v['regular'],O(missing,prior_miss),O(pet,prior_pet)),E(has('used to','always'),"that's the kind of little routine that can leave a big gap.",
            E(positive,"that's such a sweet memory.","it sounds like you miss having that company.")),
        E(A(N(prior_miss),N(positive)),ask('what do you find yourself remembering')))
    say(A(v['regular'],O(missing,prior_miss),d.anything,N(negative)),E(d.shift,P('so seeing',thing,'brought you right back.'),
        P('it sounds like',d.side,'holds a lot of memories.')),ask(E(social,P('what do you remember doing with',actor),'what do you picture first')))
    say(A(v['regular'],O(missing,prior_miss),social,N(want)),E(negative,P("i'm sorry. it sounds like",actor,'means a lot to you.'),
        E(prior_miss,'that sounds like a memory worth hanging onto.',P('it sounds like you have a lot of history with',actor,'.'))),
        E(N(prior_miss),ask('what do you most like doing together')))
    say(A(v['regular'],victory,N(v['negative'])),E(endure,'all that work paid off !',P('congratulations',you,'!')),
        ask(E(prior_worry,'what was it like hearing the news after all those nerves',E(d.one,'what surprised you most','who did you tell first'))))
    say(A(v['regular'],prior_win,worry),
        'that makes the good news even sweeter.',ask('was there a moment when you started to feel more confident'))
    say(A(v['regular'],prior_problem,O(relief,positive),N(problem)),
        E(prior_worry,'that must have been a relief.',"i'm glad it turned around."),ask('what changed'))
    say(A(v['regular'],O(fluster,prior_shame)),E(d.funny,'funny in hindsight, maybe a little less so at the time.',
        E(O(prior_shame,d.old_action),"i can see why you'd want to disappear for a second.",'that could feel pretty awkward.')),
        E(N(d.funny),ask(E(social,P('how did',actor,'react'),'did anyone else notice'))))
    say(A(v['regular'],social,visiting),P('how long is',actor,'staying ?'),
        E(v['upbeat'],'it sounds like you are looking forward to it.'))
    say(A(v['regular'],worry,prior_create,d.topic_known),P('what would make',thing,'more reliable ?'),
        E(has('fall/tip/balance/wobbly'),"i'd check where the weight sits relative to the base."))
    say(A(v['regular'],worry,d.topic_known,N(v['planning'])),P('what part',detail,'is worrying you most ?'))
    say(A(v['regular'],d.contrast,person,has('thought/thinks/assumed/assumes/believed')),
       'sounds like a misunderstanding.',ask(E(social,P('did you get a chance to explain it to',actor),'did you clear it up')))
    say(A(v['regular'],O(d.contrast,has('mixed/bittersweet')),O(negative,worry,positive),N(want)),
       E(O(v['win'],positive),'you can feel good about one part and still be unsure about the rest.',
         'sounds like part of you is still on the fence.'),ask('which part keeps coming to mind'))
    say(A(v['regular'],dramatic,has('day/thing/something/happened','guess what'),N(problem)),
        E(d.funny,'now i am curious.',"you've got my attention."),ask('what happened'))
    say(A(v['regular'],d.funny,d.history,N(problem)),E(d.topic_known,P('now i can picture',thing,'.'),
        'i can see why you laughed.'),ask(E(person,'did they find it funny too','did anyone else see it')))
    say(A(v['regular'],create,d.anything,d.past,N(problem),N(d.direct),N(v['naming'])),
       E(d.one,P('your first',d.person[-16:],'!'),P('you made',d.side,'yourself ?')),
       ask('what was the trickiest part to get right'))
    say(A(v['regular'],prior_create,ability,d.was_object),E(d.shift,P('how does',thing,'handle',d.side,'?'),
        P('how did you get',thing,'to do that ?')))
    say(A(v['regular'],prior_find,d.was_object,d.related,N(problem)),E(d.shift,P('that is closer than i would expect',E(d.topic_known,P('to get to',thing)),'.'),
        E(d.old_action,P('now i am wondering what',thing,'did next.'),P('what happened after that ?'))))
    say(A(v['regular'],adventure,d.anything,N(problem),N(d.direct)),
        E(d.one,P('was that your first time seeing',d.side,'?'),P('what caught your eye about',d.side,'?')))


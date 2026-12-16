"""Persistent grammatical choices for short interpersonal drafts.

Message purpose, voice and length vary independently. All choices compile
to priority and conjunction rows over mention and last-turn features.
"""

def add(d):
    c,t,s,g,v=d.c,d.t,d.s,d.g,d.v
    A,O,N=c.all,c.any,c.inv
    P,E=g.phrase,g.either
    has,beg=s.has,s.start
    choose,live=d.choose,d.live
    # A drafting request can be implicit in an interpersonal question.
    text=has('text/message/dm/email/note/card/letter/reply/respond/response/apology/apologize/apologise/invite',
             'say to','tell him/her/them','thank you note','thank him/her/them','ask her/him/them','reach out',
             'turn down','say no','let them down','say sorry','tell my','write to','send to')
    compose=O(has('write/draft/craft/compose/phrase/word/wording/say/send/text/ask/tell/apologize/apologise/invite/respond/reply',
        'what do i say','how to say','turn down','come up with','help with','something to send','a line'),
        A(has('need/want/help/suggest'),text))
    task=O(d.direct,has('i want','i need','can you','could you','would you','can i','need help','need a',
        'help me','i wanna','how do','how should','what should','what do i','what could','what can','i have to','i should'),
        beg('text/write/draft/compose/say/send/phrase/word/help/suggest','give me','need/want','make me'))
    words=O(has('what should i say','what do i say','what could i say','how do i say','how do i word',
                 'how would you word','can you phrase','put it into words','what to say','what can i say',
                 'what would you say','what should i tell','how do i tell','how should i respond','how should i reply',
                 'how do i respond','how do i reply','suggest a reply','what do i tell','help me say'),
             A(has('wording/phrase/phrase/word'),has('it/that/this','how do','can you','could you')))
    creative=has('story/novel/song/poem/scene/script/plot/character/book/fantasy','once upon','short story')
    explicit=A(O(A(compose,task,text),words,has('can/could/would you ask my','help me ask my')),N(creative),N(has('what did','did i say','what i said','tell me about','tell me what','tell a joke','can you tell me','text adventure','text game','text file','text editor','read the text')))
    explicit=A(explicit,N(has('forget what to say','forgot what to say','no idea what to say to you',
        'i want to tell you','can i tell you','i just want to tell you','should i pick','tell me why','how would you say it works')))
    drafting=c.state(1)
    revision=A(drafting[0],N(d.fresh),N(creative),
            O(d.refine,has('mention/include/add/swap/avoid/keep/change/replace/leave/sounds/sound/rewrite/trim/cut/tone/tweak',
                          'one sentence','it should','too formal','more like','what if','try a','one line','something like',
                          'no excuses','don t make excuses','take responsibility','less stiff','more sincere','more natural','just the message',
                          'not so','actually','swap','a reason','a little','make sure','friendlier','without','less intense','shorten',
                          'no questions','can you suggest','can we suggest')))
    ask=O(explicit,revision)
    c.write(drafting,[A(ask,N(d.block),N(g.previous))])

    # Preserve both parties' likely intentions across intervening turns.
    meeting=s.last('sunday','monday','tuesday','wednesday','thursday','friday','saturday','tomorrow','tonight','today','weekend')
    substitute=has('reschedule/postpone/move/suggest/instead/offer','how about','what about','another day','different day','another time')
    proposal=A(live(meeting),substitute,O(revision,has('cancel/reschedule/postpone/another')))
    date=d.remember(meeting,A(live(meeting),N(proposal)))
    weekday=E(d.match(date,'weekend'),'this weekend',E(d.match(date,'today tomorrow tonight'),date,P('^',date)))
    when=E(live(date),weekday)
    alt=d.remember(meeting,proposal)
    alternative=E(d.match(alt,'weekend'),'this weekend',E(d.match(alt,'today tomorrow tonight'),alt,P('^',alt)))
    resuggest=E(live(alt),P('would',alternative,'work instead ?'),'could we pick another day ?')
    mood=d.match(d.actor,'dad grandma grandpa mom mum')
    close=E(mood,P('^',d.actor))
    occasion=has('birthday/bdays/bday')
    plans=has('invited/invitation/party/event/plans/meet/meeting/hangout/dinner/lunch/picnic/movie/practice/concert/trip',
              'come over','hang out','get together','coming over','asked me to','wants me to')
    conflict=has('argument/fight/disagreement/upset/mad/fighting/argued/hurt/offended/ignored/rude/yelled/cold/distant',
                  'hurtful','stopped talking','left out','not invited','in the wrong','not speaking','bad terms')
    raised=d.sticky(has('snapped/yelled/shouted','raised my voice','lost my temper'))
    fault=has('sorry/apologize/apology/apologise/forgot/forget/missed/late/ruined/broke/hurt/failed/embarrassed',
              'let down','let them down','my fault','messed up','snapped at','feel bad','made a mistake','lost my temper')
    leave=has('moving/moved/leaving/sold/retiring/graduating','moved away','said goodbye','last day','going away')
    thankful=has('thanks/thank/gratitude/grateful/thankful/appreciate/helped/gave/gift/present/helping/brought',
                 'there for me','came through','showed up','help me with')
    cancel=has('cancel/cancelled/canceled/reschedule/postpone/decline/declining/skip/raincheck/unavailable',
        'say no','say i can t','cannot come','can t come','can t go','can t make','cant make','cant go',
        'not up for','turn down','turn it down','let them down','don t want to go','dont want to go',
        'busy that day','have other plans','something came up','not able','need to cancel','rather not')
    reschedule=has('postpone/reschedule','another time','another day','rain check','instead','move it','change plans')
    desire=has('invite','ask if','ask her/him/them to','want to go','want to join','ask my','wanna hang','join me','come over','hang out','make plans')
    checkin=has('reach out','check on','check in','feel better','hard time','rough time','rough day','rough week',
                'struggling','worried about','sad','upset','sick','cheer up','cheer them up','support','feeling down')
    bound=has('boundaries/boundary/uncomfortable/uneasy/annoying','stop doing','stop asking','ask them to stop',
              'leave me alone','need some space','need space','not okay','bothers me','not comfortable')
    helpme=has('ask for help','help me with','ask for an extension','more time','could use','for a favor','asking for help','ask for a favor')
    disconnected=has('miss','missed them','not spoken','haven t seen','haven t talked','been a while','long time','reconnect','catch up','lost touch','old friend')
    congrats=has('congratulate/congrats/congratulations/celebrate/won/graduated/passed','got the job','did it','promotion','proud of')
    # Each feature is retained separately, so a later apology can include a
    # previously mentioned cancellation, for example.
    cues=[cancel,reschedule,bound,occasion,fault,thankful,congrats,helpme,desire,
          conflict,checkin,disconnected,leave,plans,d.nostalgia]
    carry=c.state(len(cues))
    remains=A(d.history,O(revision,ask,d.related,d.contrast,N(d.anyone)))
    q=[O(now,A(remains,old)) for now,old in zip(cues,carry)]
    c.write(carry,q)
    (drop,later,limit,bday,apology,appreciate,congrat,favor,invite,
     tension,support,reconnect,away,planned,nostalgic)=q
    # An imperative can introduce a verb complement with an unseen object.
    obj=s.after('ask him/her/them to','asking him/her/them to','want to ask you to','ask you to',
                'ask/asking/inviting/remind/reminding my/our/the friend/coworker/neighbor/neighbour/neighbors/teacher/professor/boss/coach/classmate/sister/brother/dad/mom/parents/roommate/roommates/teammate/cousin/manager/partner/team/colleague to',
                'invite them/her/him to','if he/she/they can','if you could','want them to',
                'asking if you could','ask/asking if he/she/they can/could/would','ask/asking him/her/them if he/she/they can/could/would',
                'remind him/her/them to','could you please','request that they',
                n=11,breaks='but or because without please though casually politely since kindly')
    complete=A(live(obj[0]),N(live(obj[-1])),N(d.match(obj[0],'a an the my our thing he i it they do help tell change write make send phrase')))
    ask_for=E(complete,obj[:10])
    complement=d.words(d.remember([x for w in ask_for for x in w],complete))
    # Additional inclusions can be open-class words; form a complete phrase.
    extra=s.after('include','mention','about','add','bring up','work in','something about',
           n=7,breaks='but and or without too though instead please keep make')
    valid_extra=A(live(extra[0]),N(live(extra[-1])),N(d.match(extra[0],
               'this that it what him her them us how i we myself themselves they are the my our your to when not giving why he she his')))
    avoid=has('don t mention','do not mention','without mentioning','avoid','leave out','take out','remove','drop the','not mention','dont mention')
    compact=d.sticky(d.concise,clear=O(N(revision),has('longer/expand/detail/detailed')))
    style=has('formal/professional/polite/respectful/professor/teacher/coach/boss')
    friendly=has('informal/casual/chill/relaxed/normal/real/natural/text/warm/warmer','less formal','not formal',
                 'sound like me','friendly','more personal')
    formal=d.sticky(A(style,N(friendly)),clear=O(friendly,N(revision)))
    funny=d.sticky(A(has('funnier/funny/humorous/playful/silly/joke'),N(has('not funny','less funny','not too funny','no joke'))),
                   clear=O(N(revision),has('serious','less funny','no joke')))
    softer=has('gentle/softer/nicer/warm/warmer/gently/kinder/politely/kind','less harsh','less blunt','more personal')
    direct=has('blunt/direct/straight','to the point','more confident')
    beginning=E(A(N(compact),N(direct)),E(formal,'hello,',P(E(softer,'hi','hey'),close,',')))
    about=E(A(d.topic_known,N(avoid)),P('about',d.item))
    shared=s.after('used to','we would','we always','we used to','we both',n=9,breaks='but together and because every')
    complete_shared=A(live(shared[0]),N(live(shared[-1])),N(d.match(shared[0],'be just have think say feel know')),O(live(shared[1]),N(d.match(shared[0],'go play do'))))
    oldtime=d.words(d.remember([x for w in shared[:8] for x in w],complete_shared))
    keepsake=choose((A(d.has_sense,N(avoid)),P('the way it reminded me of',d.sensory)),
                    (A(live(oldtime[0]),N(avoid)),P('how we used to',oldtime)),
                    (A(valid_extra,N(avoid)),extra[:-1]),(A(d.topic_known,N(avoid)),d.item),
                    (1,'our time together'))
    activity=choose((A(d.topic_known,N(avoid)),d.item),(1,'our plans'))
    have_request=live(complement[0])
    # Preserve an explicitly offered explanation independently of the speech
    # act. Realize common contractions from the lexicalized source registers.
    explanation=s.after('because','since','explain that','mention that','include that','mention','add that','say that',
        'let them know that','say why','make sure to mention',n=13,breaks='but and though please without instead')
    explain=A(live(explanation[0]),N(live(explanation[-1])),N(d.match(explanation[0],'it that this you your him her them why how')),
              O(ask,has('because','since')),N(has('do not mention','don t mention','no mention','not mention','without mentioning','avoid')))
    def expand(i,x):
        if i==0:return x
        prev=explanation[i-1]
        return c.pick(A(d.match(x,'m'),d.match(prev,'i')),t.code('am'),
                 c.pick(A(d.match(x,'ll'),d.match(prev,'i we')),t.code('will'),
                 c.pick(A(d.match(x,'re'),d.match(prev,'we they')),t.code('are'),
                 c.pick(A(d.match(x,'s'),d.match(prev,'it he she')),t.code('is'),
                 c.pick(A(d.match(x,'ve'),d.match(prev,'i we they')),t.code('have'),x)))))
    reason=d.words(d.remember([x for i,w in enumerate(explanation[:-1]) for x in expand(i,w)],explain))
    withhold=d.sticky(O(avoid,has('excuses','no reason','without explaining','leave out','no explanation','no details','don t explain','without a reason','rather not explain','just say no')),clear=O(explain,N(revision)))
    context=A(live(reason[0]),N(withhold),O(N(compact),explain))
    warmer=d.sticky(softer,clear=O(direct,formal,N(revision)))
    regret=O(raised,apology)
    avoid_offer=O(direct,has('no rain check','no alternative','leave it','no other','don t offer','no questions','no follow up','without suggesting'))
    # A single sentence per primary intent, additional supporting clauses
    # only when the user has room for them.
    key=choose(
        (A(have_request,N(drop)),P(E(A(compact,context),P(reason,',')),E(A(compact,context),'so'),
                           E(formal,'would you please',E(direct,'please',E(friendly,'can you','could you'))),complement,E(direct,'.','?'))),
        (A(occasion,N(apology)),P('happy birthday',E(mood,P(',','^',d.actor)),'!')),
        (limit,E(direct,'please stop.','i need a little space right now.')),
        (drop,P(E(O(direct,A(compact,live(alt))),'i cannot make it',E(formal,'i am sorry, but i will not be able to make it',
                     E(warmer,"i'd really love to come, but i can't make it","i'm sorry, i can't make it"))),when,
                     E(context,P('because',reason)),E(A(live(alt),compact,N(avoid_offer)),P(', but i could do',alternative,'instead')),'.')),
        (A(apology,bday),"i'm sorry i missed your birthday."),
        (A(raised,regret),"i'm sorry i raised my voice at you."),
        (fault,P("i'm sorry",E(has('forgot/forget'),"i forgot",E(has('late'),"i was late",
                  E(has('snapped/yelled'),"i snapped at you",E(has('missed'),"i missed it",about)))),'.')),
        (A(appreciate,N(has('no thanks','not thank'))),P(E(softer,'it meant a lot to me that you were there.','thank you so much'),
                   E(N(softer),P('for',E(d.topic_known,d.item,'being there for me'),'.')))),
        (congrat,E(softer,'i know how much this meant to you and i am so proud of you !','you did it !')),
        (favor,P('could i ask for',E(has('extension','more time'),'a little more time','some help'),about,'?')),
        (apology,P("i'm sorry",E(tension,'for how i handled that',about),'.')),
        (invite,P(E(formal,'would you be free to','want to'),E(planned,'get together','hang out'),when,'?')),
        (bday,'happy birthday !'),
        (tension,E(softer,"i care about you, and i'd like us to talk this through.","i've been thinking about what happened.")),
        (O(away,nostalgic,d.has_sense),P(E(funny,'i still laugh when i think about','i keep thinking about'),keepsake,'.')),
        (support,E(formal,'i hope you are doing okay.',"i'm thinking of you.")),
        (reconnect,"it's been a while and i miss talking to you."),
        (planned,P('are we still on',when,'?')),
        (A(valid_extra,N(avoid)),P("i've been thinking about",extra[:-1],'.')),
        (1,P(E(softer,"i'd love to catch up","can we talk"),about,E(softer,'.','?'))))
    second=choose(
        (A(have_request,N(drop)),E(context,P(reason,'.'),E(formal,'thank you for considering it.',"i'd really appreciate it."))),
        (limit,E(softer,"i'll reach out when i'm ready.","please give me some time.")),
        (O(later,drop),E(avoid_offer,'thanks for understanding.',resuggest)),
        (bday,E(funny,"i hope the cake survives long enough for a photo !","i hope you get a day that feels like you.")),
        (O(apology,tension),E(O(withhold,raised),"that was unfair to you. i should have listened.",E(softer,"i'd like to hear your side when you're ready.","can we talk it over ?"))),
        (appreciate,E(funny,"i owe you a snack at the very least.","it made a real difference to me.")),
        (congrat,"i'm so glad all that work paid off."),
        (favor,'i would really appreciate it.'),
        (invite,"no worries if you're busy."),
        (A(d.has_sense,d.topic_known),P("remember",d.item,'?')),
        (O(away,nostalgic,d.has_sense),E(funny,'i bet you do too.','glad we got to share that.')),
        (support,"no need to reply, but i'm here if you want to talk."),
        (reconnect,'want to catch up sometime ?'),
        (1,'let me know when you have a minute.'))
    d.speak(ask,beginning,key,E(A(N(compact),N(direct)),second))


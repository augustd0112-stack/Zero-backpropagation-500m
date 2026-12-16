"""Build pragmatic inference gates over events, reasons and turn state.

All flow here emits rows, wires and registers. No source from this module is
required by the forward executor. The g object represents the output circuit.
"""
import graph
import frames

def cause(c,t,s,g,v):
    """Remember closed cause/effect clauses. Inhibit unsupported certainty."""
    A,O,N=c.all,c.any,c.inv
    has,beg=s.has,s.start
    P,E,act=g.phrase,g.either,g.act
    shift=v['perspective_shift']
    field,record=v['field'],v['record']
    answer=s.after('because','the reason is','that s why','so that',n=12,breaks='but although')
    # Reject a sentence fragment clipped in mid-clause. Apostrophe pieces
    # would require separate agreement and are not passed through this head.
    enough=A(O(*answer[0]),N(O(*answer[-1])),N(has('ll/ve/re/d/t','because of that','that s why')))
    reason=field(11)
    mask=A(enough,N(v['question']))
    vals=[shift(w) for w in answer[:-1]]
    record(mask,reason,vals)
    request=O(beg('why did i','why am i','why do i','why was i','why didn t i','why did we','why are we'),
              has('my reason','reason i gave','why i chose','why i did','why i was','why i wanted','why i said'))
    act(A(request,O(*reason[0])),'you said it was because',reason,'.')
    return mask,vals

def add(c,t,s,g,v,reason):
    A,O,N=c.all,c.any,c.inv
    has,beg=s.has,s.start
    P,E,act=g.phrase,g.either,g.act
    question,short,initial=v['question'],v['short'],v['initial']
    negative,delight,win=v['negative'],v['delight'],v['win']
    positive=O(delight,win)
    person,noun,oldnoun=v['person'],v['noun'],v['lastnoun']
    concrete,head,lasthead=v['concrete'],v['head'],v['lasthead']
    shift=v['perspective_shift']
    live=lambda x:O(*x)
    alt=v['alt']
    def vary(*parts): return v['rot'](v['cycle'],*parts)
    def match(x,words): return graph.lex(c,t,x,words.split())
    def quote(*words): return P('“',*words,'”')
    rows=list(frames.read())
    prior=c.state(len(rows))
    earlier=c.state(len(rows))
    # Keep a lexically backed event separately from the domain grammar.
    # Recent history conditions the second and third reactions. A topic
    # switch without evidence clears unsupported implications.
    loose=has('anyway/anyways','different subject','unrelated','switch topics','different topic','change the subject','new topic','forget that','something else')
    broad=A(v['explicit'],N(has('imagine','what if','i think about','thinking about')))
    supportive=O(v['quiet_now'],v['dislike_request'])
    wants_response=has('what do you think','what would you do','what should i do','any ideas','any advice','what now','any suggestions')
    wants_more=O(v['more'],wants_response,beg('and then','what about you','how about you','you','go on','then what'))
    personal=has('i/me/we/my/mine/our/us/he/she/they/her/him/them','myself/ourselves','there was','there s','there is','today/tonight/yesterday/tonite/tomorrow')
    quiet=A(supportive,N(question))
    speculative=O(has('hypothetical/imaginary/fantasy/fictional/imagine/imagining','imagine if','what if','suppose','in my story','in my world','would happen','if you could','if we could','invented','alternate universe'),
                  beg('imagine','picture this','let s pretend'))
    fragments=has('again/still/also/even/too/then/now/actually/next/really/anymore','same','yet','that/it/its/they/them/she/he/him/her/this')
    exhausted=N(s.count[2])
    yes,no,uncertain=v['yes'],v['no'],v['uncertainty']
    opens=A(v['greeting'],N(v['social']))
    restart=A(loose,N(v['back']))
    # Conditions remain separate from sentence realization.
    first=has('my first','first time','never tried','never done','first ever','just started','first attempt')
    practiced=has('again','second time','finally','at last','for weeks','for months','for years','keep trying','still')
    lifted=has('relieved','worked out','turned out','ended up','actually worked','after all','in the end','finally','at least','better than','easier than')
    contrast=has('but/though/although/however/yet/instead','on the other hand','at the same time','even though')
    distressed=O(negative,has('messed up','went wrong','ruined','badly','let down','disappointing','hardest','disaster','terrified','embarrassing','afraid','disappointed','worse','terribly','failed','nobody','rejected'))
    conflicting=O(v['mixed'],has('bittersweet','mixed feelings','torn','part of me','other part','happy and sad','excited and nervous','nervous and excited'),
                  A(contrast,positive,distressed))
    noticing=has('noticed/noticing/realised/realized/realise/realize/struck','turns out','weird how','funny how','strange how','interesting how','never thought','never noticed','never knew')
    humour=has('lol/lmao/haha/hahaha/funny/hilarious/silly/joking/joke/laughing/laughed/ridiculous','made me laugh','funniest','cracked me up')
    anticipate=O(v['future'],has('can t wait','excited for','looking forward','until/till/countdown','in a few days'))
    victory=O(win,has('success','made it','got in','got accepted','it worked','did well','it paid off','personal record','new record'))
    change=O(v['twist'],has('somehow','suddenly','unexpected','didn t expect','never expected','ended up','turns out'))
    would=has('wish/wishes','wish i could','dream of','someday','i would love','always wanted')
    creation=O(v['creative'],has('character/characters/novel/plot/build/design/writer/painting/inventing','new idea','short story','a story','working on','i drew','i created','inventing','my game','my world'))
    correction=O(has('i meant','scratch that','let me rephrase','i mean','no wait','wrong word','not what i meant','you misunderstood','got that wrong','you misunderstood','mixing up'),A(beg('no','nope'),has('i said','i meant','talking about','was saying')))
    more_details=has('want to hear','wanna hear','guess what','something happened','can i tell','can i share','funny thing happened','you know what','you won t believe','got a story','i have news','i have a story')
    fprev=c.state(12)
    upset,excited,was_creating,was_future,was_funny,was_first,was_tip,was_question,was_torn,was_quiet,was_planning,was_personal=fprev
    raw=[A(has(*terms),N(has('show up','show me','show you','show them','show off')) if 'show' in terms[0].split('/') else 1) for terms,*_ in rows]
    # Suppress isolated weak lexical matches in a stronger speech act.
    strength=O(*(raw[:15]))
    idx=graph.first(c,raw)
    anyhit=O(*raw)
    same=A(anyhit,O(*(A(a,b) for a,b in zip(idx,prior))))
    anchored=A(O(*prior),N(restart),N(broad),N(v['asking']))
    related=A(anchored,O(same,N(anyhit),fragments,personal))
    again=A(related,N(anyhit))
    returning=A(v['back'],O(*earlier),N(anyhit))
    active=c.pick(returning,earlier,c.pick(anyhit,idx,c.pick(related,prior,[0]*len(idx))))
    changed=A(anyhit,N(same))
    c.write(prior,active)
    c.write(earlier,c.pick(O(changed,returning),prior,earlier))
    def slot(i,states): return g.choose([(bit,row[i]) for bit,row in zip(states,rows)])
    idea,consequence,opening,follow=[slot(i,active) for i in range(1,5)]
    key=O(*active)
    subject=E(same,follow,E(again,follow,opening))
    general=P(idea,'can',consequence,'.')
    # Extract a single closed phrase only when both boundaries are supported.
    clumsy=O(match(head,'thing part name minute sort lot kind bunch way someone somebody something anyone everyone none day morning monday today time moment bit rest everything one first last cause question option stuff something lot most point end worst best'),
             match(head,'feel think know said saying doing looking talking trying think come went start english similar big working too day wait stuck yourself supposed'))
    grounded=A(concrete,N(clumsy),N(match(head,' '.join(v['family']))),N(match(head,'story project book character movie novel game idea break day school life advice weekend job friend name class problem situation choice question food thing hobby')))
    recent=A(live(lasthead),v['continuing'],N(loose))
    detail=E(grounded,noun,E(recent,oldnoun,'that'))
    # Preserve capitalization, contractions and lexical order when quoting.
    # Use complete spans only. No arbitrary last-word substitution.
    quoted=A(live(s.words[0]),N(live(s.words[9])),s.count[2],N(has('i m','i am','that is','thank/thanks','you','lol','yeah','ok','and/but','no/not')))
    echo=quote(s.words[:9])
    shortstory=A(O(personal,v['continuing'],s.count[3],anyhit),N(broad),N(loose),N(question),N(v['asking']),N(v['goodbye']),N(v['back']))
    advice=has('what should i do','how should i','how can i','any advice','give me advice','what do i do','should i','what would you do','help me','what would help','what can i do','any tips','what do you suggest','how do i','what next')
    project=A(O(creation,was_creating),N(restart),N(broad))
    direct=A(v['planning'],N(anticipate),N(personal),N(v['anecdote']))
    earlier_recognized=g.previous
    def speak(test,*txt): return act(A(test,N(v['asking']),N(v['social'])),*txt)
    def ask(test,*words):
        return E(A(test,N(quiet)),P(*words,'?'))
    # Handle a discourse repair before trying to continue a story.
    feeling_query=has('how do you think i feel','how am i feeling','what am i feeling','how do i feel')
    speak(feeling_query,E(upset,'it sounds like you might be frustrated or disappointed.',E(excited,'you sounded pleased about it.','i am not sure how you feel yet.')),'am i close ?')
    speak(A(question,has('you/your'),has('work/reason/think/intelligence/trained/training'),has('how','did you','were you','can you explain'),N(has('you think','my','about','should'))),
        'i use',E(has('trained/training'),'fixed','handwritten'),'circuits to follow words, remember details and combine facts.',E(has('trained/training'),'my weights were built without training.','i can miss things when the wording changes.'))
    speak(has('ask me','your turn to ask','give me a question'),E(key,P(follow,'?'),vary('what is something you wish you could build ?','what is the best part of your day so far ?','if you could learn one skill overnight, what would you pick ?')))
    speak(A(has('you/u','talk/chat/speak'),has('human','normal','naturally','person','casually','like me')), 'i can keep it casual.',v['openask'])
    speak(A(v['regular'],has('a good idea','an idea','a new idea','a crazy idea','an interesting idea'),N(has('what','about','for','need'))),
          'what do you have in mind ?')
    speak(A(has('i want to be','i want to become','i hope to be','i wish i could be','i want to go','i wanna be'),N(question),N(v['negative'])),
          E(live(v['goal'][0]),P('what makes you want to',v['goal'],'?'),'what got you interested in that ?'))
    speak(A(advice,related,upset,N(v['creative'])),E(was_creating,'i would try changing one thing at a time.','i would start with the last thing that went wrong.'),E(key,ask(1,follow),'what is one thing you can change ?'))
    speak(A(related,has('improve','better','learn'),question), 'i would pick one thing that went wrong, try it again without help, then compare the two attempts.',ask(key,follow))
    speak(more_details,E(positive,'that sounds promising.',E(distressed,'i am listening.','go ahead.')),E(distressed,'what happened ?',E(has('story','tell','hear','share'),'how did it start ?','what happened ?')))
    speak(A(correction,N(question)),E(has('misunderstood','not what i meant','got that wrong','mixing up'),'i think i misread that.','thanks for clearing that up.'),
          E(grounded,P('you mean',noun,', right ?'),E(short,'what did you mean instead ?','what part should i focus on ?')))
    speak(A(has('no more questions','stop asking','don t ask','just listen','no questions','just vent','just sharing','no advice'),N(question)),
          E(distressed,'that sounds hard.','okay.'),'i','\'','ll give you room to tell it.')
    letdown=has('left me','didn t show','never came','did not show','cancelled/canceled','let me down','didn t come','couldn t make it','forgot about me','no one came')
    speak(A(quiet,shortstory),E(O(distressed,letdown),'that sounds like a lot to deal with.',E(positive,'that sounds lovely.',vary('i hear you.','go on.','i follow.'))))
    speak(A(letdown,shortstory),'that sounds disappointing.',ask(1,'did you find out what happened'))
    speak(A(shortstory,has('need/want a break','need/want to rest','need/want a nap','need some sleep')),'it sounds like you could use a little time to yourself.',E(upset,'you have had a lot going on.'))
    speak(A(has('you keep','stop','same thing','you re repeating','say something else'),has('repeating/asking/saying/repeat/same','say something else')),
          'i got stuck on one detail.',E(key,P('let me try a different angle.',follow,'?'),'i can try a different angle.'))
    speak(A(uncertain,short,was_question,N(positive),N(question)),E(upset,'you don','it doesn'),"'",'t have to',E(upset,'figure it out right now.','be a big answer.'),
          E(key,E(alt,general,P(follow,'?')),'we can leave that open.'))
    # Two clauses with contrasting affect imply ambivalence. Contrast alone
    # does not. A changed outcome after a setback has its own continuation.
    speak(A(conflicting,N(question),N(broad)),E(anticipate,'you can look forward to something and still be nervous about it.','it sounds like you have two feelings about the same thing.'),
          ask(N(was_torn),E(anticipate,'what are you most looking forward to','which part is on your mind right now')))
    speak(A(upset,O(lifted,victory,delight),N(distressed),N(question),N(loose)),
          E(victory,'you pulled it off after all !','that sounds like a relief.'),ask(1,'what changed'))
    speak(A(positive,first,N(distressed),N(question)),E(victory,'you did it on your first try !','that sounds like a good first experience.'),
          ask(1,E(grounded,P('what surprised you about',noun),'what was the best part')))
    speak(A(distressed,negative,N(question),N(broad),N(humour)),E(v['worry'],'that sounds stressful.',E(v['weary'],'you sound worn out.',E(v['frustration'],'that sounds frustrating.','i am sorry it has been so rough.'))),
          E(O(upset,A(same,was_question)),E(key,P(follow,'?'),'what would help most right now ?'),E(key,P(opening,'?'),'what happened ?')))
    # Named conditionals reserve their answer for the graph expert. A
    # creative hypothetical builds an imagined consequence or a test.
    hypothesis=s.after('what if','imagine if','suppose','imagine that',n=13,breaks='then')
    premise=[shift(x) for x in hypothesis[:12]]
    hypoth=A(speculative,N(has('where','how many','how much','true','every','all','always','implies','necessarily','then')),s.count[3])
    speak(A(hypoth,has('talk/speak/communicate/talking'),O(live(s.petkind),has('animals/trees/plants'))),
          'i wonder what they would ask us first.',E(live(s.petkind),'they could finally explain which of our habits confuse them.','we might have to learn to listen very differently.'))
    speak(A(hypoth,project),E(grounded,P('i would make',noun,'important to the plot.'),'i would give that world one rule nobody can break.'),
          ask(1,E(grounded,'who would be the first to notice if it disappeared','who would have the most to gain by breaking it')))
    speak(hypoth,E(A(live(hypothesis[0]),N(live(hypothesis[-1]))),P('if',premise,',','i would start with the everyday consequences.'),'it is an interesting possibility.'),
          E(v['isknown'],P('one thing that could change is',v['left'],'.'),E(grounded,P('what would happen to',noun,'first ?'),'who would notice the change first ?')))
    speak(A(would,N(question),N(negative)),E(grounded,P('what would you do first if you had',noun,'?'),P('if you could make that happen tomorrow, what would you do first ?')))
    # A reason supported by the input can be used independently of a topic.
    hascause,reasonwords=reason
    speak(A(hascause,N(distressed),N(v['liking'])),E(has('i chose','i picked','i decided'),'that helps explain your decision.','that makes sense.'),
          E(grounded,P('would you feel differently about',noun,'without that ?'),P('would you make the same choice if that changed ?')))

    # Reuse a prior subject only while the event is still in focus.
    # Conditionally continue the requested mode of conversation.
    goal=v['gsubject']
    hasgoal=v['hasgoal']
    budget=has('money/budget/cost/expensive/afford/cheap/free')
    time=has('time/hours/minutes/deadline/days/hour/minute/tonight/tomorrow/week')
    resource=O(time,budget,has('only','without','limited','cannot','can t','don t have','not enough','short on','lack'))
    specific_goal=A(hasgoal,live(goal[0]),N(match(goal[0],'know understand choose be talk have decide ask see say hear tell feel remember go think')))
    speak(A(specific_goal,resource, O(v['pgoal'],was_planning,advice,v['planning']),N(broad),N(v['reciprocal']),N(has('how many/much'))),
          'to',goal,',',E(budget,'i would try it once with what you already have before buying anything.',E(time,
          'i would pick a single part you can finish in the time you have. leave a few minutes to check it.',
          'i would start by working out which part actually needs the missing piece.')),
          ask(N(time),'what is the smallest version you could try'))
    speak(A(related,upset,advice,N(creation),N(v['isknown'])),E(was_quiet,'since you asked,','if it were my decision,'),
          'i would start with the part you can change today.',E(grounded,P('what would help with',noun,'?'),'what is still in your control ?'))
    wants_story=has('tell me a story','make up a story','write a story','short story','make up something','invent a story','tell a story')
    # Compose a two-sentence microfiction from subject, obstacle and effect.
    setting=E(has('space/moon/planet/star/alien/aliens'),'on the last night of the voyage',E(has('forest/tree/woods/trees'),'deep in the woods','just before sunrise'))
    hero=s.after('hero named','about a/an','story about','featuring','story with a','about the',n=1,exclude='a an the little small')[0]
    protagonist=E(live(hero),P('a',hero),vary('a traveler','a young inventor','a musician'))
    mystery=vary('a letter dated tomorrow','a map with a moving coastline','a key made of ice')
    twist=vary('the handwriting was unmistakably their own','the last island on the map had just appeared outside the window','somewhere nearby, a lock began to melt')
    speak(wants_story,setting,',',protagonist,'found',mystery,'.',twist,'.')
    # Interpreting feedback about a task is different from advising a plan.
    craft=A(project,N(v['liking']),N(broad),N(v['pchoice']))
    fiction=has('plot/character/characters/story/stories/novel/fiction/fantasy/ending/worldbuilding/scene/villain/hero/book')
    design=has('idea/ideas/name/title/design','any thoughts','help me','what should','what could','what do you think','what would','how can','how do')
    speak(A(craft,fiction,design,N(has('name/title'))),E(grounded,P('i would give',noun,'a secret that matters to someone else.'),'i would give the main character two things they care about and let them keep only one.'),
          'the choice can reveal more about them than a description would.')
    speak(A(craft,O(fiction,A(was_creating,has('about','character','protagonist','main','who'))),shortstory,N(v['planning'])),E(grounded,P('what role does',noun,'play in the story ?'),E(was_creating,'what would force the character to make a choice ?','what is the story about ?')))
    speak(A(creation,has('name/title/call'),question,design,N(has('my name','its name','his name','her name','your name','named'))),
          'i would start with',E(grounded,P(quote('beyond',noun)),quote('the last echo')),'.',E(fiction,'it hints at a mystery without giving away the ending.','does that fit the mood you want ?'))
    speak(A(v['reciprocal'],v['isknown'],N(v['planning']),N(related)),P('i would go with',E(alt,v['left'],v['right']),'.'),v['observation'],'.')
    # Pronouns and concrete descriptions outrank a lexical domain switch.
    rel=v['relates']
    speak(A(shortstory,rel,v['agentref'],N(v['naming']),N(distressed),N(creation),N(humour),N(v['setflags'][7])),
          E(v['petref'],P('does','^',v['object_now'],'do that often ?'),
            P('so','^',v['object_now'],v['relation_key'],v['pred'],'.',E(alt,'what happens next ?','how does that work ?'))))
    speak(A(shortstory,v['petref'],live(v['obj']),N(v['naming']),N(negative)),
          E(humour,P('sounds like','^',v['obj'],'has quite a personality.'),P('what did','^',v['obj'],'do next ?')),
          ask(humour,'does that happen a lot'))
    speak(A(v['pchoice'],O(v['agreeleft'],v['agreeright'],has('both/neither')),N(broad),v['isknown']),E(has('neither'),'what would you put first instead ?',
          P(E(has('both'),'both could be worth exploring.',P('let','\'','s focus on',v['selected'],'.')),v['observation'],'.')))
    speak(A(wants_response,related,was_creating,N(hasgoal),N(v['isknown'])),
          E(grounded,P('i would start by making',noun,'stand out.'),'i would build one detail around the part you like most.'),'then see what you can leave out.')
    # A question about a previously raised event can seek a perspective,
    # rather than a second introduction to a loosely associated topic.
    rhetorical=O(has('right','isn t it','don t you think','weird how','funny how','ever feel','know what i mean','does that make sense','is that weird','is that normal','sound silly','am i weird','you know','huh'),A(personal,noticing))
    speak(A(rhetorical,question,N(broad),N(has('who/when/where/which','how many/much'))),
          E(negative,'i can see why that would bother you.',E(humour,'i can see the funny side of that.','i can see why you feel that way.')),
          E(A(key,N(humour)),general,E(grounded,P('the part about',noun,'stands out.'),'sometimes a small detail is what stays with you.')))
    speak(A(related,question,O(has('you think','thoughts','sound good','your take','should i','your opinion','your favorite'),v['reciprocal']),N(v['planning']),N(v['isknown'])),
          E(positive,'i would take that as a good sign.',E(negative,'i can see why that would be hard.',general)),
          ask(1,follow))
    speak(A(key,question,wants_response,N(v['isknown']),N(advice)),general,ask(1,follow))
    speak(A(shortstory,v['liking'],N(hascause),N(v['dislike']),N(v['pchoice']),live(v['likes'][0]),O(N(live(s.domain)),has('being','how','when','that','because'))),
          'what do you like most about',v['likes'],'?')
    speak(A(shortstory,v['liking'],hascause),E(grounded,P('that explains what you like about',noun,'.'),'that makes sense.'),
          E(key,ask(1,subject),ask(1,'has that always been the part you liked most')))
    speak(A(shortstory,O(anticipate,v['planning']),N(v['hasgoal']),N(v['negative']),N(v['uncertainty']),N(v['liking']),N(v['pchoice']),N(has('build','making','playing','help','ideas','should'))),
          E(positive,'you sound excited about it.',E(grounded,P('what made you pick',noun,'?'),'how did you settle on that plan ?')),ask(positive,'what are you looking forward to most'))
    # Story acts choose follow-up details and rotate away from previously
    # emitted questions. Do not reuse the question that the user answered.
    event=A(shortstory,N(v['dislike']),N(v['liking']),N(has('advice/ideas/suggest/tips','i want to','my goal','trying to','talk about')),
            N(A(short,O(v['pchoice'],v['pguess'],yes,no,uncertain))),N(beg('go on','tell me','explain','why','how','what','say more','keep going','more','example')))
    speak(A(event,victory,N(negative),N(anticipate)),E(practiced,'you stuck with it and it paid off !',E(delight,'that sounds like a great feeling !','nice work !')),
           E(A(key,N(was_question)),ask(1,subject),ask(1,E(grounded,P('what was the hardest part of getting',noun,'right'),'what do you think made the difference'))))
    speak(A(event,humour,N(distressed)),E(was_funny,'it keeps getting better.',E(change,'that was a twist.',E(grounded,P('i can picture',noun,'now.'),'that sounds like quite a scene.'))),
           E(A(key,N(same),N(was_funny)),ask(1,opening),ask(N(was_funny),E(person,P('did your',v['partner'],'laugh too'),'did you manage to keep a straight face'))))
    speak(A(event,noticing),E(grounded,P('what made you notice that about',noun,'?'),E(related,'what do you think changed ?','what made you notice that ?')))
    speak(A(event,change,was_future,N(negative)),E(grounded,P('so',noun,'changed the plan.'),'that is a change of plans.'),ask(1,'did it work out better than you expected'))
    speak(A(event,has('couldn t','couldnt','cannot','can t','cant'),has('understand','figure','solve','make it work','finish','get it')),
          'what part did you get stuck on ?')
    speak(A(event,change,related,N(negative)),E(lifted,'that sounds like a pleasant surprise.',E(humour,'that took a funny turn.','that changes the picture.')),
           ask(1,E(v['past'],'how did it turn out','what are you leaning toward now')))
    speak(A(event,delight,N(humour),N(negative)),E(grounded,P('sounds like',noun,'made an impression.'),'that sounds like a really good moment.'),
           E(A(key,N(was_question)),ask(1,subject),ask(N(excited),'what made it stand out for you')))
    speak(A(event,person,has('helped/helps/helping','showed up','came over','came by','met','went','visited','called','sent','gave','surprised')),
          E(has('helped/helps/helping'),P('it sounds like your',v['partner'],'came through for you.',ask(1,'did that make it easier')),
          E(has('showed up','came over','came by'),P('did you two have anything planned ?'),P('how did that go with your',v['partner'],'?'))))
    speak(A(event,anyhit,N(strength),N(personal),N(v['past']),N(v['continuing']),N(initial),short),E(same,P(follow,'?'),P(general,opening,'?')))
    speak(A(event,anyhit,N(A(v['pchoice'],short)),N(A(same,was_question)),N(v['pgoal'])),
           E(A(first,N(anticipate)),'first attempts can be unpredictable.',E(A(N(was_question),N(v['past']),N(grounded),N(change),N(personal)),general)),
           ask(1,subject))
    speak(A(event,same,was_question),E(v['past'],E(grounded,P('what happened after that with',noun,'?'),P(follow,'?')),E(was_personal,P(general),P(follow,'?'))))
    speak(A(event,again,O(fragments,was_question),N(v['pchoice']),N(v['pgoal']),N(negative),N(v['relates'])),
          E(grounded,P('what stood out about',noun,'?'),E(was_question,E(alt,P(general),P(follow,'?')),P(follow,'?'))))
    speak(A(event,grounded,N(v['agentref']),N(v['pchoice']),N(v['pgoal']),N(negative)),
          E(v['past'],P('how did that go with',noun,'?'),P('tell me a little more about',noun,'.')))
    # If no proposition was proved, explicitly separate missing evidence from
    # a false conclusion. An unanswered factual query should not become chat.
    inference=O(has('implies','is it true','logically','can we conclude','must be','follows from','does it follow','enough information','can we infer','must/necessarily','deduce','if all','imply'),
                A(beg('is/are','can','does'),has('taller/shorter/older/younger/faster/slower/heavier/lighter/bigger/smaller/before/after/above/below/north/east/south/west','ancestor/descendant','than','inside','reach')),
                A(s.count[4],has('all/every/each','if'),has('?'),N(personal),N(speculative)))
    speak(A(inference,question,N(personal),N(v['reciprocal'])), 'unknown')
    speak(A(v['regular'],has('implies','if','all','every','no'),has('is/are/then/implies'),N(personal),N(negative),N(speculative)),
           E(has('if','every','all','implies'),'i will keep that rule in mind.','i will remember that detail.'))
    speak(A(question,v['command'],N(v['precise']),has('how much/many'),N(has('you'))),
          'i could not work out which quantities go together.')
    # A pending turn and its response mode are stored as neural bits.
    spoken=A(g.previous,N(earlier_recognized))
    c.write(fprev,[A(distressed,N(restart)),A(positive,N(restart)),A(O(creation,A(was_creating,fragments)),N(restart)),anticipate,humour,first,advice,
                   A(spoken,N(quiet)),conflicting,quiet,v['planning'],personal])

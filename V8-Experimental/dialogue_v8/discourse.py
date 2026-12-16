"""A compiler for conversational moves. No part runs in the executor.

An event retains a participant, a concrete object, a sensory detail, a
reason, and a target. These are separate fields, so an answer can mention a
person from one turn and a new plan from another. Fields age out with the
event. Revision state is separate from ordinary topic tracking.
"""
import graph

RELATIONS = ('friend friends buddy teammate teammates sibling siblings brother sister mom mother dad father '
             'uncle aunt grandpa grandma grandmother grandfather cousin niece nephew family parents '
             'classmates classmate roommate roommates neighbor neighbour coach teacher boss coworker colleague '
             'partner grandparents group team bestie boyfriend girlfriend son daughter').split()
AVOID = ('part way half time point bunch lot day idea advice opinion plan plans problem minute mess subject '
         'week weekend night night morning afternoon evening year minute month moment bit whole question goal '
         'one thing things kind type sort reason fact place chance conversation job first last best next other '
         'one own only few little same second more most good hard hard long bad wrong right new old best version '
         'line reply message text note email letter word words name name title help suggestion option example '
         'draft something anything everyone nobody nothing somebody someone couple thing rest story advice '
         'difference feeling feelings turn answer question detail original idea reason mind life point project '
         'real bit bit much favorite favourite birthday today tomorrow yesterday idea day issue moment thought '
         'middle side few fun long small big nice whole line favor surprise trouble habit').split()
STOPS = ("""i im am my mine we me you your our they their he him she hers his her us them it its its this
that here there those these what how who which whose where why whom when are were was is not got get do
did done didn don doesn won isn weren hasn wasn has have had been being only can will would could need want
wants wanted should might gotta now so but or and both while even at in for about as with inside behind
during over on near out about under without to from off then around back before after through since out up
by every next into until of through than if when instead though except unless because like really quite
just totally lately actually now still never first once again someday soon enough also too yesterday
today tomorrow tonight last recently suddenly later ago already always finally other then together
some all too here there know knows keeps keep said says saying loves love likes likes thinks look looks
feels seems feels felt sounds sounds sounded smells smelled tastes tasted tried trying thought went took told
bought made gave gone made did saw liked enjoyed hated created got turned decided helped asked sat came made
found broke seen left became brought used goes moved started decided let changed hated asked gets wouldn
cannot missed asked shared suggested began gave started heard sold lost forgot sent invited called named
tries ran wanted stopped read joined learned noticed opened came met suggested goes wants found finished helped
wants watched moved saw broke told sent asked needs asked passed works keeps sent wants asked texted wrote
happened got asked read made said thinking gave wanted turns looked showed keeps looked feels please lol
haha honestly lmao learned seemed tried received turned decided needed wants walked brought went laughed
told seems interested asked making called says gets got figured lives started found decided fell became kept
bringing sounds laughing put looked promised being stole saw came saying handed wearing felt started seemed
got recommended made turned asked surprised doesn still sat said just popped worked chased ended answered""".split()
         + 'a an the full filled covered packed named with keep'.split())


def read_object(c,t,s):
    """Select a complete determiner phrase. Reject truncated and generic spans.

    The end test requires lexical closure on the right. Remember the first
    valid referent for this turn and a second one for creative composition.
    """
    A,O,N=c.all,c.any,c.inv
    with c.phase('read'):
        art=t.is_('a','an','the','my','her','his','their','our','this','that')
        det_stop=sorted(set(STOPS)-set('first last other'.split()))
        break_after=O(N(t.nextword),graph.lex(c,t,t.nextid,det_stop))
        good=A(t.word,N(t.is_(*det_stop)))
        track=c.reg(4)
        c.set(track,[art]+[A(good,m) for m in track[:-1]])
        boundary=A(good,break_after,O(*track),N(t.is_(*sorted(set(RELATIONS+AVOID)))))
        choices=[]
        for j,enabled in enumerate(track):
            # trailing zero padding never renders
            phrase=list(reversed(s.history[:j]))+[t.id]+[[0]*16]*(3-j)
            choices.append((enabled,[b for w in phrase for b in w]))
        value=c.select(choices,64)+t.id
        first=c.reg(80)
        last=c.reg(80)
        c.set(first,c.pick(A(boundary,N(O(*first[-16:]))),value,first))
        c.set(last,c.pick(A(boundary,N(c.same(first[-16:],t.id))),value,last))
        actor=c.reg(16)
        c.set(actor,c.pick(A(t.is_(*RELATIONS),graph.lex(c,t,s.history[0],['my','our','best','closest','little','older','younger','his','her','their','another','a','the'])),t.id,actor))
    return first,last,actor


class Scene:
    def __init__(self,c,t,s,g,v):
        self.c,self.t,self.s,self.g,self.v=c,t,s,g,v
        A,O,N=c.all,c.any,c.inv
        P,E=g.phrase,g.either
        has,beg=s.has,s.start
        live=self.live
        # Explicit change of subject and loss of event salience invalidate
        # old slots before a new user turn can attend to them.
        fresh=O(v['switch'],has('unrelated','new subject','different subject','start over',
            'subject change','other news','on another note','different question','unrelated question',
            'forget that','talk about something else','can we change','anyway/anyways'))
        self.fresh=fresh
        self.question=v['question']
        self.one=O(has('first time','my first','never done','never tried','never had','for the first'))
        self.direct=O(v['planning'],has('tips','any suggestions','any advice','what can i do','ideas','what now',
            'how would you','should we','how could i','how can we','what would you do','need help',
            'what could i','what would help','any idea','suggestions','what do i do','how do we','please help'))
        self.more=O(v['more'],has('more detail','make it','instead','shorter','again','something else',
                                   'how about that','a different one','one more','anything else','a little more'),
                   A(v['short'],O(v['yes'],v['no'],v['uncertainty'])))
        self.story=O(has('i/we/my/me/our/they/them/he/she/him/her/it/yesterday/today/tonight/this/lately',
                         'there was','there is','there s','used to','actually','recently','just now'),v['regular'])
        self.neg=O(v['negative'],has('uncomfortable/embarrassing/embarrassed/awkward/ruined/failed/upsetting/horrible',
               'messed up','went wrong','not sure','worse','hated','disappointing','jealous','guilty',
               'can t decide','changed their mind','let me down','felt bad','feel bad','felt awful','feel awful'))
        self.pos=O(v['upbeat'],v['win'],has('delighted/exciting/glad/surprised/impressed/enjoyed/amazing/beautiful/pleased/proud/cute/adorable/loved','made me smile','made my day','went well','turned out well','it worked'))
        self.funny=has('haha/lol/laugh/laughing/laughed/joke/funny/hilarious/ridiculous/silly/weird/goofy/unexpected','cracked up','made me laugh')
        self.past=has('went/bought/gave/got/sold/left/broke/failed/passed/made/did/came/built/found/lost/said/told/asked/showed/tried/forgot/missed/happened/saw/started/yesterday/realized/realised/decided/learned/wrote/invited/spent/played/finished/painted/drew/shared/heard/ate/ended/turned/felt')
        self.future=O(v['planning'],has('going to','about to','tomorrow/tonight/might/planning/soon/thinking/hoping/considering','next week','next year','this weekend'))
        self.progress=has('finally/after/eventually/managed/actually','in the end','it worked','worked out','turns out','ended up','at last','gave it another','did it')
        self.contrast=has('but/yet/except/though/instead/although/however','on the other hand','at the same time','even though','not sure','part of me')
        self.short=v['short']
        self.asked=O(A(O(v['asking'],v['recall_request']),N(has('should/can/could/would i say','do i say','should/can/could i tell','do i tell'))),v['namequestion'],has('your name','who are you','what are you','who made you','your model','introduce yourself','your training','you trained','you a robot'))
        self.block=O(v['addname'],v['social'],v['goodbye'],self.asked,
                    A(v['thanks'],N(s.count[4])),A(v['requested'],N(self.direct),N(has('write/draft/help/text/idea/suggest/word/phrase'))),
                    A(v['greeting'],N(s.count[4])),v['command'])
        self.person,self.person2,self.currentperson=read_object(c,t,s)
        p1,p2,person=self.person,self.person2,self.currentperson
        self.anything=live(p1[-16:])
        self.anyone=live(person)
        self.motif=s.after('smell of','smelled like','smelt like','sounds like','sounded like',
              'reminds me of','reminded me of','looked like','tastes like','tasted like','smells like',
              'made me think of','looks like','felt like',n=5,breaks='but and then when because so though every')
        self.sense=A(live(self.motif[0]),N(live(self.motif[-1])),N(self.match(self.motif[0],'i im we me they he she you my him her us what this that it a an the')))
        self.nostalgia=has('miss/remembering/remember/memory/memories/nostalgia/nostalgic/childhood/old/back/grew',
                           'used to','years ago','remind me','reminds me','reminded me','when i was','when we were','from when','a kid','as kids','growing up','long time')
        self.related=has('he/she/they/him/her/it/that/his/their/them/this/still/then/so/now/also/actually/again','one more','something else','what about','only','without','make it')
        # A finite lease prevents a stray earlier subject from lasting through
        # unrelated dialogue. Short fragments prolong the current episode.
        ttl=c.state(6)
        self.active=A(O(*ttl),N(fresh))
        self.standalone=A(N(self.related),N(self.direct),N(self.more),N(v['correct']),N(self.question))
        self.retire=O(fresh,N(self.active),A(self.anyone,self.anything,self.standalone,N(self.nostalgia)))
        self.history=A(self.active,N(self.retire))
        self.actor=self.remember(person,self.anyone)
        self.actor_known=live(self.actor)
        self.who=E(self.actor_known,P('your',self.actor),'them')
        # Older subject plus current detail remain separately accessible.
        subject=c.state(80)
        self.old_subject=c.pick(self.history,subject,[0]*80)
        self.was_object=live(self.old_subject[-16:])
        self.subject=c.pick(self.was_object,self.old_subject,p1)
        c.write(subject,self.subject)
        self.topic_known=live(self.subject[-16:])
        self.named=self.subject[-16:]
        self.theme=self.words(self.subject[:64])
        self.item=E(self.topic_known,P('the',self.theme),'that')
        self.detail=c.pick(live(p2[-16:]),p2[:64],p1[:64])
        self.shift=A(self.anything,self.was_object,N(c.same(self.named,p1[-16:])))
        self.side=E(self.anything,P('the',self.words(self.detail)),self.item)
        self.has_sense=self.sticky(self.sense)
        self.sensory=self.words(self.remember([x for w in self.motif[:4] for x in w],self.sense))
        self.talk=O(self.anything,self.anyone,self.past,self.direct,self.neg,self.pos,self.nostalgia,
                    A(self.history,self.related),v['liking'],v['explicit'],v['uncertainty'],v['bored'])
        c.write(ttl,c.pick(self.talk,[1]*6,c.pick(self.history,ttl[1:]+[0],[0]*6)))
        self.old_neg=self.previous(self.neg)
        self.old_pos=self.previous(self.pos)
        self.old_humor=self.previous(self.funny)
        self.old_lookback=self.previous(self.nostalgia)
        self.old_action=self.previous(self.past)
        self.old_goal=self.previous(self.future)
        self.noq=O(has('no questions','stop asking','don t ask','dont ask','no more questions','just listen','just vent','just sharing','only listen','no advice','no suggestions','just needed to vent','not looking for advice','without asking','just telling','just wanted to share','no need to answer'),has('please listen'))
        self.noq=O(self.noq,has('don t want advice','dont want advice','do not want advice','not asking for advice','can i vent','can i just vent','need to vent','can i rant','can you listen','just venting','just ranting'))
        quiet=c.state(1)
        self.silent=O(self.noq,A(quiet[0],N(fresh),N(self.direct),N(has('ask me','your turn','you can ask')),N(self.question)))
        c.write(quiet,[self.silent])
        self.concise=has('shorter/brief/short/quick/briefly/simpler/simple','one sentence','one line','as few words','two words','less words','keep it light')
        self.previous_move=g.previous
        self.refine=O(self.more,self.concise,v['correct'],has('less/more/warmer/funnier/warm/polite/nicer/softer/formal/casual/direct/again/serious',
            'not that','too much','make that','change it','different one','another one','try again','nope','without','another','instead','longer','one more','the other','don t mention'))
        self.affinity=has('just want','i want','i wish','i think','i feel','i like','i really','my favorite','i love','i miss','i used','i do')

    def sticky(self,bit,clear=0):
        slot=self.c.state(1)
        now=self.c.any(bit,self.c.all(slot[0],self.history,self.c.inv(clear)))
        self.c.write(slot,[now])
        return now

    def previous(self,bit):
        slot=self.c.state(1)
        self.c.write(slot,[bit])
        return self.c.all(slot[0],self.history)

    def remember(self,value,valid):
        slot=self.c.state(len(value))
        now=self.c.pick(valid,value,self.c.pick(self.history,slot,[0]*len(value)))
        self.c.write(slot,now)
        return now

    def words(self,arr):
        return [arr[i:i+16] for i in range(0,len(arr),16)]

    def live(self,x): return self.c.any(*x)
    def match(self,w,words): return graph.lex(self.c,self.t,w,words.split())
    def choose(self,*pairs):
        flags=graph.first(self.c,[flag for flag,_ in pairs])
        return self.g.choose([(b,words) for b,(_,words) in zip(flags,pairs)])
    def vary(self,*choices): return self.v['rot'](self.v['cycle'],*choices)
    def speak(self,test,*words):
        return self.g.act(self.c.all(test,self.c.inv(self.block)),*words)
    def ask(self,*words):
        return self.g.either(self.c.inv(self.silent),self.g.phrase(*words,'?'))


def add(c,t,s,g,v):
    ctx=Scene(c,t,s,g,v)
    import chat5, chat5_coach, chat5_events
    chat5_events.open_topic(ctx)
    chat5_coach.add(ctx)
    chat5.recommend(ctx)
    import correspondence
    correspondence.add(ctx)
    import imagination
    imagination.add(ctx)
    chat5_events.add(ctx)
    import conversation_plan
    conversation_plan.add(ctx)
    import responsive
    responsive.add(ctx)

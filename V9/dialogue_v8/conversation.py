"""Compile turn features, discourse state, and a compositional surface grammar.

This module is build-time only. The executor reads tensors and token IDs.
"""
from functools import lru_cache
import re
import graph
from engine import TOKEN

Z=[0]*16
H=8
WORDS=48
MODEL_NAME='Zero-backpropagation-500m V9'

@lru_cache(None)
def domains():
    import chat_tech,chat_world
    base=tuple(chat_tech.topics())+tuple(chat_world.topics())
    import chat_tech_more,chat_world_more
    extra=tuple(chat_tech_more.details())+tuple(chat_world_more.details())
    assert [x[1] for x in base]==[x[0] for x in extra]
    assembled=tuple(row+tuple(details[1:]) for row,details in zip(base,extra))
    return assembled+(
       ('chess chessboard chessboards endgame checkmate','chess','setting up a long plan','spotting a tactical chance','moving a single pawn','a new route for a piece','play a position from the other side of the board','two moves can reach the same position in a different order','both players could see only the part of the board their pieces could reach'),
       ('boardgame boardgames tabletop','tabletop games','the social side','the strategy','a shared goal','an unexpected alliance','invent a game that uses only paper and a single die','the order of turns can change the value of a rule','each player could change one rule per round'),
       ('aliens alien extraterrestrial extraterrestrials','alien life','how it might communicate','what its home might look like','a different source of energy','a very different way of living','invent a language based entirely on patterns of light','what counts as a comfortable home depends on the creature living there','a visitor communicated only by changing color'),
       ('manga anime','animated stories','the characters','the visual style','a pause before a big reveal','a stronger sense of surprise','sketch a reaction using only a pair of eyes','a still frame can sometimes say as much as a whole scene','the setting changed to match the mood of the main character'),
       ('superhero superheroes superpower superpowers','superpowers','the possibilities','the limits','a very specific limitation','a more inventive solution','give an ordinary person a power that works once a day','a small power can change an everyday routine','the power only worked when nobody could see it'),
       ('memes meme','internet humor','the timing','the shared references','a tiny change to a familiar format','a completely new joke','describe an ordinary moment as if it were a dramatic event','a familiar setup lets people recognize a joke in very few words','the same image had to express two opposite feelings'),
    )

# Low-information words for episodic queries. Full original words still enter memory.
STOP="""i m me my myself we our us you your yours she he hers her him his they them their it its a an the this that these those at and or but of with without about to for from up out so as on in by how why what when where which who whose can could would may will should shall did does do have has had am is was be been being were are re ve ll d s don t didn not no yes yeah yea yep yup okay ok actually well just also sure hi hello hey oh yo really very more now too again back first second both neither there here then than into want wants need would that let tell say said saying know talk talked talking discuss chat chatting mentioned mention remember recall forgot remind before earlier previous previously please ask think thinking mean meant feel feeling feels get getting go going got favorite favourite called named name like love enjoy prefer guess rather something anything nothing everything one some much still today yesterday tomorrow perhaps maybe because exactly thanks thank bye cool awesome interesting idea ideas hobby thing things make made making building build help good bad nice great right wrong different change switch start looking about explain try trying plan point question answer understand tell other happened time fun actually do stuff day kind sort pretty bit all new ever never next best little old way hows whats im really lets idk lol haha need again given come comes go ahead bring keep tell said someone heard say trying sort any did before guess yet usually everyday everyone somewhere already other conversation topic topics last said asked done cannot dont back even wait whatever myself else something want choose pick""".split()
PETS='dog puppy cat kitten fish hamster rabbit bird turtle pet parrot horse gecko lizard snake bunny pets dogs cats'.split()
EMOTIONS="""tired sleepy exhausted nervous worried scared anxious sad upset lonely bored angry frustrated confused stressed terrible horrible awful rough hard scared disappointed happy proud excited glad thrilled better fantastic amazing incredible annoyed stuck overwhelmed miserable down sick embarrassed hurt anxious angry bored scared disappointed lonely terrible excited curious hungry fine okay good great alright bad sorry ready unsure afraid scared stressed struggling depressed worried learning building making trying working playing going thinking wondering doing planning having getting interested into obsessed looking taking feeling talking reading writing creating called studying designing moving considering""".split()

def slots(n): return [[0]*16 for _ in range(n)]
def flatten(vs): return [x for v in vs for x in v]
def chunks(v,n=16): return [v[i:i+n] for i in range(0,len(v),n)]

class Scan:
    def __init__(self,c,t):
        self.c,self.t=c,t
        self.hits={}
        self.events={}
        self.phrases={}
        A,O,N=c.all,c.any,c.inv
        self.lex=O(t.word,t.number)
        self.wordstop=t.is_('.','?','!',';',',')
        self.history=[c.reg(16) for i in range(6)]
        for old,r in zip([t.id]+self.history,self.history):
            c.set(r,c.pick(self.lex,old,r))
        # Occupancy is a thermometer. Retain first 48 lexical words and
        # apostrophes for quoted memory. The grammar also gets plain words.
        def record(n,enable):
            occupied=c.reg(n)
            c.set(occupied,c.pick(enable,[1]+occupied[:-1],occupied))
            words=[c.reg(16) for _ in occupied]
            for i,row in enumerate(words):
                take=A(enable,N(occupied[i]),occupied[i-1] if i else 1)
                c.set(row,c.pick(take,t.id,row))
            return words,occupied
        self.words,_=record(WORDS,O(self.lex,t.is_("'")))
        self.plain,self.count=record(14,self.lex)
        self.cues=[c.reg(16) for _ in range(H)]
        take=A(self.lex,N(t.is_(*STOP)))
        for old,row in zip([t.id]+self.cues,self.cues): c.set(row,c.pick(take,old,row))
        self.cue0=c.reg(16)
        c.set(self.cue0,c.pick(A(take,N(O(*self.cue0))),t.id,self.cue0))
        # Select the most recently mentioned domain. A literal may appear
        # in more than one list. Earlier definitions then take priority.
        ignore=set('chat talk talking chatting conversation conversations new planning goal goals favorite time memory memories assistant using'.split())
        compounds={'black holes':['black hole/holes'],'frozen desserts':['ice cream'],'artificial intelligence':['artificial intelligence'],
                   'machine learning':['machine learning'],'game development':['game design/development','making games'],
                   'language models':['language model/models'],'science fiction':['science fiction','sci fi'],
                   'neural networks':['neural net/nets/network/networks'],'video games':['video games/game'],
                   'personal goals':['personal goal/goals'],'the moon':['full moon']}
        groups=[]
        for v in domains():
            literal=t.is_(*(w for w in v[0].split() if w not in ignore))
            groups.append(O(literal,*(self.event(p) for p in compounds.get(v[1],()))))
        generic=t.is_('food','dinner','lunch','game','games','project','projects','school','people','learning','friend','friends','family','music','things','city','day','play','work','world','time','story','stories','dreams','ai','design')

        self.domain=c.reg(12)
        self.keyword=c.reg(16)
        current=c.select([(fire,c.const(i+1,12)) for i,fire in enumerate(graph.first(c,groups))],12)
        take_domain=A(O(*groups),O(N(generic),N(O(*self.domain))))
        c.set(self.domain,c.pick(take_domain,current,self.domain))
        c.set(self.keyword,c.pick(take_domain,t.id,self.keyword))
        self.petkind=self.last(*PETS)
        self.numeral=c.reg(16)
        c.set(self.numeral,c.pick(t.number,t.id,self.numeral))
        self.firstnum=c.reg(16)
        c.set(self.firstnum,c.pick(A(t.number,N(O(*self.firstnum))),t.id,self.firstnum))

    def last(self,*words):
        c,t=self.c,self.t
        with c.phase('read'):
            r=c.reg(16)
            c.set(r,c.pick(t.is_(*words),t.id,r))
        return r
    def event(self,phrase):
        c,t=self.c,self.t
        with c.phase('read'):
            if phrase not in self.events:
                parts=phrase.split()
                match=[t.is_(*parts[-1].split('/')) if phrase!='/' else t.is_('/')]
                for word,token in zip(reversed(parts[:-1]),self.history):
                    match.append(graph.lex(c,t,token,word.split('/')))
                assert len(parts)<=len(self.history)+1
                self.events[phrase]=c.all(*match)
            return self.events[phrase]
    def has(self,*patterns):
        c=self.c
        flags=[]
        with c.phase('read'):
            for pattern in patterns:
                if pattern not in self.hits:
                    r=c.bit()
                    c.set(r,c.any(r,self.event(pattern)))
                    self.hits[pattern]=r
                flags.append(self.hits[pattern])
        return c.any(*flags)
    def start(self,*patterns):
        c,t=self.c,self.t
        return c.any(*(c.all(*(graph.lex(c,t,self.plain[i],p.split('/')) for i,p in enumerate(s.split()))) for s in patterns))
    def after(self,*patterns,n=5,exclude='',breaks='but and because though so actually'):
        c,t=self.c,self.t
        # Capture a variable span following the last matching grammatical cue.
        with c.phase('read'):
            trigger=c.any(*(self.event(p) for p in patterns))
            done=c.any(self.wordstop,t.is_(*breaks.split()))
            accept=c.all(self.lex,c.inv(t.is_(*exclude.split())),c.inv(done))
            indicators=c.reg(n)
            result=[c.reg(16) for i in range(n)]
            for i,bit in enumerate(indicators):
                advance=indicators[i-1] if i else 0
                c.set(bit,c.mux(trigger,int(i==0),c.all(c.inv(done),c.mux(accept,advance,bit))))
                c.set(result[i],c.pick(trigger,Z,c.pick(c.all(accept,bit),t.id,result[i])))
        return result

def scan(c,t): return Scan(c,t)

class Grammar:
    """Small grammar IR. Every phrase becomes parallel, gated token slots."""
    def __init__(self,c,t):
        self.c,self.t=c,t
        self.productions=[]
        self.previous=0
    def phrase(self,*pieces):
        out=[]
        for p in pieces:
            if isinstance(p,str):
                out.extend(self.t.code(w) for w in TOKEN.findall(p.lower()))
            elif p:
                out.extend(p if isinstance(p[0],list) else [p])
        return out
    def either(self,yes,a,b=''):
        c=self.c
        x,y=self.phrase(a),self.phrase(b)
        n=max(len(x),len(y))
        return chunks(c.pick(yes,flatten(x+slots(n-len(x))),flatten(y+slots(n-len(y)))))
    def choose(self,pairs):
        c=self.c
        p=[(flag,self.phrase(part)) for flag,part in pairs]
        n=max(len(words) for _,words in p)
        return [c.select([(flag,words[j]) for flag,words in p if j<len(words)]) for j in range(n)]
    def act(self,test,*body):
        # Priority inhibition applies to complete discourse acts.
        c=self.c
        fire=c.all(test,c.inv(self.previous))
        self.previous=c.any(self.previous,test)
        self.productions.append((fire,self.phrase(*body)))
        return fire
    def compile(self):
        return self.choose(self.productions)

def decode(c,t,s,recall,base):
    A,O,N=c.all,c.any,c.inv
    has,beg=s.has,s.start
    g=Grammar(c,t)
    P,E,act=g.phrase,g.either,g.act
    def live(x): return O(*x)
    def present(phrase): return live(phrase[0])
    def match(x,*words): return graph.lex(c,t,x,words)
    def keep(n): return c.state(n)
    def save(old,val): c.write(old,val)
    def hold(mask,old,val): save(old,c.pick(mask,val,old))
    def field(length):
        return chunks(keep(length*16))
    def record(mask,old,new): hold(mask,flatten(old),flatten(new))
    def rot(index,*forms): return g.choose([(v,forms[i%len(forms)]) for i,v in enumerate(index)])
    # Distinct clocks for global wording and progress within a topic.
    clock=keep(12)
    initial=N(live(clock))
    cycle=[O(clock[0],initial)]+clock[1:]
    save(clock,cycle[-1:]+cycle[:-1])
    alt=O(*cycle[::2])
    short=N(s.count[4])
    tiny=N(s.count[2])
    first=s.plain[0]
    question=O(has('?'),beg('what/whats/who/how/hows/where/when/which/why/does/did/do/can/could/would/should/is/are/will/have/was/whom','tell me','remind me'))
    greeting=beg('hi/hey/hello/hiya/howdy/yo/hiyaa/sup/heya/greetings','good morning/evening/afternoon','what s up','whats up')
    social=O(has('how was your day','how is your day going','how you been','how are you','how you doing','how r u','how have you been','how is your day','how s your day','how s it going','how do you feel'),O(beg('what s up','whats up','sup'),has('what s up','whats up')))
    reciprocal=O(has('what about you','how about you','and you','your turn','you think','your opinion','you like','you prefer','your favorite/favourite'),A(tiny,beg('you')))
    thanks=has('thanks/thank/thx/ty/appreciate')
    yes=beg('yeah/yes/yea/yep/yup/sure/exactly/definitely/right/absolutely/okay/ok/true/correct/certainly')
    no=beg('no/nah/nope/neither/not')
    correct=O(beg('actually/correction/instead/oops/wait','i meant','i mean','sorry i meant'),A(no,N(tiny)),has('changed my mind','i meant','instead of','not anymore'))
    goodbye=O(beg('bye/goodbye/goodnight/gn','see you','gotta go','i have to go','good night'),has('talk later'))
    more=O(beg('why/how','go on','keep going','tell me more','say more','expand','explain','another','more','what else','and then','then what','continue','anything else'),has('an example','for example','more about','elaborate'))
    uncertainty=O(has('idk','don t know','dont know','not sure','do not know','no idea','unsure','you decide','up to you'),beg('maybe/dunno'))
    planning=O(has('plan/planning/goal/goals/advice/idea/ideas/suggest/suggestions/recommend/help/improve/tips','i want','i need','i wish','trying to','i hope','going to','how to','how do i','how can i','where do i','should i','i d like to','i wanna'),beg('let s make','let s build'))
    dislike=has('hate/hates/dislike/dislikes','don t like','dont like','not like','no longer like','don t love')
    liking=A(has('i like/love/enjoy/prefer/adore','i really like/love/enjoy','i am into','i m into','im into','favorite/favourite','i have been into'),N(dislike))
    reasons=has('because/since')
    explicit=O(has('talk about','talk to me about','discuss','chat about','topic is','back to','thoughts on','think about','interested in','change to','let s talk','lets talk','you know about','ever heard of'),beg('what about','how about','tell me about','imagine','new topic'))
    conversational=has('talk about','talk to','to chat','to discuss','have a conversation')
    planning=A(planning,N(conversational),N(has('do you know how')))
    switch=O(beg('anyway/anyways','different topic','something else','new subject'),has('change the subject','switch topics','something else','something different','change topic','change the topic','move on'))
    back=O(has('go back','get back','return to','earlier topic','previous topic','before that','previous subject','back to','talking about before'))
    asking=O(has('remember/recall/remind','i tell','i said','i say','i mention','i told','i talking about','we talking about','we discussing','did we talk about','did we discuss','said earlier','told you','you know my'))
    recall_request=A(question,asking)
    # Sentiment is a set of features. Explicit negative polarity inhibits
    # upbeat continuations. Named feelings remain quotable in later turns.
    pain=has('sad/lonely/upset/unhappy/heartbroken/miserable/disappointed/depressed/cried/cry/crying/hurt/awful/terrible/rough/lost','bad day','not good','not great','not okay','not happy')
    worry=has('worried/anxious/nervous/afraid/scared/stressed/panic/overwhelmed/stressful/overwhelming/worry/worrying')
    frustration=has('stuck/frustrating/frustrated/angry/mad/annoyed/annoying/failed/failing/broke/broken/confused/difficult/hard/struggling/sucks','doesn t work','doesnt work','can t figure')
    weary=has('tired/exhausted/sleepy/drained')
    bored=has('bored/boring/boredom')
    win=has('won/winning/finished/passed/succeeded/proud/finally/nailed/achieved','i did it','it works','got it working')
    upbeat=A(has('excited/happy/glad/thrilled/awesome/fantastic/amazing/great/excellent/incredible/fun/cool/wonderful/lucky/good/fine/better'),N(pain),N(worry),N(frustration))
    negative=O(pain,worry,frustration,weary)
    # Memory for the assistant's last move. It lets a short reply answer
    # an actual outstanding question rather than opening a fresh topic.
    pending=keep(9)
    pday,pask,pchoice,ptrial,pemotion,pgoal,pname,popen,pguess=pending
    lastattribute=keep(11)
    user=keep(16)
    animal=keep(16)
    new_name=s.after('my name is','my name s','i am named','i m named','im named','i am called','i m called','call me','i go by','you can call me','name is actually',n=1,exclude='actually just')[0]
    intro=s.after('i m','im','i am','this is',n=1)[0]
    name_change=s.after('actually','it s','its','i meant','i mean','is actually','instead','correction','now',n=1,exclude='my name is it s')[0]
    namequestion=A(question,O(has('my name','who am i','you call me','who i am','remember me'),A(beg('what name'),has('me'))))
    petquestion=A(question,O(live(s.petkind),has('pet'),A(live(animal),has('his name','her name','its name','their name'))),O(has('name/called/named','do i have','my','remember'),beg('who is')))
    regular=A(N(question),N(goodbye))
    identity=A(live(intro),N(match(intro,*EMOTIONS,'named','going','kinda','confident','interested','trying','fine','just','a','an','from','not','also','so','really','very','fine','no','yes','here','back','only','with','at','the','too','now','sure','new','okay','sorry','about','into','thinking','still','on','more','using','gonna','kind','bored','busy','in')),N(live(s.numeral)),N(live(s.domain)),N(s.count[4]),O(greeting,pname))
    corrected_name=A(lastattribute[0],O(correct,beg('it s','its')),live(name_change),N(live(s.petkind)),N(s.count[5]),N(has('because','my day','i am','today','i had','i m','i was','i like','i got','i feel','that was','i think','my favorite','it was')))
    addname=A(O(regular,beg('call me','you can call me','can you call me','please call me')),N(live(s.petkind)),
              O(live(new_name),identity,corrected_name,A(pname,tiny,live(s.cues[0]),N(negative),N(upbeat),N(greeting))))
    who=c.pick(live(new_name),new_name,c.pick(corrected_name,name_change,c.pick(identity,intro,s.cues[0])))
    hold(addname,user,who)
    known_user=live(user)
    def perspective_shift(word):
        pronouns=[('i','you'),('me','you'),('my','your'),('mine','yours'),('myself','yourself'),('we','you'),('our','your'),('am','are')]
        flags=[match(word,k) for k,_ in pronouns]
        return c.pick(O(*flags),c.select([(f,t.code(v)) for f,(_,v) in zip(flags,pronouns)]),word)
    # Personal attribute bindings carry exact original spans, independently
    # addressable by their type and by correction to the previous binding.
    color=has('color/colour/colors/colours')
    food=has('food/meal/dish/snack')
    fav=has('favorite/favourite','fav')
    petnew=s.after('named/called','name is','name s','his name is','her name is','pet is','dog is','cat is','puppy is','kitten is',n=1,exclude='actually now')[0]
    petcue=O(live(s.petkind),has('his/her/its/their name'),A(lastattribute[1],correct))
    petvalue=c.pick(live(petnew),petnew,c.pick(correct,name_change,s.cues[0]))
    setpet=A(regular,petcue,O(live(petnew),A(correct,lastattribute[1])),live(petvalue),N(match(petvalue,*EMOTIONS,'a','an','the','my','your','very','so','quite','in','at','outside','inside','on','not')))
    hold(A(regular,live(s.petkind)),animal,s.petkind)
    pettype=c.pick(live(s.petkind),s.petkind,c.pick(live(animal),animal,t.code('pet')))
    askplace=A(question,O(has('where i live','where do i live','my city','where am i from','where i am from','where i m from','where do i come from','my hometown','what city','which city','what town','where i was born','where did i move','where i moved')))
    askage=A(question,has('my age','how old am i','how old i am'))
    likesq=A(question,N(reciprocal),O(has('i like/love/enjoy/prefer','favorite/favourite','my hobby','hobbies','i into','i dislike/hate'),A(asking,has('like/love/prefer/enjoy'))))
    askcolor=A(question,N(reciprocal),color,O(fav,has('my','i like','i prefer','i love')))
    askfood=A(question,N(reciprocal),food,O(fav,has('my','i like','i love')))
    goalq=A(question,O(has('my goal','my plan','i want','i trying','my project','i building','i planning','i working','i making','i going to','i aiming')))
    askfriend=A(question,has('my friend','my best friend','my brother','my sister','my buddy'))
    askwork=A(question,has('my job','i do for work','i studying','my major'))
    likes=s.after('i like/love/enjoy/prefer/adore','i really like/love/enjoy','i m into','i am into','im into','hobby is','favorite is','favourite is',n=6,exclude='really actually now')
    likes=[perspective_shift(w) for w in likes]
    likedfav=s.after('is','are',n=6,exclude='actually now')
    colval=s.after('color/colour is','color/colour to','prefer','i like','it s','its','actually','i meant',n=3,exclude='actually now')
    meal=s.after('food/meal/dish/snack is','food/meal/dish/snack to','prefer','i like','actually','i meant',n=5,exclude='actually now')
    place=s.after('live in','living in','from','moved to','city is','hometown is','based in','live near',n=4,exclude='actually now')
    goal=s.after('i want to','i need to','i hope to','my goal is','trying to','i plan to','i wanna','going to','i d like to','i want','my plan is','working on','i am building','im building','i m building',n=7,exclude='actually now')
    goal=[perspective_shift(w) for w in goal]
    gerund=has('i am building','i m building','im building','working on')
    goal=E(gerund,P(E(has('working on'),'work on','build'),goal)[:7],goal)
    # A kinship noun on its own is not a name binder.
    friend=s.after('friend/brother/sister named/called','name is','is called','friend/brother/sister s name s',n=1,exclude='is named called')
    job=s.after('work as','i study','i m studying','i am studying','my major is','my job is',n=5)
    replacement=s.after('actually','i meant','i mean','it s','its','i prefer','correction','change it to','now',n=7,exclude='actually now is it s i like prefer love my favorite favourite',breaks='but not instead and because')
    change=A(regular,O(correct,beg('it s','its')),present(replacement),N(negative),N(has('bit','a bit','i also','also','even','too','anymore','somewhat','kinda','just a','like a','about','i think','i need','always','for me')))
    age=A(live(s.firstnum),has('years old','my age','i turned','i just turned'),N(s.count[9]))
    favother=A(fav,N(color),N(food))
    newtopic=O(explicit,switch)
    # Assignment masks determine which conversational slot a correction targets.
    specs=[
      ('your name',[user],addname,[who],namequestion),
      (P('your',pettype),field(1),setpet,[petvalue],petquestion),
      ('your favorite color',field(3),A(color,present(colval),O(fav,liking,correct)),colval,askcolor),
      ('your favorite food',field(5),A(food,present(meal),O(fav,liking,correct)),meal,askfood),
      ('your home',field(4),A(present(place),has('i live','i am from','i m from','im from','i moved','my city','my hometown','living in','i am based','i live near')),place,askplace),
      ('your age',field(1),age,[s.firstnum],askage),
      ('your goal',field(7),A(present(goal),O(planning,has('my project','i m building','i am building','im building','working on','i made','i built','i plan'))),goal,goalq),
      ('your friend',field(1),A(present(friend),has('my friend','my best friend','my brother','my sister','a friend named/called')),friend,askfriend),
      ('your work',field(5),present(job),job,askwork),
      ('something you dislike',field(5),dislike,s.after('hate/dislike','don t like','dont like','not like',n=5),A(likesq,has('dislike/hate'))),
      ('something you like',field(6),A(liking,N(O(color,food)),O(present(likes),A(favother,present(likedfav)))),E(present(likes),likes,likedfav),likesq)]
    newflags=[]
    setflags=[]
    oldvals=[]
    allnew=O(*(v[2] for v in specs))
    for i,(label,old,direct,value,wanted) in enumerate(specs):
        if i:
            amend=A(change,lastattribute[i],O(int(i in [1,2,3,4,5,7,8]),A(correct,has('i meant','change it to','instead','correction'))),N(allnew),N(newtopic),N(s.count[8]),N(has('i had','i was','i did','i feel','we','happened','i thought','i found','i got','because','i have','he','she','i went','the other','i made','i m','i decided','it was')),O(correct,A(short,N(has('been','going','very','pretty','kind','really','nice','hard','good','fine','great','okay')))))
            update=A(regular,O(A(direct,present(value)),amend))
            value=E(amend,replacement[:len(old)],value)
            record(update,old,value)
        else: update=addname
        setflags.append(update)
        newflags.append(wanted)
        oldvals.append(value)
    recalls=graph.first(c,newflags)
    lastset=graph.first(c,setflags)
    hold(O(*setflags,*newflags),lastattribute,c.pick(O(*newflags),recalls,lastset))
    requested=O(*newflags)
    oldkey=g.choose([(flag,v[0]) for flag,v in zip(recalls,specs)])
    oldanswer=g.choose([(flag,v[1]) for flag,v in zip(recalls,specs)])
    newkey=g.choose([(flag,v[0]) for flag,v in zip(lastset,specs)])
    newvalue=g.choose(list(zip(lastset,oldvals)))
    updated=O(*setflags)
    # Discourse center and suspended topic. A turn can explicitly pop back
    # to a subject even when its name is absent. Keep open-class names
    # separately from the structured lexicon.
    # Named objects and their predicates bind to a cross-turn referent.
    obj=keep(16)
    obj_person=keep(1)
    description=field(8)
    verb=keep(16)
    labelname=s.after('called/named','my invention is','i invented','i created','my idea is','i made up',n=1,exclude='a an the')[0]
    definition=A(regular,has('is','means'),N(has('implies','then','than')),N(live(s.petkind)),N(updated),N(beg('this/that/there/it/he/she/my/the/a/an/every/all/i/you/what/who')),live(s.cue0),N(has('than','in','inside','of','with','not')))
    petref=O(setpet,A(present(specs[1][1]),beg('she/he/it/they','his/her/its')))
    naming=A(regular,N(addname),live(labelname),N(O(setpet,addname)),N(has('my name','my friend')),N(match(labelname,'the','a','an','to','for','my','me','you','us','it','him','her','them','this','that')))
    arbitrary=A(regular,explicit,live(s.cues[0]),N(live(s.domain)),N(switch))
    object_new=O(naming,setpet,setflags[7],definition,arbitrary)
    hold(object_new,obj_person,[setflags[7]])
    reference=c.pick(naming,labelname,c.pick(setpet,petvalue,c.pick(setflags[7],friend[0],c.pick(arbitrary,s.cues[0],s.cue0))))
    hold(object_new,obj,reference)
    object_now=c.pick(object_new,reference,obj)
    agentref=O(A(beg('it/its/this/that'),N(obj_person[0])),beg('he/she/his/her/they'),A(live(obj),c.same(first,obj)))
    pred=s.after('is/are/can/has/have/means/likes/loves/lives/does/plays/works',n=8)
    relation_key=s.last('is','are','can','has','have','means','likes','loves','lives','does','plays','works')
    pred=[perspective_shift(w) for w in pred]
    relates=A(regular,live(object_now),O(agentref,definition),N(naming),N(pain),present(pred),live(relation_key))
    hold(O(relates,object_new),verb,c.pick(relates,relation_key,Z))
    record(O(relates,object_new),description,E(relates,pred,slots(8)))
    focusref=A(live(obj),O(has('he/she/him/her/them/they'),A(has('it/its'),N(obj_person[0])),c.same(s.cues[0],obj)))
    objectquestion=A(O(question,asking),focusref,O(has('what/who/where/which','remember','tell me'),beg('does')))
    center=keep(12)
    earlier=keep(12)
    anchor=field(4)
    prior_anchor=field(4)
    step=keep(6)
    prior_move=keep(4)
    action=keep(16)

    newreason=s.after('because/since',n=4)
    previous_utterance=field(WORDS)
    record(1,previous_utterance,s.words)
    named=O(live(s.domain),live(s.cues[0]))

    personalq=O(namequestion,petquestion,askplace,askage,askcolor,askfood,goalq,askfriend,askwork)
    unbound=O(N(present(anchor)),initial)
    greeting_only=A(greeting,N(live(s.domain)),N(live(s.cues[0])))
    keepfocus=O(reciprocal,personalq,asking,social,thanks,goodbye,negative,upbeat,yes,uncertainty,A(more,N(explicit)),A(tiny,no))
    hold_subject=A(N(explicit),O(agentref,beg('sounds/seems','that sounds','that seems'),A(pgoal,N(liking)),A(pchoice,O(tiny,yes,no)),has('any ideas','some ideas')))
    active_domain=A(live(s.domain),N(O(personalq,social,asking,hold_subject)),O(explicit,N(A(more,N(explicit))),unbound))
    explicit_alt=A(live(s.cues[0]),N(live(s.domain)),O(explicit,liking,planning,beg('i made','i have','i invented','i created','i found','i discovered','do you know','have you heard','imagine')))
    resume=A(back,N(named),present(prior_anchor))
    replace=A(N(addname),N(resume),O(active_domain,A(explicit_alt,N(asking),N(hold_subject),N(reciprocal)),A(unbound,named,N(keepfocus)),
                                     A(switch,named,N(asking))))
    recent=c.pick(active_domain,s.domain,[0]*12)
    changed=A(replace,O(N(c.same(recent,center)),N(live(center))))
    novelty=O(changed,resume)
    focus=c.pick(resume,earlier,c.pick(replace,recent,center))
    isknown=live(focus)
    # Compact unknown-phrase pointer, preserving order of the final four
    # informative words. Lexical cue and canonical topic remain independent.
    # Left-pack open phrases by thermometer length.
    opaque=g.choose([(A(live(s.cues[i]),N(live(s.cues[i+1])) if i<3 else 1),list(reversed(s.cues[:i+1]))) for i in range(4)])
    rawanchor=E(naming,labelname,E(definition,s.cue0,E(active_domain,s.keyword,opaque)))
    newanchor=E(resume,prior_anchor,E(replace,rawanchor,anchor))
    hold(novelty,earlier,center)
    record(novelty,prior_anchor,anchor)
    save(center,focus)
    record(1,anchor,newanchor)

    hold(live(s.cues[0]),action,s.cues[0])

    engaged=O(present(newanchor),isknown)
    first_stage=O(novelty,N(live(step)))
    stages=[first_stage]+[A(N(first_stage),b) for b in step[1:]]
    stages[0]=O(stages[0],A(N(first_stage),step[0]))
    save(step,c.pick(engaged,stages[-1:]+stages[:-1],step))
    indicators=[c.match(focus,j+1) for j in range(len(domains()))]
    def semantic(index):
        return g.choose([(f,row[index]) for row,f in zip(domains(),indicators)])
    label,left,right,cause,effect,trial,observation,hypothesis=[semantic(i) for i in range(1,9)]
    observation_line=P(E(alt,'one thing about','a detail about'),label,'is that',observation,'.')
    imagine=P(E(alt,'what if','imagine'),hypothesis,E(alt,'?','.'))
    topic=E(isknown,label,E(present(newanchor),newanchor,'that'))
    previous=E(present(anchor),anchor,'this')
    thisword=E(live(s.cues[0]),s.cues[0],topic)
    detail=E(A(live(s.cues[0]),N(c.same(s.cues[0],newanchor[0]))),s.cues[0],topic)
    freshcue=A(live(s.cues[0]),N(c.same(s.cues[0],action)),N(c.same(s.cues[0],newanchor[0])))
    # One recent project or interest can be brought up when context is thin.
    goalmem=specs[6][1]
    interest=specs[10][1]
    from_user=E(present(interest),interest,E(present(goalmem),goalmem,previous))
    gsubject=E(setflags[6],goal,goalmem)
    hasgoal=O(setflags[6],present(goalmem))
    # Compose a response in layers. The same propositions can be asserted,
    # questioned, contrasted or connected to an experiment.
    # Rotate the kind of contribution separately from the word choice.
    # The immediately preceding proposition is inhibited on a follow-up.
    used_observation,used_cause,used_trial,used_scenario=prior_move
    connector=rot(cycle,'sometimes','in practice,','one possibility is that','often,','in some cases,','for example,')
    relation=rot(cycle,'can lead to','can mean','can lead to','can result in')
    proposition=P(connector,cause,relation,effect,'.')
    experiment=P(rot(cycle,'you could','one way to explore it is to','as an experiment, you could','it might be worth trying to'),trial,'.')
    contrast=P(rot(cycle,'which interests you more,','what matters more to you,','which would you pick,','which would you rather explore,'),left,'or',right,'?')
    compare=P(E(alt,'there are two sides to','two things stand out about'),topic,':',left,'and',right,'.')
    agreeleft=O(beg('the first','first','former','option one'),A(pchoice,has('first/former')))
    agreeright=O(beg('the second','second','latter','option two'),A(pchoice,has('second/latter')))
    selected=E(agreeright,right,E(agreeleft,left,E(freshcue,s.cues[0],E(alt,left,right))))
    opening=rot(cycle,'hi','hey','hello','hey there')
    namepart=E(known_user,P(',','^',user))
    salutation=P(opening,namepart,'!')
    ask_day=rot(cycle,'how is your day going ?','how has your day been ?','what have you been up to ?','how are things going today ?')
    openask=rot(cycle,'what is on your mind ?','what would you like to explore ?','what have you been thinking about lately ?','what are you curious about today ?')
    # Precision readout for the existing compiled circuits. The hard
    # decision and fallback stay inside the graph, including both vetoes.
    precision=A(O(*(live(token) for token in base)),N(c.same(base[0],t.code('unknown'))))
    failure=c.same(base[0],t.code('error'))
    mathlike=O(has('+','*','/','=','%','<','>'),A(live(s.numeral),O(beg('calculate/compute/evaluate/solve/next','what is','is','how many','sort/median/rotate/min/max/range/sum/count'),has('plus/minus/times/divided','-'))))
    command=O(mathlike,beg('sort/rotate/median/reverse/count/palindrome/pluralize/singularize/active/passive/negate/correct/statement/question/subject/patient/agent/verb/future/past/present/solve/calculate/compute/evaluate'))
    precise=A(precision,O(N(failure),command),N(requested),N(recall_request),N(social),N(reciprocal),N(addname),N(asking))
    import quantities,choices,spatial,clockmath,reactions,scope,stacks,navigation,algebra
    import letters,bindings,ranking
    import layout,civiltime,measure,associations
    import logic8
    c.xp={}
    def extra(name,func,*args):
        mark=c.params()
        func(*args)
        c.xp[name]=c.params()-mark
        print(name,c.xp[name],flush=True)
    import xlogic
    if not getattr(c,'share_control',False):
        import discourse9,deduce9
        if not getattr(c,'preflight',False):
            import strings9
            extra('strings9',strings9.add,c,t,s,g)
        extra('discourse9',discourse9.add,c,t,s,g)
        extra('deduce9',deduce9.add,c,t,s,g)
    extra('xlogic',xlogic.add,c,t,s,g)
    extra('logic',logic8.add,c,t,s,g)
    associations.add(c,t,s,g)
    civiltime.add(c,t,s,g)
    layout.add(c,t,s,g)
    measure.add(c,t,s,g)
    ranking.add(c,t,s,g)
    bindings.assignments(c,t,s,g)
    import words8
    words8.ordering(c,t,s,g)
    letters.add(c,t,s,g)
    stacks.add(c,t,s,g)
    scope.add(c,t,s,g)
    navigation.add(c,t,s,g)
    clockmath.add(c,t,s,g)
    spatial.add(c,t,s,g)
    quantities.add(c,t,s,g,algebra.add(c,t,s,g))
    import companion8
    extra("people",companion8.people,c,t,s,g)
    words8.add(c,t,s,g)
    graph_answer=act(precise,base)
    if hasattr(c,'graph_reasoning'):
        import witness
        witness.line(c,A(graph_answer,c.graph_valid,O(*c.graph_reasoning[0])),c.graph_reasoning)
    import notebook
    notebook.add(c,t,s,g)
    extra("companion",companion8.add,c,t,s,g,locals())
    # Handled graph facts, calculations and notebook requests keep priority.
    import enrich6
    enrich6.add(c,t,s,g)
    choices.add(c,t,s,g,question)
    reason_record=reactions.cause(c,t,s,g,locals())
    import discourse
    discourse.add(c,t,s,g,locals())
    # Recover references before lexical associations can redirect the topic.
    act(A(O(objectquestion,A(asking,live(obj),c.same(s.cues[0],obj))),live(verb),N(personalq),N(has('its name','it called'))),'^',obj,verb,description,'.')
    act(A(regular,has('is taller/shorter/faster/slower/heavier/lighter/older/younger','is inside/in','implies','is located','connects to'),N(personalq),N(updated),N(negative),N(has('we/i/my/our'))),
        E(alt,'got it.','okay.'),E(has('implies'),'i can use that rule.',E(has('in/inside'),P('i','\'','ll remember that location.'),P('i','\'','ll keep that relationship in mind.'))))
    act(A(question,live(obj),O(has('project','invention','creation'),A(has('its name'),N(live(animal)))),has('called/name/named','remember','my project')), 'you called it',obj,'.')
    aboutme=A(question,O(has('about me','you remember me','what do you remember'),beg('who am i')))
    act(A(aboutme,O(known_user,present(interest),present(goalmem),present(specs[2][1]),present(specs[1][1])),N(namequestion)),
        E(known_user,P('you','\'','re','^',user,'.')),
        E(present(interest),P('you like',interest,'.')),E(present(specs[2][1]),P('your favorite color is',specs[2][1],'.')),
        E(present(specs[1][1]),P('your',pettype,'is called','^',specs[1][1],'.')),E(present(goalmem),P('you wanted to',goalmem,'.')))
    act(A(question,has('we talking about','our topic','our subject','topic were we','we discussing','what was i talking about'),present(anchor)),
        'we were talking about',previous,'.')
    act(A(has('listen','vent'),O(has('just','need','want','can you listen','could you listen'),pemotion)),E(alt,'go ahead','okay'),namepart,'.','i','\'','ll listen.')
    logical_statement=A(regular,has('if','every','all','implies','no'),has('is/are/then/implies/can'),N(has('i/my/we/you/friends/family','today','tonight')))
    act(logical_statement,'i will keep that rule in mind.')
    act(A(question,live(verb),live(obj),beg('why/how'),has('he/she/it/they'),N(asking)),
        'you mentioned that','^',obj,verb,description,'.','i do not know the cause yet.',E(petref,'when does it usually happen ?','what changes just before it happens ?'))
    act(A(switch,N(live(s.cues[0]))),'sure',namepart,'.',rot(cycle,'would you rather explore space or invent a game ?','what else has been on your mind ?','what would you like to talk about instead ?'))

    # Proposition grammar for personal memory. Attributes select agreement,
    # viewpoint and a predicate. The bound value can be a never-seen phrase.
    askverb=g.choose([(recalls[0],'you asked me to call you'),(recalls[1],P('your',pettype,'is called')),
        (recalls[2],'your favorite color is'),(recalls[3],'your favorite food is'),
        (recalls[4],'you told me about living in'),(recalls[5],'you said you were'),
        (recalls[6],'your goal was to'),(recalls[7],'you mentioned'),(recalls[8],'you mentioned'),
        (recalls[9],'you dislike'),(recalls[10],'you like')])
    known_response=P(askverb,E(O(recalls[0],recalls[1],recalls[4],recalls[7]),'^'),oldanswer,E(recalls[5],'years old'),'.')
    act(A(requested,present(oldanswer)),known_response)
    act(A(petquestion,live(animal),N(has('name/named/called'))),'you mentioned a',animal,'.')
    needname=act(A(requested,recalls[0]),'i don','\'','t know',oldkey,'yet.', 'what should i call you ?')
    act(requested,'i don','\'','t have',oldkey,'yet.',E(live(s.cues[0]),P('what should i remember about',s.cues[0],'?'),openask))
    # Quoted episodic projection, gated by content overlap or last-turn deixis.
    lastq=O(has('last thing','last message','just say','just tell','last time','just said','before this','last said','just ask'))
    reread=O(recall_request,A(question,beg('what about','what was','did i','what did i','what do you remember'),has('before/earlier/last/mention/mentioned/say/said/tell/told/remember')))
    query_recall=E(A(present(recall),N(lastq)),recall,previous_utterance)
    act(A(reread,present(previous_utterance),O(lastq,present(recall),N(live(s.cues[0])))),
        E(alt,'you said','you told me'),':','“',query_recall,'”','.')
    act(A(reread,present(recall)), 'you mentioned',':','“',recall,'”','.')
    act(reread,'i can','\'','t place',thisword,'yet.', 'what would you like me to know about it ?')
    act(goodbye,E(alt,'take care','see you later'),namepart,'.',E(engaged,P('we can pick up',topic,'another time.')))
    # A self-description is assembled from the system identity and current
    # capability rather than pretending to have a personal history.
    selfname=O(has('your name','who are you','what are you','who made you','who built you'),beg('introduce yourself'))
    ability=has('talk to me','what can you do','can you talk','can we chat','can we talk','can you chat','what do you do')
    me=E(alt,'i am','you can call me')
    identity_device=has('are you a robot','are you real','are you alive','are you an ai','are you a human','are you human','are you sentient')
    identity=t.code(MODEL_NAME.lower())
    act(identity_device,'i','\'','m',identity,', a local chat program.',E(engaged,P('we can keep talking about',topic,'.'),openask))
    act(A(selfname,N(has('doing/thinking/working'))),me,identity,'.',E(engaged,P('we were talking about',topic,'.'),P('i can follow a topic, remember details and work through ideas.')),openask)
    act(A(ability,N(explicit)),E(greeting,salutation),'we can talk through',E(engaged,topic,'an idea'),', compare options or follow a story.',openask)
    act(A(conversational,N(named),N(switch)),E(greeting,salutation),'we can try a new topic.',openask)
    # Salutation, a state assertion, then a conversational handoff.
    daymove=act(A(social,N(explicit)),E(greeting,salutation),'i','\'','m ready to chat',E(engaged,P('about',topic)),'.',ask_day)
    namemove=act(addname,E(O(correct,corrected_name),'got it,',E(greeting,'hi,','nice to meet you,')),'^',who,
                 E(O(correct,corrected_name),'.','!'),E(O(correct,corrected_name),P('i','\'','ll use','^',who,'from now on.'),E(engaged,P('what got you interested in',topic,'?'),ask_day)))
    greetmove=act(A(greeting,O(greeting_only,tiny),N(live(s.domain))),salutation,E(engaged,P('want to keep talking about',topic,'or try something new ?'),E(alt,ask_day,openask)))
    act(A(thanks,N(explicit),N(planning),short),'you','\'','re welcome',namepart,'!')
    # Acknowledgments and targeted follow-up questions share role phrases.
    update=act(A(updated,O(change,correct,has('now'),A(setflags[1],present(specs[1][1])))),E(alt,'got it.','thanks for correcting me.'),
               E(setflags[1],P('your',pettype,'is called'),P('for',newkey,', i','\'','ll remember')),newvalue,'.')
    petmove=act(setflags[1],petvalue,'is',E(alt,'a fun','a great'),'name for a',pettype,'.',
                E(alt,P('what is','^',petvalue,'like ?'),P('how did you pick the name','^',petvalue,'?')))
    attrmove=act(O(setflags[2],setflags[3]),'so',newkey,'is',newvalue,'.',
                 E(setflags[2],P('where do you most like seeing',newvalue,'?'),P('what makes',newvalue,'your first pick ?')))
    homemove=act(setflags[4],newvalue,',',E(alt,'got it.','i see.'),'what do you like most about living there ?')
    agemove=act(setflags[5],E(alt,'okay,','got it,'),'you','\'','re',newvalue,'.',openask)
    friendmove=act(setflags[7],'so',newvalue,'is',E(has('brother/sister'),'in your family','your friend'),'.','what do you two like to do together ?')
    rolemove=act(setflags[8],'what got you interested in',newvalue,'?')
    firstlabel=keep(16)
    secondlabel=keep(16)
    another=O(has('other','second','another'),A(live(firstlabel),has('also','next')))
    recordlabel=A(regular,live(labelname),has('called/named'),N(has('my name','i am called')),N(match(labelname,'it','that','them','him','her','me','you','a','the','my','and','us')))
    hold(A(recordlabel,N(another)),firstlabel,labelname)
    hold(recordlabel,secondlabel,c.pick(another,labelname,Z))
    act(A(question,has('called/named/name'),has('first/second/other'),live(firstlabel),O(has('first'),live(secondlabel))),
        'you called the',E(has('first'),'first','second'),'one','^',c.pick(has('first'),firstlabel,secondlabel),'.')
    act(A(recordlabel,has('other/second'),live(firstlabel)),'so the first is','^',firstlabel,'and the second is','^',labelname,'.')
    act(A(recordlabel,has('one/first'),live(animal)),P('what is','^',labelname,'like ?'))
    act(A(regular,live(s.petkind),has('i have','we have','i own','i got','we got','i adopted'),N(setpet),N(naming),N(negative)),
        E(has('two/three/four/five/pets/dogs/cats'),P('what are their names ?'),P('what is your',pettype,'like ?')))
    act(naming,'so you call it','^',labelname,'.', E(isknown,P('what do you want people to notice first about','^',labelname,'?'),P('how would you describe it to someone who has never seen it ?')))
    # Narrative attention. A completed noun phrase is a much stronger
    # candidate for a reference than an isolated content word. The end
    # boundary and closed class exclusions apply to all open vocabularies.
    family='sister brother mother father mom mum dad cousin aunt uncle nephew niece grandma grandpa grandfather grandmother friend buddy classmate neighbor neighbour teacher coach teammate roommate partner boss coworker parents friends family grandparents'.split()
    article='a an the my our your her his their its'.split()
    stop="""is was were am are be being been has had have having will could can should would might must may did does do don didn doesn won isn aren wasn won i you he she it they we me him them us who which whose when where why how what in at as to of for after before onto into by while through with from under down up near about behind out over off around between on without inside outside during since than like but or also and just then now too though so because today tomorrow yesterday tonight last lately still very all too already even really totally kinda pretty quite sorta always never finally yet sometimes again instead actually recently probably literally there here lol haha lmao tbh btw keeps keep go goes get got look looks put says say said told went took came left started finished bought let wants wanted started made makes making decided found seemed seems started gave asked helped showed saw called named feels felt sounds went laughed looked started moved joined loved likes loves tried started stopped turned used brought sent went ate think thinks went supposed enough ever first only other every one time day lot couple some two few more part rest most best end kind sort bit little much""".split()
    # Restrict the right edge, allowing common modifiers inside a span.
    head_block='this that these those next extra same new different favorite favourite whole big best last first small good bad long weird old nice fun other very little real only own end some one half bunch kind sort part few bit lot more most thing way side day back time other place what stuff something'.split()
    delimiters=set(stop+article+'this that these those right wrong here there yesterday lately please again away outside back better worse once seems seem stayed around now where everywhere instead again sometimes enjoys starts sees moved saw jumped felt fell cried yelled wasn isn that these stopped talks slept kinda ever next down then always broke sitting holding wanting trying suddenly doing behind waiting walking listening keeps needed needs got finished loves took goes likes asked really getting arrived took together absolutely'.split())
    delimiters-=set('last first only other one day time best little'.split())
    with c.phase('read'):
        d=t.is_(*article)
        lexical=A(t.word,N(t.is_(*sorted(delimiters))))
        next_break=O(N(t.nextword),graph.lex(c,t,t.nextid,sorted(delimiters)))
        active=c.reg(3)
        c.set(active,[d,A(lexical,active[0]),A(lexical,active[1])])
        # The shift bank keeps at most three content words per phrase.
        ended=A(lexical,next_break,O(*active),N(t.is_(*head_block)))
        span=c.reg(4*16)
        alts=[]
        for length,mask in enumerate(active,1):
            det=s.history[length-1]
            det=c.pick(graph.lex(c,t,det,['my','our']),t.code('your'),
                c.pick(graph.lex(c,t,det,['a','an']),t.code('the'),det))
            alts.append((mask,flatten([det]+list(reversed(s.history[:length-1]))+[t.id]+slots(3-length))))
        candidate=c.select(alts,4*16)
        c.set(span,c.pick(ended,candidate,span))
        head=c.reg(16)
        c.set(head,c.pick(ended,t.id,head))
        companion=c.reg(16)
        c.set(companion,c.pick(A(t.is_(*family),graph.lex(c,t,s.history[0],['my','our','best'])),t.id,companion))
    noun=chunks(span)
    concrete=live(head)
    person=live(companion)
    lastnoun=field(4)
    lasthead=keep(16)
    same_item=A(live(lasthead),O(*(c.same(lasthead,w) for w in s.cues)))
    # Detect a speaker's activity and transitions. Persistent stance
    # bits carry affect and the type of event across a fragment.
    continuing,had_issue,had_goal,had_laugh,had_creation,had_other,quiet=keep(7)
    oldperson=keep(16)
    reference_back=beg('it/that/this/they/he/she/its/his/her/their/then/also/and/but/now/so/apparently/turns')
    other=O(person,A(had_other,beg('he/she/they/him/her/his/their/them')))
    partner=c.pick(person,companion,oldperson)
    anecdote=has('i/we/our/my/us/me/mine/they/she/he/him/her/them','there was','there is','there s','yesterday/today/tonight/lately/recently','just got','used to','turns out','ended up','found','took','went','happened','ever since')
    humorous=has('lol/lmao/haha/funny/joke/hilarious/laughed/laughing/weird/silly/ridiculous/goofy/absurd/laugh/funniest/awkward','made me smile','can t stop laughing')
    creative=has('write/wrote/writing/drawing/drew/painted/painting/paint/building/built/created/creating/designed/designing/making/crafted/invented/imagining/imagine/invent/imagined/fictional/story/character/characters/sketching/sketch/song/novel/poem/comic/artwork/idea','made a/an/the/some')
    imagine_world=has('imagine/imagining/imagined/invented/fictional/dreamed/dreamt','what if','would be','could be','if you could','i wish','in my story','in my world')
    past=has('tried/went/got/did/was/were/had/saw/started/took/drew/came/made/won/found/didn/gave/showed/learned/learnt/ran/heard/sat/ended/brought/decided/kept/spent/yesterday/built/bought/missed/wrote/created/invented/designed/painted/dropped/visited/stayed/flew/forgot/remembered/played')
    twist=has('but/except/however/instead/actually/though/suddenly/apparently/unexpectedly/surprised/surprise/strange','turns out','ended up','didn t expect','plot twist','out of nowhere','for some reason','at first')
    delight=has('excited/glad/delighted/happy/beautiful/lovely/gorgeous/pleased/enjoyed/amazing/perfect/wonderful/loved/cute/sweet/adorable/awesome/great/relieved/fun/best','made my day')
    mixed=O(A(O(negative,worry,delight,win),has('but/although/weird/mixed/bittersweet')),has('mixed feelings','at the same time','part of me','happy and sad','not sure how to feel'))
    nostalgic=has('miss/missing/remember/memories/nostalgic/nostalgia/childhood/reminds/reminded','used to','when i was','when we were','years ago','back then','long time ago','grew up')
    trying=has('tried/trying/learning/practicing/practising/started/retrying','first time','my first','took up','getting into','gave it','never done','never tried')
    discovery=has('found/discovered/realized/realised/noticed/learned/learnt/saw/spotted/heard','came across','ran into','figured out','found out','stumbled on')
    future=has('tomorrow/soon/planning/might/hoping/considering/maybe/thinking/plan','next week','next month','next year','going to','i want to','i hope','i wonder','i was thinking','we want to','i should')
    dislike_request=has('no advice','just listen','just listening','just vent','just sharing','no questions','don t ask','stop asking','just telling','keep it short')
    quiet_now=O(dislike_request,A(quiet,N(question),N(explicit),N(switch),N(has('ask me','go ahead','your turn'))))
    reactions.add(c,t,s,g,locals(),reason_record)
    open_narrative=A(regular,N(A(uncertainty,short)),N(A(live(obj),has('deadline','hours','minutes','days','weeks'))),N(explicit),N(asking),N(reciprocal),N(social),N(goodbye),
        N(more),N(bored),N(has('help/advice/tips/suggest','tell me','let s talk','lets talk','talk about','any ideas','let s try')),
        N(A(O(pchoice,pguess),O(short,agreeleft,agreeright))),N(A(short,O(no,yes))),N(A(liking,N(twist),N(past),N(continuing))),
        N(A(pgoal,has('only/without/budget/limit/deadline'))),
        O(A(s.count[3],O(anecdote,continuing,creative,past,twist,humorous,trying,future,concrete)),A(s.count[1],O(negative,delight,win,discovery)),dislike_request))
    remember=A(open_narrative,concrete,N(match(head,*family)))
    record(remember,lastnoun,noun)
    hold(remember,lasthead,head)
    hold(A(open_narrative,person),oldperson,companion)
    save([continuing,had_issue,had_goal,had_laugh,had_creation,had_other,quiet],
         [open_narrative,A(open_narrative,negative),A(open_narrative,future),A(open_narrative,humorous),
          A(open_narrative,creative),A(open_narrative,other),quiet_now])
    callback=A(continuing,live(lasthead),O(same_item,A(reference_back,N(concrete),N(humorous))))
    referent=E(concrete,noun,E(callback,lastnoun,'that'))
    known_item=O(concrete,callback)
    # Joint conditions for personal news, setbacks, transitions and
    # responses to the previous speaker act. No answer is looked up.
    def tell(condition,*parts): return act(A(open_narrative,condition),*parts)
    def ask(*parts): return E(N(quiet_now),P(*parts,'?'))
    def split(*choices): return rot(cycle,*choices)
    next_event=split('what happened next','how did that turn out','what happened after that','how did it go from there','what came of it')
    reaction=E(other,P('how did your',partner,'react'),split('how did you react','what was going through your mind','how did that feel'))
    detail_q=E(known_item,P('what stood out about',referent),P('what stood out to you'))
    # Selective mirroring in the second person, with the original sentence
    # boundary and articles preserved. Only use on brief complete clauses.
    reflectable=A(beg('i/we'),N(has('you/your','but/and/or','m/ve/ll/d/re/s/t','lol/haha')),s.count[3],N(s.count[10]))
    reflected=[perspective_shift(x) for x in s.plain[:10]]
    subject=E(O(concrete,callback),P('with',referent))
    tell(quiet_now,E(negative,'that sounds like a lot.',E(delight,'that sounds lovely.',E(known_item,P('i hear you about',referent,'.'),split('go on.','i see.','take your time.','i understand.')))))
    tell(A(uncertainty,N(future),N(negative)),E(known_item,P('it sounds like you are still making up your mind about',referent,'.'),'it is okay to leave that open.'),ask('what feels uncertain'))
    tell(A(has('missed/forgot/failed/dropped/broke','a mess','went wrong','bad luck','messed up','stopped working','fell apart','didn t work'),N(humorous),N(negative)),
         E(continuing,'oh no.','that sounds frustrating.'),ask(E(past,E(continuing,'did you find a way around it','what did you do next'),P('what happened',subject))))
    tell(mixed,split('both feelings make sense together.','it sounds like there are two sides to that.'),
         ask(E(future,'which part are you thinking about most','which feeling is stronger right now')))
    tell(negative,E(worry,'that sounds stressful',E(weary,'that sounds exhausting',E(frustration,'that sounds frustrating','that sounds tough'))),namepart,'.',
         E(had_issue,'that is a lot to deal with at once.',ask(E(weary,'was it one big thing or did it all add up',E(worry,'what part worries you most',P('what happened',subject))))))
    tell(A(had_issue,O(win,delight,twist)),P('that sounds like a change after a rough moment.'),ask('what made the difference'))
    tell(A(had_issue,N(humorous)),E(known_item,P('so',referent,'was part of it.'),'i see.'),ask('how are you feeling about it now'))
    tell(A(win,N(uncertainty)),E(trying,'getting there on a first try is a big deal',E(had_goal,'you followed through','you did it')),namepart,'!',
         ask(E(trying,'what would you do differently the next time',E(known_item,P('what are you most proud of',subject),'what was the moment you knew it worked'))))
    tell(nostalgic,E(known_item,P('there','\'','s a memory tied to',referent,'.'),'some memories come back all at once.'),
         ask(E(other,P('what do you remember most about that time with your',partner),E(past,'what part can you still picture','what do you miss most about it'))))
    tell(humorous,E(had_laugh,'it keeps getting better.',E(known_item,P('i can picture',referent,'now.'),E(twist,'that took a turn.','that sounds like quite a scene.'))),
         ask(E(other,reaction,E(past,'did you manage to keep a straight face',E(continuing,'was that the funniest part','what happened')))))
    tell(A(discovery,N(creative)),E(concrete,P(noun,'!',E(alt,'what caught your attention first ?','was that what you expected to find ?')),
         P(E(twist,'that sounds unexpected.','oh,'),ask(E(twist,'what did you expect instead','how did you come across that')))))
    tell(A(imagine_world,N(creative)),E(known_item,P('i can picture',referent,'.'),'that opens up a lot of possibilities.'),ask('what would be different in that world'))
    tell(A(creative,O(imagine_world,future,N(past))),E(known_item,P('i can imagine',referent,'.'),P('i like the idea of exploring that.')),
         E(had_creation,ask('what would change if you took that idea even further'),ask(E(imagine_world,'what is one rule of that world','what do you picture when it is finished'))))
    tell(A(trying,N(future)),E(known_item,E(has('tried'),P('what did you think of',referent,'?'),E(continuing,P('how is it going',subject,'?'),P('how did you get started',subject,'?'))),ask(E(past,'how did it feel to give it a try','what got you interested'))),
         E(had_goal,'you have already taken the first step.'))
    tell(A(twist,continuing),E(known_item,P('i wasn','\'','t expecting the part about',referent,'.'),'that changes things.'),
         ask(E(past,'did it turn out better than you expected',E(uncertainty,'what are you leaning toward now','how do you feel about that now'))))
    tell(A(creative,N(delight)),E(known_item,P('i can picture',referent,'.'),P('that sounds like a project.')),
         ask(split('which part did you most enjoy making','how close is it to what you first pictured','what was the hardest part to get right')))
    tell(A(other,has('idea/ideas/plan/plans/thinks/suggested/suggests/wants')),ask('what does your',partner,'have in mind'))
    tell(A(continuing,planning,live(lasthead),has('it/that/them/this'),N(has('advice/help/ideas'))),
         E(concrete,P('how do you picture',lastnoun,'fitting in with',noun,'?'),P('what would be the next step for',lastnoun,'?')))
    tell(A(continuing,beg('it/this/that'),present(pred),live(lasthead),N(creative),N(same_item),N(negative)),
         'so',lastnoun,relation_key,pred,'.',ask(E(alt,'what do you like most about it','is that how you pictured it')))
    tell(A(future,uncertainty),E(known_item,P('what gives you pause about',referent,'?'),ask('what are you torn between')))
    tell(A(future,N(planning)),E(reflectable,P('so',reflected,'.'),E(other,P('is your',partner,'in on the plan ?'),'that could be worth trying.')),
         E(O(reflectable,N(other)),ask(E(had_goal,'what would make it worth doing','what part appeals to you most'))))
    tell(A(delight,N(liking)),E(known_item,P('sounds like',referent,'made an impression.'),P('that sounds like a good moment',namepart,'.')),
         ask(E(other,reaction,E(continuing,'do you think you will do it again','what was the best part'))))
    tell(A(other,N(planning)),E(alt,P('what did your',partner,'think',E(A(concrete,N(c.same(head,partner))),P('about',noun)),'?'),P('how did that go with your',partner,'?')))
    tell(A(had_creation,concrete,N(planning)),E(alt,P('how does',noun,'fit into the bigger picture ?'),P('was',noun,'part of the original idea ?')))
    tell(A(live(obj),agentref,relates,N(negative)),P('so','^',obj,relation_key,pred,'.'),ask(E(alt,'what would that look like','what else should i know')))
    tell(A(continuing,callback,N(past),N(planning),N(liking),N(dislike)),E(same_item,P('what else stands out about',referent,'?'),P('is that what you expected',subject,'?')))
    tell(A(past,N(planning)),E(reflectable,P('so',reflected,'.'),E(twist,'that sounds unexpected.',E(known_item,P('i can picture',referent,'.'),E(continuing,'i see.','go on.')))),
         ask(E(continuing,E(alt,reaction,next_event),E(known_item,detail_q,next_event))))
    tell(A(greeting,N(continuing)),salutation,ask(E(known_item,detail_q,ask_day[:-1])))
    tell(A(continuing,N(planning),N(dislike),N(liking)),E(known_item,E(same_item,P('back to',referent,'.'),P('that adds some detail.')),E(alt,'i see.','go on.')),
         ask(E(alt,E(known_item,detail_q,reaction),next_event)))
    tell(A(N(planning),N(liking),N(dislike)),E(reflectable,P('so',reflected,'.'),E(known_item,P('tell me more about',referent,'.'),'go on.')),
         E(O(reflectable,N(known_item)),ask(E(alt,'how did that come up','what got you thinking about that'))))
    act(A(relates,N(negative)),E(alt,'so','if i understand you,'),'^',object_now,relation_key,pred,'.',
        E(petref,E(match(relation_key,'is','are'),P('what is a good example ?'),P('does','^',object_now,'do that often ?')),E(alt,P('how does that work ?'),P('what does that change for','^',object_now,'?'))))
    act(A(regular,agentref,live(obj),N(negative),N(relates),N(liking),N(planning)),E(alt,P('what else do you notice about','^',obj,'?'),P('what happened next with','^',obj,'?')))
    # Affect selection overlays the active subject and the user's words.
    negprefix=E(worry,'that sounds stressful',E(weary,'that sounds exhausting',E(frustration,'that sounds frustrating','that sounds really tough')))
    stresskey=E(A(live(s.cues[0]),N(match(s.cues[0],*EMOTIONS))),s.cues[0],E(live(s.cues[1]),s.cues[1],previous))
    comfort=rot(cycle,'do you want to talk it through','would it help to unpack it','would you like to tell me more')
    negmove=act(A(negative,N(A(question,command))),negprefix,namepart,'.',
        E(A(planning,isknown),P('one small thing to try is to',trial,'.'),
          E(A(live(s.cues[1]),N(weary)),P('what was the hardest part',E(has('school/exam/test/homework'),P('about',E(has('exam/test'),'the'),stresskey)),'?'),
            E(weary,P('would you rather keep this light or talk about what wore you out ?'),P(comfort,'?')))))
    act(A(pemotion,O(yes,no,uncertainty),short),E(no,P('that','\'','s okay.', 'we can talk about something lighter.'),P('take your time.', 'what happened first ?')))
    act(A(pemotion,N(negative),N(explicit),N(planning),N(asking),N(upbeat)),
        E(A(live(s.cues[0]),N(tiny)),P('it sounds like',thisword,'is part of what happened.'),P('i','\'','m listening.')),
        E(alt,'what would make things a little easier right now ?','what happened after that ?'))
    celebratemove=act(A(win,N(question)),E(alt,'nice work','that sounds like a win'),namepart,'!',
                      E(hasgoal,P('how did it go with your plan to',gsubject,'?'),P('what was the moment you knew it had worked ?')))
    dayanswer=act(A(pday,O(upbeat,A(tiny,yes)),N(live(s.domain))),E(alt,'glad to hear it','that sounds good'),namepart,'!',E(alt,'what made today stand out ?','what was the best part of your day ?'))
    boredmove=act(O(bored,A(switch,N(explicit),N(live(s.cues[0])))),'let','\'','s try something different.',
             E(isknown,P('here','\'','s a challenge for',topic,':',trial,'.'),rot(cycle,'would you rather invent a game or plan a trip to another planet ?','if you could give an everyday object a new job, what would you pick ?','what could you build out of three objects in the room ?')))
    act(A(regular,has('deadline','hours','minutes','days','weeks'),live(obj),N(hasgoal)),P('for','^',obj,', i','\'','d separate what has to work from what can wait.'),'what would count as a finished first version ?')
    # Compare the user's two alternatives on one explicit criterion.
    aopt=s.cues[1]
    bopt=s.cues[0]
    option_pair=field(2)
    alternatives=A(has('or/vs/versus','between'),live(aopt),N(c.same(aopt,bopt)),N(has('either way')))
    record(alternatives,option_pair,[aopt,bopt])
    comparing=act(alternatives,P('between',aopt,'and',bopt,','),
                E(isknown,P('which fits your priorities better,',left,'or',right,'?'),
                   P('i','\'','d compare what you gain and what you give up.', 'what matters most to you ?')))
    decided=act(A(pguess,present(option_pair),N(explicit)),E(O(agreeleft,agreeright),P('so you','\'','re leaning toward',E(agreeright,option_pair[1],option_pair[0]),'.','what tipped the balance ?'),
             P('if',thisword,'comes first,','which option gives you more of it,',option_pair[0],'or',option_pair[1],'?')))
    dislike_move=act(dislike,'what is it about',E(setflags[9],oldvals[9],topic),'that doesn','\'','t work for you ?')
    # A goal and a constraint can arrive on different turns. A proposal
    # combines the goal, an estimated consequence, and a small trial.
    constraint=has('only','limited','budget','deadline','without','can t','cant','cannot','but','problem','challenge','expensive','cheap','instead','hours','minutes','days')
    goalaction=act(A(constraint,hasgoal,N(explicit),N(reciprocal)),
        'given that limit,', 'what','\'','s the smallest way to',gsubject,'?',
        P('i','\'','d keep one essential part and leave the rest for later.'))
    goalmove=act(A(planning,N(reciprocal),O(hasgoal,engaged),N(A(used_trial,N(novelty),N(setflags[6])))),E(hasgoal,P('you want to',gsubject,'.'),P('for',topic,',')),
        E(isknown,P(experiment,E(alt,P('what would you change first ?'),P('would that fit your idea ?'))),
          P('i','\'','d start with a version you could test in a day.', 'what would it need to do first ?')))
    goalmore=act(A(pgoal,engaged,N(explicit),N(novelty),N(question),N(reasons)),
        E(freshcue,P('so',thisword,'matters for your plan.'),'that narrows it down.'),
        E(isknown,proposition,P('how would you know if the first version worked ?')))
    # Dialogue control operates over semantic features instead of a table
    # indexed by a user question. Earlier choices gate future continuations.
    act(A(isknown,planning,used_trial,N(novelty)),P('another angle on',topic,':',imagine),'what could you make out of that idea ?')
    preference=act(A(reciprocal,isknown,N(planning)),
        'for',topic,', i',
        '\'','d explore',E(alt,left,right),'first.',E(alt,P(observation,'.'),proposition),E(alt,'what do you think ?'))
    act(A(N(isknown),beg('why/how'),live(obj),live(verb),focusref),
        'we know that',obj,verb,description,'.','what could we change to test why that happens ?')
    act(A(reciprocal,N(isknown)),E(engaged,P('i','\'','d start by asking what makes',topic,'different from other things you like.'),
        P('i don','\'','t have personal experiences,','but i can help you think through an idea.',openask)))
    reasonmove=act(A(reasons,present(newreason)),E(alt,'so','it sounds like'),newreason,'is part of the reason.',
                   E(isknown,P(proposition),P('would you feel the same about',previous,'without that ?')))
    act(A(regular,yes,popen,N(isknown),live(obj)),P('what would be the easiest way to show me how','^',obj,'works ?'))
    reactchoice=act(A(isknown,pchoice,O(agreeleft,agreeright,yes,no,uncertainty,A(short,N(question),N(more))),N(explicit),N(novelty)),
        E(no,P('neither of those fits ?','what would you put first for',topic,'?'),
          E(uncertainty,P('we could try both sides of',topic,'.',experiment),
            P(E(has('both'),P('both sides of',topic,'can matter.'),P('let','\'','s focus on',selected,'.')),E(alt,proposition,P(observation,'.'))))))
    act(A(ptrial,yes,short,N(novelty),isknown),'then try it with one change at a time.', 'what happens to',effect,'when you vary',cause,'?')
    act(A(engaged,no,short,N(explicit),N(novelty)),E(alt,'fair enough.','okay.'),'what would you change about',topic,'?')
    act(A(uncertainty,engaged,isknown),'we could start small with',topic,'.',experiment)
    act(A(isknown,has('surprise me','fun fact','something unexpected','something interesting')),P('here','\'','s a thought about',topic,':',imagine))
    act(A(isknown,has('what if','imagine'),N(explicit)),P('for',topic,', i','\'','d start with',left,'.','how would that change if',hypothesis,'?'))
    explain=act(A(isknown,beg('why'),N(novelty)),E(used_cause,P('one reason is that',observation,'.'),P(cause,'can lead to',effect,'.')),E(used_trial,imagine,experiment))
    example=act(A(isknown,has('example','instance','show me'),N(novelty)),E(used_trial,P('take',topic,'.',imagine),experiment))
    moremove=act(A(isknown,O(more,A(yes,short)),N(novelty)),
                 E(A(N(used_observation),O(stages[1],stages[4],used_scenario)),observation_line,
                    E(A(N(used_trial),O(stages[2],stages[5],used_observation)),P('for',topic,',',experiment),P(imagine,'how would that affect',left,'?'))))
    pivot=act(A(resume,engaged),'back to',topic,'.',E(isknown,P(proposition,contrast),P('what should we pick up from last time ?')))
    act(A(switch,N(explicit),N(engaged)),E(alt,'sure.','okay.'),openask)
    # New subjects admit several closely related moves. A preference
    # selects a comparison. An explicit request gets an observation first.
    enthuse=act(A(isknown,O(liking,upbeat),N(reciprocal)),
        E(liking,P('what draws you to',E(A(setflags[10],present(likes),N(has('and'))),likes,topic),',',left,'or',right,'?'),
                  P('what do you like most about',topic,'?')))
    introduction=act(A(isknown,O(novelty,explicit,initial),N(liking)),
        E(greeting,salutation),E(back,P('back to',topic,'.',proposition),observation_line),contrast)
    perspective=act(A(isknown,O(stages[1],stages[4],freshcue),N(uncertainty)),
        E(A(freshcue,N(question)),P('how does',detail,'fit into',topic,'?'),P('what about',left,'?')),
        E(alt,proposition,experiment))
    experimentmove=act(A(isknown,O(stages[2],stages[5])),P('one way to explore',topic,':',trial,'.'),
                   E(alt,P('would you try that ?'),P('what result would surprise you ?')))
    knownmove=act(isknown,compare,E(alt,imagine,proposition))
    # Open vocabulary. Use the speaker's nouns and prior discourse center
    # as copy vectors. No unsupported facts are asserted about a new word.
    coined=naming
    act(A(engaged,uncertainty),'we can take',topic,'one piece at a time.', 'what is the part you are sure about ?')
    act(A(engaged,upbeat),E(alt,'that sounds great','glad you enjoyed it'),namepart,'!', 'what stood out to you about',topic,'?')
    act(A(engaged,liking),'you like',E(present(likes),likes,topic),'.',
        E(alt,P('what got you into it ?'),P('what keeps you coming back to it ?')))
    act(A(engaged,more,N(explicit),N(novelty)),
        E(alt,P('i','\'','m still getting a sense of',topic,'.','could you give me an example ?'),
              P('for',topic,',','i','\'','d look at what changes and what stays the same.', 'which part are you thinking of ?')))
    unknownmove=act(A(engaged,O(novelty,explicit,unbound)),
        E(greeting,salutation),
        E(question,P('i','\'','m not sure about',topic,'yet.'),
                   P('you mentioned',topic,'.')),
        rot(cycle,'what would you like me to know about it ?','what makes it interesting to you ?','what is it like ?','how did that come up ?'))
    connect=act(A(engaged,freshcue,N(tiny)),E(alt,P('where does',thisword,'come in with',topic,'?'),
        P('so there','\'','s a connection between',topic,'and',thisword,'.','how does that work ?')))
    act(A(engaged,O(short,yes)),E(yes,'okay.',E(alt,'i see.','go on.')),E(alt,P('what happened next with',topic,'?'),
                              P('what is the part of',topic,'you find most interesting ?')))
    act(engaged,E(alt,P('what would change if',topic,'worked differently ?'),
                           P('could you walk me through one example of',topic,'?')))
    act(A(upbeat,short),'glad to hear that',namepart,'!',openask)
    act(A(uncertainty,N(engaged)),'we can start anywhere.',E(alt,'what was the last thing that made you curious ?','would you like a creative idea or a puzzle ?'))
    act(A(initial,N(named)),salutation,openask)
    act(1,E(yes,'okay.',E(no,'fair enough.',E(alt,'i see.','all right.'))),
        E(O(present(interest),present(goalmem)),P('should we pick up where we left off with',from_user,'?'),openask))
    save(prior_move,[O(introduction,A(moremove,O(stages[1],stages[4])),A(explain,used_cause),A(reactchoice,N(alt))),
                     O(A(reactchoice,alt),A(preference,N(alt)),A(explain,N(used_cause)),A(perspective,alt),pivot),
                     O(goalmove,experimentmove,A(moremove,O(stages[2],stages[5])),A(explain,N(used_trial)),A(example,N(used_trial))),
                     O(A(moremove,O(stages[0],stages[3])),A(explain,used_trial),A(knownmove,alt))])
    save(pending,[O(daymove,namemove,greetmove),O(petmove,attrmove,homemove,friendmove,rolemove),
                  O(introduction,A(enthuse,liking),pivot),
                  O(experimentmove,A(moremove,O(stages[2],stages[5]))),
                  negmove,O(goalmove,goalaction),needname,O(coined,unknownmove,connect),comparing])
    return g.compile()



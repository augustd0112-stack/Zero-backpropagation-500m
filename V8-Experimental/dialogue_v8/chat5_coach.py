"""Goal, obstacle and duration fields controlling a three-stage plan decoder."""
import graph, witness
from build import decimal

# domain, tool, entry, focus, check, repair, exercise, signal
SKILLS = [
 ('speech/presentation/present/presenting/speaking/debate/pitch/interview', 'speaking', 
  'write the one point you want people to remember','practice the opening and one example aloud','try it without notes','keep a card with just three cue words and pause to look at it if you lose your place','tell me your opening line as if i were in the audience','can someone repeat the point after listening once'),
 ('lines/audition/acting/rehearsal/script/stage','rehearsal',
  'read the line before yours','cover your lines and respond to each cue','perform the passage without looking','pair each line with a movement and repeat that pair slowly','say the first line aloud and then type what comes next','can you start from a cue halfway through'),
 ('piano/keyboard/guitar/drums/violin/song/music/instrument/ukulele/saxophone/cello','music practice',
  'play one familiar phrase slowly','loop the hardest two bars at an even pace','play through once without stopping','practice the transition one note at a time before bringing the tempo back up','tap the rhythm of a difficult phrase and tell me where the beat gets uneven','can you keep a steady beat through the transition'),
 ('language/languages/french/german/spanish/japanese/korean/italian/russian/vocabulary/english/mandarin','language practice',
  'choose three expressions for one situation','say them aloud in a short pretend conversation','try to recall them without looking','keep the same sentence and change just one word each time','tell me how you would introduce yourself using one of the phrases','can you use a phrase in a different sentence'),
 ('essay/essays/paper/report/article','writing',
  'write your main point in one line','draft a paragraph with one example','read it aloud and cut a repetition','write down the example first and explain why it matters in plain words','send me the main claim as one sentence','does the example support your main point'),
 ('homework/test/tests/exams/exam/assignment/quiz/physics/chemistry/maths/math/biology/algebra/study/studying/revision/coursework','study',
  'choose one problem and list what you know','try solving it without notes','check each step against an example','mark the first step you cannot explain and compare just that step with a worked example','tell me the problem and the last step that made sense','can you explain the hardest step without looking'),
 ('coding/code/programming/program/software/app/website/python/javascript','programming',
  'choose one input and write the expected output','build the smallest version of that behavior','try a different input and compare','compare the actual and expected values after each step until you find the first difference','tell me one input and what you expect the program to do','does a new example work too'),
 ('drawing/sketching/sketch/draw/painting/paint/doodle/art/illustration','art practice',
  'choose one object and block in its shape','add just the largest areas of light and shadow','step back to check the balance','try the change on a small scrap before you change the original','describe the subject in three shapes','can you still recognize the subject from across the room'),
 ('write/writing/fiction/novel/chapter/poetry','writing',
  'choose one scene and one character','write what they want and what gets in the way','read it aloud and cut one extra detail','start in the middle of a conversation and fill in the setup when you know what happens','give me a character and one thing they desperately want','does the scene change anything for the character'),
 ('basketball/baseball/tennis/volleyball/soccer/sport/sports/football','practice',
  'pick one movement to work on','repeat it slowly and notice what changes','try it at a comfortable pace','take a break and ask a coach to watch one attempt','tell me the movement you want to improve','does it feel more consistent'),
 ('room/rooms/cleaning/organizing/organize/tidying/chores/mess/clutter','tidying',
  'choose a small surface','put away the items that already have a home','group the remaining items together','start with a single category like books or clothes','name the first three things you see that are out of place','is your chosen surface usable again'),
 ('robot/robotics/model/build/building/prototype/project/projects/design/invention/engineering','a project',
  'pick one function to test','try a simple version using what you have','record what worked and what changed','test each part on its own before trying the whole thing again','describe the one thing the finished version needs to do','did the test give you a clear result'),
 ('practice/practicing/practise/learn/learning/skill/task/deadline/work/tasks/procrastination/procrastinating','focused work',
  'choose one small result','work on that one thing without switching tasks','note the next step for later','make the first step small enough to finish in two minutes','tell me what you want to finish first','is there one result you can point to'),
]

def duration(c,t,s):
    """Time literal from a token or a cardinal phrase followed by a unit."""
    A,O,N=c.all,c.any,c.inv
    numbers=['zero','one','two','three','four','five','six','seven','eight','nine','ten','eleven','twelve','thirteen',
             'fourteen','fifteen','sixteen','seventeen','eighteen','nineteen']
    tens=['twenty','thirty','forty','fifty','sixty','seventy','eighty','ninety']
    with c.phase('read'):
        time=c.reg(9)
        tens_flags=[graph.lex(c,t,s.history[0],[w]) for w in tens]
        forms=[]
        for i,w in enumerate(numbers+tens):
            k=i if i<20 else 20+10*(i-20)
            bit=t.is_(w)
            mixed=A(O(*tens_flags),int(0<i<10))
            forms.append((A(bit,N(mixed)),c.const(k,9)))
            if 0<i<10:
                forms.extend((A(bit,b),c.const(i+20+10*j,9)) for j,b in enumerate(tens_flags))
        valid=A(t.number,N(O(*t.value[9:])))
        forms.extend([(valid,t.value[:9]),(t.is_('an','a'),c.const(1,9)),(t.is_('half'),c.const(30,9))])
        val=c.select(forms,9)
        c.set(time,val)
        minutes=c.reg(9)
        counted=A(t.is_('minute','minutes','min','mins'),O(*time))
        by_hour=[(c.match(time,i),c.const(i*60,9)) for i in range(1,7)]
        hour=A(t.is_('hour','hours','hr','hrs'),O(*(f for f,_ in by_hour)))
        c.set(minutes,c.pick(counted,time,c.pick(hour,c.pick(graph.lex(c,t,s.history[1],['half']),c.const(30,9),c.select(by_hour,9)),minutes)))
    return minutes

def add(d):
    c,t,s,g,v=d.c,d.t,d.s,d.g,d.v
    A,O,N=c.all,c.any,c.inv
    P,E=g.phrase,g.either
    has,beg=s.has,s.start
    choose=d.choose
    prior=c.state(len(SKILLS))
    prev=c.state(4)
    started,was_worried,was_plan,was_example=prev
    stage=has('school play','in a play','a role','the lead','my part','my lines','on stage','drama club')
    lit=[has(row[0]) for row in SKILLS]
    lit[1]=O(lit[1],stage)
    lit[4]=A(lit[4],N(has('no paper','no pencils','without paper','don t have paper','piece of paper')))
    lit[10]=A(lit[10],O(has('clean/cleaning/mess/organize/tidy/tidying/chores/clutter'),has('room is a mess')))
    lit[11]=A(lit[11],N(has('make a plan','make me a plan')))
    speaking=has('public speaking','in front of','in front of people')
    lit[0]=O(lit[0],speaking)
    now=graph.first(c,lit)
    minutes=duration(c,t,s)
    timed=O(*minutes)
    more=O(has('steps/plan/planning/routine/tips/practice/prepare/schedule/strategy/suggestions/exercise','where do i start','what first','what now','help me','how can i','how should i','how could i','where should i','break it down','break that','how do i start','what should i','how do i prepare','what can i do','what do i do','how to start','what would you','any advice','should i start','what do you suggest'),A(started,beg('what next','and then','and now','why','how','any tips')))
    failure=has('mess up','forget/forgetting/messing/stuck/trouble/struggling/struggle/frustrated/discouraged/difficulty/failing/hate/problems/ruined/confused','putting off','not sure how','keep getting','hard part','not working','give up','start over','can t figure','can t seem','i can t','i cant','don t know how','don t know where','no idea how','don t know if','what if i','having trouble','go blank','procrastinate/procrastinating')
    worry=O(v['worry'],has('pressure/anxiety/terrified/stressed/stressful/worrying/worry/uneasy/scared/overwhelmed','what if i','go blank'))
    repaired=has('better','managed','improved','succeeded','passed','i did it','worked out','it worked','it helped','much easier','thanks','thank you')
    doing=O(v['planning'],has('started/beginner/practicing/preparing/homework/deadline/tomorrow/soon','i want to learn','love to learn','i have a','due on','trying to','i have to','i m learning','i need to','i started','got picked','i finished','i finally finished','i just finished','finally finished','start learning'))
    example=has('practice now','practice with','practice together','can we practice','try it now','give me an exercise','test me','give me a challenge','give me a prompt','let s practice')
    together=has('i/my/me/we/our/us','you help','help with','any advice','any tips')
    continuing=O(more,example,timed,failure,worry,repaired,d.related,d.short,d.refine,has('tomorrow/later/next/today','only have','i only','i have','not enough','i just','don t have'))
    switch=O(v['switch'],v['back'],has('unrelated','forget that','different subject','different question','change of subject','talk about','something else'))
    active=A(started,N(switch),continuing)
    # A generic request to make a plan must not displace a more precise skill.
    retain=A(active,O(N(O(*lit[:-2])),A(N(doing),lit[11]),has('break it','break that','make a plan','make me','for that','for it')))
    skill=c.pick(retain,prior,now)
    eligible=A(N(g.previous),N(d.silent),N(v['addname']),N(v['command']),N(A(v['asking'],d.question)),N(v['requested']),N(v['namequestion']),
               N(has('whose','your','implies','who did','how much','how many','every','true or false','who is','what is','what are','translate','what does','gift','song lyrics','recipe','shopping','movie','how old','birthday','thank you note','email/message/letter/apologize/cancel/invite','write a story','tell a story','tell me a','write a poem','a name for','name my','should i say','write me','help me write','can you write','any ideas for','for dinner','how do i tell','what do i tell','going to say','what should i say','ask my','to tell my')),
               O(*skill),O(active,A(O(doing,more,example,worry,failure),O(together,timed,beg('help','plan','give me','how','any','make me')))))
    c.write(prior,[A(eligible,x) for x in skill])
    opening,task,check,repair,exercise,signal=[g.choose([(m,row[j]) for m,row in zip(skill,SKILLS)]) for j in range(2,8)]
    duration_slot=c.state(9)
    limit=c.pick(timed,minutes,c.pick(active,duration_slot,[0]*9))
    c.write(duration_slot,c.pick(eligible,limit,[0]*9))
    # Split into two quarter-hour fractions and a central remainder, in whole
    # minutes, with invariant 2*floor(t/4)+(t-2*floor(t/4)) = t.
    quarter=limit[2:]+[0,0]
    carry=0
    half=[]
    for a,b in zip(limit[:2]+[0]*7,[0]+quarter[:-1]):
        half.append(c.xor(c.xor(a,b),carry))
        carry=c.ge(2,a,b,carry)
    valid_duration=O(*quarter)
    def minute(x):
        digits=decimal(c,t,x,0)[-3:]
        return P(digits,E(c.match(x,1),'minute','minutes'))
    qa=minute(quarter)
    qb=minute(half)
    anxious=O(worry,A(was_worried,active,N(repaired)))
    plan=A(eligible,O(example,A(active,more),A(more,together,N(worry)),A(timed,O(active,doing)),A(doing,failure,N(worry)),A(doing,more,N(worry)),A(doing,has('learning','practice','studying','new to','free time','get better','improve'))))
    c.write(prev,[eligible,A(eligible,anxious),plan,A(eligible,example)])
    # Each response below is composed from the same skill record, including
    # after context-only follow-ups with no repeated subject.
    g.act(A(eligible,active,was_example,has('again','another one','next exercise','one more')),task,'.',signal,'?')
    g.act(A(eligible,example),exercise,'.')
    g.act(A(eligible,active,repaired,N(more),N(failure)),E(v['win'],'you did it !','glad it helped.'),d.ask('what made the difference'))
    g.act(A(eligible,worry,O(v['win'],v['upbeat'],has('excited/happy/glad/proud'))),
          "it's possible to be excited and nervous about the same thing.",d.ask('what are you most excited about'))
    g.act(A(eligible,active,failure,N(timed),O(was_plan,was_worried,has('what if','should i','how do i','hate','start over'))),
          E(anxious,"it's okay to pause."),repair,'.')
    g.act(A(eligible,worry,N(more),N(timed)),E(skill[0],"speaking in front of people can feel like a lot.",'that sounds like a lot of pressure.'),
          E(failure,P(repair,'.'),d.ask('which part are you most worried about')))
    g.act(A(eligible,active,was_plan,has('why','how come','is that enough')), 'the idea is to test one specific thing.',signal,'?')
    g.act(A(eligible,active,was_plan,has('tomorrow','next time','the next day','next day','the day after','day two','once i finish')),
          'start by trying the same thing from memory.',signal,'?',E(N(d.concise),'if so, change one detail and try again.'))
    g.act(A(eligible,active,was_plan,has('shorter','simplify','one thing','one step','just the first','smaller','easier')),opening,'.')
    g.act(A(eligible,active,was_plan,has('more detail','break that','break it','steps','step by step','explain','how exactly','what first')),
         'start here.',opening,'. then',task,'.',signal,'?')
    g.act(A(plan,O(*limit),N(valid_duration)), 'for now,',opening,'.')
    timing=g.act(A(plan,valid_duration),qa,'to start.',opening,'. then take',qb,'to',task,'. use the last',qa,'to',check,'.')
    witness.line(c,timing,'Time available in minutes',limit+[0])
    witness.line(c,timing,'Start, focus, review in minutes',quarter+[0],'+',half+[0],'+',quarter+[0],'=',limit+[0])
    g.act(A(plan,N(valid_duration)),E(anxious,'take it one part at a time.'),opening,'. then',task,'. finally,',check,'.')
    g.act(A(eligible,failure),repair,'.')


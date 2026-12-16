"""Compile comparisons with a changing priority into a small working memory."""
import graph

# Each axis specifies a preferred property, evidence in the reverse direction,
# and expressions of a preference. Comparatives alone never set a goal.
AXES=[
 ('cost','cheap cheaper cheapest inexpensive affordable budget cheaper','expensive pricier costly pricy overpriced','price cost budget money affordability inexpensive cheap cheaper cheapest affordable saving'),
 ('speed','fast faster fastest quick quicker quickest speedy','slow slower slowest','speed time fastest faster quick soon hurry quicker performance'),
 ('quiet','quiet quieter quietest silent peaceful calm','loud louder noisy noisier','noise silence peace calm quiet quieter quietest'),
 ('weight','light lighter lightest portable','heavy heavier heaviest bulky','portability portable lighter lightest weight'),
 ('comfort','comfortable comfier comfy softer','uncomfortable stiff harder','comfort comfortable comfy softer'),
 ('reliability','reliable dependable robust consistent','unreliable inconsistent','reliability dependable reliable consistency'),
 ('distance','near nearer closest closer nearby','far farther further farthest','distance nearer closest closer nearby'),
 ('space','roomy roomier spacious bigger larger biggest largest','smaller tiny cramped','space size room capacity bigger largest larger'),
 ('simplicity','easy easier easiest simpler simple straightforward','hard difficult harder complicated complex','ease easier easiest simplicity simpler simple'),
 ('durability','durable stronger strongest sturdy tougher','fragile weaker flimsy','durability stronger sturdy toughness'),
 ('brightness','bright brighter brightest sunny','dark darker dim dimmer','brightness light brighter daylight sunshine'),
 ('fun','fun exciting interesting funnier exciting','boring dull tedious','fun excitement exciting entertainment'),
 ('warmth','warm warmer warmest cozy','cold colder chilly','warmth warm warmer cozy'),
 ('flexibility','flexible adaptable adjustable','rigid fixed inflexible','flexibility flexible adaptable'),
 ('battery life','efficient lasting','inefficient','battery efficiency efficient'),
]

def add(c,t,s,g,question):
    A,O,N=c.all,c.any,c.inv
    has,beg=s.has,s.start
    P,E,act=g.phrase,g.either,g.act
    live=lambda w:O(*w)
    z=[0]*16
    axes=len(AXES)
    # Each update stores an argument, polarity and the exact predicate
    # spoken by the user. Another comparison can supply a counterparty.
    h=s.history
    with c.phase('read'):
        is_link=graph.lex(c,t,h[0],['is','was','seems','feels','looks','runs','sounds','are','costs'])
        special=graph.lex(c,t,h[0],['more','less','much','way','pretty','really','slightly','very','so','too','bit','rather','little'])
        subj=c.pick(special,h[2],h[1])
        linked=O(is_link,A(special,graph.lex(c,t,h[1],['is','was','seems','feels','runs','sounds','are','looks'])))
        valid=A(live(subj),linked,N(graph.lex(c,t,subj,"which what that it this one who how where every problem there mine he she they when not if and or than".split())))
        props=[]
        for i,(_,pos,neg,_) in enumerate(AXES):
            p,q=t.is_(*pos.split()),t.is_(*neg.split())
            prop=A(valid,O(p,q))
            reverse=c.xor(q,graph.lex(c,t,h[0],['less']))
            st=c.reg(50)
            rel=c.reg(1)
            c.set(rel,[prop])
            comp=c.bit()
            c.set(comp,A(rel[0],t.is_('than')))
            other=A(comp,t.word,N(t.is_('the','my','that','a','an','your','our')))
            new=[1,reverse]+subj+t.id+z
            c.set(st,c.pick(prop,new,c.pick(other,st[:34]+t.id,st)))
            props.append(st)
        # Keep the two sides of explicit single-token choices separately.
        left,right=c.reg(16),c.reg(16)
        pair=A(t.is_('or','vs','versus'),live(h[0]),t.nextword,
               N(graph.lex(c,t,h[0],['it','you','i','me','that','this','one','which','who','what','yes','no','more','do','should'])),
               N(graph.lex(c,t,t.nextid,'not should would the i you we do just maybe will can are is he she they my your how'.split())))
        c.set(left,c.pick(pair,h[0],left))
        c.set(right,c.pick(pair,t.nextid,right))
    reset=has('different topic','new choice','new question','forget that','forget everything','start over','new topic','switch topics')
    paired=A(live(left),N(c.same(left,right)))
    newprops=O(*(row[0] for row in props))
    option_a,option_b=c.state(16),c.state(16)
    mem=[c.state(50) for i in AXES]
    selected=c.state(16)
    axis=c.state(axes)
    prev_decision=c.state(1)[0]
    few=N(s.count[6])
    ask=O(beg('which','what should','what would','would you','should i','should we','do i','pick','decide','choose','help me','what do','what if','how about','what about'),
          has('recommend','pick/choose/prefer','choice','between','decide','rather','better','torn','versus/vs','option','decision','which one','best one','important','matters','matters more','priority','more important','care about','i need','i want','go with','save money','in a hurry'))
    # New options from a pair of assertions about different subjects.
    found=[r[0] for r in props]
    firstsub=c.select(zip(graph.first(c,found),[r[2:18] for r in props]))
    secondsub=c.select(zip(graph.first(c,[A(r[0],N(c.same(r[2:18],firstsub))) for r in props]),[r[2:18] for r in props]))
    bound=c.select(zip(graph.first(c,[live(r[34:]) for r in props]),[r[34:] for r in props]))
    zero=c.const(0,16)
    incoming=c.pick(paired,left,firstsub)
    counterpart=c.pick(paired,right,c.pick(live(secondsub),secondsub,bound))
    both=A(live(incoming),live(counterpart),N(c.same(incoming,counterpart)))
    newpair=A(both,N(O(c.same(option_a,incoming),c.same(option_b,incoming))))
    drop=O(reset,newpair)
    single=A(live(incoming),N(both),N(c.same(option_a,incoming)),N(c.same(option_b,incoming)))
    a=c.pick(both,incoming,c.pick(single,c.pick(live(option_a),option_a,incoming),option_a))
    b=c.pick(both,counterpart,c.pick(A(single,live(option_a)),incoming,option_b))
    for dest,w in [(option_a,a),(option_b,b)]:
        c.write(dest,c.pick(reset,z,w))
    good_pair=A(live(a),live(b),N(c.same(a,b)),N(reset))
    table=[]
    for old,row in zip(mem,props):
        entry=c.pick(row[0],row,c.pick(drop,[0]*50,old))
        c.write(old,entry)
        table.append(entry)
    # An explicit criterion only counts if it has a supported observation.
    # Negated evidence for one option can favor the other when comparing.
    flags=[]
    alternatives=[]
    for i,((name,pos,neg,cues),row) in enumerate(zip(AXES,table)):
        x,detail,other=row[2:18],row[18:34],row[34:]
        for_a,for_b=c.same(x,a),c.same(x,b)
        alternate=c.pick(for_a,b,a)
        usable=A(row[0],O(for_a,for_b),O(N(live(other)),c.same(other,alternate)))
        mention=has('/'.join(cues.split()))
        flags.append(A(usable,mention))
        alternatives.append((x,detail,c.pick(row[1],alternate,x),row[1],name))
    want=has('priority','more important','matters','care','priority is','important','prefer','budget','hurry','save','need','want','mostly','instead','matters most','really matters','looking for')
    # If both an adjective and a criterion occur, prefer the criterion
    # being evaluated to an adjective in a premise.
    focus=[A(f,has('/'.join([w for w in cues.split() if w not in pos.split()] or cues.split()))) for f,(_,pos,_,cues) in zip(flags,AXES)]
    choose=graph.first(c,[A(f,O(k,N(O(*focus)))) for f,k in zip(flags,focus)])
    evidence=c.select([(fire,x[0]) for fire,x in zip(choose,alternatives)])
    predicate=c.select([(fire,x[1]) for fire,x in zip(choose,alternatives)])
    result=c.select([(fire,x[2]) for fire,x in zip(choose,alternatives)])
    criterion=g.choose([(fire,x[4]) for fire,x in zip(choose,alternatives)])
    negated=O(*(A(fire,x[3]) for fire,x in zip(choose,alternatives)))
    requested=A(good_pair,live(result),O(ask,A(few,N(newprops),prev_decision)),N(has('who','how many','how much','where')))
    direct=A(question,has('which/what'),N(want),N(has('should','choose','pick','think','recommend','better')))
    fired=act(requested,E(direct,result,P('for',criterion,', i would lean toward',result,'.',
          E(negated,P('you described',evidence,'as',predicate,', which counts against it.'),P('you said',evidence,'was',predicate,'.')))))
    import witness
    witness.line(c,fired,'Selected criterion',criterion)
    witness.line(c,fired,'Recorded comparison',evidence,'→',predicate)
    c.write(selected,c.pick(fired,result,c.pick(drop,z,selected)))
    c.write(axis,c.pick(fired,choose,c.pick(drop,[0]*axes,axis)))
    was=g.choose([(f,opt[4]) for f,opt in zip(axis,alternatives)])
    why=A(prev_decision,live(selected),beg('why','how come','explain','what makes'),few,N(reset))
    info=c.select([(f,row[18:34]) for f,row in zip(axis,table)])
    owner=c.select([(f,row[2:18]) for f,row in zip(axis,table)])
    act(why,'you put',was,'first.',owner,'was the one you described as',info,', so i picked',selected,'.')
    acknowledged=act(A(good_pair,newprops,N(question),N(has('than','every','all','implies','if','because')),N(has('i','me','my','we'))),
        E(live(secondsub),P(firstsub,'and',secondsub,'have different strengths.'),P('that gives us a way to compare',a,'and',b,'.')),
        'what matters most to you ?')
    opened=act(A(paired,ask,N(has('taller/older/younger/shorter/faster/slower/bigger/larger/longer/stronger/heavier/hotter/lighter','who','what color','which is','which one is','route','path','true','possible','before','after','either','is it','does')),N(has('i like','i prefer','i love')),N(newprops)),
          'between',a,'and',b,', what would make one a better fit for you ?')
    c.write([prev_decision],[O(fired,acknowledged,opened,why)])


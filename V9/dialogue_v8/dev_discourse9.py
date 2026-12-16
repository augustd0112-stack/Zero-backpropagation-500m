"""Isolated development probes of compiled V9 relation gates."""
import sys
from pathlib import Path
import numpy as np

sys.path.insert(1,str(Path(__file__).resolve().parents[1]))
import chat_compile as cc
import chat_engine
import conversation
from v5_engine import Dialogue
import discourse9 as d9


def build():
    c = cc.TurnCircuit()
    t = cc.TurnToken(c)
    t.root = c.alloc(16)
    with c.phase('read'):
        scan = conversation.scan(c,t)
    with c.phase('last'):
        g = conversation.Grammar(c,t)
        start = c.params()
        d9.add(c,t,scan,g)
        print('Discourse coefficients',c.params()-start,flush=True)
        out = g.compile()
    d = c.pack(t,{},ticks=2)
    r,b,l = (d[k] for k in ('rows','blocks','links'))
    for idx,gate in c.guarded:
        b[idx,0] |= gate<<5
    lib = chat_engine._native()
    assert lib.validate(r.ctypes.data,len(r),b.ctypes.data,len(b),l.ctypes.data,len(l),c.size)
    assert c.guarded
    stream = Dialogue.__new__(Dialogue)
    stream.base = t.lex
    stream.meta = dict(ticks=2,characters=len(t.letters),morphology=16,turns=1)
    stream.data = dict(persist=np.array(c.keep),boundary=np.empty((0,2),int))
    tmp = np.empty(len(l),np.uint8)
    unguarded=b.copy()
    unguarded[:,0] &= 31
    def execute(b,turns):
        stream.reset()
        boundary={}
        for turn in turns:
            tape = stream.encode(turn)
            x = np.zeros(c.size,np.uint8)
            x[c.keep] = stream.prior
            for dst,src in c.boundary:x[dst]=boundary.get(dst,0)
            lib.runphase(x.ctypes.data,tape.ctypes.data,len(tape),tape.shape[1],r.ctypes.data,b.ctypes.data,
                         len(b),l.ctypes.data,len(l),2,tmp.ctypes.data,0,len(tape))
            stream.prior = x[c.keep]
            boundary={dst:x[src] for dst,src in c.boundary}
        ids = x[out] @ (1<<np.arange(16,dtype=np.int64))
        answer = ' '.join(stream.display[int(w)] for w in ids if w)
        return answer.lower(),bool(x[c.guarded[0][1]])
    def run(*turns):
        if '--parity' not in sys.argv:return execute(b,turns)
        first=execute(b,turns)
        second=execute(unguarded,turns)
        assert first==second,turns
        return first
    return run

def cases():
    yield 'city',['Runa lives in Lisbon.', 'Where does she live?'],'lisbon'
    yield 'relocation',['Mina lives in Doha. She moved to Lima.','Where does Mina live?'],'lima'
    yield 'correction',['Tara likes apricots.','Actually peaches.','What does she like?'],'peaches'
    yield 'old',['Tara likes apricots.','Actually she likes figs.','What did she like before?'],'apricots'
    yield 'parallel',['Fia likes mints. Tavi likes figs.','What does Fia like?', 'What about Tavi?'],'figs'
    yield 'opaque',['Oline speaks Lomu.', 'Who speaks Lomu?'],'oline'
    yield 'favorite',["Yuna's favorite color is green.","What is her favorite color?"],'green'
    yield 'attr',['Deni plays violin.', 'Does Deni play violin?'],'yes'
    yield 'negative',['Bea does not own a kayak.','Does Bea own a kayak?'],'no'
    yield 'role',['Lena is the mother of Rafi.','Who is Rafi\'s mother?'],'lena'
    yield 'child',["Essi's father is Omar.",'Who is Omar\'s child?'],'essi'
    yield 'directed',['Fia is the daughter of Zed.','Is Zed the parent of Fia?'],'yes'
    yield 'two steps',['Bela is the mother of Isa. Isa is the father of Mona.',"Who is Mona's grandmother?"],'bela'
    yield 'describe',['Bela is the mother of Isa. Isa is the father of Mona.',"How is Bela related to Mona?"],'grandmother'
    yield 'sib',['Rey is the mother of Noa. Rey is the mother of Ada.',"Who is Noa's sibling?"],'ada'
    yield 'cousin',['Ren is the father of Val. Ren is the father of Dot.','Dot is the mother of Jim. Val is the father of Lee.',"Who is Jim's cousin?"],'lee'
    yield 'niece',['Emily is the daughter of Roxy.', 'Roxy is the sister of Thomas.',"Who is Thomas's niece?"],'emily'
    yield 'aunt',['Jana is the sister of Tala. Tala is the mother of Mai.',"Who is Mai's aunt?"],'jana'
    yield 'inherit',['All zorps are sorps. All sorps like oats.','Ida is a zorp.','What does Ida like?'],'oats'
    yield 'inherit reverse',['All zorps are sorps. All sorps like oats.','Ida is a zorp.','Who likes oats?'],'ida'
    yield 'exception',['All zorps like beats. Mina is a zorp.','Mina does not like beats.', 'Does Mina like beats?'],'no'
    yield 'irrelevant',['Deni plays flute.','What is 16 plus 9?'],''
    yield 'unknown',['Kora is the daughter of Sal.',"Who is Kora's son?"],''
    yield 'negative-role',['Zara is not the sister of Mali.',"Who is Mali's sister?"],''
    yield 'uncertain',['Lou lives in York.','Does Jo live in York?'],''
    yield 'order',['Zoe is taller than Lex.','Is Zoe taller than Lex?'],''
    yield 'independent',['Tala plays cello.','Nina is a painter.','What does Nina play?'],''
    yield 'no-inverse',['Miki is a parent of Ida.','Is Ida a parent of Miki?'],''
    yield 'avoid',['Tell me about space.'],''
    yield 'speaker',["My sister is Tara.","Who is my sister?"],'tara'
    yield 'speaker inverse',["Tara is my sister.", "Who is my sister?"],'tara'
    yield 'speaker path',["My mother is Roz. Roz is the daughter of Vivian.", "Who is my grandparent?"],'vivian'
    yield 'overlap',["Suri is the mother of Maya. Suri is the mother of Jin.","Who is Maya's sibling?"],'jin'
    yield 'kin inverse explicit',["Nora is George's grandmother.","Who is Nora's grandchild?"],'george'
    yield 'joint',["Sara and Fred are siblings.","How is Fred related to Sara?"],'sibling'
    yield 'ability',["All otters can swim. Kit is an otter.",'Can Kit swim?'],'yes'
    yield 'ability inverse',["Every crane can fly. Quin is a crane.", "Who can fly?"],'quin'
    yield 'inventory',["All drins have shells. Anza is a drin.",'Who has shells?'],'anza'
    yield 'not replacing',["Ada lives in Paris. Ada does not live in Lima.",'Where does Ada live?'],'paris'
    yield 'downstream',["Una is a parent of Zoe. Zoe is a parent of Joy. Joy is a parent of Trin.",'Is Trin a descendant of Una?'],'yes'
    yield 'scope',["Jae is my sister.",'What do I like?'],''
    yield 'independent negative',["All ducks can swim. Wren is a duck. Wren cannot swim.",'Can Wren swim?'],'no'

    yield 'referent',['Fia plays cello. Fia lives in Lima.','Who plays cello?', 'Which city does she live in?'],'lima'
    yield 'kin referent',['Helen reads epics. Helen is the mother of Rosa.',"Who is Rosa's mother?", 'What does she read?'],'epics'
    yield 'novel',['Kyo fleems zava.','What does Kyo fleem?'],'zava'
    yield 'novel inverse',['Kyo fleems zava.','Who fleems zava?'],'kyo'
    yield 'novel inherited',['All sorps fleem tara. Kyo is a sorp.','What does Kyo fleem?'],'tara'
    yield 'repeated role',['Riz is the mother of Sal. Bea is the mother of Tim.',"Who is Sal's mother?",'What about Tim?'],'bea'
    yield 'location',['Cilla lives in Lima.',"Where is she?"],'lima'
    yield 'composition',['Uri is the grandparent of Orla. Orla is the father of Hiro.',"Is Uri an ancestor of Hiro?"],'yes'
    yield 'aunt chain',['Una is the aunt of Leigh. Theo is the son of Una.',"Who is Leigh's cousin?"],'theo'

def oracle_cases():
    """Generate a balanced tree and independently compute exact allowed paths.

    Zero support expects abstention, not a closed-world negative answer.
    No generated label or example is consumed by the network compiler.
    """
    from random import Random
    import itertools
    rng=Random(817390)
    names=['Nalori','Uril','Tova','Fenir','Lyrio','Varto','Heni']
    parent={i:(i-1)//2 for i in range(1,len(names))}
    def relatives(x):
        line=[]
        while x in parent:
            x=parent[x]
            line.append(x)
        return line
    for role in ('ancestor','descendant','parent','child','sibling','cousin','grandparent','grandchild'):
        rng.shuffle(names)
        statements=[]
        for child,p in parent.items():
            a,b=names[p],names[child]
            statements.append(rng.choice((f'{a} is the parent of {b}.',
                f'{b} is the child of {a}.',f"{a}'s child is {b}.",
                f"{b}'s parent is {a}.",f'{a} has a child named {b}.')))
        rng.shuffle(statements)
        for i,j in itertools.permutations(range(len(names)),2):
            a,b=relatives(i),relatives(j)
            truth={'ancestor':i in b,'descendant':j in a,'parent':i in b[:1],
                   'child':j in a[:1],'sibling':bool(a and b and a[0]==b[0]),
                   'cousin':len(a)>=2 and len(b)>=2 and a[1]==b[1] and a[0]!=b[0],
                   'grandparent':i in b[1:2],'grandchild':j in a[1:2]}[role]
            prompt=' '.join(statements)+f' Is {names[i]} the {role} of {names[j]}?'
            yield role,[prompt],'yes' if truth else ''
    # Exercise the maximum configured number of upward and downward hops.
    chain=['Kolo'+chr(97+i) for i in range(d9.DEPTH+1)]
    body=' '.join(f'{a} is a parent of {b}.' for a,b in zip(chain,chain[1:]))
    yield 'max up',[body,f'Is {chain[0]} an ancestor of {chain[-1]}?'],'yes'
    yield 'max down',[body,f'Is {chain[-1]} a descendant of {chain[0]}?'],'yes'
    species=['zavo'+chr(97+i)+'r' for i in range(d9.DEPTH)]
    body=' '.join(f'All {a}s are {b}s.' for a,b in zip(species,species[1:]))
    body+=f' Every {species[-1]} enjoys oats.'
    yield 'inheritance depth',[body,f'Myra is a {species[0]}.','What does Myra like?'],'oats'
    yield 'inverse depth',[body,f'Myra is a {species[0]}.','Who likes oats?'],'myra'

if __name__=='__main__':
    if '--small' in sys.argv:
        d9.NFACT=12
        d9.DEPTH=4
    run=build()
    checks=[cases]
    if '--oracle' in sys.argv:checks.append(oracle_cases)
    for suite in checks:
        n=ok=0
        for group,turns,want in suite():
            got,_=run(*turns)
            n+=1
            if got==want:ok+=1
            elif n-ok<=6:print(group,repr(got),'expected',repr(want),turns[-1][-90:])
        print(suite.__name__,ok,'/',n,flush=True)
        assert ok==n


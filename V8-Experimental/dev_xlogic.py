"""Exercise only the compiled order circuit, using the native token runtime."""
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0,str(Path(__file__).parent/'dialogue_v8'))
import chat_compile as cc
import chat_engine
import conversation
from v5_engine import Dialogue
import xlogic


def build():
    c = cc.TurnCircuit()
    t = cc.TurnToken(c)
    t.root = c.alloc(16)
    with c.phase('read'):
        scan = conversation.scan(c,t)
    with c.phase('last'):
        g = conversation.Grammar(c,t)
        start = c.params()
        xlogic.add(c,t,scan,g)
        print('Order coefficients',c.params()-start,flush=True)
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
    def run(*turns):
        stream.reset()
        for turn in turns:
            tape = stream.encode(turn)
            x = np.zeros(c.size,np.uint8)
            x[c.keep] = stream.prior
            lib.runphase(x.ctypes.data,tape.ctypes.data,len(tape),tape.shape[1],r.ctypes.data,b.ctypes.data,
                         len(b),l.ctypes.data,len(l),2,tmp.ctypes.data,0,len(tape))
            stream.prior = x[c.keep]
        ids = x[out] @ (1<<np.arange(16,dtype=np.int64))
        answer = ' '.join(stream.display[int(w)] for w in ids if w)
        return answer.lower(),bool(x[c.guarded[0][1]])
    return run


def tests():
    yield 'yes','Ula is wider than Paz. Paz is wider than Ro. Is Ro narrower than Ula?'
    yield 'no','Isak is quicker than Bea. Bea is quicker than Uma. Is Uma faster than Isak?'
    yield 'yes','Ivy is the same age as Rae. Rae is older than Miki. Is Ivy older than Miki?'
    yield 'no','Juno is equally fast as Fia. Is Juno faster than Fia?'
    yield 'yes','Sia is no weaker than Rio. Rio is stronger than Eli. Is Sia stronger than Eli?'
    yield 'unknown','Sia is no weaker than Rio. Is Sia stronger than Rio?'
    yield 'unknown','Sol is dimmer than Wyn. Vera is dimmer than Wyn. Is Vera brighter than Sol?'
    yield 'unknown','Ara is colder than Gio. Gio is slower than Ian. Is Ara colder than Ian?'
    yield 'no','Rin is at most as old as Min. Is Rin older than Min?'
    yield 'yes','A is ahead of B, B is ahead of C. Is C behind A?'
    yield 'yes','Evie is as fast as Cai. Cai is as fast as Miro. Is Evie as fast as Miro?'
    yield 'yes','Jae is less flexible than Yaz. Yaz is less flexible than Bo. Is Bo more flexible than Jae?'
    yield 'yes','A is fresher than B. B is fresher than C. Is A fresher than C?'
    yield 'yes','Birch is more expensive than Pine. Pine costs more than Yew. Is Yew cheaper than Birch?'
    yield 'yes','The red car is faster than the blue car. The blue car is faster than the white car. Is the white car slower than the red car?'
    yield 'yes','Kai is as loud as Suki. Suki is not as loud as Ven. Is Kai quieter than Ven?'
    yield 'yes','Axel precedes Vera. Zed follows Vera. Does Axel precede Zed?'
    yield 'yes','Jax is east of Teo. Teo is east of Kam. Is Kam west of Jax?'
    yield 'yes','X is not smaller than Y. Y is not smaller than X. Are X and Y the same size?'
    yield 'contradiction','Kit is louder than Opal. Opal is louder than Kit. Is Kit louder than Opal?'
    yield 'tim','Tim is thicker than Gus. Pat is thinner than Gus. Who is thickest?'
    yield 'pat','Tim is thicker than Gus. Pat is thinner than Gus. Who is thinnest?'
    yield 'gus','Tim is thicker than Gus. Pat is thinner than Gus. Which is thicker, Pat or Gus?'
    yield 'yes','Mia is stronger than Lou.','Lou is stronger than Tai.','Is Mia stronger than Tai?'
    yield 'no','A is larger than B.','Is A larger than B?','Is B larger than A?'
    yield '', 'Tell me about spring.'
    yield '', 'What is 13 plus 28?'
    yield '', 'Nigel is faster than Inez. How far did he run?'
    yield '', 'Quinn arrived before Dee. Did Quinn arrive immediately before Dee?'
    yield '', 'If Q is older than T, X is blue. Is Q older than T?'
    letters = ['M'+chr(97+j//26)+chr(97+j%26) for j in range(xlogic.EDGES+1)]
    chain = ' '.join(f'{u} is higher than {v}.' for u,v in zip(letters,letters[1:]))
    yield 'yes',chain+f' Is {letters[-1]} below {letters[0]}?'


def feasible_orders():
    """Independent finite-model oracle, with all ties and orderings allowed."""
    import random
    import itertools
    import operator
    rng = random.Random(6435732)
    names = ['Uri','Mei','Dru','Lex']
    assignments = list(itertools.product(range(4),repeat=4))
    edges = [('louder than',operator.gt),('no quieter than',operator.ge),
             ('as loud as',operator.eq),('quieter than',operator.lt),('not louder than',operator.le)]
    for _ in range(30):
        truth = rng.choice(assignments)
        constraints = []
        for j in range(5):
            a,b = rng.sample(range(4),2)
            label,pred = rng.choice([(l,p) for l,p in edges if p(truth[a],truth[b])])
            constraints.append((a,b,label,pred))
        facts = ' '.join(f'{names[a]} is {l} {names[b]}.' for a,b,l,_ in constraints)
        worlds = [s for s in assignments if all(p(s[a],s[b]) for a,b,_,p in constraints)]
        for a,b in itertools.permutations(range(4),2):
            label,pred = rng.choice(edges)
            options = {pred(x[a],x[b]) for x in worlds}
            answer = 'unknown' if len(options)==2 else ('yes' if True in options else 'no')
            yield answer,f'{facts} Is {names[a]} {label} {names[b]}?'


if __name__ == '__main__':
    oracle = '--oracle' in sys.argv
    # A six-constraint instance runs the same circuit on small graphs.
    if oracle:
        xlogic.EDGES = 6
    run = build()
    errors = 0
    for n,(expected,*turns) in enumerate(feasible_orders() if oracle else tests(),1):
        actual,active = run(*turns)
        if actual != expected or active != bool(expected):
            errors += 1
            print('Failure',n,actual,active,expected,turns[-1][:130])
    print(n-errors,'/',n)
    assert errors == 0

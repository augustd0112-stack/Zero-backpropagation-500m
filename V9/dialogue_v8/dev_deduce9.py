"""Exercise compiled event deduction in isolation on self-authored probes."""
import sys
from pathlib import Path
from statistics import median
from time import perf_counter_ns
import numpy as np

sys.path.insert(1,str(Path(__file__).resolve().parents[1]))
import chat_compile as cc
import chat_engine
import conversation
from v5_engine import Dialogue
import deduce9


def build():
    c = cc.TurnCircuit()
    t = cc.TurnToken(c)
    t.root = c.alloc(16)
    with c.phase('read'):
        scan = conversation.scan(c,t)
    with c.phase('last'):
        g = conversation.Grammar(c,t)
        start,span,neurons,synapses = c.params(),c.size,c.nneur,c.nsyn
        deduce9.add(c,t,scan,g)
        count = c.params()-start
        print('Deduction coefficients',count,'activation bytes',c.size-span,
              'synapses',c.nsyn-synapses,'biases',c.nneur-neurons,
              'register links',count-(c.nsyn-synapses)-(c.nneur-neurons),flush=True)
        out = g.compile()
    d = c.pack(t,{},ticks=2)
    r,b,l = (d[k] for k in ('rows','blocks','links'))
    def parameters(start,end):
        count = 0
        while start<end:
            k = int(r[start+2])
            terms = k if k>=0 else (-k-1)//4
            start += 3+terms*2
            count += terms+1
        assert start==end
        return count
    costs = [parameters(*map(int,b[idx,1:])) for idx,_ in c.guarded]
    print('Guarded coefficients',costs,'always active',count-sum(costs))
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
    dense = d['blocks'].copy()
    dense[:,0] &= 31
    def run(*turns,unguarded=False,profile=None):
        blocks = dense if unguarded else b
        stream.reset()
        for turn in turns:
            tape = stream.encode(turn)
            x = np.zeros(c.size,np.uint8)
            x[c.keep] = stream.prior
            begin = perf_counter_ns()
            lib.runphase(x.ctypes.data,tape.ctypes.data,len(tape),tape.shape[1],r.ctypes.data,blocks.ctypes.data,
                         len(b),l.ctypes.data,len(l),2,tmp.ctypes.data,0,len(tape))
            if profile is not None:
                profile.append((perf_counter_ns()-begin)/1e6)
            stream.prior = x[c.keep]
        ids = x[out] @ (1<<np.arange(16,dtype=np.int64))
        answer = ' '.join(stream.display[int(w)] for w in ids if w)
        return answer.lower(),[int(x[wire]) for _,wire in c.guarded]
    return run



def probes():
    yield 'yes', 'If Kala rests, then Omi reads. Kala rests. Does Omi read?'
    yield 'no', 'If Kala rests, then Omi reads. Omi does not read. Does Kala rest?'
    yield 'unknown', 'If Kala rests, then Omi reads. Omi reads. Does Kala rest?'
    yield 'unknown', 'If Kala rests, then Omi reads. Kala does not rest. Does Omi read?'
    yield 'yes', 'If the river rises, then the road closes. If the road closes, the bus stops. The river rises. Will the bus stop?'
    yield 'yes', 'If it rains, the field is muddy. It rains. Is the field muddy?'
    yield 'yes', 'If Neve sings, she smiles. Neve sings. Does Neve smile?'
    yield 'no', 'The lamp lights only if the switch is on. The switch is not on. Does the lamp light?'
    yield 'yes', 'The lamp lights if the switch is on. The switch is on. Does the lamp light?'
    yield 'yes', 'Unless the bell rings, we wait. The bell does not ring. Do we wait?'
    yield 'yes', 'A implies B. B implies C. A. Is C true?'
    yield 'yes', 'A implies B. B implies C. If A, is C true?'
    yield 'unknown', 'A implies B. B implies C. If C, is A true?'
    yield 'yes', 'A iff B. B. Is A true?'
    yield 'yes', 'If A and B then C. A. B. Is C true?'
    yield 'no', 'If A and B then C. A. C is false. Is B true?'
    yield 'yes', 'If A or B then C. B. Is C true?'
    yield 'yes', 'If A or B then C. A. Is C true?'
    yield 'yes', 'If A then B and C. A. Is C true?'
    yield 'yes', 'If A then B and C. A. Is B true?'
    yield 'yes', 'If A then B or C. A. B is false. Is C true?'
    yield 'yes', 'A or B. A implies C. B implies C. Is C true?'
    yield 'yes', 'P or Q. P or R. R implies S. Q implies S. If P then S. Is S true?'
    yield 'yes', 'P or Q. P implies R. Q implies R. R implies T. Is T true?'
    yield 'yes', 'If the lamp glows, the door opens. If the lamp does not glow, the door opens. Does the door open?'
    yield 'yes', 'If the code is valid, the light turns green. The code is valid. Does the light turn green?'
    yield 'yes', 'If the sun shines and the wind blows, the kite flies. The sun shines. The wind blows. Does the kite fly?'
    yield 'no', 'If Rem sings then Pat dances. If Pat dances, Ben smiles. Ben does not smile. Does Rem sing?'
    yield 'contradiction', 'A implies B. A. B is false. Is B true?'
    yield 'yes', 'If Maz bakes, Jori eats.', 'Maz bakes.', 'Does Jori eat?'
    yield '', 'What is 7 times 9?'
    yield '', 'Tell me a story.'
    yield '', 'If someone is fast then they are quick. Tom is fast. Is Tom quick?'
    yield '', 'If A is taller than B then A is red. Is A taller than B?'
    yield '', 'A implies B. What is my name?'
    yield '', 'Mira is tall. Is Mira tall?'
    yield '', 'If A then B. Is C true?'
    for length in (8,9,12,13,16,17):
        names = ['V'+chr(97+i) for i in range(length)]
        yield 'yes' if length<=16 else '', ' '.join(f'{a} implies {b}.' for a,b in zip(names,names[1:]))+f' {names[0]}. Is {names[-1]} true?'
    yield 'no', 'A xor B. A. Is B true?'
    yield 'no', 'Either A or B, but not both. B. Is A true?'
    yield 'unknown', 'Either A or B. B. Is A true?'
    yield 'yes', 'A if and only if B. A. Is B true?'
    yield 'yes', 'A implies B. B implies C. Is C true if A?'
    yield 'yes', 'A implies B. B implies C.', 'If A, is C true?', 'If C, is A true?', 'Is B true if A?'
    yield 'unknown', 'A implies B. B implies C.', 'If A, is C true?', 'Is C true?'
    yield '', ' '.join(['P implies Q.']*19)+' Is Q true?'
    yield 'yes', ' '.join(['P implies Q.']*17)+' P. Is Q true?'


def exhaustive_probes():
    """Generate independent Boolean programs with all possible worlds small."""
    from itertools import product
    from random import Random
    rng = Random(15309)
    events = ['Gobi','Vale','Ruma','Kin','Holm','Nia']
    for _ in range(180):
        facts = []
        worlds = list(product((False, True),repeat=len(events)))
        def sign():
            return rng.choice([True,False])
        def label(i,positive):
            return ('' if positive else 'not ')+events[i]
        for _ in range(rng.randint(3,11)):
            a,b,c = rng.sample(range(len(events)),3)
            pos1,pos2,pos3 = sign(),sign(),sign()
            x,y,z = label(a,pos1),label(b,pos2),label(c,pos3)
            shape = rng.randrange(11)
            facts.append([
                f'{x}.',f'{x} or {y}.',f'{x} xor {y}.',f'{x} iff {y}.',
                f'If {x} then {y}.',f'If {x} or {y} then {z}.',f'If {x} and {y} then {z}.',
                f'If {x} then {y} and {z}.',f'If {x} then {y} or {z}.',
                f'{x} if {y}.',f'Unless {x}, {y}.'][shape])
            def agrees(w):
                l,m,n = w[a]==pos1,w[b]==pos2,w[c]==pos3
                return [l,l or m,l!=m,l==m,not l or m,
                        not (l or m) or n,not (l and m) or n,not l or (m and n),
                        not l or (m or n),not m or l,l or m][shape]
            worlds = [w for w in worlds if agrees(w)]
        asked = sign()
        possible = {w[a]==asked for w in worlds}
        verdict = 'unknown' if len(possible)==2 else 'contradiction' if not possible else 'yes' if True in possible else 'no'
        yield verdict,' '.join(facts)+f' Is {label(a,asked)} true?'


if __name__=='__main__':
    run=build()
    errors=0
    from itertools import chain
    for n,(expected,*turns) in enumerate(chain(probes(),exhaustive_probes()),1):
        actual,active=run(*turns)
        assert actual==run(*turns,unguarded=True)[0]
        if expected!=actual:
            errors+=1
            print('Failure',n,actual,active,expected,turns)
        elif 37<n<=43 or n==31:
            timings = [[],[]]
            for repeat in range(7):
                for dense,profile in enumerate(timings):
                    run(*turns,unguarded=dense,profile=profile)
            print('Probe',n,'gates',active,'guarded/dense native ms',
                  [round(median(values),3) for values in timings])
    print(n-errors,'/',n)
    assert errors==0

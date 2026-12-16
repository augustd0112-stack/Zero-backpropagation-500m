"""Isolated development probes of compiled V9 sequence gates."""
import sys
from pathlib import Path
import numpy as np

sys.path.insert(1,str(Path(__file__).resolve().parents[1]))
import chat_compile as cc
import chat_engine
import conversation
from v5_engine import Dialogue
import strings9 as d9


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
        print('Sequence coefficients',c.params()-start,flush=True)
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
    yield 'reverse',['Reverse the words: moss fern cedar'],'cedar fern moss'
    yield 'punct',['Reverse the words: Jade, Echo, Orchid!'],'orchid echo jade'
    yield 'raw',['Remember these words: reverse these words'],'reverse these words'
    yield 'repeat',['Word list: Lima Rome Cairo','Repeat them'],'lima rome cairo'
    yield 'compose',['Words: Tea Jade Jam Tea', 'Remove duplicates', 'Reverse them'],'jam jade tea'
    yield 'swap',['Swap amber and kiwi: peach kiwi amber lime kiwi'],'peach amber kiwi lime amber'
    yield 'pairs',['Swap adjacent words: lexa lexo jar zaro tip'],'lexo lexa zaro jar tip'
    yield 'rotate',['Rotate left by 2: a b c d e'],'c d e a b'
    yield 'rotate right',['Rotate right: 30 21 18 42'],'42 30 21 18'
    yield 'index',['What is the third word: Ada Tori Hana Lisa'],'hana'
    yield 'rank',['Position of Tor: Mil Ada Tor Tor Via'],'3'
    yield 'range',['Words between B and E: A B C D E F'],'c d'
    yield 'span',['Reverse from Jade to Rex: Xen Jade Lou Viv Rex Nora'],'xen rex viv lou jade nora'
    yield 'drop',['Remove train: train ship train plane train'],'ship plane'
    yield 'substitute',['Replace echo with nova: Echo sun echo bright echo'],'nova sun nova bright nova'
    yield 'odd',['Keep odd positions: One Two Three Four Five'],'one three five'
    yield 'even',['Take even positions: One Two Three Four Five'],'two four'
    yield 'first',['First 3 words: one two three four five'],'one two three'
    yield 'last',['Last two words: one two three four five'],'four five'
    yield 'stable',['Sort words by frequency: cat dog sun dog cat dog sky'],'dog dog dog cat cat sun sky'
    yield 'single',['Keep unique words: cat dog dog sun cat'],'sun'
    yield 'repeats',['Keep repeated words: cat dog dog sun cat'],'cat dog dog cat'
    yield 'collapse',['Collapse repeats: aba aba bab bab aba a'],'aba bab aba a'
    yield 'before',['Words before x: a b x c x d'],'a b'
    yield 'after',['After x: a b x c x d'],'c x d'
    yield 'empty',['Remove Q: Q Q Q'],'empty'
    yield 'count',['Count occurrences of bird: Bird owl bird bird'],'3'
    yield 'undo',['Reverse words: jade egg tree boat','Remove tree','Undo last edit'],'boat tree egg jade'
    yield 'restore',['Rotate right: red blue yellow','Replace red with purple','Restore original words'],'red blue yellow'
    yield 'read only',['Sequence: sun moon star','Count words','Reverse them'],'star moon sun'
    yield 'noninterference',['Tell me about cats.'],''
    yield 'noninterference',['Reverse this sentence please'],''
    yield 'noninterference',['I will be back after lunch'],''
    yield 'noninterference',['What is the third word?'],''
    yield 'too short',['Word 7: red blue'],''
    yield 'too many',['Reverse words: '+' '.join(['abc']*(d9.WIDTH+1))],''
    yield 'multi cycle',['Rotate left by 14: a b c d'],'c d a b'
    yield 'multi right',['Rotate right by 15: a b c d'],'b c d a'
    yield 'group',['Group equal words: A B C A C B C'],'a a b b c c c'
    yield 'front',['Move blue to the front: red blue green blue white'],'blue blue red green white'
    yield 'back',['Put blue last: red blue green blue white'],'red green white blue blue'
    yield 'numeric range',['Words 3 through 6: One two three four five six seven eight'],'three four five six'
    yield 'stride',['Keep every third word: alpha beta gamma delta epsilon zeta eta'],'gamma zeta'
    yield 'omit',['Remove every second word: alpha beta gamma delta epsilon zeta eta'],'alpha gamma epsilon eta'
    yield 'unrelated',['Words: Lima Land','Hello there','Reverse them'],''
    full=[str(1000+i) for i in range(d9.WIDTH)]
    yield 'capacity',['Reverse words: '+' '.join(full)],' '.join(reversed(full))
    yield 'capacity rotate',['Rotate left by 5: '+' '.join(full)],' '.join(full[5:]+full[:5])
    yield 'capacity count',['Count words: '+' '.join(full)],str(len(full))

def properties():
    """Independent Python list oracles for synthetic sequence identities.

    These reference operations only run in development, after the compiler
    finishes. They are never imported by any inference or generation module.
    """
    import random
    from collections import Counter
    rng=random.Random(91)
    for n in (1,2,5,7,13,d9.WIDTH//2,d9.WIDTH-1,d9.WIDTH):
        words=[rng.choice('akari moss kelp rain blue gum leek iris sable elm vine'.split()) for _ in range(n)]
        counts=Counter(words)
        a=words[0]
        amount=rng.randint(1,d9.WIDTH)
        stride=rng.randint(1,min(10,d9.WIDTH))
        low=rng.randint(1,n)
        high=rng.randint(low,n)
        cut=amount%n
        tests=[
           ('Remove duplicates',list(dict.fromkeys(words))),
           ('Group equal words',sorted(words,key=words.index)),
           ('Sort by frequency',sorted(words,key=lambda x:-counts[x])),
           ('Swap pairs',[words[j^1] if j^1<n else w for j,w in enumerate(words)]),
           ('Keep odd positions',words[::2]),
           ('Keep even positions',words[1::2]),
           ('Collapse repeats',[w for i,w in enumerate(words) if not i or words[i-1]!=w]),
           ('Keep repeated words',[w for w in words if counts[w]>1]),
           ('Keep unique words',[w for w in words if counts[w]==1]),
           ('Remove '+a,[w for w in words if w!=a]),
           ('Put '+a+' first',sorted(words,key=lambda w:w!=a)),
           ('Put '+a+' last',sorted(words,key=lambda w:w==a)),
           ('Rotate right by '+str(amount),words[-cut:]+words[:-cut]),
           ('Rotate left by '+str(amount),words[cut:]+words[:cut]),
           (f'Words {low} through {high}',words[low-1:high]),
           (f'Take every {stride} word',words[stride-1::stride]),
           (f'Remove every {stride} word',[w for j,w in enumerate(words,1) if j%stride]),
           ('Count occurrences of '+a,[str(counts[a])]),
           ('Count words',[str(n)])]
        for command,answer in tests:
            yield command,[command+': '+' '.join(words)],' '.join(answer) or 'empty'
        yield 'rotation inverse',['Rotate left by '+str(amount)+': '+' '.join(words),'Rotate right by '+str(amount)],' '.join(words)
        yield 'reversal involution',['Reverse words: '+' '.join(words),'Reverse them'],' '.join(words)

if __name__=='__main__':
    if '--small' in sys.argv:d9.WIDTH=16
    run=build()
    n=ok=0
    checks=list(cases())
    if '--properties' in sys.argv:checks.extend(properties())
    for name,text,want in checks:
        got,_=run(*text)
        n+=1
        if want==got:ok+=1
        else:print(name,repr(got)[:95],'expected',repr(want)[:95])
    print(ok,'/',n)
    assert ok==n


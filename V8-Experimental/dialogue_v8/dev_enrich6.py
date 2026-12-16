"""Independent development probes for V6's lexical and hierarchy circuits.

Run py -3.12 dialogue_v6/dev_enrich6.py for the isolated gates or pass
--model models/v6-500m.npz to exercise the integrated inference engine.
These generated examples are development checks, not held-out benchmarks.
"""
from pathlib import Path
from collections import Counter
from random import Random
import argparse
import sys
sys.path.insert(1,str(Path(__file__).resolve().parents[1]))

def cases():
    rng=Random(3238)
    # Authored independently of the compiler's data and graph.
    birds=['hawk','penguin','robin','puffin','swan','crow','duck','parrot']
    mammals=['otter','rabbit','dolphin','tiger','sloth','whale','cow','horse']
    insects=['moth','termite','beetle','ant','wasp','bee','grasshopper','butterfly']
    for n,(bird,mammal,bug) in enumerate(zip(birds,mammals,insects)):
        pair=[bird,bug]
        rng.shuffle(pair)
        yield 'classify',[f'Is a {mammal} a vertebrate?'],'yes'
        yield 'exclude',[f'Is a {bug} a vertebrate?'],'no'
        yield 'choice',[f'Which is an insect, the {pair[0]} or the {pair[1]}?'],bug
        yield 'transfer',[f'A {bird} is to a bird as a {mammal} is to what?'],'mammal'
        yield 'feature',[f'Does a {bird} have feathers?'],'yes'
        yield 'inheritance',[f'How many legs does a {bug} have?'],'6'
        yield 'shared',[f'What do a {bird} and a {mammal} have in common?'],'vertebrates'
        group=rng.sample(mammals,3)+[bug]
        rng.shuffle(group)
        yield 'odd',[f'Find the odd one out: {", ".join(group)}.'],bug
        a,b=['Tovi','Navo','Pyrin','Opal','Shuvi','Vik','Mora','Tavi'][n], 'Kep'
        yield 'subject',[f'{a} is a {bird}.',f'{b} is a {bug}.',f'Is {a} a vertebrate?'],'yes'
        yield 'revision',[f'{a} is a {mammal}.',f'{a} is a {bug}.',f'Is {a} a mammal?'],'no'
        yield 'referent',[f'Is a {bug} an insect?',f'What about a {mammal}?'],'no'
        yield 'pronoun',[f'What is a {bird}?','Does it have a backbone?'],'yes'
        yield 'joint',[f'Are a {bird} and a {mammal} both vertebrates?'],'yes'
        yield 'contrast',[f'What is the difference between a {bug} and a {bird}?'],('insect','bird','animals')
    for a,b in [('early','late'),('dark','bright'),('deep','shallow'),('wrong','right'),
                ('high','low'),('empty','full'),('rich','poor'),('day','night')]:
        yield 'opposites',[f'What is the opposite of {a}?'],b
        yield 'followup',['What is the antonym of large?',f'And {a}?'],b
        yield 'analogy',[f'Happy is to sad as {a} is to what?'],b
    for a,b in [('choose','select'),('leap','jump'),('brave','bold'),('hard','tough'),
                ('silent','quiet'),('smart','clever'),('weary','tired'),('strange','odd')]:
        yield 'synonyms',[f'Are {a} and {b} synonyms?'],'yes'

def controls():
    return [
        'There are 17 birds and 3 fly away. How many birds remain?',
        'If all birds are purple, is a crow purple?',
        'What is the tallest tree in the world?',
        'I want to talk about my cat.',
        'How do I get to the red building from here?',
        'Is a word the same as an abbreviation?',
        'Name a color that appears in my picture.',
        'Tell me a story about the violin.',
        'How many sides do 3 squares have altogether?',
        'Is a rabbit bigger than a horse?',
        'The cat was on my desk. Where was the cat?',
        'What is your favorite planet?',
        'I have two dogs. Can you help me name them?',
        'A crow is to my left and the hawk is to my right. Where is the crow?',
        'Are wolves usually found in the same area as deer?',
        'Find the odd one out: guitar, cello, quorx, flute.',
    ]

def run(net,isolate=False,verbose=False):
    counts,success=Counter(),Counter()
    for family,turns,answer in cases():
        net.reset()
        for prompt in turns:
            actual=net.reply(prompt)
        counts[family]+=1
        ok=all(w in actual.lower() for w in answer) if isinstance(answer,tuple) else actual.casefold()==answer
        success[family]+=ok
        if verbose and not ok: print(family,turns,answer,actual[:100])
    if isolate:
        for prompt in controls():
            net.reset()
            got=net.reply(prompt)
            if got:print('unexpectedly handled', prompt,got)
            counts['inhibit']+=1
            success['inhibit']+=not got
    for family,n in counts.items():print(family,success[family],n)
    print('Overall',sum(success.values()),sum(counts.values()))
    return sum(success.values())==sum(counts.values())

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--model')
    ap.add_argument('--verbose',action='store_true')
    ap.add_argument('--check',action='store_true')
    args=ap.parse_args()
    if args.model:
        from v5_engine import Dialogue
        net=Dialogue(args.model)
    else:
        from dev_isolate import build
        import enrich6
        net=build(enrich6)
    ok=run(net,args.model is None,args.verbose)
    if args.check and not ok:raise SystemExit(1)


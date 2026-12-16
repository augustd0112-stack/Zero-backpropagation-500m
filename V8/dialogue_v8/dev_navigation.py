"""Development checks for the isolated navigation graph. Run with py -3 dialogue_v3/dev_navigation.py."""
from pathlib import Path
from random import Random
import sys

sys.path.insert(1, str(Path(__file__).resolve().parents[1]))
import conversation
import navigation
from circuits import Circuit, Token
from engine import Network


def compile_walk():
    c = Circuit()
    t = Token(c)
    with c.phase('read'):
        scan = conversation.scan(c, t)
    with c.phase('last'), c.section('navigation'):
        grammar = conversation.Grammar(c, t)
        navigation.add(c, t, scan, grammar)
        outputs = dict(enumerate(grammar.compile()))
    print(c.sections)
    assert c.sections['navigation'] < 1_000_000
    return Network(c.pack(t, outputs, ticks=3))


def checks():
    yield 'Facing east, turn left. Which direction am I facing?', 'north'
    yield 'Turn right. Turn around. Turn right. Which way am I facing?', 'north'
    yield 'Which direction am I facing? Face west. Turn 90 degrees left.', 'south'
    yield 'Turn 180 degrees. What direction am I facing?', 'south'
    yield 'Face west. Turn right 270 degrees. Which way am I facing?', 'south'
    yield 'Face west. Turn 270 degrees right. Which way am I facing?', 'south'
    yield 'Face south. Turn left twice. Am I facing north?', 'yes'
    yield 'Am I facing north? Face south. Turn right. Turn around.', 'no'
    yield 'Face west. Take 4 steps left. Which direction am I facing?', 'west'
    yield 'Walk three steps. Turn right. Walk four steps. How far from the start?', '5'
    yield 'Walk three steps. Turn right. Walk four steps. How many steps in total?', '7'
    yield 'Take a step left. Take a step forward. How far from the start?', 'square root of 2'
    yield 'Walk right twenty one steps. Walk 21 steps to the left. Am I back at the start?', 'yes'
    yield 'How far am I from my starting point? Move 10 steps backward. Go 4 steps forward', '6'
    yield 'I move two steps left and two steps back. Where am I relative to the start?', 'southwest'
    yield 'I move two steps left and two steps back. Where do I end up relative to the start?', 'southwest'
    yield 'Walk 4 steps. Turn left. Walk 3 steps. Did I return to the starting point?', 'no'
    yield 'Turn right at the library. What books did I buy?', ''
    yield 'I sold 3 apples. How many apples are left?', ''
    yield 'I have 5 blocks left. How many blocks do I have left?', ''
    yield 'I walked east 4 steps and north 9 steps. How many steps east am I?', ''
    yield 'I walked 2 miles right and 4 meters left. How far from the start?', ''
    yield 'Walk 1.5 steps left. How far from the starting point?', ''
    rng = Random(487)
    for i in range(96):
        heading, pos = 1j, 0j
        route = []
        for _ in range(6):
            if i % 2:
                word, rotation = rng.choice([('left', 1j), ('right', -1j), ('around', -1)])
                heading *= rotation
                route.append('Turn ' + word + '.')
            else:
                if not route:
                    route.append('Always face forward.')
            word, offset = rng.choice([('left', 1j), ('right', -1j), ('forward', 1), ('backward', -1)])
            count = rng.randrange(1, 20)
            if i % 2:
                offset = 1
                route.append(f'Take {count} steps.')
            else:
                route.append(f'Move {count} steps {word}.')
            pos += heading * offset * count
        # Resolve the remaining displacement in the walker's own frame.
        relative = pos / heading
        dx, dy = int(relative.imag), int(relative.real)
        if i % 4 < 2:
            dy += 1
        route.append(f'Move {abs(dx)} steps ' + ('right.' if dx > 0 else 'left.'))
        route.append(f'Move {abs(dy)} steps ' + ('backward.' if dy > 0 else 'forward.'))
        question = 'If I follow this route, do I end up back at the starting point?'
        route.insert(0 if i % 3 else len(route), question)
        yield ' '.join(route), 'no' if i % 4 < 2 else 'yes'


if __name__ == '__main__':
    model = compile_walk()
    failures = 0
    for n, (prompt, wanted) in enumerate(checks(), 1):
        answer = model.predict(prompt)
        if wanted != answer:
            failures += 1
            if failures <= 5:
                print(prompt, repr(answer), 'expected', repr(wanted))
    print(n - failures, '/', n)
    assert not failures

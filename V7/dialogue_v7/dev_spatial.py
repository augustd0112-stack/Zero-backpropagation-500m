"""Small isolated checks for the threshold geometry network."""
from pathlib import Path
import sys
sys.path.insert(1, str(Path(__file__).resolve().parents[1]))
import chat_compile
import conversation
import spatial
from engine import Network


def build():
    c = chat_compile.TurnCircuit()
    t = chat_compile.TurnToken(c)
    with c.phase('read'):
        s = conversation.scan(c, t)
    with c.phase('last'), c.section('geometry'):
        g = conversation.Grammar(c, t)
        spatial.add(c, t, s, g)
        outputs = g.compile()
    print(c.sections, flush=True)
    return Network(c.pack(t, {str(i): v for i, v in enumerate(outputs)}, ticks=4))


if __name__ == '__main__':
    net = build()
    examples = [
        ('The bank is north of the park. The cafe is east of the bank. Which direction is the cafe from the park?', 'northeast'),
        ('I walk 4 steps east and 2 steps west. How far am I from where I started?', '2'),
        ('I went three kilometers north and four kilometers west. How far away am I?', '5'),
        ('A is south of B. B is west of C. Where is C relative to A?', 'northeast'),
        ('Red is 8 miles north of Blue. Gray is 2 miles north of Blue. How far is Gray from Red?', '6'),
        ('A is north of B. B is west of C. Is A north of C?', 'yes'),
        ('A is north of B. B is west of C. Is C west of A?', 'no'),
        ('I ran 12 steps south, then 5 steps east. How many steps did I run in total?', '17'),
        ('We walk north 9 meters then east 12 meters. How far from the start are we?', '15'),
        ('I go 2 steps south, then 2 steps north. How far from the start am I?', '0'),
        ('We move 2 steps south and 3 west. What direction are we from the origin?', 'southwest'),
        ('We move 2 steps south and 3 west. How far are we from the origin?', 'square root of 13'),
        ('Which direction is north?', ''),
        ('I walked 5 steps. How many steps did I walk?', ''),
        ('Jane is north of the forest. What is a forest?', ''),
        ('I walk 3 miles east and 5 meters west. How far from the start am I?', ''),
        ('Kim walks east for 3 blocks, then north for 4 blocks. How far is she from her starting point?', '5'),
        ('I went 3 miles west and 4 miles north. How far north am I?', '4'),
        ('A is 3 km north of B, C is 4 km east of A. How far north is C from B?', '3'),
        ('A is 3 km north of B, C is 4 km east of A. How far is C from Z?', ''),
        ('A is west of B, B is west of C. Is A east or west of C?', 'west'),
        ('If A is north of B and B is north of C, is A north of C?', 'yes'),
        ('I walk north. Where is the bus?', ''),
        ('I walk north 2 steps and then south 3 steps. Where is the capital of Italy?', ''),
    ]
    bad = []
    for prompt, expected in examples:
        answer = net.predict(prompt)
        if answer != expected:
            bad.append((prompt, expected, answer))
    print(len(examples)-len(bad), 'passed of', len(examples))
    assert not bad, bad

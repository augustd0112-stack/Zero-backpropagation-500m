"""Independent synthetic regression cases for the compiled ordinal network."""
import argparse
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(1, str(ROOT))
from v5_engine import Dialogue
from ranking import ORDINAL


def examples():
    yield 'A, B, C, and D are running. A is first. D is last. C is not second. Who is second?', 'B'
    yield ('The red book is to the left of the blue book. The green book is to the right of the blue book. '
           'What book is in the middle?'), 'Blue'
    yield ('Three objects are on a shelf: a pen, an eraser, and a cup. The pen is on the left. '
           'The cup is on the right. Which is second from the left?'), 'Eraser'
    yield ('Jo is older than Cam. Cam is younger than Tom. Jo is older than Tom. '
           'Which statement is true? Options: (A) Jo is youngest. (B) Tom is second oldest. (C) Cam is oldest.'), '(B)'
    yield ('Kiwi is second from the right. Banjo is to the left of Kiwi. Zinc is on the far right. '
           'Which option is true? (A) Kiwi is leftmost. (B) Banjo is first. (C) Zinc is second.'), '(B)'
    yield 'A finished first. B finished fourth. C finished immediately after A. D finished before B. Who finished third?', 'D'
    yield 'A is before B. A is before C. Who is second?', 'Unknown'
    yield 'Jody finished first. Bo finished third. Al finished before Bo. What position did Al finish?', 'Second'
    yield 'Jody finished first. Bo finished third. Al finished before Bo. Is Al second?', 'Yes'
    yield 'In a race, Anna came before Bjorn. Bjorn came before Cole. Who finished third?', 'Cole'
    yield ('On a shelf, the vase is to the left of the ball. The ball is to the left of the box. '
           'Which is second from the right?'), 'Ball'


def shuffled(count):
    rng = random.Random(123456)
    names = 'Arlo Dara Mina Bo Cass Leon Una Pavel Inez Felix'.split()
    axes = [('finished before', 'finished after', 'Who finished {}?'),
            ('is to the left of', 'is to the right of', 'Who is {} from the left?'),
            ('is older than', 'is younger than', 'Who is {} oldest?'),
            ('is more expensive than', 'is less expensive than', 'Who is {} most expensive?')]
    for n in range(3, 9):
        for k in range(count):
            order = rng.sample(names, n)
            fwd, rev, question = axes[k % len(axes)]
            clues = []
            for left, right in zip(order, order[1:]):
                if rng.randrange(2):
                    clues.append(f'{left} {fwd} {right}.')
                else:
                    clues.append(f'{right} {rev} {left}.')
            rng.shuffle(clues)
            j = rng.randrange(n)
            prompt = ' '.join(clues + [question.format(ORDINAL[j])])
            expected = order[j]
            if k % 3 == 0:
                choices = order[:]
                rng.shuffle(choices)
                expected = '(' + chr(65 + choices.index(expected)) + ')'
                prompt += ' Options: ' + ' '.join(f'({chr(65+i)}) {w}' for i, w in enumerate(choices))
            yield prompt, expected


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('model', nargs='?', type=Path, default=ROOT / 'models' / 'v5-small.npz')
    parser.add_argument('--per-size', type=int, default=4)
    args = parser.parse_args()
    model = Dialogue(args.model)
    cases = list(examples()) + list(shuffled(args.per_size))
    errors = []
    for prompt, expected in cases:
        model.reset()
        actual = model.reply(prompt)
        if actual != expected:
            errors.append((prompt, expected, actual))
    for item in errors[:5]:
        print(item)
    print(f'{len(cases)-len(errors)}/{len(cases)} correct')
    sys.exit(bool(errors))

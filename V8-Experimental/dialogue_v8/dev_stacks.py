"""Exercise the compiled threshold gates against independent generated cases."""
import itertools
import operator
from pathlib import Path
import random
import sys

sys.path.insert(1, str(Path(__file__).resolve().parents[1]))
import conversation
import stacks
from circuits import Circuit, Token
from engine import Network
from chat_engine import _render


def build():
    c = Circuit()
    t = Token(c)
    with c.phase('last'):
        g = conversation.Grammar(c, t)
        stacks.add(c, t, None, g)
        outputs = {str(i): word for i, word in enumerate(g.compile())}
    print('Stack parameters including readout', c.params())
    assert c.params() < 800_000
    return Network(c.pack(t, outputs, ticks=2))


def main():
    net = build()
    rng = random.Random(294)
    checks = 0

    def check(text, expected):
        nonlocal checks
        vals, words = net.raw(text)
        got = _render([words[v] for v in vals.values() if v])
        assert got == expected, (text, expected, got)
        checks += 1

    operators = [('and', operator.and_), ('xor', operator.xor), ('or', operator.or_)]

    def formula(depth):
        if depth == 0 or rng.random() < 0.18:
            x = rng.choice((False, True))
            return str(x), x
        if rng.random() < 0.35:
            expr, x = formula(depth - 1)
            return 'not ' + expr, not x
        lhs, x = formula(depth - 1)
        rhs, y = formula(depth - 1)
        symbol, combine = rng.choice(operators)
        return f'({lhs} {symbol} {rhs})', combine(x, y)

    for _ in range(300):
        expr, expected = formula(8)
        prefix = rng.choice(('Evaluate ', 'Compute: ', 'Please simplify the expression '))
        check(prefix + expr + rng.choice((' is', '?', '')), str(expected))
    for a, b, d, e in itertools.product((False, True), repeat=4):
        check(f'{a} or {b} xor {d} and not {e}', str(a or (b ^ (d and not e))))
        check(f'not {a} and {b} xor {d} or {e}', str(((not a and b) ^ d) or e))
    check('Evaluate not (True and False) or False', 'True')
    check('What is not not False?', 'False')
    check('!(True & False) | False', 'True')
    check('(' * stacks.DEPTH + 'not False' + ')' * stacks.DEPTH, 'True')

    pairs = dict(zip('([{<', ')]}>'))
    for _ in range(200):
        symbols, endings = [], []
        for _ in range(rng.randint(1, 90)):
            if endings and rng.random() < .42:
                symbols.append(endings.pop())
            else:
                opening = rng.choice(list(pairs))
                symbols.append(opening)
                endings.append(pairs[opening])
        close = list(reversed(endings))
        prompt = rng.choice((' ', '')).join(symbols)
        check(prompt, ' '.join(close) or 'Balanced')
        check('Complete the brackets: ' + prompt, ' '.join(close) or 'Balanced')
        check('Are these balanced? ' + prompt + ''.join(close), 'Yes')
        check('Are these balanced? ' + prompt + ''.join(close) + ']', 'No')
    check('Complete the brackets: ( [ { }', '] )')
    check('Are the brackets ([)] balanced?', 'No')
    check('[' * stacks.DEPTH, ' '.join(']' * stacks.DEPTH))
    for text in ('Evaluate False and', 'Evaluate (True or False', '(3 + 5) * 2',
                 'What is (1+2)?', '1 < 2', 'I like cats (and birds)',
                 'That is true.', 'That is not true.', 'Why is this not true?',
                 'Not sure about that', 'Are you okay?', ':)', 'I feel sad :(',
                 'Evaluate True and 1', 'Who is not tall?', 'Where is the bracket?',
                 '(' * (stacks.DEPTH + 1), 'not (' * (stacks.DEPTH + 1) + 'False'
                 + ')' * (stacks.DEPTH + 1)):
        check(text, '')
    print(checks, 'checks passed')


if __name__ == '__main__':
    main()

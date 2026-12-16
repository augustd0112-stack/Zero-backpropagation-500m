"""Run independent checks on the compiled dialogue expression reader."""
from pathlib import Path
import random
import sys

sys.path.insert(1, str(Path(__file__).resolve().parents[1]))
import algebra
from conversation import Grammar
from circuits import Circuit, Token
from engine import Network, detokenize


def main():
    c = Circuit()
    t = Token(c)
    with c.phase('last'):
        g = Grammar(c, t)
        valid, signed = algebra.add(c, t, None, g)
        out = {str(i): word for i, word in enumerate(g.compile())}
    assert c.params() < 1_000_000
    net = Network(c.pack(t, dict(out, valid=valid, signed=signed), ticks=2))
    count = 0

    def check(expr, value):
        nonlocal count
        vals, words = net.raw(expr)
        got = detokenize([words[vals[k]] for k in out if vals[k]])
        assert got == str(value), (expr, value, got)
        assert bool(vals['valid']) == isinstance(value, int), (expr, vals)
        if vals['valid']:
            assert vals['signed'] == (value & 0xffffffff), (expr, value, vals)
        count += 1

    for expr, value in [
        ('Can you solve 2 * 9?', 18),
        ('Please compute the value of -(15 - 8)(2 + 6).', -56),
        ("What's 8 x -3?", -24),
        ('What is twenty three times negative two?', -46),
        ('Evaluate: 7 - 2 * 3 - 8 / 3 =', -1),
        ('36 divided by -5 multiplied by 2', -14),
        ('-7 % 4', -3), ('-7 % -4', -3), ('7 % -4', 3),
        ('1--2*--3', 7), ('10 - 8 - 4', -2), ('48/3/2', 8),
        ('1/(-5 + 5)', 'error'), ('-5 % 0', 'error'),
        ('-2147483648 + 0', -2147483648), ('2147483647 + 1', 'error'),
        ('-2147483648 / -1', 'error'), ('-(-2147483648) + 1', 'error'),
        ('65536*65536', 'error'), ('2147483648 - 1', 'error'),
        ('('*algebra.DEPTH + '1 + 1' + ')'*algebra.DEPTH, 2),
    ]:
        check(expr, value)
    # An empty output means the next discourse rule can still answer.
    for text in ('5 + 2 = 7', '2x + 5 = 11', '2x + 5', 'solve for x: x - 2 = 4',
                 '5 + 1 > 4', '3 + 4 apples', 'unknown 2 * 6',
                 'I saw 8 - 2 birds.', 'Tell me about 3 + 4',
                 '5.4 + 1', '4+2? 6', '1,000 + 2', '2 *', '3 + (4',
                 '4 5 + 6', '5^4 + 1', '5 + ()', '9 + 2)'):
        check(text, '')

    rng = random.Random(42)
    for _ in range(160):
        a, b, d, e, f = [rng.randrange(-100, 101) for _ in range(5)]
        check(f'({a} - {b} * {d}) + ({e} * -({f} + {b})) =',
              (a - b*d) + (e * -(f + b)))
        divisor = e or 1
        numerator = a*b + d
        q = abs(numerator) // abs(divisor)
        if (numerator < 0) != (divisor < 0):
            q = -q
        check(f'({a}*{b} + {d})/{divisor} - {f}', q - f)
        check(f'({a}*{b} + {d})%{divisor} + {f}', numerator - divisor*q + f)
    print(count, 'checks passed,', c.params(), 'standalone parameters')


if __name__ == '__main__':
    main()

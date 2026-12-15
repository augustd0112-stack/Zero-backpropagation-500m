"""Independent development checks for compiled arithmetic. Never imported at inference.

Run `py -3 dev_arithmetic.py` after building the generic native kernel.
The generated prompts and expected answers are test data only. No test data
or outputs are input to the construction of any connection.
"""
from collections import Counter
from random import Random

from arithmetic import build, build_small
from circuits import test_model


def bounded(n):
    return n if -(1 << 31) <= n < (1 << 31) else "error"


def decoded(model, prompt):
    result = model(prompt)
    if not result["valid"]:
        return "error" if result["error"] else "abstain"
    if result["check"]:
        return "yes" if result["verified"] else "no"
    return result["value"] * (-1 if result["negative"] else 1)


def main():
    rng = Random(3567702)
    small = test_model(build_small)
    expert = test_model(build)
    counts = Counter()

    def check(category, prompt, expected, model=expert):
        actual = decoded(model, prompt)
        if actual != expected:
            raise AssertionError((category, prompt, "expected", expected, "received", actual))
        counts[category] += 1

    for x in range(-20, 21):
        for y in range(21):
            check("small signed addition", f"{x} + {y}", x + y, small)
            check("small signed subtraction", f"{x} - {y}", x - y, small)

    # Exhaust argument signs and zero on a small domain. Division is signed
    # truncation toward zero and r = x - q*y (not necessarily Python's %).
    def exercise(x, y):
        q = (abs(x) // abs(y)) * (-1 if x*y < 0 else 1) if y else None
        for symbol, expected in [("+", bounded(x + y)), ("-", bounded(x - y)),
                                 ("*", bounded(x * y)), ("/", bounded(q) if y else "error"),
                                 ("%", x-q*y if y else "error")]:
            check("signed integer operations", f"{x} {symbol} {y}", expected)

    for x in range(-7, 8):
        for y in range(-7, 8):
            exercise(x, y)
    for _ in range(160):
        x, y = (rng.randrange(-(1 << 31), 1 << 31) for _ in range(2))
        exercise(x, y)
        for cmp, truth in [("<", x < y), ("<=", x <= y), (">", x > y),
                           (">=", x >= y), ("=", x == y), ("!=", x != y)]:
            check("comparison", f"is {x} {cmp} {y}?", "yes" if truth else "no")

    for _ in range(160):
        a, b, k, x = (rng.randint(-300, 300) for _ in range(4))
        check("nested expressions", f"{a} + ({b} - ({k} + {x}) * {a})", a+b-(k+x)*a)
        check("precedence", f"{x}-{a}*{b}+{k}", x-a*b+k)
        if a != k:
            d = (a-k)*x+b
            check("affine equation", f"solve {a}*x+{b} = {k}*x + {d}", x)
        check("affine equation", f"solve 3(y + {b}) = {3*(x+b)}", x)

    for _ in range(48):
        first = rng.randrange(-50, 50)
        step = rng.randint(-50, 50)
        factor = rng.choice([-5, -4, -3, -2, 2, 3, 4, 5])
        for seq in ([first+step*j for j in range(7)],
                    [first+step*j+j*j for j in range(7)],
                    [first*factor**j for j in range(7)],
                    [first*factor**j for j in range(6, -1, -1)]):
            check("sequences", "next: " + ", ".join(map(str, seq[:-1])) + "?", seq[-1])
        u, v = rng.randint(100, 500), rng.randint(100, 500)
        transfer = rng.randint(1, 99)
        scene = f"Nell has {u} coins. Etta has {v} coins. "
        for clause in (f"Nell gives Etta {transfer} coins.", f"Nell gives {transfer} coins to Etta."):
            for who, answer in [("Nell", u-transfer), ("Etta", v+transfer)]:
                check("transfer", f"{scene}{clause} How many coins does {who} have?", answer)
            check("conservation", f"{scene}{clause} How many coins altogether?", u + v)

    for prompt, answer in [
        ("What is forty seven plus fifty three?", 100),
        ("Subtract 9 from 2", -7),
        ("The difference between 3 and 10", -7),
        ("Multiply eleven by seventeen", 187),
        ("divide twenty seven by nine", 3),
        ("The sum of five and twenty two and 9", 36),
        ("Is five times six greater than twenty?", "yes"),
        ("is (2 + 4) * -5 = -30?", "yes"),
        ("Is 4 greater than 4?", "no"),
        ("-2147483648", -(1 << 31)),
        ("-2147483648 % -1", 0),
        ("2147483647 + 0", (1 << 31) - 1),
        ("(" * 8 + "7" + ")" * 8, 7),
        ("2(3 + 4)", 14),
        ("4 x 3", 12),
        ("3x + 10 = x - 4", -7),
        ("solve for z: 2*(z+4) = 18", 5),
        ("(6*x+4)/2=11", 3),
        ("next 1, 1, 2, 3, 5, 8", 13),
        ("next 2, 7, 2, 7", 2),
        ("next 1, 8, 27, 64, 125", 216),
        ("next 1, 10, 2, 20, 3, 30", 4),
        ("next 8 0 0 0", 0),
        ("Nia starts with 25 stones. She loses 8 and finds 6. How many are left?", 23),
        ("Poe has 9 beads. He gives away 4 beads. How many does he have?", 5),
        ("Who are the 3 people?", "abstain"),
        ("What color is the sky?", "abstain"),
    ]:
        check("directed checks", prompt, answer)
    for prompt in [
        "1 / 0", "1 % 0", "2147483647+1", "2147483648", "-2147483648/-1",
        "-(-2147483648)", "65536 * 65536", "1 +", "1 + (2", "2 * / 3",
        "2 = 3 = 4", "1.3 + 4", "2 ^ 3", "(" * 9 + "3" + ")" * 9,
        "x*x=10", "x + y = 7", "x=x", "x=x+1", "3*x=1", "x/2=3",
        "x % 4 = 2", "next 8 4 2 1", "Eva has 5 apples. How many does Jim have?"
    ]:
        check("rejected", prompt, "error")
    print(dict(counts))
    print("Development checks passed:", sum(counts.values()))


if __name__ == "__main__":
    main()

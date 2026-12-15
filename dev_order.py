"""Development properties for the order expert. No construction uses these examples."""
from collections import Counter
from random import Random

from build import decimal
from circuits import test_model
from engine import detokenize
from order import CAPACITY, build


def joined(values):
    return " ".join(map(str, values)) or "empty"


def as_half(twice):
    return ("-" if twice < 0 else "") + str(abs(twice)//2) + (".5" if twice % 2 else "")


def main():
    rng = Random(905501)
    m = test_model(lambda c, t: build(c, t, decimal))
    passed = Counter()

    def check(prompt, expected, group="directed"):
        on, tokens = m(prompt)
        actual = detokenize(tokens) if on else None
        if actual != expected:
            raise AssertionError((prompt, "expected", expected, "received", actual))
        passed[group] += 1

    for length in range(1, CAPACITY + 1):
        for random_range in [5, 1 << 31]:
            data = [rng.randrange(-random_range, random_range) for _ in range(length)]
            numbers = ", ".join(map(str, data))
            ordered = sorted(data)
            check("sort: " + numbers, joined(ordered), "permutation")
            check("sort descending: " + numbers, joined(reversed(ordered)), "permutation")
            check("sort unique odd: " + numbers, joined(sorted({x for x in data if x % 2})), "composition")
            check("sum even: " + numbers, str(sum(x for x in data if x % 2 == 0)), "composition")
            check("count positive: " + numbers, str(sum(x > 0 for x in data)), "composition")
            check("min: " + numbers, str(min(data)), "reduction")
            check("max: " + numbers, str(max(data)), "reduction")
            check("median: " + numbers, as_half(ordered[length//2]+ordered[(length-1)//2]), "reduction")
            check("range: " + numbers, str(max(data) - min(data)), "reduction")
            check("sum: " + numbers, str(sum(data)), "reduction")
            check("sorted: " + numbers, "yes" if data == ordered else "no", "comparison")
            check("sorted descending: " + joined(reversed(ordered)), "yes", "comparison")
            check("reverse: " + numbers, joined(reversed(data)), "permutation")
            check("unique: " + numbers, joined(dict.fromkeys(data)), "permutation")
            check("count distinct: " + numbers, str(len(set(data))), "composition")
            check("first: " + numbers, str(data[0]), "reduction")
            check("last: " + numbers, str(data[-1]), "reduction")
        words = [rng.choice(["mot", "silk", "plaf", "blue", "mount", "dog"]) for _ in range(length)]
        words_text = joined(words)
        offset = rng.randrange(1 << 32)
        j = offset % length
        check(f"rotate left by {offset}: " + words_text, joined(words[j:] + words[:j]), "permutation")
        check(f"rotate right by {offset}: " + words_text, joined(words[-j:] + words[:-j]), "permutation")
        check("palindrome: " + words_text, "yes" if words == words[::-1] else "no", "comparison")
        half = words[:length//2]
        check("palindrome: " + joined(half + half[::-1]) if half else "palindrome:", "yes", "comparison")
        peak = max(Counter(words).values())
        winner = next(x for j, x in enumerate(words) if words[:j+1].count(x) == peak)
        check("mode: " + words_text, winner, "reduction")
        check("frequency: " + words_text, str(peak), "reduction")

    for prompt, expected in [
        ("sum: " + "2147483647 " * 32, "68719476704"),
        ("sum: " + "-2147483648 " * 32, "-68719476736"),
        ("range: -2147483648 2147483647", "4294967295"),
        ("median: -2147483648 2147483647", "-0.5"),
        ("median: -2147483648 -2147483648", "-2147483648"),
        ("median: 2147483646 2147483647", "2147483646.5"),
        ("sort: 8 4 -1", "-1 4 8"),
        ("sort unique descending odd: -7, 1, 1, 3, 4", "3 1 -7"),
        ("odd: 2 4 6", "empty"),
        ("reverse: maroon tangerine lavender", "lavender tangerine maroon"),
        ("reverse: -3 0 -5 dog", "dog -5 0 -3"),
        ("rotate left: a b c d", "b c d a"),
        ("rotate right: a b c d", "d a b c"),
        ("rotate left by 0: a b c d", "a b c d"),
        ("rotate right by 4294967295: a b c d", "b c d a"),
        ("rotate right by 16: a b c d", "a b c d"),
        ("reverse: yellow blue left right", "right left blue yellow"),
        ("count distinct: 0 1 -1 1 bee bee owl", "5"),
        ("sort the numbers in descending order: 6, 3, 7", "7 6 3"),
        ("ascending: 3, 4, 1, 1", "1 1 3 4"),
        ("descending: 0, -2147483648, 2147483647", "2147483647 0 -2147483648"),
        ("mode: 2 2 -3 -3 -3 2", "-3"),
        ("sum: -0 0", "0"),
        ("sum:", "0"),
        ("count:", "0"),
        ("sort:", "empty"),
        ("sort: 4.4 6", "error"),
        ("sort: 2147483648", "error"),
        ("sort: -2147483649", "error"),
        ("sort: 1 -", "error"),
        ("sort: " + "7 " * 33, "error"),
        ("count: " + "a " * 33, "error"),
        ("median: apple orange", "error"),
        ("rotate by xyz: a b", "error"),
        ("What is the sum of 4 and 8?", None),
        ("Mina has 6 pens. How many are left?", None),
        ("Max is a cat. Is Max a cat?", None),
        ("sum of (2 + 3) and 4", None),
        ("negative 8 minus 3", None),
        ("5 + 7", None),
    ]:
        check(prompt, expected)
    print(dict(passed))
    print("Development checks passed:", sum(passed.values()))


if __name__ == "__main__":
    main()

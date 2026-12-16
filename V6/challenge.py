"""Independent supplemental exact-answer tasks for additional capabilities.

No model imports or external data. Each call reproduces the entire same
mixed set. Categories beginning with open/ use alternate request formats.
Depth counts operations or links in one direct solution, with zero for no
witness and one per requested list transformation or role extraction.
"""
from random import Random


def _term(n):
    return f"+ {n}" if n >= 0 else f"- {-n}"


def _equations(r):
    for i in range(16):
        a, c = r.sample([2, 3, 4, 5, 7, 9], 2)
        if i % 4 == 1:
            a = -a
        if i % 4 == 2:
            c = -c
        x = (-1 if i % 3 == 0 else 1) * r.randint(2, 24)
        b = r.choice([-13, -10, -7, 8, 11, 15])
        mul = " * " if i % 2 else ""
        if i < 8:
            left = f"{a}{mul}x {_term(b)}"
            d = (a-c)*x + b
            depth = 3
        else:
            left = f"{a}{mul}(x {_term(b)})"
            d = (a-c)*x + a*b
            depth = 4
        right = f"{c}{mul}x {_term(d)}"
        category = "equations" if i < 14 else "open/equations"
        prefix = "Solve" if i < 14 else "Find the value of x if"
        yield category, f"{prefix} {left} = {right}", str(x), depth


def _progressions(r):
    for i in range(12):
        if i < 6:
            seq = [i + 3, r.randint(12, 19)]
            for _ in range(5):
                seq.append(seq[-1] + seq[-2])
            cat = "additive_sequence"
        else:
            start, high = r.randint(2, 12), r.randint(70, 90)
            p, q = r.sample([2, 3, 4, 7, 8], 2)
            seq = [v for j in range(5) for v in (start + j*p, high - j*q)]
            seq = seq[:8 if i % 2 else 9]
            cat = "interleaved_sequence"
        if i in (5, 11):
            cat = "open/" + cat
            prefix = "Give the missing next term: "
        else:
            prefix = "What comes next: "
        yield cat, prefix + ", ".join(map(str, seq[:-1])) + ", ?", str(seq[-1]), 2


def _transfers(r):
    for i in range(12):
        one, two = r.sample(["Lila", "Pia", "Kian", "Max", "Otis", "Seth"], 2)
        obj = r.choice(["pins", "pears", "tickets", "coins", "stones"])
        count = {one: r.randint(32, 49), two: r.randint(14, 29)}
        words = [f"{p} has {v} {obj}." for p,v in count.items()]
        steps = 1 + i % 3
        for j in range(steps):
            src, dst = (one, two) if j % 2 == 0 else (two, one)
            n = r.randint(2, 9)
            count[src] -= n
            count[dst] += n
            if i >= 10:
                words.append(f"{src} gives {n} {obj} to {dst}.")
            else:
                words.append(f"{src} gives {dst} {n} {obj}.")
        name = one if i % 2 else two
        words.append(f"How many {obj} does {name} have?")
        cat = "transfer" if i < 10 else "open/transfer"
        yield cat, " ".join(words), str(count[name]), steps


def _lists(r):
    for i in range(14):
        values = [r.randint(-42, 42) for _ in range(4)] + [-11, 18, 18, -11, 3, 6]
        r.shuffle(values)
        unique, descending = i % 2, i % 4 >= 2
        parity = ["", "odd", "even"][i//4 % 3]
        spec = " ".join(w for w in ["sort", "unique" if unique else "",
                                     "descending" if descending else "", parity] if w)
        selected = [v for v in values if not parity or v % 2 == (parity == "odd")]
        result = sorted(set(selected) if unique else selected, reverse=descending)
        if i >= 12:
            spec = "Put the numbers in ascending order" + (" without duplicates" if unique else "")
        yield ("sorting" if i < 12 else "open/sorting", spec + ": " + ", ".join(map(str, values)),
               " ".join(map(str, result)), 1 + unique + int(bool(parity)))
    for i in range(8):
        values = r.sample(range(-50, 51), 5 + 2*(i % 3))
        key = "median" if i % 2 else "range"
        result = sorted(values)[len(values)//2] if i % 2 else max(values)-min(values)
        yield key, key + ": " + ", ".join(map(str, values)), str(result), 2
    for i in range(12):
        words = r.sample("bee fern coral frost hawk wren snail otter reed gem moon ivy".split(), 5+i%4)
        n = 1+i%3
        if i < 4:
            key = f"Rotate left by {n}"
            out = words[n:] + words[:n]
        elif i < 8:
            key = f"Rotate right by {n}"
            out = words[-n:] + words[:-n]
        else:
            key, out = "Reverse", words[::-1]
        yield "word_lists", key + ": " + " ".join(words), " ".join(out), 1


def _language():
    for q, a in [
        ("Agent: the window was opened by Marta", "Marta"),
        ("Patient: the lion follows the rabbit", "the rabbit"),
        ("Agent: the young boys carried a box", "the young boys"),
        ("Patient: Vera was admired by Tim", "Vera"),
        ("Agent: the blue cars will be washed by my students", "my students"),
        ("Patient: Nora will visit the old teacher", "the old teacher"),
    ]:
        yield "semantic_roles", q, a, 1
    for q, a in [
        ("Future passive: Zoe drew a flower", "a flower will be drawn by Zoe"),
        ("Past active: the bikes are taken by our students", "our students took the bikes"),
        ("Past question: the artist paints the car", "did the artist paint the car"),
        ("Present passive: Pam built the houses", "the houses are built by Pam"),
        ("Future negate: the boys watch the birds", "the boys will not watch the birds"),
        ("Past passive: my teacher sees a small mouse", "a small mouse was seen by my teacher"),
    ]:
        yield "language_composition", q, a, 2


def _conjunctions(r):
    for i in range(12):
        x, y = r.sample(["Nola", "Bert", "Milo", "Luca", "Suki"], 2)
        p, q, z, t, u = r.sample("fep lisk dov nab tek zag tiv jom glen wug".split(), 5)
        facts = [f"{x} is {p}.", f"{y} is {q}.", f"{y} is {u}.",
                 f"If something is {p} and {q} then it is {z}."]
        if i % 3 == 0:
            facts.append(f"{x} is {q}.")
            ans, depth = "yes", 3
        elif i % 3 == 1:
            facts += [f"{x} is {t}.", f"{t} implies {q}."]
            ans, depth = "yes", 4
        else:
            facts.append(f"{x} is {u}.")
            ans, depth = "unknown", 0
        r.shuffle(facts)
        yield "conjunction", " ".join(facts + [f"Is {x} {z}?"]), ans, depth


def _nested(r):
    for i in range(4):
        x, y, z, u = r.sample("Elin Bert Rina Troy Ana Mira Cody Emma".split(), 4)
        obj, other = r.sample("ring kite boat violin truck bike".split(), 2)
        first, second = r.sample("blue red green pink yellow".split(), 2)
        facts = [f"{x} owns the {obj}.", f"The {obj} is {first}.",
                 f"{y} owns the {other}.", f"The {other} is {second}."]
        r.shuffle(facts)
        query = f"What color is the object that {x} owns?"
        yield "nested_color", " ".join(facts + [query]), first, 2
        country, capital = [("Italy", "Rome"), ("Japan", "Tokyo"),
                            ("Spain", "Madrid"), ("Egypt", "Cairo")][i]
        facts = [f"{x} lives in {country}.", f"{z} lives in Canada."]
        r.shuffle(facts)
        query = f"What is the capital of the country where {x} lives?"
        yield "nested_capital", " ".join(facts + [query]), capital, 2
        facts = [f"{y} is the parent of {x}.", f"{z} is the parent of {y}.",
                 f"{u} is the parent of {z}."]
        r.shuffle(facts)
        query = f"Who is the grandparent of {x}?"
        yield "nested_family", " ".join(facts + [query]), z, 2


def cases():
    """Yield (category, prompt, expected_as_string, depth)."""
    rng = Random(0xFD87F361E572F77B56AFB05EA40B1C9B)
    rows = [case for group in (_equations, _progressions, _transfers, _lists)
            for case in group(rng)]
    rows += [*_language(), *_conjunctions(rng), *_nested(rng)]
    rng.shuffle(rows)
    yield from rows

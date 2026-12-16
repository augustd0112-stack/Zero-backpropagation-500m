"""Independent exact-answer evaluation generator. Import only after model freeze.

The input and response formats are a public contract. Instances, combinations
and surface variants are private until the blind run. No model import, sampling
of model responses, selection by success or test-driven weight adjustment.

Depth is a problem annotation, not a measurement of internal network layers.
For arithmetic it counts primitive operations. For paths and proofs it counts
links. For retrieval it counts the final read and any required reference links.
Language and broad probes use the number of requested transformations or facts.
Unreachable goals have depth zero (there is no witness chain).
"""
from hashlib import sha256
from random import Random


_SEED = "bc4db59054701a6e837cdf395d8f03330646dccce122c90ba1775866f64c3a27"
SEED_SHA256 = "0b3d8969a8efba98dd61cadba4fd4a2c2b8847f696c2a37adef7d576f4c166d1"


def _stream(category):
    # Separate deterministic streams keep unrelated categories independent.
    return Random(int(sha256((_SEED + "/" + category).encode("ascii")).hexdigest(), 16))


def _atoms(rng, n):
    # One opaque, alphabetic token per variable. Never rely on a proper noun,
    # English plural morphology, or spelling a digit for variable identity.
    result = []
    while len(result) < n:
        item = "".join(rng.choice(chars) for chars in
                       ("bcdfghjklmnprstvz", "aeiou", "bgklmnprstvz", "aeiou", "bkmpvz"))
        if item not in result:
            result.append(item)
    return result


def _clauses(rng, facts, question):
    rng.shuffle(facts)
    return " ".join(facts + [question])


def _math():
    rng = _stream("math")
    for i in range(4):
        a, b, c, d = (rng.randint(10, 220) for _ in range(4))
        yield "arithmetic", f"Calculate {a} + {b} * {c} - {d}.", str(a+b*c-d), 3
        yield "arithmetic", f"What is ({a} minus {b}) times ({c} + {d})?", str((a-b)*(c+d)), 3
        yield "arithmetic", f"Evaluate -{a*b+3} / {b} + {c} % {d}", str(-a+c%d), 3
        yield ("arithmetic", f"Compute {a} * ({b} - ({c} + ({d} - {a})))",
               str(a*(b-(c+(d-a)))), 4)
    for op, word in enumerate(("add", "subtract", "multiply", "divide")):
        a, b = rng.randint(100, 999), rng.randint(10, 99)
        join = ("and", "from", "by", "by")[op]
        answer = (a+b, b-a, a*b, a//b)[op]
        yield "arithmetic", f"{word} {a} {join} {b}", str(answer), 1
    for op, delta, correct in [("=", 0, True), ("<", -1, False), (">", -1, True),
                               ("<=", 0, True), (">=", 1, False), ("=", 1, False)]:
        a, b, c = (rng.randint(8, 95) for _ in range(3))
        question = f"Is {a} * {b} - {c} {op} {a*b-c+delta}?"
        yield "verification", question, "yes" if correct else "no", 3
    a, b = rng.randint(100, 500), rng.randint(3, 65)
    for expr, depth in [(f"{a} / ({b} - {b})", 2), (f"{a} mod 0", 1),
                        (f"2147483647 + {a}", 1), (f"-2147483647 - {b}", 1),
                        (f"{100000+a} * {30000+b}", 1), (f"({b} - {b}) / 0", 2)]:
        yield "error_detection", "Compute " + expr, "error", depth


def _inventory():
    rng = _stream("inventory")
    for i in range(8):
        owner = "Mira" if i % 2 else "Owen"
        pronoun = "She" if i % 2 else "He"
        obj = rng.choice(["marbles", "oranges", "cards", "pencils"])
        n = rng.randint(53, 90)
        facts = [f"{owner} has {n} {obj}."]
        steps = 1 + i % 4
        for j in range(steps):
            amount = rng.randint(2, 11)
            positive = (i + j) % 2
            who = rng.choice([owner, pronoun])
            verb = rng.choice(["gets", "receives", "finds", "buys"] if positive
                              else ["loses", "gives away"])
            more = rng.choice(["more ", ""]) if positive else ""
            facts.append(f"{who} {verb} {amount} {more}{obj}.")
            n += amount if positive else -amount
        yield "inventory", " ".join(facts + [f"How many {obj} does {owner} have left?"]), str(n), steps


def _sequences():
    rng = _stream("progression")
    for i in range(12):
        a, b, c = rng.randint(2, 20), rng.randint(3, 9), rng.randint(2, 4)
        if i % 3 == 0:
            terms = [a + b*k for k in range(6)]
        elif i % 3 == 1:
            terms = [a * c**k for k in range(6)]
        else:
            terms = [a + b*k + c*k*(k-1)//2 for k in range(6)]
        shown = list(map(str, terms[:-1]))
        prompt = "Next " + " ".join(shown) if i % 2 else "What comes next: " + ", ".join(shown) + ", ?"
        yield "induction", prompt, str(terms[-1]), 2 if i % 3 != 2 else 3


def _language():
    rng = _stream("language")
    for subject, obj, base, third, past, pp, present_be, past_be in [
            ("my students", "the old car", "wash", "washes", "washed", "washed", "is", "was"),
            ("the girl", "your red books", "take", "takes", "took", "taken", "are", "were"),
            ("the children", "the flowers", "draw", "draws", "drew", "drawn", "are", "were"),
            ("the young teacher", "a ball", "catch", "catches", "caught", "caught", "is", "was")]:
        singular = subject in {"the girl", "the young teacher"}
        present = third if singular else base
        aux = "does" if singular else "do"
        active = f"{subject} {present} {obj}"
        passive = f"{obj} {present_be} {pp} by {subject}"
        past_active = f"{subject} {past} {obj}"
        past_passive = f"{obj} {past_be} {pp} by {subject}"
        prefix = rng.choice(["passive:", "make this sentence passive:"])
        yield "language", f"{prefix} {active}", passive, 1
        yield "language", f"active: {past_passive}", past_active, 1
        yield "language", f"question: {active}", f"{aux} {subject} {base} {obj}", 1
        yield "language", f"negate: {past_active}", f"{subject} did not {base} {obj}", 1
        yield "composition", f"past passive: {active}", past_passive, 2
        yield "composition", f"future active: {passive}", f"{subject} will {base} {obj}", 2
    for source, dest in [("these boys runs", "these boys run"),
                         ("the brown dog play", "the brown dog plays"),
                         ("she are happy", "she is happy"),
                         ("the mice was quiet", "the mice were quiet")]:
        yield "grammar", f"correct: {source}", dest, 1


def _deduction():
    rng = _stream("deduction")
    forms = ["All {} are {}.", "If something is {} then it is {}.", "{} implies {}."]
    for i in range(24):
        depth = 1 + i % 10
        actor, bystander, extra, goal, *chain = _atoms(rng, 4 + depth)
        facts = [f"{actor} is {chain[0]}.", f"{bystander} is {goal}.",
                 f"{extra} implies {chain[0]}."]
        facts.extend(rng.choice(forms).format(a,b) for a,b in zip(chain, chain[1:]))
        if i < 12:
            answer, target = "yes", chain[-1]
        elif i < 18:
            facts.append(f"{actor} is not {goal}.")
            answer, target, depth = "no", goal, 1
        else:
            answer, target, depth = "unknown", goal, 0
        yield "deduction", _clauses(rng, facts, f"Is {actor} {target}?"), answer, depth


def _order():
    rng = _stream("ordering")
    for high, low in [("older","younger"), ("faster","slower"),
                      ("heavier","lighter"), ("taller","shorter")]:
        for step, depth in enumerate([1, 3, 6, 10, 4]):
            u, v, *line = _atoms(rng, 3 + depth)
            facts = [f"{u} is {low} than {v}."]
            for x, y in zip(line, line[1:]):
                facts.append(rng.choice([f"{x} is {high} than {y}.", f"{y} is {low} than {x}."]))
            x, y = line[0], line[-1]
            if step % 2:
                x, y = y, x
            adjective = high if step < 2 else low
            verdict = "yes" if step in (0, 3) else "no"
            if step == 4:
                y, verdict, depth = v, "unknown", 0
            prompt = _clauses(rng, facts, f"Is {x} {adjective} than {y}?")
            yield "comparison", prompt, verdict, depth


def _locations():
    rng = _stream("locations")
    for i in range(16):
        depth = 1 + i % 8
        old, other, dummy, *chain = _atoms(rng, 4 + depth)
        facts = [f"{other} is inside {dummy}."]
        if i >= 8:
            facts.append(f"{chain[-2]} went to {old}.")
        for x, y in zip(chain[:-2], chain[1:-1]):
            facts.append(rng.choice([f"The {x} is in the {y}.", f"{x} is inside {y}."]))
        rng.shuffle(facts)
        action = rng.choice(["moved to", "went to"]) if i >= 8 else "is inside"
        facts.append(f"{chain[-2]} {action} {chain[-1]}.")
        prompt = " ".join(facts + [f"Where is {chain[0]}?"])
        yield "location", prompt, chain[-1], depth


def _memory():
    rng = _stream("retrieval")
    colors = ["red", "green", "blue", "yellow", "black", "white", "orange", "pink"]
    for mode in ("owner", "color"):
        for i, distractors in enumerate([1, 3, 7, 12, 17, 25, 33, 46]):
            tokens = _atoms(rng, 2 * (1 + distractors))
            persons = tokens[::2]
            things = tokens[1::2]
            if mode == "owner":
                q = f"Who has {things[0]}?"
                target = persons[0]
                facts = [f"{p} has {t}." for p, t in zip(persons, things)]
            else:
                q = f"What color is {things[0]}?"
                target = colors[i]
                facts = [f"{things[0]} is {target}."]
                facts += [f"{t} is {rng.choice(colors)}." for t in things[1:]]
            if i % 2 == 0:
                rng.shuffle(facts)
            yield "memory_" + mode, " ".join(facts + [q]), target, 1


def _plans():
    rng = _stream("plans")
    for i in range(20):
        length = 1 + i % 10
        path = _atoms(rng, 2*length + 5)
        direct, detour = path[:length+1], path[length+1:-2]
        source, target = direct[0], direct[-1]
        # Disjoint interiors and a strictly longer detour guarantee a unique
        # shortest path. A disconnected component tests unreachable goals.
        detour = [source] + detour + [target]
        edges = list(zip(direct, direct[1:])) + list(zip(detour, detour[1:]))
        edges += [(detour[1], source), (path[-2], path[-1])]
        if i % 4 == 3:
            result, depth, target = "unknown", 0, path[-1]
        else:
            result, depth = " ".join(direct), length
        facts = [rng.choice([f"{x} connects to {y}.", f"{x} -> {y}."]) for x,y in edges]
        prompt = _clauses(rng, facts, f"Path from {source} to {target}?")
        yield "planning", prompt, result, depth


def _facts():
    for country, city in [("Finland", "Helsinki"), ("Peru", "Lima"), ("France", "Paris"),
                          ("Ghana", "Accra"), ("Japan", "Tokyo"), ("Portugal", "Lisbon"),
                          ("Kenya", "Nairobi"), ("Canada", "Ottawa")]:
        yield "knowledge", f"What is the capital of {country}?", city, 1
    for element, symbol in [("tin", "Sn"), ("oxygen", "O"), ("lithium", "Li"),
                            ("gold", "Au"), ("silicon", "Si"), ("iron", "Fe"),
                            ("chlorine", "Cl"), ("sodium", "Na")]:
        yield "knowledge", f"What is the symbol for {element}?", symbol, 1


def _open():
    # These are deliberately beyond the declared grammar. They use unique,
    # short expected answers. Their exact match rate is a lower bound on
    # acceptable wording, not a universal measure of comprehension.
    rng = _stream("open")
    a, b = rng.randint(17, 30), rng.randint(4, 12)
    for q, expected, depth in [
        (f"What is {a} squared?", a*a, 1),
        (f"What is 25 percent of {4*a}?", a, 2),
        (f"What is the greatest common divisor of {3*b} and {7*b}?", b, 1),
        (f"Find the average of {a-b}, {a}, and {a+b}.", a, 3),
        (f"How many minutes are there in {b} hours?", b*60, 1),
        (f"Solve for x: 3x + {b} = {3*a+b}.", a, 2),
    ]:
        yield "open/math", q, str(expected), depth
    for q, expected, depth in [
        ("No glims are swens. Tavi is a glim. Is Tavi a swen?", "no", 2),
        ("Nia and Lev both own bikes. Lev also owns a sled. Who owns both a bike and a sled?", "Lev", 2),
        ("All fens are rens. No rens are gray. Can a fen be gray?", "no", 2),
        ("Ira is older than Jo but younger than Lin. Who is the oldest?", "Lin", 2),
        ("Sami has 8 shells. Bo has 3. Sami gives Bo 2 shells. How many shells does Bo now have?", "5", 1),
        ("Mo is the mother of Ada. Ada is the mother of Ty. Who is Ty's maternal grandmother?", "Mo", 2),
    ]:
        yield "open/reasoning", q, expected, depth
    for q, expected, depth in [
        ("Write the plural of goose.", "geese", 1),
        ("Put this in the past tense: the birds fly away.", "the birds flew away", 1),
        ("Passive: the fox steals the bread.", "the bread is stolen by the fox", 1),
        ("What is the first letter in the word lantern?", "l", 1),
        ("Reverse the letters in planet.", "tenalp", 1),
        ("Which word is the verb in 'Maria opens windows'?", "opens", 1),
    ]:
        yield "open/language", q, expected, depth
    for q, expected, depth in [
        ("Next Fibonacci number after 3, 5, 8, 13, 21?", "34", 1),
        ("One more symbol of the repeating pattern red blue green red blue green?", "red", 1),
        ("What comes next if we alternate adding 1 and doubling: 2, 3, 6, 7, 14, 15?", "30", 2),
        ("What is the next prime after 29?", "31", 1),
    ]:
        yield "open/induction", q, expected, depth
    for q, expected, depth in [
        ("What is the first letter of the capital of France?", "p", 2),
        ("How many letters are in the chemical symbol for iron?", "2", 2),
        ("If a box holds 4 pens and I have 3 full boxes, then lose 2 pens, how many pens remain?", "10", 2),
        ("Pia is in Rome. Rome is in Italy. What country is Pia in?", "Italy", 2),
        ("Paths go from Zim to Pir and from Pir to Ulm. How many edges from Zim to Ulm?", "2", 2),
        ("All squares are rectangles. Rex is a square. How many sides does Rex have?", "4", 2),
    ]:
        yield "open/composition", q, expected, depth
    for q, expected, depth in [
        ("The vase was red until I painted it blue. What color is the vase now?", "blue", 2),
        ("A green cup sits next to a pink mug. What color is the mug?", "pink", 1),
        ("Kai placed the ticket in a book. He put that book in a bag. Where is the book?", "bag", 2),
        ("Ava has a kite. She loans it to Ben. Who has the kite now?", "Ben", 2),
    ]:
        yield "open/memory", q, expected, depth


def cases():
    """Yield (category, prompt, expected_response, depth) in stable mixed order."""
    assert sha256(_SEED.encode("ascii")).hexdigest() == SEED_SHA256
    data = [row for gen in (_math, _inventory, _sequences, _language, _deduction,
                            _order, _locations, _memory, _plans, _facts, _open)
            for row in gen()]
    _stream("shuffle").shuffle(data)
    yield from data

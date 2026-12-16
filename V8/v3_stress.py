"""Post-freeze synthetic stress test. One process, one model, one turn per reset."""
from collections import Counter
from hashlib import sha256
import json
import operator
from pathlib import Path
from random import Random
import string

from chat_engine import Dialogue
from v3_freeze import OUT, verify

MODEL = "models/v3-500m.npz"
SEED = 0xF15417DC93B6
DEPTHS = (2, 4, 8, 16)
REPEATS = 8
MATH = {"+": operator.add, "-": operator.sub, "*": operator.mul}
LOGIC = {"and": operator.and_, "or": operator.or_, "xor": operator.xor}


def tree(rng, depth, ops):
    """Exact binary height, randomly oriented, with small branching subtrees."""
    if depth == 0:
        value = rng.choice((True, False)) if ops is LOGIC else rng.randint(1, 19)
        return str(value), value
    sides = [depth - 1, rng.randrange(min(depth, 3))]
    rng.shuffle(sides)
    (a, x), (b, y) = [tree(rng, d, ops) for d in sides]
    symbol = rng.choice(list(ops))
    value = ops[symbol](x, y)
    if abs(value) >= 2**30:
        raise OverflowError
    return f"({a} {symbol} {b})", value


def labels(rng, count):
    names = []
    while len(names) < count:
        name = "Z" + "".join(rng.choices(string.ascii_lowercase, k=7)) + "q"
        if name not in names:
            names.append(name)
    return names


def cases():
    rng = Random(SEED)
    for depth in DEPTHS:
        for rep in range(REPEATS):
            for task, ops in (("integer", MATH), ("boolean", LOGIC)):
                while True:
                    try:
                        text, value = tree(rng, depth, ops)
                    except OverflowError:
                        continue
                    if ops is MATH or value == bool(rep % 2):
                        break
                yield task, depth, rep, "Evaluate " + text, str(value)

            # Shuffled facts, randomly alternating direction. Ask the same
            # endpoint comparison twice, changing only the question wording.
            path = labels(rng, depth + 1)
            facts = [f"{a} is older than {b}." if rng.getrandbits(1)
                     else f"{b} is younger than {a}." for a, b in zip(path, path[1:])]
            rng.shuffle(facts)
            first, last = path[0], path[-1]
            if rep % 2:
                first, last = last, first
            context = " ".join(facts) + " "
            yield "age", depth, rep, context + f"Who is older, {first} or {last}?", path[0]
            yield "age_reworded", depth, rep, context + f"Which of {first} and {last} is older?", path[0]

            # One given, then exactly depth rules. Both polarities are always
            # present. Only one rule terminates the queried chain.
            who, other, *traits = labels(rng, depth + 3)
            facts = [f"{who} is {traits[0]}."]
            for a, b in zip(traits, traits[1:-1]):
                facts.append(f"If something is {a} then it is {b}.")
            pos, neg = traits[-2], other
            if rep % 2:
                pos, neg = neg, pos
            goal = traits[-1]
            facts += [f"If something is {pos} then it is {goal}.",
                      f"If something is {neg} then it is not {goal}."]
            rng.shuffle(facts)
            question = " ".join(facts) + f" Is {who} {goal}?"
            yield "deduction", depth, rep, question, "no" if rep % 2 else "yes"


def summarize(rows):
    return dict(correct=sum(r["ok"] for r in rows), total=len(rows))


def main():
    lock = verify()
    script_hash = sha256(Path(__file__).read_bytes()).hexdigest()
    samples = list(cases())
    assert len(samples) == len({c[3] for c in samples}) == 160
    fingerprint = sha256(json.dumps(samples, separators=(",", ":")).encode()).hexdigest()
    print("Generated before loading model:", fingerprint, flush=True)
    net = Dialogue(MODEL)
    rows = []
    for task, depth, rep, prompt, expected in samples:
        net.reset()
        try:
            reply = net.reply(prompt)
            ok = reply.strip().casefold() == expected.casefold()
        except (KeyError, ValueError) as error:
            reply, ok = repr(error), False
        rows.append(dict(task=task, depth=depth, rep=rep, prompt=prompt,
                         expected=expected, reply=reply, ok=ok))
        if len(rows) % 40 == 0:
            print("Depth", depth, summarize(rows[-40:]), flush=True)
    summary = {}
    for task in sorted({r["task"] for r in rows}):
        subset = [r for r in rows if r["task"] == task]
        summary[task] = dict(**summarize(subset), by_depth={
            d: summarize([r for r in subset if r["depth"] == d]) for d in DEPTHS})
    paired = Counter((a["ok"], b["ok"]) for a, b in
                     zip(rows[2::5], rows[3::5], strict=True))
    pairs = {"both": paired[True, True], "original_only": paired[True, False],
             "reworded_only": paired[False, True], "neither": paired[False, False]}
    report = dict(model=MODEL, model_sha256=lock["sha256"][MODEL],
                  script_sha256=script_hash, cases_sha256=fingerprint, seed=SEED,
                  protocol=[
                      "Synthetic post-freeze test of selected grammar families. No fitting.",
                      "Eight samples per task and depth. Single turn with reset per prompt.",
                      "Exact entire reply ignoring case and exterior whitespace only.",
                      "Expression depth is binary tree height. Integer intermediates have absolute value below 2**30.",
                      "Boolean values, correct age option positions and deduction labels are balanced at each depth.",
                      "Age depth counts shuffled edges. Age variants share facts, endpoints and expected names.",
                      "Deduction depth counts rules after the initial given. One extra rule has the opposite conclusion."],
                  total=summarize(rows), tasks=summary, paired_age=pairs, cases=rows)
    assert script_hash == sha256(Path(__file__).read_bytes()).hexdigest()
    (OUT / "stress.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(summary, pairs, report["total"])


if __name__ == "__main__":
    main()

"""Deterministic paired evaluation. No inference code is imported by the generator."""

import hashlib
import json
from pathlib import Path
import re


MODEL = "models/v3-500m.npz"
NAMES = ("Vela Torin Amri Selen Orlo Mavi Juna Elio Kavi Zaya Bren Nuri "
         "Luma Kora Tycho Xavi Eira Davi Mika Remi").split()
RULE = (
    "Score the final reply only. Casefold, strip surrounding whitespace, remove "
    "one final period or exclamation point and strip again. An optional exact "
    "plural unit listed on a numeric case may follow the answer after whitespace. "
    "Require full-string equality with the normalized key. No substring matching, "
    "number extraction, alternate phrasings or partial credit. A pair passes "
    "only if both independent conversations pass."
)


def normalize(text, unit):
    text = text.casefold().strip()
    if text.endswith((".", "!")):
        text = text[:-1].strip()
    if unit:
        text = re.sub(r"\s+" + re.escape(unit) + r"\Z", "", text)
    return text


def pair(category, index, versions, unit=None):
    cases = [{"messages": messages, "expected": str(answer)}
             for messages, answer in versions]
    if index % 2:
        cases.reverse()
    a, b = cases
    assert normalize(a["expected"], unit) != normalize(b["expected"], unit)
    assert len(a["messages"]) == len(b["messages"])
    # A single token substitution or insertion/deletion of the negation 'not'.
    edits = [(x.split(), y.split()) for x, y in zip(a["messages"], b["messages"])
             if x != y]
    assert len(edits) == 1
    x, y = edits[0]
    if len(x) == len(y):
        assert sum(u != v for u, v in zip(x, y)) == 1
    else:
        longer, shorter = sorted((x, y), key=len, reverse=True)
        assert longer.count("not") == 1
        assert [word for word in longer if word != "not"] == shorter
    return dict(category=category, id=f"{category}-{index + 1:02d}",
                unit=unit, cases=cases)


def build_pairs():
    traits = [("striped", "green"), ("fast", "red"), ("round", "heavy"),
              ("smooth", "blue"), ("soft", "small")]
    groups = [("trays", "muffins"), ("boxes", "pencils"), ("bags", "marbles"),
              ("shelves", "books"), ("baskets", "pears")]
    # Fixed leg, two possible perpendicular legs and their hypotenuses.
    walks = [(12, 5, 13, 9, 15), (15, 8, 17, 20, 25), (20, 15, 25, 21, 29),
             (24, 7, 25, 10, 26), (40, 9, 41, 30, 50)]
    pairs = []
    for i, name in enumerate(NAMES):
        feature, result = traits[i % 5]
        pairs.append(pair("logic", i, [
            ([f"{name} is {feature}. All {feature} things are {neg}{result}. "
              f"Is {name} {result}?"], answer)
            for neg, answer in [("", "yes"), ("not ", "no")]
        ]))

        # Both alternatives require two links in the same five-person ordering.
        order = [NAMES[(i + 3 * j) % len(NAMES)] for j in range(5)]
        assert len(set(order)) == 5
        relation = ["taller", "older", "faster", "heavier"][i % 4]
        facts = [f"{a} is {relation} than {b}." for a, b in zip(order, order[1:])]
        pairs.append(pair("comparison", i, [
            (facts + [f"Who is {relation}, {order[2]} or {order[j]}?"],
             order[min(2, j)]) for j in (0, 4)
        ]))

        container, item = groups[i % 5]
        count, each = 3 + i % 9, 4 + (7 * i) % 13
        pairs.append(pair("groups", i, [
            ([f"{name} has {n} {container} with {each} {item} in each. "
              f"How many {item} does {name} have in total?"], n * each)
            for n in (count, count + 2)
        ], item))

        def expression(n):
            b, c, d = 2 + i % 6, 3 + i % 7, 2 + i % 5
            return [
                (f"({n} + {b}) * {c} - {d}", (n + b) * c - d),
                (f"{n} * ({b} + {c}) + {d}", n * (b + c) + d),
                (f"({n} - {b}) * ({c} + {d})", (n - b) * (c + d)),
                (f"{n} + ({b} * {c}) - {d}", n + b * c - d),
                (f"({n} * {b} - {c}) + {d}", n * b - c + d),
            ][i % 5]

        pairs.append(pair("arithmetic", i, [
            ([f"What is {expr}?"], answer)
            for expr, answer in map(expression, (11 + i, 14 + i))
        ]))

        fixed, leg1, hyp1, leg2, hyp2 = walks[i % 5]
        scale = (1, 3, 7, 11)[i // 5]
        north = fixed * scale
        paths = []
        for leg, hyp in ((leg1, hyp1), (leg2, hyp2)):
            east, distance = leg * scale, hyp * scale
            assert north ** 2 + east ** 2 == distance ** 2
            paths.append(([f"I walk {north} steps north and {east} steps east. "
                           "What is the straight-line distance from my start in steps?"],
                          distance))
        pairs.append(pair("compass", i, paths, "steps"))

    assert len(pairs) == 100
    assert len({tuple(case["messages"]) for p in pairs for case in p["cases"]}) == 200
    return pairs


def summarize(pairs):
    return {
        "pairs": len(pairs),
        "both_correct": sum(p["both_correct"] for p in pairs),
        "changed_reply": sum(p["changed_reply"] for p in pairs),
        "individual_correct": sum(c["correct"] for p in pairs for c in p["cases"]),
        "individual_total": 2 * len(pairs),
    }


def main():
    from v3_freeze import verify, OUT
    lock = verify()
    from chat_engine import Dialogue
    pairs = build_pairs()
    dialogue = Dialogue(MODEL)
    for p in pairs:
        for case in p["cases"]:
            dialogue.reset()
            replies = [dialogue.reply(message) for message in case["messages"]]
            actual = normalize(replies[-1], p["unit"])
            case.update(replies=replies, normalized=actual,
                        correct=actual == normalize(case["expected"], p["unit"]))
        left, right = p["cases"]
        p["both_correct"] = left["correct"] and right["correct"]
        p["changed_reply"] = left["normalized"] != right["normalized"]
    categories = sorted({p["category"] for p in pairs})
    summary = {cat: summarize([p for p in pairs if p["category"] == cat])
               for cat in categories}
    summary["overall"] = summarize(pairs)
    report = dict(model=MODEL, model_sha256=lock["sha256"][MODEL],
                  script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  scoring=RULE, summary=summary, pairs=pairs)
    (OUT / "counter.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

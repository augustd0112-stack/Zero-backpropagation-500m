"""Run one frozen comparison with python v3_eval.py chat|reasoning|regression."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
import math
from multiprocessing import get_context
from pathlib import Path
from random import Random
import re
from statistics import median
import sys
from time import perf_counter


OUT = Path(__file__).resolve().parent / "v3_results"
MODELS = {"listener": "models/listener-500m.npz", "v3": "models/v3-500m.npz"}


def encode(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def peak_memory():
    """OS high-water mark for this model's entire worker, including loading."""
    if sys.platform == "win32":
        import psutil
        mem = psutil.Process().memory_info()
        return mem.peak_wset if hasattr(mem, "peak_wset") else mem.peak_rss
    import resource
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (
        1 if sys.platform == "darwin" else 1024
    )


def infer(path, conversations):
    sys.dont_write_bytecode = True
    from chat_engine import Dialogue

    start = perf_counter()
    net = Dialogue(path)
    load_ms = 1000 * (perf_counter() - start)
    outputs, times = [], []
    for messages in conversations:
        net.reset()
        replies = []
        for message in messages:
            start = perf_counter()
            answer = net.reply(message)
            times.append(1000 * (perf_counter() - start))
            if not isinstance(answer, str):
                raise TypeError("Expected a text reply")
            replies.append(answer)
        outputs.append(replies)
    peak = peak_memory()
    texts = [answer.strip() for replies in outputs for answer in replies]
    nonempty = [s for s in texts if s]
    metrics = {
        "path": path, "load_ms": load_ms, "turns": len(times),
        "nonempty": len(nonempty), "unique": len(set(texts)),
        "unique_nonempty": len(set(nonempty)), "median_ms": median(times),
        "p95_ms": sorted(times)[math.ceil(.95 * len(times)) - 1],
        "total_reply_ms": sum(times), "latencies_ms": times,
        "peak_rss_bytes": peak, "peak_rss_mib": peak / 2**20,
    }
    return outputs, metrics


def run_model(name, conversations):
    # A fresh worker prevents an earlier model's peak from affecting this one.
    with ProcessPoolExecutor(max_workers=1, mp_context=get_context("spawn")) as worker:
        return worker.submit(infer, MODELS[name], conversations).result()


def chat():
    from v3_blind import dialogues

    data = [(topic, list(messages)) for topic, messages in dialogues()]
    if len(data) != 24 or any(len(messages) != 4 for _, messages in data):
        raise ValueError("Expected 24 conversations with four turns each")
    rng = Random(0x80DFA24D63C7D2A982FDBB0C1FA95EF8)
    packet = {"dialogues": []}
    key = {"assignments": {}, "models": {}}
    for i, (topic, messages) in enumerate(data, 1):
        ident = f"D{i:02d}"
        a, b = rng.sample(list(MODELS), 2)
        key["assignments"][ident] = {"topic": topic, "A": a, "B": b}
        # Fix the field order before either model runs.
        turns = [{"turn": j, "user": msg, "A": None, "B": None}
                 for j, msg in enumerate(messages, 1)]
        packet["dialogues"].append({"id": ident, "turns": turns})

    for name in MODELS:
        outputs, key["models"][name] = run_model(name, [msgs for _, msgs in data])
        for conversation, replies in zip(packet["dialogues"], outputs, strict=True):
            labels = key["assignments"][conversation["id"]]
            side = "A" if labels["A"] == name else "B"
            for row, answer in zip(conversation["turns"], replies, strict=True):
                row[side] = answer
    payload = encode(packet)
    key["blind_sha256"] = hashlib.sha256(payload).hexdigest()
    key["timing"] = "Wall time around reply only, in dialogue and turn order. Nearest-rank p95."
    (OUT / "key.json").write_bytes(encode(key))
    (OUT / "blind.json").write_bytes(payload)
    print("Wrote 24 anonymous dialogues (96 paired turns). Keep key.json separate.")


def exact(text):
    # Preserve all internal spacing, signs, units and decimal points.
    return re.sub(r"[.?!\s]+\Z", "", text.casefold().lstrip())


def summary(rows):
    correct = sum(row["ok"] for row in rows)
    return {"correct": correct, "n": len(rows), "accuracy": correct / len(rows)}


def grouped(rows, field):
    groups = {}
    for row in rows:
        groups.setdefault(row[field], []).append(row)
    return {key: summary(group) for key, group in groups.items()}


def reasoning():
    from v3_blind import cases

    problems = [(cat, list(turns), expected, depth) for cat, turns, expected, depth in cases()]
    if len(problems) != 120 or any(not turns for _, turns, _, _ in problems):
        raise ValueError("Expected 120 problems, each with at least one turn")
    results = {"models": {}}
    for name in MODELS:
        outputs, metrics = run_model(name, [turns for _, turns, _, _ in problems])
        rows = []
        for i, (problem, replies) in enumerate(zip(problems, outputs, strict=True), 1):
            category, turns, expected, depth = problem
            actual = replies[-1]
            rows.append({
                "id": f"R{i:03d}", "category": category, "depth": depth,
                "turns": turns, "replies": replies, "expected": expected,
                "actual": actual, "ok": exact(actual) == exact(expected),
            })
        results["models"][name] = {
            **summary(rows), "categories": grouped(rows, "category"),
            "depths": grouped(rows, "depth"), "cases": rows, "metrics": metrics,
        }
        print(name, summary(rows), flush=True)
    (OUT / "reasoning.json").write_bytes(encode(results))


def regression():
    from challenge import cases as advanced
    from evaluate import normalize
    from holdout import cases

    suites = {"primary": list(cases()), "supplementary": list(advanced())}
    prompts = [[prompt] for suite in suites.values() for _, prompt, _, _ in suite]
    outputs, _ = run_model("v3", prompts)
    answers = iter(outputs)
    results = {}
    for label, suite in suites.items():
        by, records = {}, []
        for cat, prompt, expected, _ in suite:
            actual = next(answers)[0]
            passed = normalize(expected) == normalize(actual)
            counts = by.setdefault(cat, [0, 0])
            counts[0] += passed
            counts[1] += 1
            records.append([cat, prompt, expected, actual, passed])
        correct = sum(v[0] for v in by.values())
        results[label] = {"correct": correct, "n": len(records), "categories": by, "cases": records}
        print(label, correct, len(records), by, flush=True)
    (OUT / "regression.json").write_bytes(encode(results))


def main():
    sys.dont_write_bytecode = True
    modes = {"chat": chat, "reasoning": reasoning, "regression": regression}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=modes)
    args = parser.parse_args()
    from v3_freeze import verify
    if verify() is False:
        raise RuntimeError("Freeze verification failed")
    OUT.mkdir(exist_ok=True)
    modes[args.mode]()


if __name__ == "__main__":
    main()

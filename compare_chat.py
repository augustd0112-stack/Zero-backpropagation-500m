"""Generate a reviewer packet and a separate, private scoring key."""
import hashlib
import json
import math
from pathlib import Path
from random import Random
from statistics import median
from time import perf_counter


def _encode(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def main():
    from voice_freeze import verify
    if verify() is False:
        raise RuntimeError("Freeze verification failed")
    from voice_blind import dialogues
    from chat_engine import Dialogue

    cases = [(topic, list(messages)) for topic, messages in dialogues()]
    if len(cases) != 20 or any(len(messages) != 4 for _, messages in cases):
        raise ValueError("Expected 20 conversations with four turns each")
    paths = {"chat": "models/chat-500m.npz", "listener": "models/listener-500m.npz"}
    # The random stream is local. Nothing from it appears in the reviewer packet.
    rng = Random(0x1BA63EF2503CE8A55F9BA014C827D49F)
    packet = {"dialogues": []}
    key = {"assignments": {}, "models": {}}
    for i, (topic, messages) in enumerate(cases, 1):
        ident = f"D{i:02d}"
        a, b = rng.sample(list(paths), 2)
        key["assignments"][ident] = {"topic": topic, "A": a, "B": b}
        # Preallocate fields in a fixed order to avoid disclosing inference order.
        turns = [{"turn": j, "user": msg, "A": None, "B": None}
                 for j, msg in enumerate(messages, 1)]
        packet["dialogues"].append({"id": ident, "turns": turns})

    for name, path in paths.items():
        start = perf_counter()
        net = Dialogue(path)
        load_ms = 1000 * (perf_counter() - start)
        replies, times = [], []
        for conversation in packet["dialogues"]:
            net.reset()
            labels = key["assignments"][conversation["id"]]
            side = "A" if labels["A"] == name else "B"
            for row in conversation["turns"]:
                start = perf_counter()
                answer = net.reply(row["user"])
                times.append(1000 * (perf_counter() - start))
                if not isinstance(answer, str):
                    raise TypeError("Expected a text reply")
                row[side] = answer
                replies.append(answer.strip())
        del net
        nonempty = [s for s in replies if s]
        key["models"][name] = {
            "path": path, "load_ms": load_ms, "turns": len(times),
            "nonempty": len(nonempty), "unique": len(set(replies)),
            "unique_nonempty": len(set(nonempty)),
            "median_ms": median(times), "p95_ms": sorted(times)[math.ceil(.95*len(times))-1],
            "total_reply_ms": sum(times), "latencies_ms": times,
        }
    out = Path("voice_results")
    out.mkdir(exist_ok=True)
    data = _encode(packet)
    key["blind_sha256"] = hashlib.sha256(data).hexdigest()
    key["timing"] = "Wall time around reply only, in dialogue and turn order. Nearest-rank p95."
    (out / "key.json").write_bytes(_encode(key))
    (out / "blind.json").write_bytes(data)
    print("Wrote 20 anonymous dialogues (80 paired turns). Keep key.json separate.")


if __name__ == "__main__":
    main()

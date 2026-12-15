"""Freeze both scales of the listener and the comparison before opening test data."""
import json
from pathlib import Path
from chat_freeze import digest, model, verify as first

OUT = Path("voice_results")
LOCK = OUT / "freeze.json"
CASES = "5aa46fd783f6b8bcf41127d4ae3007d38ba1e5fab89f4108cbef5039f9171bc8"

def verify():
    first()
    record = json.loads(LOCK.read_text())
    assert record["sha256"]["voice_blind.py"] == CASES
    for name, expected in record["sha256"].items():
        if digest(name) != expected:
            raise RuntimeError("Changed after freeze: " + name)
    return record

if __name__ == "__main__":
    if not LOCK.exists():
        first()
        OUT.mkdir(exist_ok=True)
        paths = ["dialogue_v2/compile_listener.py", "dialogue_v2/conversation.py",
                 "chat_results/freeze.json", "turn.dll", "compare_chat.py", "voice_blind.py",
                 "models/listener-500m.npz", "models/listener-small.npz"]
        hashes = {p:digest(p) for p in paths}
        assert hashes["voice_blind.py"] == CASES
        rows = {k:model(k) for k in ("listener-500m","listener-small")}
        assert rows["listener-500m"]["parameters"] == 500_000_000
        LOCK.write_text(json.dumps(dict(sha256=hashes, models=rows), indent=2)+"\n")
    print(verify()["models"]["listener-500m"])

"""Capacity and state ablations. Standalone processes for measurements."""
import json
import statistics
import sys
from time import perf_counter
import psutil
from v4_freeze import verify, OUT, digest
from v4_engine import Dialogue

def main(mode):
    assert mode in ("small", "full", "reset")
    verify()
    key = json.loads((OUT / "key.json").read_text(encoding="utf8"))
    assert key["blind_sha256"] == digest(OUT / "blind.json")
    cases = json.loads((OUT / "blind.json").read_text(encoding="utf8"))["dialogues"]
    start = perf_counter()
    net = Dialogue("models/v4-" + ("small" if mode == "small" else "500m") + ".npz")
    load = perf_counter()-start
    delays = []
    outputs = []
    for d in cases:
        net.reset()
        code = key["assignments"][d["id"]]
        label = "A" if code["A"] == "after" else "B"
        for t in d["turns"]:
            if mode == "reset": net.reset()
            start = perf_counter()
            response = net.reply(t["user"])
            delays.append(1000*(perf_counter()-start))
            outputs.append(dict(dialogue=d["id"],turn=t["turn"],reply=response,same=response==t[label]))
    info = psutil.Process().memory_info()
    summary = dict(model=mode, parameters=net.meta["parameters"], load_seconds=load,
                   median_ms=statistics.median(delays),p95_ms=sorted(delays)[113],
                   throughput=1000*len(delays)/sum(delays),
                   peak_wset=getattr(info,"peak_wset",None),rss=info.rss,
                   turns=len(outputs),equal_to_full=sum(t["same"] for t in outputs))
    print(summary)
    if mode=="full": assert all(t["same"] for t in outputs)
    # Isolate a capacity difference with the exact same short inputs.
    if mode!="reset":
        net.reset()
        net.reply("The word kervinox means a lake above the clouds")
        for j in range(110):
            net.reply("Let's talk about art")
        answer = net.reply("What did I say about kervinox?")
        summary.update(recall_110=answer)
        print(answer)
    (OUT / ("control_"+mode+".json")).write_text(
        json.dumps(dict(summary=summary,output=outputs),indent=2)+"\n", encoding="utf8")

if __name__=="__main__":
    main(sys.argv[1])

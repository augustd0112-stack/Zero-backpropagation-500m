"""Post-freeze measurement of explanation coverage on held-out turns."""
from v5_engine import Dialogue
from v5_eval import read, save
from v5_freeze import verify
from v5_witness_check import check
import re

EQUATION = re.compile(r"(-?\d+) (\+|-|\*|div|mod) (-?\d+) = (-?\d+)")

def main():
    verify()
    model = Dialogue("models/v5-500m.npz")
    audit = {}
    for suite in ("reasoning", "chat"):
        rows = []
        for c in read("v5-500m-" + suite)["cases"]:
            model.reset()
            for index, (prompt, expected) in enumerate(zip(c["input"], c["replies"], strict=True)):
                reply = model.reply(prompt)
                if reply != expected:
                    raise AssertionError((suite, c["index"], index, reply, expected))
                lines = model.last_reasoning.splitlines()
                eqs = [m.groups() for s in lines if (m := EQUATION.fullmatch(s))]
                bad = sum(int(value) != check(int(a), op, int(b)) for a, op, b, value in eqs)
                rows.append(dict(case=c["index"], turn=index+1, final=index+1==len(c["input"]),
                                 category=c["category"], steps=lines, equations=len(eqs),
                                 bad_equations=bad, ok=c["ok"] if index+1==len(c["input"]) else None))
        finals = [r for r in rows if r["final"]]
        with_steps = [r for r in finals if r["steps"]]
        info = dict(turns=len(rows), with_steps=sum(bool(r["steps"]) for r in rows),
                    final_turns=len(finals), final_with_steps=len(with_steps),
                    equations=sum(r["equations"] for r in rows),
                    bad_equations=sum(r["bad_equations"] for r in rows))
        if suite == "reasoning":
            info["correct_with_steps"] = sum(r["ok"] for r in with_steps)
            info["correct_without_steps"] = sum(r["ok"] for r in finals if not r["steps"])
        print(suite, info, flush=True)
        audit[suite] = dict(summary=info, rows=rows)
    save("trace_audit", audit)

if __name__ == "__main__":
    main()

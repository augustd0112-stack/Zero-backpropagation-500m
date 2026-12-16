"""Differential checks of the native threshold-RNN executor.

    py -3 verify_kernel.py
    py -3 verify_kernel.py --model models/core.npz

The reference uses unbounded Python integers, a bytearray for all activations,
and no early stopping, sparse-library operations, or native computation.
The tokenizer and prompt framing are shared. This checks execution of encoded
networks, not the correctness of the compiler, tokenizer or language answers.
Use only models built locally by the compiler.
"""
from argparse import ArgumentParser
import hashlib
import json
from random import Random
from time import perf_counter

import numpy as np

from circuits import Circuit, Token
from engine import Network, detokenize, frame, tokenize


class Reference:
    """Literal interpreter of the archived threshold rows and recurrence map."""
    def __init__(self, model):
        self.size = model.meta["size"]
        self.ticks = model.meta["ticks"]
        self.rows = model.data["rows"].tolist()
        self.blocks = model.data["blocks"].tolist()
        self.links = model.data["links"].tolist()

    def run(self, tape):
        # Construct the full clock schedule directly from the number of
        # source tokens. The terminal tick reads out without another commit.
        count = len(tape) - self.ticks - 1
        if count < 0 or self.ticks < 1:
            raise ValueError("expected source tokens, an EOS and padding")
        clocks = [1]*count + [2]
        if self.ticks > 1:
            clocks += [16] + [4]*(self.ticks-2)
        clocks += [8]
        x = bytearray(self.size)
        x[1] = 1
        rows = self.rows
        for phase, encoded in zip(clocks, tape, strict=True):
            x[2:2+len(encoded)] = encoded.tobytes()
            for mask, pos, stop in self.blocks:
                if not phase & mask:
                    continue
                while pos < stop:
                    out, cutoff, degree = rows[pos:pos+3]
                    pos += 3
                    end = pos + degree*2
                    charge = 0
                    while pos < end:
                        charge += x[rows[pos]] * rows[pos+1]
                        pos += 2
                    x[out] = charge >= cutoff
            if phase != 8:
                # Keep a snapshot independently from the native scratch
                # scheme. In particular, cyclic assignments are simultaneous.
                previous = x[:]
                for mask, dst, src in self.links:
                    if phase & mask:
                        x[dst] = previous[src]
        return bytes(x)


def native_state(model, tape):
    """Capture even unexposed hidden neurons, before any decoder is used."""
    tape = np.ascontiguousarray(tape, dtype=np.uint8)
    r,b,l = (model.data[k] for k in ("rows","blocks","links"))
    x = np.zeros(model.meta["size"], dtype=np.uint8)
    scratch = np.empty(len(l), dtype=np.uint8)
    model.lib.forward(x.ctypes.data,tape.ctypes.data,len(tape),tape.shape[1],
                      r.ctypes.data,b.ctypes.data,len(b),l.ctypes.data,len(l),
                      model.meta["ticks"],scratch.ctypes.data)
    return x.tobytes()


def compare(net, ref, tape, label):
    expected = ref.run(tape)
    got = native_state(net, tape)
    if got != expected:
        diff = [i for i,(a,b) in enumerate(zip(expected,got)) if a != b]
        i = diff[0]
        raise AssertionError(f"{label}: {len(diff)} wire differences. Wire {i} "
                             f"reference={expected[i]}, native={got[i]}")
    return expected


def stress_net(ticks, fixed):
    """Alternating shift cells, clock counters and an irregular signed network."""
    c = Circuit()
    t = Token(c)
    # A two-state oscillator distinguishes synchronous from in-place updates.
    a,b = c.reg(2)
    with c.phase("read" if fixed else "always"):
        c.set(a,c.mux(t.first,1,b))
        c.set(b,c.mux(t.first,0,a))
    clocks = {}
    for name in ("init","read","end","prepare","think","last","always"):
        with c.phase(name):
            bit = c.bit()
            clocks[name] = bit
            c.set(bit, bit if fixed and name in ("think","always") else c.inv(bit))

    rng = Random(52391)
    bank = c.reg(28)
    pool = [a,b,*clocks.values(),*bank,*t.id,*t.value,t.end,t.word,t.pad,t.number]
    phases = list(clocks)
    for i in range(121):
        with c.phase(phases[i % len(phases)]):
            # Force both signs and exact equality cases. Every new neuron
            # may also use a neuron updated under a different clock mask.
            sources = rng.sample(pool, rng.randrange(2,14))
            terms = [(s,rng.choice((-7,-3,-1,1,2,5))) for s in sources]
            v = c.threshold(terms, rng.randrange(-3,5))
            pool.append(v)
    for i,q in enumerate(bank):
        with c.phase("read" if fixed else phases[i % len(phases)]):
            c.set(q,c.xor(pool[-1-i],bank[(i+1)%len(bank)]))
    # The fixed variant has no changing register after prepare, which tests
    # final readout after the native fixed-point shortcut.
    with c.phase("last"):
        tap = c.xor(t.pad,c.any(a,pool[-1]))
    return Network(c.pack(t,{"swap":[a,b],"tap":tap},ticks)), (a,b), clocks


def stress(trials):
    rng = Random(718113)
    count = bits = 0
    for fixed in (False,True):
        for ticks in (2,3,5,17,40):
            net,swap,clocks = stress_net(ticks,fixed)
            ref = Reference(net)
            for i in range(trials):
                n = i if i < 4 else rng.randrange(4,35)
                tape = np.zeros((n+1+ticks,53), np.uint8)
                for j in range(n):
                    tape[j,3:] = [rng.getrandbits(1) for _ in range(50)]
                tape[0,0] = tape[n,1] = 1
                tape[n+1:,2] = 1
                label = f"stress fixed={fixed} ticks={ticks} trial={i}"
                state = compare(net,ref,tape,label)
                # Explicit invariants are independent of both interpreters.
                commits = n+1 if fixed else n+ticks
                if [state[q] for q in swap] != [commits%2,1-commits%2]:
                    raise AssertionError(f"{label}: swap parity")
                expected = {"init":n,"read":n+1,"end":1,"prepare":1,"last":0,
                            "think":0 if fixed else ticks-1,"always":0 if fixed else n+ticks}
                for phase,w in clocks.items():
                    if state[w] != expected[phase]%2:
                        raise AssertionError(f"{label}: {phase} parity")
                count += 1
                bits += len(state)
    return {"stress_tapes":count,"final_wire_values":bits,"mismatches":0}


def prompt_checks(path,prompts):
    net = Network(path)
    ref = Reference(net)
    for prompt in prompts:
        tape,_ = frame(tokenize(prompt),net.vocab,net.meta["ticks"])
        start = perf_counter()
        state = compare(net,ref,tape,prompt)
        elapsed = perf_counter()-start
        decoded,words = net.raw(prompt)
        for name,wires in net.meta["outputs"].items():
            if isinstance(wires,int):
                wires = [wires]
            value = sum(state[k]<<i for i,k in enumerate(wires))
            if decoded[name] != value:
                raise AssertionError(f"{prompt!r}: native output {name} differs")
        text = detokenize([words.get(v,"<?>") for v in decoded.values() if v])
        yield {"model":str(path),"prompt":prompt,"response":text,
               "steps_in_reference":len(tape),"final_wire_values":len(state),
               "mismatches":0,"state_sha256":hashlib.sha256(state).hexdigest(),
               "comparison_seconds":round(elapsed,3)}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--model",help="Optional local weight archive")
    parser.add_argument("--prompt",action="append",help="Use these prompts instead of the defaults")
    parser.add_argument("--trials",type=int,default=8,help="Stress tapes per clock configuration")
    args = parser.parse_args()
    if args.trials < 1 or (args.prompt and not args.model):
        parser.error("Use positive --trials and pass --model when supplying prompts")
    print(json.dumps(stress(args.trials)),flush=True)
    if args.model:
        probes = args.prompt or [
            "What is 13 * (20 - 7)?",
            "Passive: the quiet artists draw pictures.",
            "A is taller than B. B is taller than C. Is A taller than C?",
        ]
        for result in prompt_checks(args.model,probes):
            print(json.dumps(result),flush=True)


if __name__ == "__main__":
    main()

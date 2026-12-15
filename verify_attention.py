"""Cross-check turn attention, selection, projection and shifts on synthetic histories.

Use the same directory and OpenCL installation as gpu_verify.py. The independent
oracle uses ordinary 16-bit word equality, masked set membership and array copies.
The native CPU kernel and both OpenCL kernels instead consume actual coefficients.
This is a functional component test, not a conversation or throughput benchmark.
"""
import argparse
import ctypes as ct
import hashlib
import json
from pathlib import Path
import sys
from time import perf_counter

import numpy as np
from gpu_verify import _devices, cl


_CL = """
// Each work item independently computes one position using the serialized weights.
__kernel void score_rows(__global const uchar *memory, __global const char *bank,
                         __global const int *offset, __global const uchar *length,
                         __global const uchar *key, __global const uchar *valid,
                         __global int *score) {
    const int i = get_global_id(0), k = length[i], stride = 98*k + 2;
    const int base = offset[i], votes = base + 8*stride;
    int result = bank[votes+8];
    for (int h=0; h<8; h++) {
        int head = base + h*stride;
        int pool = head + 97*k;
        int activation = bank[pool+k] * valid[h];
        for (int j=0; j<k; j++) {
            int word = head + 97*j, sum = 0;
            for (int b=0; b<16; b++) {
                int a = word + 6*b;
                int x = key[16*h+b], y = memory[768*i+16*j+b];
                int both = bank[a]*x + bank[a+1]*y >= bank[a+2];
                sum += bank[a+3]*both + bank[a+4]*x + bank[a+5]*y;
            }
            activation += bank[pool+j] * (sum >= bank[word+96]);
        }
        result += bank[votes+h] * (activation >= bank[pool+k+1]);
    }
    score[i] = result;
}

// Stable maximum with a null selection at nonpositive scores.
__kernel void read_value(__global const uchar *memory, __global const char *bank,
                         __global const int *offset, __global const uchar *length,
                         __global const int *score, int n, __global int *hit,
                         __global uchar *out) {
    int high=0, win=-1;
    for (int i=0; i<n; i++) {
        if (score[i] > high) { high = score[i]; win = i; }
    }
    hit[0] = win;
    int bits = win < 0 ? 0 : 16*length[win];
    for (int j=0; j<bits; j++)
        out[j] = (memory[768*win+j] * bank[offset[win+1]-2*bits+j] > 0);
    for (int j=bits; j<768; j++) out[j]=0;
}

// Double buffering gives synchronous movement. Inactive tails stay untouched.
__kernel void shift_rows(__global const uchar *memory, __global const char *bank,
                         __global const int *offset, __global const uchar *length,
                         __global const uchar *incoming, __global uchar *next) {
    const int j = get_global_id(0), i = j/768, b = j%768, limit = 16*length[i];
    if (b >= limit) { next[j]=memory[j]; return; }
    const int source = i ? memory[j-768] : incoming[b];
    next[j] = source * bank[offset[i+1]-limit+b] > 0;
}
"""


def _bits(words):
    raw = np.ascontiguousarray(words, dtype="<u2").view(np.uint8)
    return np.unpackbits(raw, bitorder="little").reshape(*words.shape, 16)


def _expected(words, mask, keys, enabled):
    # 2*(x AND y) - x - y equals -XOR(x,y). Thus the summed bit test
    # accepts exactly equal IDs. Each enabled head votes once, even on repeats.
    scores = np.full(len(words), -1, np.int32)
    for key, active, vote in zip(keys, enabled, range(10, 2, -1)):
        if active:
            scores += np.any((words == key) & mask, axis=1) * np.int32(vote)
    top = int(scores.argmax())
    hit = top if scores[top] > 0 else -1
    selected = np.zeros(48, np.uint16)
    if hit >= 0:
        selected[mask[hit]] = words[hit, mask[hit]]
    return scores, hit, _bits(selected)


class _CPU:
    def __init__(self, history, bank, lengths, offsets):
        name = "turn.dll" if sys.platform == "win32" else "turn.so"
        self.lib = ct.CDLL(str(Path(__file__).resolve().with_name(name)))
        p, i = ct.c_void_p, ct.c_int
        self.lib.attend.argtypes = [p, p, p, p, p, p, i, p]
        self.lib.attend.restype = i
        self.lib.shiftbank.argtypes = [p, p, p, p, i]
        self.lib.shiftbank.restype = None
        self.history = history.copy()
        self.args = (bank.ctypes.data, lengths.ctypes.data, len(lengths))
        self.info = {"device": name}

    def run(self, key, enabled):
        scores = np.empty(len(self.history), np.int32)
        value = np.full((48, 16), 255, np.uint8)
        hit = self.lib.attend(value.ctypes.data, self.history.ctypes.data, key.ctypes.data,
                              enabled.ctypes.data, *self.args, scores.ctypes.data)
        return scores, hit, value

    def shift(self, incoming):
        self.lib.shiftbank(self.history.ctypes.data, incoming.ctypes.data, *self.args)
        return self.history


class _GPU:
    def __init__(self, board, device, history, bank, lengths, offsets):
        ctx = cl.Context([device])
        self.q = cl.CommandQueue(ctx)
        self.info = {"board": board, "device": device.name, "driver": device.driver_version}
        prg = cl.Program(ctx, _CL).build()
        self.score, self.select, self.move = prg.score_rows, prg.read_value, prg.shift_rows
        m = cl.mem_flags
        self.args = [cl.Buffer(ctx, m.READ_ONLY | m.COPY_HOST_PTR, hostbuf=a)
                     for a in (bank, offsets, lengths)]
        self.mem = cl.Buffer(ctx, m.READ_WRITE | m.COPY_HOST_PTR, hostbuf=history)
        self.other = cl.Buffer(ctx, m.READ_WRITE, history.nbytes)
        self.n = len(lengths)
        self.key = cl.Buffer(ctx, m.READ_ONLY, 128)
        self.active = cl.Buffer(ctx, m.READ_ONLY, 8)
        self.incoming = cl.Buffer(ctx, m.READ_ONLY, 768)
        self.scores = cl.Buffer(ctx, m.READ_WRITE, 4*self.n)
        self.hit = cl.Buffer(ctx, m.WRITE_ONLY, 4)
        self.value = cl.Buffer(ctx, m.WRITE_ONLY, 768)

    def run(self, key, enabled):
        cl.enqueue_copy(self.q, self.key, key)
        cl.enqueue_copy(self.q, self.active, enabled)
        self.score(self.q, (self.n,), None, self.mem, *self.args, self.key, self.active, self.scores)
        self.select(self.q, (1,), None, self.mem, *self.args, self.scores, np.int32(self.n),
                    self.hit, self.value)
        scores, hit, value = np.empty(self.n, np.int32), np.empty(1, np.int32), np.empty((48, 16), np.uint8)
        for dst, src in ((scores,self.scores), (hit,self.hit), (value,self.value)):
            cl.enqueue_copy(self.q, dst, src)
        return scores, int(hit[0]), value

    def shift(self, incoming):
        cl.enqueue_copy(self.q, self.incoming, incoming)
        self.move(self.q, (self.n*768,), None, self.mem, *self.args, self.incoming, self.other)
        self.mem, self.other = self.other, self.mem
        current = np.empty((self.n, 48, 16), np.uint8)
        cl.enqueue_copy(self.q, current, self.mem)
        return current


def _check(report, case, field, actual, expected):
    bad = np.asarray(actual) != expected
    count = int(np.count_nonzero(bad))
    report["mismatches"][field] += count
    if count and "first_failure" not in report:
        pos = int(bad.argmax())
        report["first_failure"] = dict(case=case, field=field, flat_index=pos,
                                       actual=int(np.asarray(actual).flat[pos]),
                                       expected=int(np.asarray(expected).flat[pos]))


def verify(lengths, bank, seed=3244619):
    started = perf_counter()
    n = lengths.size
    if (lengths.dtype != np.uint8 or lengths.shape != (n,) or not 3 <= n < 100000
            or lengths.min() < 8 or lengths.max() > 48 or np.any(lengths[1:] > lengths[:-1])):
        raise ValueError("Expected decreasing lengths in 8..48 for at least three rows")
    lengths = np.ascontiguousarray(lengths)
    offsets = np.r_[0, np.cumsum(816*lengths.astype(np.int64)+25)]
    if offsets[-1] > 500_000_000 or bank.dtype != np.int8 or bank.shape != (offsets[-1],):
        raise ValueError("Invalid signed coefficient array or dimensions")
    offsets = offsets.astype(np.int32)
    bank = np.ascontiguousarray(bank)
    rng = np.random.Generator(np.random.PCG64(seed))
    words = rng.integers(1, 60000, (n, 48), dtype=np.uint16)
    mask = np.arange(48)[None, :] < lengths[:, None]
    poison, crossing = 65000, 65001
    words[~mask] = poison
    keys = rng.choice(np.arange(61000, 64000, dtype=np.uint16), size=8, replace=False)
    # All partial match subsets, then one perfect match at the oldest age.
    rows = np.arange(n)
    subsets = rows % 255
    subsets[:2] = 15
    for h in range(8):
        ids = rows[(subsets & (1 << h)) != 0]
        words[ids, (ids*3+h) % lengths[ids]] = keys[h]
    words[0, 4:8] = keys[:4]
    words[-1, -8+int(lengths[-1]):int(lengths[-1])] = keys
    edges = np.flatnonzero(lengths[:-1] != lengths[1:])
    # The word at the first discarded column must disappear on the next shift.
    words[edges, lengths[edges+1]] = crossing
    history = _bits(words)
    args = (history, bank, lengths, offsets)
    cpu = _CPU(*args)
    gpus = [_GPU(name, dev, *args) for name,dev in _devices()]
    targets = [cpu, *gpus]
    for t in targets:
        t.info["mismatches"] = dict(scores=0, winners=0, projected_bits=0, shifted_bits=0)
    cases, shifts = [], 0

    def run(label, ids=keys, active=(1,)*8, require=None):
        enabled = np.array(active, dtype=np.uint8)
        scores, hit, value = _expected(words, mask, ids, enabled)
        if require is not None and hit != require:
            raise RuntimeError(f"Synthetic fixture failed in {label}")
        cases.append(dict(case=label, expected_index=hit, max_score=int(scores.max()),
                          positive_positions=int(np.count_nonzero(scores > 0)),
                          score_sha256=hashlib.sha256(scores).hexdigest()))
        query = _bits(ids)
        for t in targets:
            result, winner, projection = t.run(query, enabled)
            _check(t.info, label, "scores", result, scores)
            _check(t.info, label, "winners", winner, hit)
            _check(t.info, label, "projected_bits", projection, value)

    run("unique_oldest", require=n-1)
    run("sparse_head_mask", keys[::-1], (1,0,1,1,0,1,0,1))
    run("repeated_keys_recent_tie", np.tile(keys[:4], 2), require=0)
    run("all_heads_disabled", active=(0,)*8, require=-1)
    run("ignored_tail", np.full(8, poison, np.uint16), require=-1)
    probe = np.full(8, crossing, np.uint16)
    if len(edges):
        run("before_width_drop", probe, require=int(edges[0]))
    for step in range(3):
        incoming = rng.integers(1, 60000, 48, dtype=np.uint16)
        if step == 0:
            incoming[:8] = keys[::-1]
        sources = np.vstack((incoming, words[:-1]))
        np.copyto(words, sources, where=mask)
        expected = _bits(words)
        name = f"shift_{step+1}"
        for t in targets:
            _check(t.info, name, "shifted_bits", t.shift(_bits(incoming)), expected)
        shifts += 1
        run("after_" + name, require=step)
        if step == 0 and len(edges):
            run("after_width_drop", probe, require=-1)
    return dict(method="Synthetic full history vs uint16 membership and masked copy oracle",
                scope="Attention only. Indices start at zero for newest. Minus one means no hit.",
                seed=seed, turns=n, attention_parameters=int(bank.size),
                attention_sha256=hashlib.sha256(bank).hexdigest(),
                widths={str(k):int(np.sum(lengths == k)) for k in np.unique(lengths)},
                inactive_word_slots=int((~mask).sum()), shift_count=shifts,
                checks_per_backend=dict(scores=n*len(cases), winners=len(cases),
                                        projected_bits=768*len(cases), shifted_bits=shifts*n*768),
                cases=cases, cpu=cpu.info, devices=[g.info for g in gpus],
                passed=all(not any(t.info["mismatches"].values()) for t in targets),
                elapsed_seconds=perf_counter()-started)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("save", type=Path, nargs="?")
    args = parser.parse_args()
    with np.load(args.archive, allow_pickle=False) as archive:
        report = verify(archive["ages"], archive["attention"])
    output = json.dumps(report, indent=2)
    print(output)
    if args.save:
        args.save.write_text(output + "\n", encoding="utf-8")
    return int(not report["passed"])


if __name__ == "__main__":
    raise SystemExit(main())

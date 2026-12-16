"""Compare isolated threshold rows on two AMD GPUs with a NumPy CSR oracle.

Run with PYTHONPATH=.gpu and py -3 gpu_verify.py file.npz [save.json].
Independent random inputs replace ALL upstream signals except constants.
This tests row arithmetic only. It does not execute a sequence or measure
language model throughput, accuracy, or the correctness of network wiring.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
from time import perf_counter

os.environ.setdefault("PYOPENCL_NO_CACHE", "1")
import numpy as np
import pyopencl as cl


KERNEL = """
__kernel void threshold(__global const int *records, __global const int *starts,
                        __global const uchar *x, __global uchar *out) {
    const size_t i = get_global_id(0);
    size_t p = starts[i];
    const int k = records[p+1], n = records[p+2];
    long acc = 0;
    p += 3;
    for (int j = 0; j < n; ++j, p += 2)
        acc += (long)x[records[p]] * (long)records[p+1];
    out[i] = (uchar)(acc >= (long)k);
}
"""


def _starts(rows):
    p = 0
    while p < rows.size:
        if p + 3 > rows.size or rows[p+2] < 0:
            raise ValueError(f"Malformed row at word {p}")
        yield p
        p += 3 + 2 * int(rows[p+2])
    if p != rows.size:
        raise ValueError("Truncated source/weight list")


def _devices():
    candidates = []
    for platform in cl.get_platforms():
        for device in platform.get_devices(device_type=cl.device_type.GPU):
            try:
                board = device.board_name_amd
            except (AttributeError, cl.Error):
                continue
            candidates.append((board.strip(), device))
    for model in ("R9700", "7900 XT"):
        match = next(((b,d) for b,d in candidates if b.endswith(model)), None)
        if match is None:
            raise RuntimeError(f"Required AMD GPU {model} unavailable")
        yield match


class _Runner:
    def __init__(self, board, device, rows, starts, size):
        ctx = cl.Context([device])
        self.queue = cl.CommandQueue(ctx, properties=cl.command_queue_properties.PROFILING_ENABLE)
        self.kernel = cl.Program(ctx, KERNEL).build().threshold
        flags = cl.mem_flags
        self.x = cl.Buffer(ctx, flags.READ_ONLY, size)
        self.output = np.empty(starts.size, dtype=np.uint8)
        self.y = cl.Buffer(ctx, flags.WRITE_ONLY, self.output.nbytes)
        self.rows = cl.Buffer(ctx, flags.READ_ONLY | flags.COPY_HOST_PTR, hostbuf=rows)
        self.starts = cl.Buffer(ctx, flags.READ_ONLY | flags.COPY_HOST_PTR, hostbuf=starts)
        self.result = dict(board=board, device=device.name, driver=device.driver_version,
                           mismatches=0, kernel_seconds=0.0)

    def enqueue(self, x):
        self.upload = cl.enqueue_copy(self.queue, self.x, x, is_blocking=False)
        self.event = self.kernel(self.queue, self.output.shape, None, self.rows,
                                 self.starts, self.x, self.y)
        self.download = cl.enqueue_copy(self.queue, self.output, self.y, is_blocking=False)
        self.queue.flush()

    def check(self, ref, pattern, dst):
        self.download.wait()
        self.result["kernel_seconds"] += (self.event.profile.end - self.event.profile.start) * 1e-9
        bad = self.output != ref
        self.result["mismatches"] += int(np.count_nonzero(bad))
        if self.result["mismatches"] and "first_failure" not in self.result:
            i = int(bad.argmax())
            self.result["first_failure"] = dict(pattern=pattern, row=i, dst=int(dst[i]),
                                               cpu=int(ref[i]), gpu=int(self.output[i]))


def verify(rows, size=None, patterns=24, seed=247618):
    start_time = perf_counter()
    if rows.dtype != np.int32 or rows.ndim != 1 or not 0 < rows.size < 2**31 or patterns < 1:
        raise ValueError("Expected a nonempty flat int32 record array and positive pattern count")
    rows = np.ascontiguousarray(rows)
    starts = np.fromiter(_starts(rows), dtype=np.int32)
    dst, k, counts = (rows[starts+j] for j in range(3))
    mask = np.ones(rows.size, dtype=bool)
    for j in range(3):
        mask[starts+j] = False
    links = rows[mask].reshape(-1, 2)
    del mask
    src, weights = links[:,0].copy(), links[:,1].copy()
    del links
    minimum_size = 1 + max(1, int(dst.max()), int(src.max(initial=0)))
    size = minimum_size if size is None else int(size)
    if size < minimum_size or dst.min() < 0 or src.min(initial=0) < 0:
        raise ValueError("Signal index outside activation vector")
    active = counts > 0
    offsets = (counts.cumsum() - counts)[active]
    scores = np.zeros(starts.size, dtype=np.int64)
    runners = [_Runner(board, dev, rows, starts, size) for board,dev in _devices()]
    rng = np.random.Generator(np.random.PCG64(seed))
    ref_digest = hashlib.sha256()
    for p in range(patterns):
        x = rng.integers(0, 2, size=size, dtype=np.uint8)
        x[:2] = [0, 1]
        for runner in runners:
            runner.enqueue(x)
        if src.size:
            scores[active] = np.add.reduceat(weights * x[src], offsets, dtype=np.int64)
        ref = scores >= k
        ref_digest.update(ref)
        for runner in runners:
            runner.check(ref, p, dst)
    return dict(method="isolated threshold rows, random binary input, int64 sums, NumPy CSR reference",
                rows=int(starts.size), edges=int(src.size), signals=size, patterns=patterns, seed=seed,
                checks_per_gpu=int(patterns * starts.size), rows_sha256=hashlib.sha256(rows).hexdigest(),
                reference_sha256=ref_digest.hexdigest(), devices=[r.result for r in runners],
                passed=all(r.result["mismatches"] == 0 for r in runners),
                elapsed_seconds=perf_counter()-start_time)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("save", type=Path, nargs="?")
    args = parser.parse_args()
    with np.load(args.archive, allow_pickle=False) as archive:
        size = json.loads(archive["meta"].tobytes()).get("size") if "meta" in archive else None
        result = verify(archive["rows"], size)
    output = json.dumps(result, indent=2)
    print(output)
    if args.save:
        args.save.write_text(output + "\n", encoding="utf-8")
    return int(not result["passed"])


if __name__ == "__main__":
    raise SystemExit(main())

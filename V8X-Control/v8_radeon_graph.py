"""Exact sparse threshold inference for V8's active graph on Radeon."""
import ctypes as ct
from pathlib import Path
import numpy as np
import pyopencl as cl

_CL = """
__kernel void evaluate(__global uchar *x, __global const int *rows,
                       __global const int *offsets, int start) {
    int i = offsets[start + get_global_id(0)];
    int n = rows[i+2], sum = 0;
    for (int j=0; j<n; ++j) {
        sum += x[rows[i+3+j*2]] * rows[i+4+j*2];
    }
    x[rows[i]] = sum >= rows[i+1];
}

__kernel void snapshot(__global const uchar *x, __global const int *links,
                       __global uchar *scratch) {
    int i = get_global_id(0);
    scratch[i] = x[links[3*i+2]];
}

__kernel void latch(__global uchar *x, __global const int *links,
                    __global const uchar *scratch, __global int *changed, int mask) {
    int i = get_global_id(0);
    if (links[3*i] & mask) {
        int dest = links[3*i+1];
        if (x[dest] != scratch[i]) {
            x[dest] = scratch[i];
            atomic_or(changed, 1);
        }
    }
}
"""


class Graph:
    """Execute only the pre-attention, graph-enabled recurrent stage."""
    def __init__(self, net, ctx):
        if len(ctx.devices) != 1 or not ctx.devices[0].board_name_amd.endswith('R9700'):
            raise ValueError("Expected a single Radeon AI PRO R9700")
        self.queue = cl.CommandQueue(ctx)
        self.size = net.meta["size"]
        self.ticks = net.meta["ticks"]
        mf = cl.mem_flags
        def upload(a):
            return cl.Buffer(ctx, mf.READ_ONLY | mf.COPY_HOST_PTR, hostbuf=a)
        program = cl.Program(ctx, _CL).build()
        self.evaluate = program.evaluate
        self.snapshot = program.snapshot
        self.latch = program.latch
        rows = net.data["rows"]
        blocks, links = net.stages[1]
        links = links[(links[:,0] & 20) != 0]
        if len(np.unique(links[:,1])) != len(links):
            raise ValueError("Parallel latches must have distinct destinations")
        self.links = upload(links)
        self.shape = (len(links),)
        self.x = cl.Buffer(ctx, mf.READ_WRITE, self.size)
        self.scratch = cl.Buffer(ctx, mf.READ_WRITE, len(links))
        self.changed = cl.Buffer(ctx, mf.READ_WRITE, 4)
        self.result = np.zeros(1, np.int32)
        self.layers = {4: [], 16: []}
        dll = ct.CDLL(str(Path(__file__).resolve().parent / "build/ggraph.dll"))
        layout = dll.layout
        p, i = ct.c_void_p, ct.c_int
        layout.argtypes = [p, i, i, i, p, p, i]
        layout.restype = i
        for mask, lo, hi in blocks[(blocks[:,0] & 20) != 0]:
            block = rows[lo:hi]
            offsets = np.empty(len(block)//3, np.int32)
            bounds = np.zeros(65536, np.int32)
            depth = layout(block.ctypes.data, 0, len(block), self.size,
                           offsets.ctypes.data, bounds.ctypes.data, len(bounds))
            if depth <= 0:
                raise ValueError("Unsupported graph layout")
            params, order = upload(block), upload(offsets[:bounds[depth]])
            for phase, layers in self.layers.items():
                if phase & mask:
                    layers.extend(((int(b-a),), params, order, a)
                                  for a,b in zip(bounds[:depth], bounds[1:depth+1]))

    def phase(self, x, tape, start, end):
        if (start != len(tape)-self.ticks or end != len(tape)-1 or
            x.shape != (self.size,) or x.dtype != np.uint8 or
            not np.all(tape[start:end] == tape[start])):
            raise ValueError("Expected V8's active graph and identical padding frames")
        q = self.queue
        x[1] = 1
        x[2:2+tape.shape[1]] = tape[start]
        cl.enqueue_copy(q, self.x, x, is_blocking=False)
        for tick in range(start, end):
            mask = 16 if tick == start else 4
            for shape, params, order, offset in self.layers[mask]:
                self.evaluate(q, shape, None, self.x, params, order, offset)
            self.snapshot(q, self.shape, None, self.x, self.links, self.scratch)
            cl.enqueue_fill_buffer(q, self.changed, np.int32(0), 0, 4)
            self.latch(q, self.shape, None, self.x, self.links, self.scratch,
                       self.changed, np.int32(mask))
            if mask == 4:
                cl.enqueue_copy(q, self.result, self.changed)
                if self.result[0] == 0:
                    break
        cl.enqueue_copy(q, x, self.x)

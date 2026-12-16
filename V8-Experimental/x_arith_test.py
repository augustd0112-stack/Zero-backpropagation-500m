"""Synthetic signed arithmetic checks for V8 Experimental.

Compare every bit returned by the two gate networks on the same inputs,
including out-of-range and zero-divisor paths. The independent gate evaluator
below tests construction semantics without requiring a platform-specific DLL.
"""
from itertools import product
import numpy as np
import arithmetic as ar
from circuits import Circuit


class VectorOracle(Circuit):
    """A test-only, vectorized gate evaluator. Every lane is an input pair."""
    def __init__(self, n, packed):
        super().__init__()
        self.packed = packed
        self.vals = [np.zeros(n, np.int32), np.ones(n, np.int32)]

    def wire(self, x):
        self.vals.append(x)
        return len(self.vals) - 1

    def input_word(self, v):
        return [self.wire(((v >> i) & 1).astype(np.int32)) for i in range(32)]

    def read(self, bits):
        return sum(self.vals[wire].astype(np.int64) << i
                   for i, wire in enumerate(bits))

    def combine(self, terms, bias=0):
        out = np.full_like(self.vals[0], bias)
        for wire, weight in terms:
            out += self.vals[wire] * weight
        return out

    def linear(self, terms, bias=0):
        return self.wire(self.combine(terms, bias))

    def relu(self, terms, bias=0):
        return self.wire(np.maximum(self.combine(terms, bias), 0))

    def threshold(self, terms, k):
        return self.wire((self.combine(terms) >= k).astype(np.int32))


def operands(seed=170211):
    edge = {0, 1, 2, 3, 7, 9, 10, 31, 63, 127, 128, 255, 256, 257, 511,
            1023, 1024, 32767, 32768, 32769, 46340, 46341, 65534, 65535,
            65536, 65537, 131071, 131072, 1 << 24, (1 << 30) - 1,
            1 << 30, (1 << 30) + 1, (1 << 31) - 2, (1 << 31) - 1}
    edge |= {-x for x in edge} | {-(1 << 31)}
    rng = np.random.default_rng(seed)
    cases = [np.array(list(product(sorted(edge), repeat=2)), dtype=np.int64)]
    for w in [7, 15, 16, 24, 31]:
        cases.append(rng.integers(-(1 << w), 1 << w, size=(1024, 2), dtype=np.int64))
    # Small divisors exercise long quotient and carry/borrow chains.
    cases.append(np.stack([rng.integers(-(1 << 31), 1 << 31, size=2048),
                           rng.integers(-256, 257, size=2048)], axis=1))
    return np.concatenate(cases).T


def wires(c, a, b):
    p, over = ar._product(c, a, b)
    q, r, zero, err = ar._divide(c, a, b)
    lo=c.same(a[:16],b[:16])
    hi=c.same(a[16:],b[16:])
    return p, [over], q, r, [zero], [err], [lo], [hi]


def oracle(a, b, packed):
    c = VectorOracle(len(a), packed)
    outputs = wires(c, c.input_word(a), c.input_word(b))
    return np.stack([c.read(x) for x in outputs])


def expected(a, b):
    mask = (1 << 32) - 1
    p = a * b
    zero = b == 0
    over = (p > (1 << 31) - 1) | (p < -(1 << 31))
    qmag = np.where(zero, mask, np.abs(a) // np.maximum(1, np.abs(b)))
    q = np.where((a < 0) ^ (b < 0), -qmag, qmag)
    err = (q > (1 << 31) - 1) | (q < -(1 << 31))
    r = a - b * q
    return np.stack([p & mask, over, q & mask, r & mask, zero, err,
                     (a & 65535)==(b & 65535), (a >> 16)==(b >> 16)])


def serialized(a,b,packed,native=False):
    # The first two addresses are the constant bits. The single input
    # frame drives wires 2..65, then the last-phase gates evaluate once.
    c=Circuit()
    c.packed=packed
    with c.phase('last'):
        outs=wires(c,c.alloc(32),c.alloc(32))
    frames=np.column_stack([((v >> i) & 1).astype(np.uint8)
                            for v in (a,b) for i in range(32)])
    if native:
        from engine import load_native
        lib=load_native()
        x=np.zeros(c.size,np.uint8)
        rows=np.asarray(c.rows,np.int32)
        blocks=np.asarray(c.blocks,np.int32)
        assert lib.validate(rows.ctypes.data,len(rows),blocks.ctypes.data,
                            len(blocks),None,0,c.size)
        bits=np.array(sum(outs,[]),dtype=np.int32)
        collected=np.empty((len(a),len(bits)),np.uint8)
        for row,frame in enumerate(frames):
            lib.forward(x.ctypes.data,frame.ctypes.data,1,64,rows.ctypes.data,
                         blocks.ctypes.data,len(blocks),None,0,2,None)
            collected[row]=x[bits]
        planes=np.split(collected,np.cumsum(list(map(len,outs)))[:-1],axis=1)
        return np.stack([p @ (1 << np.arange(p.shape[1],dtype=np.int64))
                         for p in planes])
    # Read actual coefficient records, including the serialized tag for
    # each unaligned scalar. Track only live inputs to bound test RAM.
    rows=[]
    uses={}
    i=0
    while i<len(c.rows):
        dst,bias,tag=c.rows[i:i+3]
        fan,kind=(tag,0) if tag>=0 else divmod(-tag-1,4)
        end=i+3+fan*2
        terms=list(zip(c.rows[i+3:end:2],c.rows[i+4:end:2]))
        assert kind in (0,1,2)
        for index,k in terms:
            assert abs(index)<dst
            uses[index]=uses.get(index,0)+1
        rows.append((dst,bias,kind,terms))
        i=end
    assert i==len(c.rows)
    values={i+2:bits.astype(np.int32) for i,bits in enumerate(frames.T)}
    keep=set(sum(outs,[]))
    for dst,bias,kind,terms in rows:
        y=np.full(len(a),bias if kind else 0,np.int32)
        for index,k in terms:
            y+=values[index]*k
            uses[index]-=1
            if not uses[index] and index not in keep:
                del values[index]
        if kind==2:
            np.maximum(y,0,out=y)
        if not kind:
            y=(y>=bias).astype(np.int32)
        key=-dst if kind else dst
        if key in keep or uses.get(key):
            values[key]=y
    return np.stack([sum(values[k].astype(np.int64) << j for j,k in enumerate(w))
                     for w in outs])


def main():
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--native',action='store_true',help='Also exercise the native neural kernel')
    parser.add_argument('--save', action='store_true')
    args=parser.parse_args()
    native=args.native
    records=[]
    a,b = operands()
    check = expected(a,b)
    for packed in (False, True):
        result = oracle(a,b,packed)
        np.testing.assert_array_equal(result, check)
        np.testing.assert_array_equal(serialized(a,b,packed), check)
        if native:
            np.testing.assert_array_equal(serialized(a,b,packed,native=True), check)
        counts={}
        for op in ('product','divide','same16','both'):
            c=Circuit()
            c.packed=packed
            u,v=c.alloc(32),c.alloc(32)
            if op in ('product','both'):ar._product(c,u,v)
            if op in ('divide','both'):ar._divide(c,u,v)
            if op=='same16':c.same(u[:16],v[:16])
            counts[op]=c.params()
        row=dict(packed=packed,pairs=len(a),zero_divisors=int(check[4].sum()),
                 product_overflow=int(check[1].sum()),division_overflow=int(check[5].sum()),
                 equality_tests=2*len(a),equal=int(check[6:].sum()),serialized=True,
                 native=native,mismatches=0,coefficients=counts)
        print(row)
        records.append(row)
    if args.save:
        import json,hashlib
        from pathlib import Path
        root=Path(__file__).resolve().parent
        names=['arithmetic.py','circuits.py','x_arith_test.py','kernel.c']
        if native:names+=['neural.dll']
        sha={f:hashlib.sha256((root/f).read_bytes()).hexdigest() for f in names}
        target=root/'results'/'arithmetic_parity.json'
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_text(json.dumps(dict(sha256=sha,seed=170211,checks=records),indent=2)+'\n',encoding='utf8')


if __name__ == '__main__':
    main()

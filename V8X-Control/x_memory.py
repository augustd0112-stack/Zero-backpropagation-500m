"""Compare the new memory formula with V8 and measure actual OpenCL time."""
import sys,json,time,ctypes as ct
from statistics import median
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from v8_radeon import Memory,device
from chat_engine import _native
sys.path.insert(0,str(Path('dialogue_v8').resolve()))
import chat_compile as cc

def main():
    net=_native()
    old=ct.CDLL(str(Path('../V8/turn.dll').resolve()))
    for name in ('attend','shiftbank'):
        a,b=getattr(old,name),getattr(net,name)
        a.argtypes,a.restype=b.argtypes,b.restype
    rng=np.random.default_rng(17054)
    create=cc.make_lengths(0,False)
    with np.load('../V8/models/v8-500m.npz',allow_pickle=False) as f:
        orig=f['ages']
        base=f['attention']
    assert (create[:len(orig)]>=orig).all() and len(create)==11752
    pair=cc.bank(orig)
    bank=cc.bank(create)
    assert bank.size==159000000
    def bits(a):
        return ((a[...,None]>>np.arange(16))&1).astype('u1')
    def query(i,history,n):
        q=rng.integers(1,65536,8,dtype='u2')
        active=rng.integers(0,2,8,dtype='u1')
        if i==0:active[:]=0
        if i==1:active[:]=1;q[:]=history[0,0]
        if i==2:active[:]=1;q[:]=history[n-1,:8]
        if i==3:active[:]=1;q[:]=0
        return bits(q),active
    def trial(lib,h,w,l,q,a,n):
        o=np.zeros(768,'u1');scores=np.empty(n,'i4')
        ptr=lambda b:b.ctypes.data
        st=time.perf_counter()
        hit=lib.attend(ptr(o),ptr(h),ptr(q),ptr(a),ptr(w),ptr(l),n,ptr(scores))
        elapsed=(time.perf_counter()-st)*1000
        return (hit,o,scores),elapsed
    def equal(a,b):
        assert all(np.array_equal(x,y) for x,y in zip(a,b))
    hist=rng.integers(0,65536,(len(create),48),dtype='u2')
    hist[0,:3]=1;hist[1,:3]=1
    h=bits(hist)
    def shift(lib,h,w,l):
        x=h[:len(l)].copy();inp=h[42]
        lib.shiftbank(x.ctypes.data,inp.ctypes.data,w.ctypes.data,l.ctypes.data,len(l))
        return x
    assert np.array_equal(shift(net,h,pair,orig),shift(old,h,base,orig))
    count=0
    for n in (1,15,160,1536,5820,len(orig)):
        for i in range(8):
            q,a=query(i,hist,n)
            equal(trial(old,h,base,orig,q,a,n)[0],trial(net,h,pair,orig,q,a,n)[0])
            count+=1
    print('Original lengths parity',count,flush=True)
    ctx,board=device()
    dev=Memory(SimpleNamespace(data=dict(attention=bank,ages=create)),ctx)
    rows=[]
    assert np.array_equal(shift(net,h,bank,create),shift(dev,h,bank,create))
    for n in (1,128,512,1024,1536,2048,4096,8192,len(create)):
        ctimes=[];gtimes=[]
        for i in range(9):
            q,a=query(i,hist,n)
            co,tc=trial(net,h,bank,create,q,a,n)
            go,tg=trial(dev,h,bank,create,q,a,n)
            equal(co,go)
            if i:ctimes.append(tc);gtimes.append(tg)
        rows.append(dict(n=n,trials=9,cpu_ms=round(median(ctimes),3),gpu_ms=round(median(gtimes),3)))
        print(rows[-1],flush=True)
    out=dict(original_slots=len(orig),new_slots=len(create),unchanged_or_longer=int((orig<=create[:len(orig)]).sum()),
        original_words=int(orig.sum()),new_words=int(create.sum()),original_params=len(base),new_params=len(bank),
        cpu_old_vs_new_same_lengths=count,same_shifts=True,board=board,results=rows)
    Path('results/memory.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':main()

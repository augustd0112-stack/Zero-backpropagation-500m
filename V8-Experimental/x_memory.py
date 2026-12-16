"""Check packed V8 Experimental attention against V8 and the R9700.

Run from the experimental folder adjacent to V8. Test fixtures use synthetic
word IDs and real coefficients. Half of each same-length test checks masking,
ties or forced hits. These tests do not load or score benchmark questions.
"""
import argparse,json,time,ctypes as ct
from statistics import median
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from v8_radeon import Memory,device
from chat_engine import _native
import sys
sys.path.insert(0,str(Path('dialogue_v8').resolve()))
import chat_compile as cc

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dll',type=Path)
    parser.add_argument('--out',type=Path,default=Path('results/memory.json'))
    args=parser.parse_args()
    net=_native(args.dll.resolve() if args.dll else None)
    old=ct.CDLL(str(Path('../V8/turn.dll').resolve()))
    for name in ('attend','shiftbank'):
        a,b=getattr(old,name),getattr(net,name)
        a.argtypes,a.restype=b.argtypes,b.restype
    rng=np.random.default_rng(17054)
    create=cc.make_lengths(0,False)
    with np.load('../V8/models/v8-500m.npz',allow_pickle=False) as f:
        orig=f['ages']
        base=f['attention']
    assert (create[:len(orig)]>=orig).all() and len(create)==11752 and create.sum()==422341
    pair=cc.bank(orig)
    bank=cc.bank(create)
    assert bank.size==22166164==52*int(create.sum())+17*len(create)+4648
    def bits(a):
        return ((a[...,None]>>np.arange(16))&1).astype('u1')
    def query(i,history,n):
        q=rng.integers(0,65536,8,dtype='u2')
        active=rng.integers(0,2,8,dtype='u1')
        if i==0:active[:]=0
        if i==1:active[:]=1;q[:]=history[0,0]
        if i==2:active[:]=1;q[:]=history[n-1,:8]
        if i==3:active[:]=1;q[:]=0
        if i==4:active[:]=1;q[:]=65535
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
    hist[:2,:8]=[1,1,1,0,65535,32768,32767,256]
    h=bits(hist)
    def shift(lib,x,w,l,inp):
        st=time.perf_counter()
        lib.shiftbank(x.ctypes.data,inp.ctypes.data,w.ctypes.data,l.ctypes.data,len(l))
        return (time.perf_counter()-st)*1000
    # Exhaust every 16-bit value at the input, query and output interfaces.
    sample=np.zeros((1,48),dtype='u2')
    values=np.resize(np.arange(65536,dtype='u2'),((65536+47)//48,48))
    for value in values:
        wire=bits(value)
        shift(net,sample,bank,create[:1],wire)
        assert np.array_equal(sample[0],value)
        for key in wire.reshape(6,8,16):
            (hit,out,score),_=trial(net,sample,bank,create,key,np.ones(8,'u1'),1)
            assert hit==0 and score[0]==51 and np.array_equal(out.reshape(48,16),wire)
    packed=hist[:len(orig)].copy()
    unpacked=h[:len(orig)].copy()
    old_shift=shift(old,unpacked,base,orig,h[42])
    new_shift=shift(net,packed,pair,orig,h[42])
    assert np.array_equal(bits(packed),unpacked)
    count=0
    old_runs=[];new_runs=[]
    for n in (1,15,160,1536,5820,len(orig)):
        for i in range(9):
            q,a=query(i,hist,n)
            expected,old_ms=trial(old,h,base,orig,q,a,n)
            got,new_ms=trial(net,hist,pair,orig,q,a,n)
            equal(expected,got)
            if i==0:assert got[0]==-1 and not got[1].any()
            if i==1:assert got[0]==0
            if n==len(orig) and i:
                old_runs.append(old_ms);new_runs.append(new_ms)
            count+=1
    print('Original lengths parity',count,flush=True)
    ctx,board=device()
    dev=Memory(SimpleNamespace(data=dict(attention=bank,ages=create)),ctx)
    rows=[]
    for n in (1,128,512,1024,1536,2048,4096,8192,len(create)):
        ctimes=[];gtimes=[];cshift=[];gshift=[]
        for i in range(9):
            q,a=query(i,hist,n)
            co,tc=trial(net,hist,bank,create,q,a,n)
            go,tg=trial(dev,hist,bank,create,q,a,n)
            equal(co,go)
            cpu,gpu=hist[:n].copy(),hist[:n].copy()
            cs=shift(net,cpu,bank,create[:n],h[42+i])
            gs=shift(dev,gpu,bank,create[:n],h[42+i])
            assert np.array_equal(cpu,gpu)
            if i:ctimes.append(tc);gtimes.append(tg);cshift.append(cs);gshift.append(gs)
        rows.append(dict(n=n,trials=9,cpu_ms=round(median(ctimes),4),gpu_ms=round(median(gtimes),4),
                         shift_cpu_ms=round(median(cshift),4),shift_gpu_ms=round(median(gshift),4)))
        print(rows[-1],flush=True)
    out=dict(original_slots=len(orig),new_slots=len(create),unchanged_or_longer=int((orig<=create[:len(orig)]).sum()),
        original_words=int(orig.sum()),new_words=int(create.sum()),original_params=len(base),new_params=len(bank),
        pack=cc.PACK,unpack=cc.UNPACK,per_word=cc.COST,per_excerpt=cc.FIXED,
        original_history_bytes=int(h[:len(orig)].nbytes),packed_history_bytes=hist.nbytes,
        original_attention_bytes=base.nbytes,packed_attention_bytes=bank.nbytes,word_ids_roundtripped=65536,
        original_full_cpu_ms=round(median(old_runs),4),packed_same_size_cpu_ms=round(median(new_runs),4),
        original_full_shift_ms=round(old_shift,4),packed_same_size_shift_ms=round(new_shift,4),
        cpu_old_vs_new_same_lengths=count,same_shifts=True,board=board,results=rows)
    args.out.write_text(json.dumps(out,indent=2))
if __name__=='__main__':main()

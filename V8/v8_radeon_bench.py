"""Timings and equality checks on the attention and shift operations of V8."""
import numpy as np
from pathlib import Path
import time, hashlib, json
from types import SimpleNamespace
from statistics import median
from v8_radeon import device, Memory
from chat_engine import _native
from v8_freeze import OUT


def measure(f):
    wall=time.perf_counter()
    cpu=time.thread_time()
    v=f()
    return v, (time.perf_counter()-wall)*1000, (time.thread_time()-cpu)*1000


def main():
    ctx,name=device()
    print(name,ctx.devices[0].name,ctx.devices[0].driver_version,flush=True)
    cpu=_native()
    path=Path('models/v8-500m.npz')
    with np.load(path,allow_pickle=False) as f:
        weights=f['attention']
        ages=f['ages']
    cold=time.perf_counter()
    gpu=Memory(SimpleNamespace(data=dict(attention=weights,ages=ages)),ctx)
    gpu.queue.finish()
    record=dict(board=name,device=ctx.devices[0].name,driver=ctx.devices[0].driver_version,
        setup_s=time.perf_counter()-cold,weights=weights.size,
        model_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),sizes=[])
    rng=np.random.default_rng(240881)
    for n in (1,4,8,16,32,64,128,256,512,1024,1536,2048,4096,len(ages)):
        def rand(size):return rng.integers(0,2,size,dtype=np.uint8)
        x=rand((n,768))
        y=x.copy()
        score0=np.empty(n,'i4')
        score1=score0.copy()
        out0=rand(768)
        out1=out0.copy()
        active=rand(8)
        runs=[]
        for j in range(8 if n <= 1024 else 5):
            new=rand(768)
            query=rand(128)
            if j%3:query[:16]=x[n//2,:16]
            active[:]=1 if j%3 else 0
            if j==2:active[:]=rand(8)
            args=(query.ctypes.data,active.ctypes.data,weights.ctypes.data,ages.ctypes.data,n)
            h,cpu1,core1=measure(lambda:cpu.attend(out0.ctypes.data,x.ctypes.data,*args,score0.ctypes.data))
            k,gpu1,_=measure(lambda:gpu.attend(out1.ctypes.data,y.ctypes.data,*args,score1.ctypes.data))
            if h!=k or not np.array_equal(out0,out1) or not np.array_equal(score0,score1):
                raise RuntimeError(f'Attention mismatch at {n}, {j}')
            post=(new.ctypes.data,*args[-3:])
            _,cpu2,core2=measure(lambda:cpu.shiftbank(x.ctypes.data,*post))
            _,gpu2,_=measure(lambda:gpu.shiftbank(y.ctypes.data,*post))
            if not np.array_equal(x,y):raise RuntimeError(f'Shift mismatch at {n}, {j}')
            if j:runs.append([cpu1,gpu1,cpu2,gpu2,core1,core2])
        row=dict(n=n,trials=len(runs),mismatch=0)
        row.update(dict(zip(('cpu_ms','gpu_ms','shift_cpu_ms','shift_gpu_ms','cpu_core_ms','shift_core_ms'),
             [round(median(v),6) for v in zip(*runs)])))
        record['sizes'].append(row)
        print(row,flush=True)
    (OUT/'radeon.json').write_text(json.dumps(record,indent=2),encoding='utf8')

if __name__=='__main__':main()

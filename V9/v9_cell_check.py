"""Compare every output, including signs and range flags, in native execution."""
from pathlib import Path
import numpy as np
import sys,json,time,statistics
sys.path.insert(0,'dialogue_v8')
from xsearch import macro,Node
from chat_engine import _native
from circuits import Circuit
def circuit(shared):
    c=Circuit()
    c.mask=8
    c.packed=True
    a,b,d,e=[c.alloc(32) for _ in range(4)]
    sub,rev=c.alloc(2)
    L=Node(a,b,*([0]*9))
    R=Node(d,e,*([0]*9))
    c.blocks.append([8,0,0])
    cell,cost=macro(shared)
    if shared:result=cell(c,L,R,sub,rev)
    else:result=[cell(c,L,R,sub,int(k==1),int(k==2),rev) for k in range(3)]
    out=np.array([j for x,y,f,g in result for j in x+y+[f,g]],np.int32)
    rows=np.array(c.rows,np.int32)
    return rows,np.array(c.blocks,np.int32),c.size,out,c.params()
def main():
    rng=np.random.default_rng(91717)
    m=8192
    nums=rng.integers(0,2**32,(m,4),dtype=np.uint32)
    special=np.array([0,1,2,3,15,31,255,256,65535,65536,65537,2**31-1,2**31,2**31+1,2**32-2,2**32-1],np.uint32)
    nums[:2048]=rng.choice(special,(2048,4))
    nums[2048:4096]%=65536
    nums[4096:6144]%=256
    nums[::11,1]=nums[::11,3]=1
    tape=np.empty((m,130),np.uint8)
    tape[:,:128]=np.unpackbits(nums.view('u1'),axis=1,bitorder='little')
    tape[:,128:]=rng.integers(0,2,(m,2))
    lib=_native()
    def execute(shared):
        rows,b,size,out,n=circuit(shared)
        x=np.zeros(size,np.uint8)
        assert lib.validate(rows.ctypes.data,rows.size,b.ctypes.data,len(b),None,0,size)
        result=np.zeros((m,len(out)),np.uint8)
        durations=[]
        for epoch in range(3):
            start=time.perf_counter()
            for i in range(m):
                lib.runphase(x.ctypes.data,tape.ctypes.data+i*130,1,130,rows.ctypes.data,b.ctypes.data,len(b),None,0,2,None,0,1)
                result[i]=x[out]
            durations.append(time.perf_counter()-start)
        return result,dict(coefficients=n,bytes=size,median_ms=1000*statistics.median(durations))
    a,before=execute(False)
    b,after=execute(True)
    assert np.array_equal(a,b)
    invalid=b[:,[64,130,196]].sum(axis=0)
    assert np.all(invalid>0) and np.all(invalid<m)
    obj=dict(seed=91717,frames=m,outputs_compared=a.size,mismatches=int((a!=b).sum()),invalid_per_op=invalid.tolist(),
             separate=before,shared=after,gross_savings=(before['coefficients']-after['coefficients'])*4740)
    print(obj)
    Path('results/cell.json').write_text(json.dumps(obj,indent=2))
if __name__=='__main__':main()

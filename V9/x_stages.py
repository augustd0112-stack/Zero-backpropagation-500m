"""Device comparison for packed per-token and final V9 stages, excluding PCIe transfers.

The device holds all weights and state before timing. A single read or
final tick is evaluated on identical test states, without any text scoring.
"""
import ctypes as ct
import json
from time import perf_counter
from statistics import median
import numpy as np
from v8_radeon import device, Base, ROOT, load_cl

def main():
    ctx,board=device()
    from v8_radeon_graph import _CL
    cl=load_cl()
    q=cl.CommandQueue(ctx)
    mf=cl.mem_flags
    def upload(arr):
        return cl.Buffer(ctx,mf.READ_ONLY|mf.COPY_HOST_PTR,hostbuf=arr)
    program=cl.Program(ctx,_CL).build()
    evaluate,snapshot,latch=program.evaluate,program.snapshot,program.latch
    net=Base(ROOT/'models/v9.npz')
    data=net.data
    size=net.meta['size']
    k=net.meta['ticks']
    x=cl.Buffer(ctx,mf.READ_WRITE,size)
    changed=cl.Buffer(ctx,mf.READ_WRITE,4)
    layout=ct.CDLL(str(ROOT/'build/ggraph.dll')).layout
    p,i=ct.c_void_p,ct.c_int
    layout.argtypes=[p,i,i,i,p,p,i]
    layout.restype=i
    rng=np.random.default_rng(8712)
    text='A shop sells 5 tickets at $12 each and 6 tickets at $8 each. How much does it earn in total?'
    tape=net.encode(text)
    capture={}
    class Monitor:
        def runphase(self,*args):
            buf=np.ctypeslib.as_array((ct.c_uint8*size).from_address(args[0]))
            last=args[-2]==len(tape)-1
            if last:capture['before']=buf.copy()
            lib.runphase(*args)
            if last:capture['after']=buf.copy()
        def __getattr__(self,k):return getattr(lib,k)
    lib=net.lib
    net.lib=Monitor()
    net.reply(text)
    net.lib=lib
    assert not np.any(capture['after'][data['gate_inputs']])
    steps,cols=tape.shape
    records=[]
    def run(name,index,mask):
        blocks,links=net.stages[index]
        b=blocks[(blocks[:,0]&mask)!=0]
        t=0 if mask==1 else steps-1
        scratch=np.empty(len(links),np.uint8)
        if mask==1:
            active=links[(links[:,0]&mask)!=0]
            assert len(np.unique(active[:,1]))==len(active)
            shape=(len(active),)
            lnk=upload(active)
            tmp=cl.Buffer(ctx,mf.READ_WRITE,len(active))
        # The GPU gets the *known* active schedule upfront. This excludes
        # command preparation, device copies and scheduling from its time.
        if mask==8:
            tags=b[:,0].view('u4')
            indices=np.where(tags>31,(tags>>5)|((tags&16)<<23),0)
            b=b[(indices==0)|(capture['after'][indices]!=0)]
        block=np.concatenate([data['rows'][lo:hi] for _,lo,hi in b])
        offsets=np.empty(len(block)//3,np.int32)
        bounds=np.zeros(65536,np.int32)
        depth=layout(block.ctypes.data,0,len(block),size,offsets.ctypes.data,bounds.ctypes.data,len(bounds))
        if depth<=0:raise RuntimeError(f'Invalid layout {name}: {depth}')
        rows,order=upload(block),upload(offsets[:bounds[depth]])
        layers=[((int(b-a),),a) for a,b in zip(bounds[:depth],bounds[1:depth+1])]
        del offsets,block
        print(board,name,depth,'levels',flush=True)
        def run_gpu():
            for shape_,offset in layers:
                evaluate(q,shape_,None,x,rows,order,offset)
            if mask==1:
                snapshot(q,shape,None,x,lnk,tmp)
                cl.enqueue_fill_buffer(q,changed,np.int32(0),0,4)
                latch(q,shape,None,x,lnk,tmp,changed,np.int32(mask))
            q.finish()
        times=[]
        for trial in range(4):
            host=capture['before'].copy() if mask==8 else np.zeros(size,dtype=np.uint8)
            host[0:2]=[0,1]
            host[2:2+cols]=tape[t]
            dest=np.empty_like(host)
            cl.enqueue_copy(q,x,host)
            a=perf_counter()
            run_gpu()
            g=perf_counter()-a
            a=perf_counter()
            net.lib.runphase(host.ctypes.data,tape.ctypes.data,steps,cols,data['rows'].ctypes.data,
                blocks.ctypes.data,len(blocks),links.ctypes.data,len(links),k,scratch.ctypes.data,t,t+1)
            c=perf_counter()-a
            cl.enqueue_copy(q,dest,x)
            if not np.array_equal(host,dest):raise RuntimeError(f'Differing activations {name}, trial {trial}')
            if trial:times.append((1000*g,1000*c))
        record=dict(stage=name,depth=depth,arena_bytes=size,trials=3,mismatches=0,
            gpu_ms=round(median(v[0] for v in times),3),cpu_ms=round(median(v[1] for v in times),3))
        print(record,flush=True)
        records.append(record)
    run('read',0,1)
    run('final_bypass',2,8)

    (ROOT/'results/stages.json').write_text(json.dumps(dict(board=board,
        gpu_resident=True,stages=records),indent=2),encoding='utf8')
if __name__=='__main__':main()

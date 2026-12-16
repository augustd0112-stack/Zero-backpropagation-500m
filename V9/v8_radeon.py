"""Optional OpenCL executor for the packed V8 Experimental and V9 profiles.

Only a board explicitly identified as R9700 is eligible. CPU work is retained
for small lookups and sequential phases. The host copy of history always stays
coherent. Kernel parameters are read directly from the model archive.
"""
from pathlib import Path
import ctypes as ct
import sys
import os
if __name__=='__main__':
    os.environ["OPENBLAS_NUM_THREADS"]=os.environ["OMP_NUM_THREADS"]="1"
    if os.name=='nt':
        k=ct.WinDLL('kernel32',use_last_error=True)
        k.GetCurrentProcess.restype=ct.c_void_p
        handle=ct.c_void_p(k.GetCurrentProcess())
        allowed,system=ct.c_size_t(),ct.c_size_t()
        if not k.GetProcessAffinityMask(handle,ct.byref(allowed),ct.byref(system)):
            raise ct.WinError(ct.get_last_error())
        bits=[1<<i for i in range(64) if allowed.value & (1<<i)]
        chosen=5 if allowed.value & 5 == 5 else sum(bits[:2])
        if chosen and not k.SetProcessAffinityMask(handle,ct.c_size_t(chosen)):
            raise ct.WinError(ct.get_last_error())
if not getattr(sys,"frozen",False):
    private=Path(__file__).resolve().parent.parent/".gpu"
    if (private/"pyopencl").is_dir():
        sys.path.append(str(private))
import numpy as np
import v5_engine

Base = v5_engine.Dialogue
ROOT = Path(__file__).resolve().parent

def load_cl():
    os.environ.setdefault("PYOPENCL_NO_CACHE","1")
    import pyopencl as cl
    return cl

def device():
    cl=load_cl()
    for platform in cl.get_platforms():
        for board in platform.get_devices(device_type=cl.device_type.GPU):
            try:name=board.board_name_amd.strip()
            except (AttributeError,cl.Error):continue
            if 'R9700' in name and 'AMD' in name:
                return cl.Context([board]),name
    raise RuntimeError("AMD Radeon AI PRO R9700 is unavailable through OpenCL")

KERNEL = r"""
inline int packcode(__global const uchar *bits,__global const int *row) {
    int code=row[16];
    for(int b=0;b<16;b++) code+=bits[b]*row[b];
    return code;
}

__kernel void prepare(__global const uchar *query,__global const int *bank,
                      __global int *keys) {
    int h=get_global_id(0);
    keys[h]=packcode(query+16*h,bank+17*h);
    keys[h+8]=query[128+h];
}

// One 64-lane group per episode. Eight lanes share each query head.
// Repeated hits are pooled by the model's stored threshold, not by voting
// repeatedly for a word. The per-head output coefficients are signed.
__kernel void correlate(__global const ushort *mem, __global const int *bank,
             __global const int *offset, __global const uchar *length,
             __global const int *query, __global int *scores) {
    const int i=get_group_id(0), k=length[i], lane=get_local_id(0);
    const int h=lane>>3, slot=lane&7;
    const int pitch=6*k+1, row=offset[i], base=row+pitch*h;
    const int pool=base+5*k;
    __local int scratch[64];
    int accum=0;
    for(int j=slot;j<k;j+=8) {
        int a=base+5*j;
        int d=bank[a]*query[h]+bank[a+1]*mem[i*48+j];
        accum+=bank[pool+j]*(bank[a+2]*(int)abs(d)+bank[a+3]*query[8+h]>=bank[a+4]);
    }
    scratch[lane]=accum;
    barrier(CLK_LOCAL_MEM_FENCE);
    int linear=row+pitch*8;
    if (!slot) {
        int v=0;
        for(int r=0;r<8;r++) v+=scratch[lane+r];
        scratch[lane]=bank[linear+h]*(v>=bank[pool+k]);
    }
    barrier(CLK_LOCAL_MEM_FENCE);
    if(!lane){
        int v=bank[linear+8];
        for(int r=0;r<64;r+=8) v+=scratch[r];
        scores[i]=v;
    }
}

__kernel void project(__global const ushort *mem, __global const int *bank,
           __global const int *offset, __global const uchar *length,
           __global const int *scores, int n, __global int *result) {
    __local int values[64], rows[64];
    int id=get_local_id(0), best=0, win=n;
    for(int i=id;i<n;i+=64) {
        if(scores[i]>best){ best=scores[i]; win=i; }
    }
    values[id]=best; rows[id]=win;
    barrier(CLK_LOCAL_MEM_FENCE);
    for(int r=32;r>0;r>>=1) {
        if(id<r && (values[id+r]>values[id] ||
                (values[id+r]==values[id] && rows[id+r]<rows[id]))) {
            values[id]=values[id+r]; rows[id]=rows[id+r];
        }
        barrier(CLK_LOCAL_MEM_FENCE);
    }
    win=rows[0];
    if(!id)result[0]=(win<n)?win:-1;
    const int words=win<n?length[win]:0;
    if(id<48) {
        int a=952+77*id,residual=0;
        if(id<words){
            int link=offset[win+1]-4*words+2*id;
            residual=mem[win*48+id]*bank[link]+bank[link+1];
        }
        for(int b=15;b>=0;b--){
            const int bit=id<words && residual*bank[a]>=bank[a+1];
            result[1+16*id+b]=bit;
            a+=2;
            if(b){
                residual=bank[a]*residual+bank[a+1]*bit+bank[a+2];
                a+=3;
            }
        }
    }
}

__kernel void shift(__global const ushort *mem, __global const int *bank,
             __global const int *offset, __global const uchar *length,
             __global const uchar *incoming,__global ushort *next) {
    int j=get_global_id(0),i=j/48,b=j%48,words=length[i];
    if(b>=words){next[j]=mem[j];return;}
    const int v=i?mem[j-48]:packcode(incoming+b*16,bank+17*(8+b));
    const int link=offset[i+1]-2*words+2*b;
    next[j]=(ushort)(v*bank[link]+bank[link+1]);
}
"""

def array(ptr,n,dtype=ct.c_uint8):
    return np.ctypeslib.as_array((dtype*n).from_address(ptr))

class Memory:
    def __init__(self,net,ctx):
        cl=self.cl=load_cl()
        self.queue=cl.CommandQueue(ctx)
        program=cl.Program(ctx,KERNEL).build()
        self.prepare=program.prepare
        self.score,self.read,self.move=program.correlate,program.project,program.shift
        f=cl.mem_flags
        bank=net.data['attention']
        lengths=net.data['ages']
        offsets=4648+np.r_[0,np.cumsum(52*lengths.astype(np.int64)+17)].astype(np.int32)
        self.limit=n=len(lengths)
        assert 0<n<100000 and offsets[-1]==len(bank) and bank.dtype==np.int32
        self.constants=[cl.Buffer(ctx,f.COPY_HOST_PTR|f.READ_ONLY,hostbuf=a) for a in (bank,offsets,lengths)]
        self.mem,self.next=[cl.Buffer(ctx,f.READ_WRITE,96*n) for _ in range(2)]
        self.keys=cl.Buffer(ctx,f.READ_ONLY,136)
        self.packed=cl.Buffer(ctx,f.READ_WRITE,16*4)
        self.scores=cl.Buffer(ctx,f.READ_WRITE,4*n)
        self.output=cl.Buffer(ctx,f.WRITE_ONLY,4*769)
        self.incoming=cl.Buffer(ctx,f.READ_ONLY,768)
        self.result=np.empty(769,np.int32)
        self.keys_host=np.empty(136,np.uint8)
        self.resident=None
        self.calls=0

    def attend(self,out,history,query,present,weights,ages,n,scores):
        if not 1<=n<=self.limit:raise ValueError('out-of-range attention size')
        q,cl=self.queue,self.cl
        upload=cl.enqueue_copy(q,self.mem,array(history,n*48,ct.c_uint16),is_blocking=False)
        self.keys_host[:128]=array(query,128)
        self.keys_host[128:]=array(present,8)
        keys=cl.enqueue_copy(q,self.keys,self.keys_host,is_blocking=False)
        self.prepare(q,(8,),None,self.keys,self.constants[0],self.packed)
        self.score(q,(64*n,),(64,),self.mem,*self.constants,self.packed,self.scores)
        self.read(q,(64,),(64,),self.mem,*self.constants,self.scores,np.int32(n),self.output)
        copy=cl.enqueue_copy(q,array(scores,n,ct.c_int32),self.scores,is_blocking=False)
        cl.enqueue_copy(q,self.result,self.output)
        array(out,768)[:]=self.result[1:]
        self.resident=(history,n)
        self.calls+=1
        return int(self.result[0])

    def shiftbank(self,history,incoming,weights,ages,n):
        if not 1<=n<=self.limit:raise ValueError('out-of-range bank size')
        q,cl=self.queue,self.cl
        a=array(history,n*48,ct.c_uint16)
        if self.resident!=(history,n):
            transfer=cl.enqueue_copy(q,self.mem,a,is_blocking=False)
        push=cl.enqueue_copy(q,self.incoming,array(incoming,768),is_blocking=False)
        self.move(q,(48*n,),None,self.mem,*self.constants,self.incoming,self.next)
        cl.enqueue_copy(q,a,self.next)
        self.resident=None
        self.mem,self.next=self.next,self.mem

class Backend:
    def __init__(self,net,ctx,minimum,shift_minimum):
        self.host=net.lib
        self.size=net.meta['size']
        self.graph_blocks=net.stages[1][0].ctypes.data
        self.graph=None
        self.graph_calls=0
        self.gpu=Memory(net,ctx)
        self.minimum=minimum
        self.shift_minimum=shift_minimum
    def runphase(self,xp,tp,steps,cols,rows,b,nb,links,nl,ticks,tmp,start,end):
        if self.graph is not None and b==self.graph_blocks and start==steps-ticks and end==steps-1:
            x=array(xp,self.size)
            tape=array(tp,steps*cols).reshape(steps,cols)
            self.graph.phase(x,tape,start,end)
            self.graph_calls+=1
            return
        self.host.runphase(xp,tp,steps,cols,rows,b,nb,links,nl,ticks,tmp,start,end)

    def attend(self,*args):
        n=args[-2]
        if n>=self.minimum and n:
            return self.gpu.attend(*args)
        return self.host.attend(*args)
    def shiftbank(self,*args):
        if args[-1]>=self.shift_minimum:
            return self.gpu.shiftbank(*args)
        self.gpu.resident=None
        return self.host.shiftbank(*args)


class RadeonDialogue(Base):
    """The same V8 inference loop, with two accelerated kernels."""
    def __init__(self,path,dense=False,*,require=False):
        super().__init__(path,dense=dense)
        self.board=None
        if self.dense or self.meta.get('display_name') not in ('Zero-backpropagation-500m V8 Experimental','Zero-backpropagation-500m V9') or self.meta['parameters']>500_000_000:
            if require:raise ValueError('Radeon executor expects a packed V8 Experimental or V9 archive')
            return
        try:
            ctx,board=device()
            from v8_radeon_graph import Graph
            # R9700 crossover from x_memory.py, including queue and copy costs.
            backend=Backend(self,ctx,1024,8192)
            backend.graph=Graph(self,ctx)
        except Exception as error:
            if require:raise
            print(f'V9 CPU fallback. R9700 setup failed ({error}).',file=sys.stderr)
            return
        self.lib=backend
        self.board=board

def main():
    # Both clients use the same library. Only install the adapter in this process.
    import v8
    if '--cpu' in sys.argv:
        sys.argv.remove('--cpu')
        if '--require-gpu' in sys.argv:raise SystemExit('Select only one backend')
        return v8.main()
    strict='--require-gpu' in sys.argv
    if strict:sys.argv.remove('--require-gpu')
    def create(*args,**kwargs):
        net=RadeonDialogue(*args,require=strict,**kwargs)
        if net.board:print(f'V9 hybrid | {net.board} | graph and long memory',file=sys.stderr,flush=True)
        return net
    v5_engine.Dialogue=v8.Dialogue=create
    v8.main()

if __name__=='__main__':
    main()


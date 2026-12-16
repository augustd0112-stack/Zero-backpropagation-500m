"""Offline streaming execution of the turn-recurrent threshold network."""
import ctypes as ct
import json, re, sys
from pathlib import Path
import numpy as np
from engine import ROOT, TOKEN, CHARS, LIMIT, bits, binary, detokenize

def _native(path=None):
    lib=ct.CDLL(str(path or ROOT/('turn.dll' if sys.platform=='win32' else 'turn.so')))
    if not hasattr(lib,'scalar_memory_abi') or lib.scalar_memory_abi()!=4648:
        raise RuntimeError("Expected the packed scalar V8 Experimental runtime. Rebuild turn.dll.")
    p,i=ct.c_void_p,ct.c_int
    lib.runphase.argtypes=[p,p,i,i,p,p,i,p,i,i,p,i,i]
    lib.runphase.restype=None
    lib.validate.argtypes=[p,i,p,i,p,i,i]
    lib.validate.restype=i
    lib.attend.argtypes=[p,p,p,p,p,p,i,p]
    lib.attend.restype=i
    lib.shiftbank.argtypes=[p,p,p,p,i]
    lib.shiftbank.restype=None
    return lib

def _render(pieces):
    # Orthography only. All surface word choices come from output wires.
    s=detokenize(pieces)
    s=re.sub(r'\^\s+(\w)',lambda m:m[1].upper(),s)
    s=re.sub(r'\s+-\s+','-',s)
    s=re.sub(r"\s+([,.;:?!])",r"\1",s)
    s=s.replace(" ' ","'").replace(' “ ',' “').replace(' ”','”')
    s=re.sub(r'\bi\b','I',s)
    s=re.sub(r'(^|[.?!]\s+)([a-z])',lambda m:m[1]+m[2].upper(),s)
    return s

class Dialogue:
    def __init__(self,path):
        with np.load(path,allow_pickle=False) as f:
            self.data=d=dict(f)
        self.meta=m=json.loads(d['meta'].tobytes())
        self.lib=lib=_native()
        r,b,l=(d[k] for k in ('rows','blocks','links'))
        ages=d['ages']
        n=m['turns']
        if (not all(x.flags.c_contiguous for x in d.values())
            or not all(x.dtype==np.int32 and x.size<2**31 for x in (r,b,l))
            or b.shape!=(len(b),3) or l.shape!=(len(l),3) or r.ndim!=1
            or not (72<=m['size']<2**31 and 2<=m['ticks']<=4096)
            or not lib.validate(r.ctypes.data,len(r),b.ctypes.data,len(b),l.ctypes.data,len(l),m['size'])
            or m['parameters']>500000000 or ages.dtype!=np.uint8 or ages.shape!=(n,)
            or not (0<n<100000) or ages.max()>48 or ages.min()<1 or np.any(ages[:-1]<ages[1:])
            or d['attention'].dtype!=np.int32 or d['attention'].shape!=(4648+n*17+52*int(ages.sum()),)
            or m['threshold_parameters']+d['attention'].size!=m['parameters']
            or d['queries'].shape!=(8,16) or d['episode'].shape!=(48,16) or d['present'].shape!=(8,)
            or not 55<=m['recall']<=m['size']-768):
            raise ValueError('Invalid conversation archive')
        # Keep all intermediate products within a signed 32-bit register,
        # including malformed archives. A codec residual cannot repeatedly
        # amplify itself. The other terms and biases have bounded magnitude.
        w=d['attention']
        codec=w[:4648]
        tail=w[4648:]
        unpack=codec[952:].reshape(48,77)
        if (codec.max()>32768 or codec.min()<-32768 or tail.max()>10 or tail.min()<-10
                or np.any(np.abs(unpack[:,0::5])>1) or np.any(np.abs(unpack[:,2::5])>1)):
            raise ValueError('Invalid scalar coefficient range')
        self.base={w:i+1 for i,w in enumerate(m['lex'])}
        self.out=np.asarray(list(m['outputs'].values()),dtype=np.int32)
        self.reset()
    def reset(self):
        self.ids=self.base.copy()
        self.display={k:w for w,k in self.ids.items()}
        self.top=65535
        self.turn=0
        self.prior=np.zeros(self.data['persist'].shape,np.uint8)
        self.context=np.zeros(len(self.data['boundary']),np.uint8)
        self.history=np.zeros((self.meta['turns'],48),np.uint16)
        self.scores=np.zeros(self.meta['turns'],np.int32)
        self.hit=-1
    def encode(self,text):
        ts=TOKEN.findall(text.translate(CHARS))
        if not ts: raise ValueError('Empty turn')
        limit=min(int(self.meta.get('input_limit',LIMIT)),8192)
        if len(ts)>limit: raise ValueError(f'Turn exceeds {limit} tokens')
        if any(w.isdecimal() and (len(w)>10 or int(w)>4294967295) for w in ts):
            raise ValueError('Numeric token exceeds 32 bits')
        if len({w.lower() for w in ts if w.lower() not in self.ids})>self.top-len(self.base):
            raise ValueError('Session vocabulary exhausted. Start a new conversation.')
        fields=np.zeros((len(ts)+1+self.meta['ticks'],70),np.uint8)
        fields[0,0]=fields[len(ts),1]=1
        fields[len(ts)+1:,2]=1
        for j,raw in enumerate(ts):
            w=raw.lower()
            if w not in self.ids:
                self.ids[w]=self.top
                self.display[self.top]=raw
                self.top-=1
            fields[j,3]=w.isalpha()
            fields[j,5:21]=bits(self.ids[w],16)
            if w.isdecimal():
                fields[j,4]=1
                fields[j,21:53]=bits(int(w),32)
        fields[:-1,53]=fields[1:,3]
        fields[:-1,54:70]=fields[1:,5:21]
        return fields
    def reply(self,text):
        tape=self.encode(text)
        m,d=self.meta,self.data
        x=np.zeros(m['size'],np.uint8)
        x[d['persist']]=self.prior
        x[d['boundary'][:,0]]=self.context
        r,b,l=(d[k] for k in ('rows','blocks','links'))
        tmp=np.empty(len(l),np.uint8)
        common=[x.ctypes.data,tape.ctypes.data,len(tape),tape.shape[1],r.ctypes.data,b.ctypes.data,len(b),l.ctypes.data,len(l),m['ticks'],tmp.ctypes.data]
        self.lib.runphase(*common,0,len(tape)-1)
        query=x[d['queries']]
        valid=x[d['present']]
        k=m['recall']
        out=x[k:k+768]
        weights=d['attention'].ctypes.data
        ages=d['ages'].ctypes.data
        self.hit=self.lib.attend(out.ctypes.data,self.history.ctypes.data,query.ctypes.data,valid.ctypes.data,
                                weights,ages,min(m['turns'],self.turn),self.scores.ctypes.data)
        self.lib.runphase(*common,len(tape)-1,len(tape))
        self.prior=x[d['persist']]
        self.context=x[d['boundary'][:,1]]
        episode=x[d['episode']]
        self.turn+=1
        self.lib.shiftbank(self.history.ctypes.data,episode.ctypes.data,weights,ages,min(m['turns'],self.turn))
        codes=x[self.out] @ (1<<np.arange(16,dtype=np.int64))
        return _render([self.display[int(i)] for i in codes if i])

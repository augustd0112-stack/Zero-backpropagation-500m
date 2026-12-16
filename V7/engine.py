"""Standalone tokenizer, generic recurrent tensor executor and token readout."""
import ctypes as ct
import json
from pathlib import Path
import re
import sys
import numpy as np

ROOT=Path(__file__).resolve().parent
LIMIT=3072
TOKEN=re.compile(r"[0-9]+|[^\W\d_]+|[^\s]",re.UNICODE)
CHARS=str.maketrans({'×':'*','÷':'/','−':'-','’':"'",'→':'->','≤':'<=','≥':'>='})

def tokenize(text):
    seq=TOKEN.findall(text.lower().translate(CHARS))
    if len(seq)>LIMIT: raise ValueError(f'Context exceeds {LIMIT} tokens')
    return seq

def bits(x,n):
    return [(x>>j)&1 for j in range(n)]

def frame(tokens,vocab,ticks):
    fields=np.zeros((len(tokens)+1+ticks,53),np.uint8)
    fields[0,0]=1
    fields[len(tokens),1]=1
    fields[len(tokens)+1:,2]=1
    dyn={}
    for i,w in enumerate(tokens):
        ident=vocab.get(w)
        if ident is None: ident=dyn.setdefault(w,65535-len(dyn))
        if ident<=len(vocab) and w in dyn: raise ValueError('Vocabulary exhausted')
        fields[i,3]=w.isalpha()
        fields[i,5:21]=bits(ident,16)
        if w.isdecimal():
            if len(w)>10 or int(w)>4294967295: raise ValueError('Number exceeds input width')
            fields[i,4]=1
            fields[i,21:]=bits(int(w),32)
    return fields,dyn

def binary(x,wire):
    if isinstance(wire,int): return int(x[wire])
    return sum(int(x[k])<<j for j,k in enumerate(wire))

def load_native():
    lib=ct.CDLL(str(ROOT/('neural.dll' if sys.platform=='win32' else 'neural.so')))
    p,i=ct.c_void_p,ct.c_int
    lib.forward.argtypes=[p,p,i,i,p,p,i,p,i,i,p]
    lib.forward.restype=None
    lib.validate.argtypes=[p,i,p,i,p,i,i]
    lib.validate.restype=i
    return lib

def detokenize(parts):
    return re.sub(r'(?<!\S)- (?=\d)', '-', ' '.join(parts).replace(' ##','').replace(' .','.'))

class Network:
    def __init__(self,source):
        if isinstance(source,dict): self.data=source
        else:
            with np.load(source,allow_pickle=False) as f: self.data=dict(f)
        self.meta=json.loads(self.data['meta'].tobytes())
        self.vocab={w:i+1 for i,w in enumerate(self.meta['lex'])}
        self.words={v:k for k,v in self.vocab.items()}
        self.lib=load_native()
        r,b,l=(self.data[k] for k in ('rows','blocks','links'))
        if (r.ndim!=1 or b.shape not in ((0,),(len(b),3)) or l.shape!=(len(l),3)
              or any(a.dtype!=np.int32 or not a.flags.c_contiguous or a.size>=2**31 for a in (r,b,l))
              or not 55<=self.meta['size']<2**31 or not 2<=self.meta['ticks']<=4096
              or self.meta['version']!=1 or self.meta['parameters']>500_000_000
              or not self.lib.validate(r.ctypes.data,len(r),b.ctypes.data,len(b),l.ctypes.data,len(l),self.meta['size'])):
            raise ValueError('Invalid threshold archive')
    def raw(self,prompt):
        m=self.meta
        f,dyn=frame(tokenize(prompt),self.vocab,m['ticks'])
        x=np.zeros(m['size'],np.uint8)
        r,b,l=(self.data[k] for k in ('rows','blocks','links'))
        tmp=np.empty(len(l),np.uint8)
        self.lib.forward(x.ctypes.data,f.ctypes.data,len(f),f.shape[1],r.ctypes.data,b.ctypes.data,len(b),l.ctypes.data,len(l),m['ticks'],tmp.ctypes.data)
        vals={k:binary(x,v) for k,v in m['outputs'].items()}
        return vals,self.words|{v:k for k,v in dyn.items()}
    def predict(self,prompt):
        vals,words=self.raw(prompt)
        return detokenize([words.get(v,'<?>') for v in vals.values() if v])

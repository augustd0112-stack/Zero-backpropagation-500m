"""Construct sparse recurrent hard-threshold nets. No examples enter this module."""
from array import array
from contextlib import contextmanager
from math import gcd
from functools import reduce
import json
import numpy as np

PHASES={'always':31,'read':3,'end':2,'think':28,'prepare':16,'last':8,'init':1}
class Circuit:
    def __init__(self):
        self.size=2
        self.mask=31
        self.cache={}
        self.words={}
        self.rows=array('i')
        self.blocks=[]
        self.links=array('i')
        self.registers=set()
        self.assigned=set()
        self.nsyn=0
        self.nneur=0
        self.sections={}
    def alloc(self,n):
        j=self.size
        self.size+=n
        return list(range(j,j+n))
    def reg(self,n):
        r=self.alloc(n)
        self.registers.update(r)
        return r
    def bit(self): return self.reg(1)[0]
    def set(self,d,s):
        if isinstance(d,int): d,s=[d],[s]
        assert len(d)==len(s)
        for a,b in zip(d,s):
            assert a in self.registers and a not in self.assigned and 0<=b<self.size,(a,b)
            self.links.extend((self.mask,a,b))
            self.assigned.add(a)
    @contextmanager
    def phase(self,name):
        before=self.mask
        self.mask=PHASES[name]
        try: yield
        finally: self.mask=before
    @contextmanager
    def section(self,name):
        before=self.params()
        try: yield
        finally: self.sections[name]=self.params()-before
    packed=False
    def scalar(self,terms,bias,kind):
        # Negative source indices identify unaligned four-byte slots.
        # Destination is always its positive byte offset. Negative fan-in
        # encodes (arity * 4 + kind + 1) under arithmetic negation.
        d={}
        for i,w in terms:
            if i==1:bias+=w
            elif i:d[i]=d.get(i,0)+w
        z=[(i,w) for i,w in d.items() if w]
        dest=self.alloc(4 if kind else 1)[0]
        if not self.blocks or self.blocks[-1][0]!=self.mask:
            self.blocks.append([self.mask,len(self.rows),0])
        self.rows.extend((dest,bias,-(4*len(z)+kind+1)))
        for pair in z:self.rows.extend(pair)
        self.blocks[-1][2]=len(self.rows)
        self.nsyn+=len(z)
        self.nneur+=1
        return -dest if kind else dest
    def linear(self,terms,bias=0):return self.scalar(terms,bias,1)
    def relu(self,terms,bias=0):return self.scalar(terms,bias,2)
    def word(self,bits):
        key=(self.mask,tuple(bits))
        if key not in self.words:
            self.words[key]=self.linear([(j,1<<i) for i,j in enumerate(bits)])
        return self.words[key]
    @contextmanager
    def when(self,gate):
        if not hasattr(self,'guarded') or not self.packed or gate==1:
            yield
            return
        assert self.mask==8 and gate>1
        ancestor=getattr(self,'active_guard',1)
        gate=self.all(ancestor,gate)
        self.active_guard=gate
        mark=len(self.guarded)
        start=len(self.blocks)
        self.blocks.append([8,len(self.rows),len(self.rows)])
        words,self.words=self.words,{}
        cache,self.cache=self.cache,{}
        yield
        self.words=words
        self.cache=cache
        self.active_guard=ancestor
        nested={i for i,_ in self.guarded[mark:]}
        for i in range(start,len(self.blocks)):
            if i in nested:continue
            assert self.blocks[i][0]==8
            if self.blocks[i][1]<self.blocks[i][2]:self.guarded.append((i,gate))
        self.blocks.append([8,len(self.rows),len(self.rows)])

    def params(self): return self.nsyn+self.nneur+len(self.links)//3
    def threshold(self,terms,k):
        # Fold constants and merge parallel synapses exactly.
        d={}
        for i,w in terms:
            if i==1: k-=w
            elif i: d[i]=d.get(i,0)+w
        z=tuple(sorted((i,w) for i,w in d.items() if w))
        if z and z[0][0]<0:return self.scalar(z,k,0)
        if sum(w for i,w in z if w>0)<k: return 0
        if sum(w for i,w in z if w<0)>=k: return 1
        if len(z)==1 and z[0][1]>0: return z[0][0]
        if len(z)<=8:
            key=(self.mask,k,z)
            hit=self.cache.get(key)
            if hit is not None: return hit
        dest=self.size
        self.size+=1
        if len(z)<=8 and len(self.cache)<450000: self.cache[key]=dest
        if not self.blocks or self.blocks[-1][0]!=self.mask:
            self.blocks.append([self.mask,len(self.rows),0])
        self.rows.extend((dest,k,len(z)))
        for pair in z: self.rows.extend(pair)
        self.blocks[-1][2]=len(self.rows)
        self.nsyn+=len(z)
        self.nneur+=1
        return dest
    def ge(self,k,*xs): return self.threshold(((x,1) for x in xs),k)
    def all(self,*xs): return self.ge(len(xs),*xs)
    def any(self,*xs): return self.ge(1,*xs)
    def inv(self,x): return self.threshold([(x,-1)],0)
    def xor(self,x,y): return self.threshold([(x,1),(y,1),(self.all(x,y),-2)],1)
    def eq(self,x,y):
        if x==y: return 1
        if x<2: return y if x else self.inv(y)
        if y<2: return x if y else self.inv(x)
        return self.threshold([(x,-1),(y,-1),(self.all(x,y),2)],0)
    def mux(self,s,a,b):
        if a==b: return a
        return self.any(self.all(s,a),self.all(self.inv(s),b))
    def const(self,x,n): return [(x>>i)&1 for i in range(n)]
    def pick(self,s,a,b):
        assert len(a)==len(b)
        return [self.mux(s,x,y) for x,y in zip(a,b)]
    def same(self,a,b):
        assert len(a)==len(b)
        if self.packed and len(a)==16 and any(x>1 for x in a) and any(y>1 for y in b):
            u,v=self.word(a),self.word(b)
            if u==v:return 1
            return self.all(self.threshold([(u,1),(v,-1)],0),self.threshold([(u,-1),(v,1)],0))
        return self.all(*(self.eq(x,y) for x,y in zip(a,b)))
    def match(self,a,k):
        return self.threshold([(x,1 if (k>>i)&1 else -1) for i,x in enumerate(a)],(k&((1<<len(a))-1)).bit_count())
    def select(self,options,n=16):
        # One-hot weighted superposition. Keep masks mutually exclusive.
        options=list(options)
        return [self.any(*(self.all(s,v[i]) for s,v in options)) for i in range(n)]
    def pack(self,t,outputs,ticks=40):
        assert self.assigned==self.registers, f'{len(self.registers-self.assigned)} unconnected registers'
        assert self.size<2**31 and len(t.lex)<65000
        meta=dict(version=1,size=self.size,lex=list(t.lex),outputs=outputs,ticks=ticks,
                  sections=self.sections,parameters=self.params(),neurons=self.nneur,
                  synapses=self.nsyn,registers=len(self.registers))
        return dict(meta=np.frombuffer(json.dumps(meta,separators=(',',':')).encode(),np.uint8),
                    blocks=np.asarray(self.blocks,np.int32),rows=np.frombuffer(self.rows,np.int32),
                    links=np.frombuffer(self.links,np.int32).reshape(-1,3))

class Token:
    def __init__(self,c):
        self.c=c
        self.lex={}
        self.matches={}
        self.first,self.end,self.pad,self.word,self.number=c.alloc(5)
        self.id=c.alloc(16)
        self.value=c.alloc(32)
    def code(self,w):
        assert w and w==w.lower(),w
        return self.c.const(self.lex.setdefault(w,len(self.lex)+1),16)
    def is_(self,*words):
        hits=[]
        for w in words:
            key=self.c.mask,w
            if key not in self.matches:
                self.code(w)
                self.matches[key]=self.c.match(self.id,self.lex[w])
            hits.append(self.matches[key])
        return self.c.any(*hits)

def test_model(build):
    from engine import Network
    c=Circuit()
    t=Token(c)
    out=build(c,t)
    language=isinstance(out,tuple)
    if language: out={'valid':out[0], **{str(i):v for i,v in enumerate(out[1])}}
    model=Network(c.pack(t,out))
    print('Parameters',c.params())
    def run(prompt):
        vals,words=model.raw(prompt)
        if language: return vals['valid'],[words.get(v,'?') for k,v in vals.items() if k!='valid' and v]
        return vals
    return run


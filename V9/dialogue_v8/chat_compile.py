"""Construction of conversational layers and position-specific episodic weights."""
from contextlib import contextmanager
import json, argparse, time
from pathlib import Path
import numpy as np
from circuits import Circuit, Token
import build, graph, arithmetic, language, order
import witness

H=8
WORDS=48
COST=H*6+4
FIXED=H*2+1
PACK=(WORDS+H)*17
UNPACK=WORDS*(16*2+15*3)
CODEC=PACK+UNPACK
CAP=500_000_000

class TurnToken(Token):
    """One lookahead channel disambiguates an article from the entity A."""
    def __init__(self,c):
        super().__init__(c)
        self.nextword=c.alloc(1)[0]
        self.nextid=c.alloc(16)
        self.letters=[c.alloc(5) for _ in range(24)]
        self.unrepresentable,self.capital=c.alloc(2)
    def is_(self,*words):
        base=super().is_(*words)
        if 'the' in words and 'an' in words and 'please' in words and ':' in words:
            c=self.c
            verbs='is are was were has likes loves implies connects leads moves moves went to goes in of or with and than before after points'.split()
            article=c.all(super().is_('a'),self.nextword,c.inv(graph.lex(c,self,self.nextid,verbs)))
            return c.any(base,article)
        return base

class TurnCircuit(Circuit):
    packed=True
    def pick(self,s,a,b):
        out=super().pick(s,a,b)
        if len(a)==32 and hasattr(self,'computations') and (tuple(a) in self.computations or tuple(b) in self.computations):
            witness.save(self,out,'mux',s,a,b)
        return out
    def __init__(self):
        super().__init__()
        self.keep=[]
        self.guarded=[]
        self.boundary=[]
    @contextmanager
    def section(self,name):
        first=self.size
        if name=='associative_attention':
            self.skip_start=len(self.rows)
            self.skip_links=len(self.links)//3
        with super().section(name):
            yield
        if name=='relational_readout':
            self.skip_end=len(self.rows)
            self.skip_endlinks=len(self.links)//3
            # No expression in a skipped block may be reused outside of it.
            self.cache.clear()
            self.words.clear()
            self.blocks.append([self.mask,self.skip_end,self.skip_end])
        if name in ('edge_memory','clause_encoder'):
            # Remember relationships and the 16-bit discourse subject only.
            # Clear the prior grammar history and question at each boundary.
            regs=sorted(x for x in self.registers if x>=first)
            if name=='edge_memory': self.keep.extend(regs)
            else:
                assert len(regs)>=13*16+14+1+16
                self.keep.extend(regs[223:239])
    def state(self,n):
        return self.reg(n)
    def write(self,reg,new):
        assert self.mask==8
        self.set(reg,new)
        self.boundary.extend(zip(reg,new))

def make_lengths(remaining,compact):
    if compact:return np.full(96,48,np.uint8)
    # 52*422341 + 17*11752 + 4648 = 22,166,164. Every previous age
    # retains at least its original length and the new tail holds 16 rows.
    n,words=11752,422341
    full,extra=divmod(words-24*n,24)
    return np.array([48]*full+([24+extra] if extra else [])+[24]*(n-full-int(extra>0)),np.uint8)

def bank(lengths):
    # Encode each query or incoming 16-bit column by an affine map.
    # Decode only the winning excerpt, by taking the high bit of the
    # remainder and subtracting its contribution before the next test.
    powers=[1<<j for j in range(16)]
    pack=(powers+[0])*(WORDS+H)
    decode=[]
    for j in range(15,-1,-1):
        decode.extend([1,powers[j]])
        if j:decode.extend([1,-powers[j],0])
    codec=pack+decode*WORDS
    assert len(codec)==CODEC==4648
    out=np.empty(CODEC+int(lengths.sum())*COST+len(lengths)*FIXED,dtype=np.int32)
    out[:CODEC]=codec
    pos=CODEC
    for k in sorted(map(int,np.unique(lengths)),reverse=True):
        count=int((lengths==k).sum())
        # A 2-term absolute difference feeds a 2-term threshold.
        # Only a zero difference on a present head reaches the pool.
        key=np.array([1,-1,-1,1,1],np.int32)
        head=np.concatenate([np.tile(key,k),np.ones(k+1,np.int32)])
        # Each scalar projection and shift is an independent affine pair.
        row=np.concatenate([np.tile(head,H),np.array([10,9,8,7,6,5,4,3,-1],np.int32),
                            np.tile(np.array([1,0],np.int32),2*k)])
        assert len(row)==k*COST+FIXED
        out[pos:pos+len(row)*count].reshape(count,-1)[:]=row
        pos+=len(row)*count
    return out

def core(edges=576):
    from conversation import scan,decode,MODEL_NAME
    c=TurnCircuit()
    t=TurnToken(c)
    t.root=c.alloc(16)
    with c.section('arithmetic'): a=arithmetic.build(c,t)
    with c.section('language'): lang=language.build(c,t)
    with c.section('list_processing'): lists=order.build(c,t,build.decimal)
    reason=graph.build(c,t,edges,min(64,edges))
    base=build.combine(c,t,a,lang,reason,lists,65)
    with c.phase('last'):
        original=c.params()
        c.graph_valid=c.all(reason[0],c.inv(c.any(a['valid'],a['error'],lang[0],lists[0])))
        c.sections['decoder']+=c.params()-original
    with c.phase('read'),c.section('dialogue_encoder'):
        state=scan(c,t)
    with c.phase('prepare'),c.section('retrieval_keys'):
        present=[c.any(*key) for key in state.cues]
    recalled=c.alloc(WORDS*16)
    print('Built V8 core',c.params(),flush=True)
    return c,t,state,recalled,base,present

def compile_model(edges=576,compact=False,saved=None):
    from conversation import decode,MODEL_NAME
    c,t,state,recalled,base,present=saved or core(edges)
    span=c.size
    with c.phase('last'),c.section('dialogue_generator'):
        outputs=decode(c,t,state,[recalled[j:j+16] for j in range(0,len(recalled),16)],list(base.values()))
    data=c.pack(t,{str(i):v for i,v in enumerate(outputs)},ticks=2*edges+5)
    for i,gate in c.guarded:
        assert data['blocks'][i,0]==8 and gate>0
        assert gate<(1<<28)
        data['blocks'][i,0]=np.uint32(8+((gate&0x7ffffff)<<5)+((gate>>27)<<4)).view(np.int32)
    if hasattr(c,'audit9'):
        data['proposals']=np.asarray(c.audit9,dtype=np.int32)
        data['families']=np.frombuffer(json.dumps(c.families9).encode(),np.uint8)
    data['gate_inputs']=np.asarray(c.query_bits,np.int32)
    data['readouts']=np.frombuffer(json.dumps(c.explanations,separators=(',',':')).encode(),np.uint8)
    data['conditional']=np.array([c.skip_start,c.skip_end,c.skip_links,c.skip_endlinks],np.int32)
    m=json.loads(data['meta'].tobytes())
    lengths=make_lengths(CAP-c.params(),compact)
    weights=bank(lengths)
    data.update(ages=lengths,attention=weights,persist=np.array(c.keep,np.int32),boundary=np.array(c.boundary,np.int32),
                queries=np.array(state.cues,np.int32),present=np.array(present,np.int32),episode=np.array(state.words,np.int32))
    m.update(profile='v8-small' if compact else 'v8-500m',display_name=MODEL_NAME,input_limit=8192,characters=len(t.letters),morphology=16,edges=edges,recall=recalled[0],turns=len(lengths),
             parameters=c.params()+weights.size,threshold_parameters=c.params(),history_words=int(lengths.sum()))
    m['sections']['turn_attention_and_registers']=weights.size
    m['memory_layout']=dict(format='packed-u16-v1',codec=CODEC,pack=PACK,unpack=UNPACK,
                            per_word=COST,per_excerpt=FIXED,history_dtype='uint16')
    assert sum(m['sections'].values())==m['parameters']<=CAP
    m['core_bytes']=span
    m['added']=getattr(c,'xp',{})
    if not compact: print('Total',m['parameters'],'additions',m['added'],flush=True)
    data['meta']=np.frombuffer(json.dumps(m,separators=(',',':')).encode(),np.uint8)
    return data,m

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--small',action='store_true')
    ap.add_argument('--out')
    args=ap.parse_args()
    start=time.perf_counter()
    data,m=compile_model(48 if args.small else 576,args.small)
    path=Path(args.out or ('models/'+m['profile']+'.npz'))
    print(m['sections'],flush=True)
    print('parameters',m['parameters'],'episodes',m['turns'],'lexicon',len(m['lex']),'history words',m['history_words'],flush=True)
    # Compress the repeated topology with a low-latency deflater.
    import zipfile
    with zipfile.ZipFile(path,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=1) as f:
        for key,x in data.items():
            with f.open(key+'.npy','w',force_zip64=True) as z: np.lib.format.write_array(z,x,allow_pickle=False)
    print(path,path.stat().st_size,'bytes',round(time.perf_counter()-start,2),'seconds')

"""V5 input embedding and readout. No task logic or prompt dispatch."""
import numpy as np
import json
from chat_engine import Dialogue as _Base, _render
from engine import ROOT, TOKEN, CHARS

class Dialogue(_Base):
    def __init__(self,path,dense=False):
        super().__init__(path)
        self.dense=dense or 'conditional' not in self.data
        if self.dense: return
        d=self.data
        records=json.loads(d['readouts'].tobytes()) if 'readouts' in d else []
        self.enable=np.asarray([row[0] for row in records],np.int32)
        self.reports=[row[1] for row in records]
        self.powers=1<<np.arange(32,dtype=np.int64)
        lo,hi,first,last=map(int,d['conditional'])
        b,l=d['blocks'],d['links']
        assert lo in b[:,1] and hi in b[:,2] and 0<=first<=last<=len(l)
        def subset(mask,bypass=False):
            blocks=b[(b[:,0]&mask)!=0]
            links=l
            if bypass:
                blocks=blocks[(blocks[:,2]<=lo)|(blocks[:,1]>=hi)]
                links=np.concatenate((l[:first],l[last:]))
            return blocks,links[(links[:,0]&mask)!=0]
        self.stages=(subset(3),subset(28),subset(28,True))

    def reset(self):
        super().reset()
        self.last_reasoning=''
        if 'display_name' in self.meta:
            label = self.meta['display_name']
            self.display[self.ids[label.lower()]]=label
            for letter in "abcdefghijklmnop":
                word='('+letter+')'
                if word in self.ids: self.display[self.ids[word]]=word.upper()

    def encode(self, text):
        tape=super().encode(text)
        n=self.meta.get('characters',0)
        if not n: return tape
        tokens=TOKEN.findall(text.translate(CHARS))
        morph=self.meta.get('morphology',0)
        width=70+5*n+2
        expanded=np.zeros((len(tape),width+morph),np.uint8)
        expanded[:,:70]=tape
        # Five-bit ASCII letter embeddings, zero-padded on the right.
        chars=np.zeros((len(tokens),n),np.uint8)
        for j,token in enumerate(tokens):
            word=token.lower()
            if not word.isalpha(): continue
            expanded[j,width-1]=token[0].isupper()
            if len(word)>n or not word.isascii():
                expanded[j,width-2]=1
                continue
            chars[j,:len(word)]=np.frombuffer(word.encode("ascii"),np.uint8)-96
        expanded[:len(tokens),70:width-2]=((chars[:,:,None]>>np.arange(5,dtype=np.uint8))&1).reshape(len(tokens),-1)
        if morph:
            # Candidate subword addresses. The neural encoder decides whether
            # a suffix is inflectional in the current grammatical context.
            roots=[]
            for tok in tokens:
                w=tok.lower()
                if len(w)>3 and w.isascii() and w.isalpha() and w.endswith('s') and not w.endswith(('ss','ous','us','is')):
                    w=w[:-3]+'y' if w.endswith('ies') else w[:-2] if w.endswith(('ches','xes','shes','sses','zzes')) else w[:-1]
                    if w not in self.ids and self.top>len(self.base):
                        self.ids[w]=self.top
                        self.display[self.top]=w
                        self.top-=1
                    roots.append(self.ids.get(w,0))
                else: roots.append(0)
            expanded[:len(tokens),width:]=((np.asarray(roots,dtype=np.uint16)[:,None]>>np.arange(16))&1)
        return expanded

    def _readout(self,x):
        # Render active columns. All gates, values, selected operators and
        # intermediate results come from the same forward pass as the reply.
        def render(item):
            if isinstance(item,str):return item
            if 'words' in item:
                ids=x[np.asarray(item['words'],np.int32)] @ self.powers[:16]
                return _render([self.display[int(i)] for i in ids if i])
            bits=item.get('integer',item.get('symbols'))
            val=int(x[bits] @ self.powers[:len(bits)])
            if 'symbols' in item:return ('+','-','*','div','mod')[val]
            return str(val-2**len(bits) if x[bits[-1]] else val)
        lines=[]
        for j in np.flatnonzero(x[self.enable]):
            line=' '.join(render(field) for field in self.reports[j]).strip()
            if line and (not lines or lines[-1]!=line):lines.append(line)
        return '\n'.join(lines)

    def reply(self,text):
        self.last_reasoning=''
        if self.dense:return super().reply(text)
        # Execute independent recurrent blocks only when their compiled
        # activation mask fires. The dense evaluator is the numerical oracle.
        tape=self.encode(text)
        m,d=self.meta,self.data
        x=np.zeros(m['size'],np.uint8)
        x[d['persist']]=self.prior
        x[d['boundary'][:,0]]=self.context
        steps=len(tape)
        tmp=np.empty(len(d['links']),np.uint8)
        def phase(index,start,end):
            b,l=self.stages[index]
            self.lib.runphase(x.ctypes.data,tape.ctypes.data,steps,tape.shape[1],
                  d['rows'].ctypes.data,b.ctypes.data,len(b),l.ctypes.data,len(l),
                  m['ticks'],tmp.ctypes.data,start,end)
        split=steps-m['ticks']
        phase(0,0,split)
        active=bool(np.any(x[d['gate_inputs']]))
        phase(1 if active else 2,split,steps-1)
        query=x[d['queries']]
        present=x[d['present']]
        k=m['recall']
        out=x[k:k+768]
        weights=d['attention'].ctypes.data
        ages=d['ages'].ctypes.data
        self.hit=self.lib.attend(out.ctypes.data,self.history.ctypes.data,query.ctypes.data,present.ctypes.data,
                                weights,ages,min(m['turns'],self.turn),self.scores.ctypes.data)
        phase(1 if active else 2,steps-1,steps)
        self.last_reasoning=self._readout(x)
        self.prior=x[d['persist']]
        self.context=x[d['boundary'][:,1]]
        episode=x[d['episode']]
        self.turn+=1
        self.lib.shiftbank(self.history.ctypes.data,episode.ctypes.data,weights,ages,min(m['turns'],self.turn))
        codes=x[self.out] @ (1<<np.arange(16,dtype=np.int64))
        return _render([self.display[int(i)] for i in codes if i])

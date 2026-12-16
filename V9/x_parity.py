"""Check public V8 development turns against reference execution.

python x_parity.py base  # original V8 vs packed-only CPU and packed-only hybrid
python x_parity.py v8x   # unguarded CPU vs guarded CPU and guarded hybrid

The original model and runtime for 'base' are in the sibling V8 directory.
Injected history cases are tensor tests, not long conversations or QA scores.
This script never changes a model on disk. Run with assertions enabled.
"""
import argparse
from copy import copy
import hashlib
import importlib
import json
from pathlib import Path
import sys
from time import perf_counter
import numpy as np
from chat_dev import DEV
from v8_radeon import RadeonDialogue, ROOT

OLD=ROOT.parent/'V8'
ORIGINAL=OLD/'models/v8-500m.npz'

def original():
    # Load the original tokenizer, runtime and DLL from their own directory.
    # Restore the experimental modules before any further imports.
    saved={name:sys.modules.pop(name) for name in ('v5_engine','chat_engine','engine')}
    old_flag=sys.dont_write_bytecode
    try:
        sys.dont_write_bytecode=True
        sys.path.insert(0,str(OLD))
        engine=importlib.import_module('v5_engine')
        assert engine.ROOT==OLD
        net=engine.Dialogue(ORIGINAL)
        assert not hasattr(net.lib,'scalar_memory_abi')
        return net
    finally:
        del sys.path[0]
        sys.dont_write_bytecode=old_flag
        sys.modules.update(saved)

def unguarded(cpu):
    # Keep the original graph and phase schedule and the intermediate
    # readouts. Only remove per-block guard addresses (bits 5 and above).
    ref=copy(cpu)
    ref.data=cpu.data.copy()
    def clear(b):
        b=b.copy()
        b[b[:,0].view('u4')>31,0]=8
        return b
    ref.data['blocks']=clear(cpu.data['blocks'])
    ref.stages=tuple((clear(b),links) for b,links in cpu.stages)
    assert all(np.max(b[:,0])<=31 for b,_ in ref.stages)
    return ref

def watch(net,guards):
    # Observe the completed readout before detokenization. This callback
    # delegates rendering to the unchanged model implementation.
    read=net._readout
    def capture(x):
        d=net.data
        k=net.meta['recall']
        net.snapshot=np.concatenate([x[net.out].ravel(),x[k:k+768],
            x[d['queries']].ravel(),x[d['present']],x[d['episode']].ravel(),x[guards]])
        net.active_guards=int(np.count_nonzero(x[guards]))
        return read(x)
    net._readout=capture

def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def codes(net,n):
    a=net.history[:n]
    if a.dtype==np.uint16:return a
    return np.packbits(a,axis=2,bitorder='little').view('<u2').reshape(n,48)

def inject(net,n):
    # Move the just-encoded episode to the last populated slot. Exercise
    # low and high addresses with valid vocabulary IDs in other rows.
    assert net.turn==1 and n<=net.meta['turns']
    src=codes(net,1)[0].copy()
    raw=np.zeros((n,48),dtype='u2')
    raw[:,:4]=np.array([1,2,3,4],dtype='u2')
    raw[-1,:24]=src[:24]
    if net.history.dtype==np.uint16:net.history[:n]=raw
    else:net.history[:n]=np.unpackbits(raw.view('u1'),axis=1,bitorder='little').reshape(n,48,16)
    net.turn=n
    return int(src.max())

def run(mode,path,out):
    gpu=RadeonDialogue(path,require=True)
    cpu=copy(gpu)
    cpu.lib=gpu.lib.host
    tags=gpu.data['blocks'][:,0].view('u4')
    addresses=np.where(tags>31,(tags>>5)|((tags&16)<<23),0)
    gates=addresses[addresses!=0]
    guards=len(gates)
    if mode=='base':
        ref=original()
        assert len(ref.meta['lex'])==len(gpu.meta['lex'])
        assert ref.lib._handle!=cpu.lib._handle
        assert np.all(ref.data['ages']<=gpu.data['ages'][:ref.meta['turns']])
    else:
        assert guards,'v8x must contain guarded blocks'
        ref=unguarded(cpu)
    nets={'reference':ref,'cpu':cpu,'hybrid':gpu}
    for net in nets.values():watch(net,gates)
    limit=min(net.meta['turns'] for net in nets.values())
    scripts=[(f'dev-{i}',DEV[i],0) for i in (7,12,17)]
    if mode in ('v8x','v9'):
        # Public development inputs with varying operand counts. Do not
        # compare to the authors' expected answers, only between executors.
        from dialogue_v8 import dev_xsearch,dev_xevents,dev_xratio,dev_xunits
        for module,which in [(dev_xsearch,(0,7)),(dev_xevents,(0,)),(dev_xratio,(0,7)),(dev_xunits,(17,20,35))]:
            for i,(name,prompt,_) in enumerate(module.examples(1)):
                if i in which:scripts.append((f'dev-{name}',[prompt],0))
    for n in (511,512,1023,1024,4096,8191,8192,limit):
        scripts.append((f'injected-{n}',[DEV[7][0],DEV[7][-1]],n))
    rows=[]
    watched=('prior','context')
    if mode=='v9':
        scripts.extend([
          ('conservation',['Lu has 15 discs. Zak has 4 discs. Lu gives Zak 6 discs. How many discs does Zak have?'],0),
          ('pricing',['I buy 4 ink jars for $3 each and 5 pens for $2 each. What is the total cost?'],0),
          ('capacity',['Each van holds 7 people. How many vans are needed to carry 50 people?'],0),
          ('condition',['If Uri swims, Hana reads. Hana does not read. Does Uri swim?'],0),
          ('reference',['Yara lives in Prague.','Where does she live?'],0),
          ('sequence',['Reverse the words: periwinkle shore wind','Undo'],0),
          ('production',['4 printers produce 24 sheets in 3 hours. How many sheets will 8 printers produce in 6 hours at the same rate?'],0)])
    for title,prompts,start in scripts:
        for net in nets.values():net.reset()
        for i,text in enumerate(prompts):
            high=None
            if start and i==1:
                keys=[inject(net,start) for net in nets.values()]
                assert keys[0]==keys[1]==keys[2]
                high=keys[0]
            g0,m0=gpu.lib.graph_calls,gpu.lib.gpu.calls
            times={};replies={}
            for kind,net in nets.items():
                then=perf_counter()
                replies[kind]=net.reply(text)
                times[kind]=round(1000*(perf_counter()-then),3)
            active=min(limit,ref.turn-1)
            n=min(limit,ref.turn)
            for kind,net in (('cpu',cpu),('hybrid',gpu)):
                where=(title,i,kind)
                assert replies[kind]==replies['reference'],(where,'reply',replies)
                assert net.last_reasoning==ref.last_reasoning,(where,'readout')
                assert net.hit==ref.hit and net.turn==ref.turn,(where,'winner/turn')
                assert np.array_equal(net.snapshot,ref.snapshot),(where,'output / recall / query / episode / guard wires')
                assert net.top==ref.top,(where,'word ID allocation')
                for field in watched:
                    assert np.array_equal(getattr(ref,field),getattr(net,field)),(where,field)
                assert np.array_equal(ref.scores[:active],net.scores[:active]),(where,'scores')
                # Compare every projected word in shared capacity, excluding
                # only columns beyond the original length of each excerpt.
                mask=np.arange(48)<ref.data['ages'][:n,None]
                assert np.array_equal(codes(ref,n)[mask],codes(net,n)[mask]),(where,'history')
            assert np.array_equal(cpu.history,gpu.history) and np.array_equal(cpu.scores,gpu.scores)
            if start and i==1:assert ref.hit==start-1,(title,ref.hit)
            rows.append(dict(script=title,turn=i+1,prompt=text,reply=replies['reference'],
                readout=ref.last_reasoning,history_before=active,highest_injected_id=high,
                winner=ref.hit,active_guarded_blocks=gpu.active_guards,graph_calls=gpu.lib.graph_calls-g0,
                memory_calls=gpu.lib.gpu.calls-m0,ms=times))
        print(title,len(rows),'turns matched',flush=True)
    assert gpu.lib.graph_calls and gpu.lib.gpu.calls>=3
    assert any(row['readout'] for row in rows)
    assert any(row['highest_injected_id']==65535 for row in rows)
    record=dict(mode=mode,model=path.name,sha256=digest(path),
        reference='V8 production' if mode=='base' else 'same archive with all guard addresses cleared',
        reference_sha256=digest(ORIGINAL) if mode=='base' else digest(path),
        board=gpu.board,driver=gpu.lib.graph.queue.device.driver_version,
        guards=guards,active_counts=sorted({row['active_guarded_blocks'] for row in rows}),matched=len(rows),common_slots=limit,
        graph_calls=gpu.lib.graph_calls,attention_calls=gpu.lib.gpu.calls,
        checks=['reply','readout','output wires','recall bits','query IDs and mask',
                'episode bits','guard activity','winning index','turn','word ID cursor','prior','context',
                'all live scores','all shared history words','full packed CPU/GPU history and scores'])
    print(record,flush=True)
    record['turns']=rows
    out.parent.mkdir(exist_ok=True,parents=True)
    out.write_text(json.dumps(record,indent=2,ensure_ascii=False),encoding='utf8')

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions must be enabled')
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('mode',choices=['base','v8x','v9'])
    ap.add_argument('--model',type=Path)
    ap.add_argument('--out',type=Path)
    a=ap.parse_args()
    run(a.mode,a.model or ROOT/f'models/{a.mode}.npz',a.out or ROOT/f'results/parity-{a.mode}.json')


"""Check counts and freeze all inference inputs before inspecting any held-out turn."""
from pathlib import Path
from freeze import digest
import json,numpy as np
from collections import Counter
FILES='chat_compile.py conversation.py chat_tech.py chat_tech_more.py chat_world.py chat_world_more.py turn_kernel.c chat_engine.py kernel.c engine.py arithmetic.py build.py circuits.py graph.py knowledge.py language.py order.py chat_blind.py'.split()
COMMIT='2606b73910c1ed5b91115bc3b90e1028ff0e43306d4cefa12a67cc456b2dc479'
OUT=Path('chat_results')
LOCK=OUT/'freeze.json'
def verify():
    obj=json.loads(LOCK.read_text())
    for p,h in obj['sha256'].items():
        if digest(p)!=h: raise ValueError('Checksum failed '+p)
    return obj
def model(name):
    with np.load('models/'+name+'.npz',allow_pickle=False) as f:
        meta=json.loads(f['meta'].tobytes())
        meta['lexicon_size']=len(meta.pop('lex'))
        meta['output_slots']=len(meta.pop('outputs'))
        ages=f['ages']
        n=int(len(ages))
        w=int(ages.sum())
        total=int(f['attention'].size)
        assert total==816*w+25*n==meta['sections']['turn_attention_and_registers']
        assert w==meta['history_words'] and n==meta['turns']
        assert f['links'].shape==(meta['registers'],3)
        # Independent row traversal counts the threshold rows and all synapses.
        rows=f['rows']
        j=syn=neurons=0
        while j<len(rows):
            k=int(rows[j+2])
            neurons+=1
            syn+=k
            j+=3+2*k
        assert j==len(rows) and neurons==meta['neurons'] and syn==meta['synapses']
        assert total+syn+neurons+meta['registers']==meta['parameters']==sum(meta['sections'].values())
        if name=='chat-500m': assert meta['parameters']==500_000_000
        meta['widths']={str(k):int(v) for k,v in Counter(ages.tolist()).items()}
        meta['conversation_bits']=int(len(f['boundary']))
        meta['persistent_graph_bits']=int(len(f['persist']))
        meta['archive_bytes']=Path('models/'+name+'.npz').stat().st_size
        return meta
def main():
    if LOCK.exists():
        verify()
        print('Existing freeze verified')
        return
    OUT.mkdir(exist_ok=True)
    files=FILES+['models/chat-500m.npz','models/chat-small.npz']
    checks={p:digest(p) for p in files}
    assert checks['chat_blind.py']==COMMIT
    obj=dict(sha256=checks,models={name:model(name) for name in ['chat-small','chat-500m']})
    LOCK.write_text(json.dumps(obj,indent=2)+'\n')
    print(obj['models']['chat-500m'],flush=True)
if __name__=='__main__': main()

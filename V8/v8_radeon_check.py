"""Paired end-to-end checks, including an artificially filled memory bank."""
from copy import copy
from statistics import median
from time import perf_counter
import json
import numpy as np
from v8_radeon import RadeonDialogue, ROOT
from v8_dialogues import DEMOS

def main():
    t0=perf_counter()
    gpu=RadeonDialogue(ROOT/'models/v8-500m.npz',require=True)
    init=perf_counter()-t0
    cpu=copy(gpu)
    cpu.lib=gpu.lib.host
    oracle=json.loads((ROOT/'v8_results/dialogues.json').read_bytes())['v8-500m']
    tests=dict(DEMOS)
    tests['graph']=['Amy is in Paris. Where is Amy?', 'What is a dog?',
        'A connects to B. B connects to C. Path from A to C?', 'What is the capital of Japan?']
    tests['synthetic long history']=['What is a bird?', 'What about a robin?']
    rows=[]
    for title,turns in tests.items():
        cpu.reset()
        gpu.reset()
        if title=='synthetic long history':
            cpu.turn=gpu.turn=gpu.meta['turns']
            gpu.history[:]=cpu.history[:]=np.random.default_rng(5148).integers(0,2,cpu.history.shape,dtype=np.uint8)
        for i,text in enumerate(turns):
            old_graph=gpu.lib.graph_calls
            old_memory=gpu.lib.gpu.calls
            times={}
            replies=[]
            for name,net in ([('cpu',cpu),('hybrid',gpu)][::1 if len(rows)%2 else -1]):
                then=perf_counter()
                replies.append(net.reply(text))
                times[name]=round(1000*(perf_counter()-then),3)
            assert replies[0]==replies[1] and gpu.last_reasoning==cpu.last_reasoning
            if title in oracle:
                assert (replies[0],gpu.last_reasoning)==tuple(oracle[title][i][k] for k in ('reply','readout'))
            assert gpu.hit==cpu.hit and gpu.turn==cpu.turn
            for field in ('prior','context','history','scores'):
                assert np.array_equal(getattr(cpu,field),getattr(gpu,field)),(title,i,field)
            rows.append(dict(test=title,turn=i+1,graph=gpu.lib.graph_calls-old_graph,
                             memory=gpu.lib.gpu.calls-old_memory,ms=times))
        print(title,len(rows),'turns matched',gpu.lib.graph_calls,'graph calls',flush=True)
    assert gpu.lib.graph_calls>=4 and gpu.lib.gpu.calls==2
    graph=[r for r in rows if r['graph'] and not r['memory']][1:]
    assert graph
    data=dict(board=gpu.board,driver=gpu.lib.graph.queue.device.driver_version,
              setup_with_model_s=round(init,3),matched=len(rows),
              graph_calls=gpu.lib.graph_calls,attention_calls=gpu.lib.gpu.calls,
              warm_graph_turns=len(graph),warm_graph_turn_median_ms={
                  key:median(r['ms'][key] for r in graph) for key in ('cpu','hybrid')})
    print(data,flush=True)
    data['turns']=rows
    (ROOT/'v8_results/radeon_chat.json').write_text(json.dumps(data,indent=2),encoding='utf8')

if __name__=='__main__':main()

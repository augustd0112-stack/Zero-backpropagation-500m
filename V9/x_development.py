"""Public development probes for the experimental circuit additions."""
from pathlib import Path
import sys, json, time
from v8_radeon import RadeonDialogue
from v8_external import judge
from freeze import digest

def main():
    path=Path('models')/((sys.argv[1] if len(sys.argv)>1 else 'v8x')+'.npz')
    net=RadeonDialogue(path,require=True)
    sys.path.append(str(Path('dialogue_v8').resolve()))
    import dev_xother,dev_xsearch,dev_xevents,dev_xratio
    import dev_xunits,dev_xlogic,dev_xcomparative
    groups={}
    # Eligibility refusals in specialist tests are assessed in isolation.
    # Here any other integrated circuit can legitimately answer instead.
    units=((k,t,v) for k,t,v in dev_xunits.examples(1) if v is not None)
    order=(('order',t,v) for row in dev_xlogic.tests() for v,t in [(row[0],row[1:] if len(row)>2 else row[1])] if v)
    eq=(('simultaneous',t,v) for v,t in dev_xcomparative.tests() if v is not None)
    print(net.board,net.meta['parameters'],flush=True)
    for cat,gen in [('search',dev_xsearch.examples(2)),('events',dev_xevents.examples(2)),
                    ('fraction',dev_xratio.examples(2)),('other',dev_xother.cases()),('units',units),('comparison',eq),('order',order)]:
        data=[]
        for i,(group,t,goal) in enumerate(gen):
            if not isinstance(t,list) and not isinstance(t,tuple):t=[t]
            net.reset()
            msgs=[net.reply(turn) for turn in t]
            ok,strict=judge('logic' if cat in ('other','order') else 'math',msgs[-1],str(goal))
            data.append(dict(group=group,turns=t,expected=str(goal),replies=msgs,ok=ok,exact=strict,
                         trace=net.last_reasoning))
            if not ok: print(cat,i,group,str(t[-1])[:115],str(goal),msgs[-1][:60],flush=True)
        groups[cat]=dict(n=len(data),correct=sum(d['ok'] for d in data),cases=data)
        print(cat,len(data),groups[cat]['correct'],flush=True)
    out=dict(model_sha256=digest(path),board=net.board,graph_calls=net.lib.graph_calls,groups=groups)
    Path('results/'+path.stem+'-development.json').write_text(json.dumps(out,indent=2),encoding='utf8')
if __name__=='__main__':main()

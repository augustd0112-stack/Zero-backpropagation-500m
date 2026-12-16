"""Independent arithmetic and trace verification. Test-side integer math only."""
from random import Random
import json, re
from v8_freeze import verify, OUT
from v5_engine import Dialogue

def check(a,op,b):
    def q():return abs(a)//abs(b)*(-1 if (a<0)!=(b<0) else 1)
    return {'+':lambda:a+b,'-':lambda:a-b,'*':lambda:a*b,'div':q,'mod':lambda:a-q()*b}[op]()
def main():
    verify()
    seed=8271069
    rng=Random(seed)
    problems=[]
    for j in range(240):
        x,y,z,w,d=(rng.randint(1,73) for _ in range(5))
        op=['+','-','*','div','mod'][j%5]
        sym={'div':'/','mod':'%'}.get(op,op)
        p=f'({x} - {y}) * ({z} + {w}) {sym} {d}'
        problems.append((p,str(check((x-y)*(z+w),op,d))))
    problems+=[(expr,'error') for expr in ['9/0','1%(7-7)','2147483647 + 1','50000*50000','-2147483648 / (-1)']]
    net=Dialogue('models/v8-500m.npz')
    records=[]
    for p,gold in problems:
        net.reset()
        out=net.reply(p)
        trace=net.last_reasoning.splitlines()
        matches=[re.fullmatch(r'(-?\d+) (\+|-|\*|div|mod) (-?\d+) = (-?\d+)',row) for row in trace]
        operations=[m.groups() for m in matches if m]
        correct=out.casefold()==gold
        checked=all(int(r)==check(int(a),op,int(b)) for a,op,b,r in operations)
        if gold=='error':
            supported=bool(trace) and not operations and not any('passed' in row for row in trace)
        else:
            supported=bool(operations) and operations[-1][-1]==out and checked
        records.append(dict(prompt=p,expected=gold,answer=out,trace=trace,correct=correct,verified=supported,
                            steps=len(operations),steps_valid=checked))
    summary=dict(seed=seed,n=len(records),correct=sum(r['correct'] for r in records),
                 supported=sum(r['verified'] for r in records),equations=sum(r['steps'] for r in records),
                 invalid_chains=sum(not r['steps_valid'] for r in records))
    print(summary)
    (OUT/'checks.json').write_text(json.dumps(dict(summary=summary,records=records),indent=2)+'\n')
if __name__=='__main__':main()

"""Generate the shared V7 validity, evidence and precedence circuit."""
from importlib import import_module

MODULES=('continuation8','scope7','xcomparative','xratio','xunits','xevents','xsearch','focus8','rational7','finance7','affine7','timeline7','chart7')

def extend(E):
    c=E['c']
    A,O,N=c.all,c.any,c.inv
    ranked={i:[] for i in range(1,6)}
    proofs={}
    journal=[]
    def offer(gate,amount,level=2,cents=False,proof=None):
        assert level in ranked and len(amount.bits)==32
        valid=A(gate,N(amount.bad))
        ranked[level].append((valid,amount.bits,bool(cents),proof,label))
    E['offer']=offer
    extras=() if getattr(c,'share_control',False) else ('story9','proportion9','batches9')
    for label in MODULES[:2]+extras+MODULES[2:]:
        init=c.params()
        import_module(label).extend(E)
        if label.startswith('x') or label.endswith('9'):
            if not hasattr(c,'xp'):c.xp={}
            c.xp[label]=c.params()-init
        print(label,c.params()-init,'running:',c.params(),flush=True)
    if extras:
        import verify9
        before=c.params()
        result=verify9.select(E,ranked)
        c.xp['verify9']=c.params()-before
        print('verify9',c.xp['verify9'],flush=True)
        return result
    pre=E['strong6']
    any6=E['any6']
    # One priority chain across both monetary and ordinary values. Score
    # bands 5, 4 and 3 outrank old solvers. Band 2 precedes weaker fallbacks.
    # Band 1 abstains whenever an earlier solver is active.
    take=1
    selected=[]
    for band in (5,4,3,2,1):
        if band==2:take=A(take,N(pre))
        if band==1:take=A(take,N(any6))
        for gate,value,scaled,proof,label in ranked[band]:
            enabled=A(gate, N(pre) if band<=2 else 1,N(any6) if band==1 else 1)
            chosen=A(take,gate)
            take=A(take,N(gate))
            selected.append((chosen,value,scaled))
            if proof is not None:proofs[chosen,id(value)]=proof
            journal.append((enabled,value,scaled,label,band))
    return selected,proofs,journal,E['save_history8']


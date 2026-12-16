"""Select proposals with query constraints and cross-family corroboration.
Every comparison is a compiled connection; audit indices are read-only.
"""
import arithmetic as ar
import witness

def select(E,ranked):
    c=E['c']
    A,O,N=c.all,c.any,c.inv
    families=[]
    audit=[]
    def record(enabled,chosen,units,amount,source,tier):
        if source not in families:families.append(source)
        audit.append([enabled,chosen,units,families.index(source),tier]+list(amount))
    def equal(x,y):return A(c.same(x[:16],y[:16]),c.same(x[16:],y[16:]))
    # Keep data from the old threshold networks available as alternative
    # hypotheses. The priority of their decimal channel precedes integer.
    old=[]
    for scaled,items in ((1,E['decimal_selections']),(0,E['selections'])):
        for flag,v in items:
            if flag:old.append((flag,v,scaled,None,'legacy',2))
    order=[]
    for band in (5,4,3,2,1):
        for gate,value,scaled,proof,source in ranked[band]:
            if gate:order.append((gate,value,int(scaled),proof,source,band))
    # Normalize exact multiples of 100 in a decimal answer for comparisons.
    # Compare each independent solver's leading answer, once per family.
    groups={}
    for row in order+old:groups.setdefault(row[4],[]).append(row)
    leads={}
    base={}
    for source,rows in groups.items():
        first=[]
        free=1
        for gate,v,scale,proof,_,band in rows:
            first.append(A(free,gate))
            free=A(free,N(gate))
        val=c.select([(w,r[1]) for w,r in zip(first,rows)],32)
        scaled=O(*(b for b,row in zip(first,rows) if row[2]))
        integer,residue,_,_=ar._divide(c,val,c.const(100,32))
        norm=c.pick(scaled,integer,val)
        trusted=O(*(w for w,r in zip(first,rows) if r[5]>=2))
        leads[source]=A(N(free),N(A(scaled,O(*residue)))),norm,trusted
        for r,b in zip(rows,first):base[id(r)]=b
    witnesses=[]
    for source,(awake,value,strong) in leads.items():
        independent=[]
        for other,(live,v,valid) in leads.items():
            if other==source:continue
            if source in ('xsearch','xevents','chart7') and other in ('xsearch','xevents','chart7'):continue
            independent.append(A(live,valid,equal(value,v)))
        witnesses.append((source,A(awake,strong,c.ge(2,*independent))))
    # A numerical answer y must also obey a separately compiled relation
    # denominator * y = numerator. Prefer a unique satisfied constraint
    # over consensus, even when the question supplies multiple quantities.
    equations=list(E.get('constraints9',[]))
    active,correct=E.get('evidence9',(0,c.const(0,32)))
    # A dimensioned batch/scale certificate binds every occupied term.
    # A partial balance can describe a subtotal in that same situation.
    # Prefer full reconstruction over a subtotal. Retain the ledger when
    # there is no such complete relation. Conflicting complete constraints
    # still require corroboration before displacing the priority path.
    complete=O(*(g for g,x,y in equations))
    equations.append((A(active,N(complete)),correct,c.const(1,32)))
    mask=O(*(g for g,x,y in equations))
    numerator=c.select([(g,v) for g,v,_ in equations],32)
    denominator=c.select([(g,d) for g,_,d in equations],32)
    unique=A(mask,N(c.ge(2,*(g for g,x,y in equations))),O(*denominator))
    # Reconstruct both the units and the quantity, with overflow controls.
    certified={}
    for source,(live,val,strong) in leads.items():
        product,bad=ar._product(c,val,denominator)
        certified[source]=A(unique,live,N(bad),equal(product,numerator))
    corroborated=dict(witnesses)
    decided=O(*certified.values())
    # Arithmetic overrides are limited to genuine statement questions.
    # Protect explicit scalar expressions and established continuation.
    enabled=A(E['query'],E['count'][1],N(A(E['expr'],N(E['bad']))))
    agree=A(enabled,N(decided),O(*corroborated.values()))
    byproof=A(enabled,decided)
    prefer=O(byproof,agree)
    # A scalar ledger cannot validate overlapping entity sums, a change
    # of dimension, or rational shares. Preserve the original decision
    # among typed specialists when a checked constraint is active.
    typed=O(*(gate for gate,_,_,_,src,band in order
              if band>=4 and src in ('xcomparative','xratio','xunits')))
    # Repeated group factors form a nested product. A clause boundary
    # introduces a subtotal only when the next factor is independent.
    nested=A(E.get('container_chain9',0),O(*(gate for gate,_,_,_,src,band in order
               if band>=2 and src=='xevents')))
    protected=O(typed,nested)
    # Annotate one-hot proposals, keeping the unchanged pre-V9 precedence
    # for disagreements with no support or certificate.
    selected=[]
    proofs={}
    journal=[]
    free=1
    for row in order:
        gate,value,scaled,proof,source,band=row
        regular=A(gate,N(E['strong6']) if band<=2 else 1,N(E['any6']) if band==1 else 1)
        agreement=A(base[id(row)],O(A(byproof,certified[source]),A(agree,corroborated[source])))
        ok=O(agreement,A(N(prefer),regular))
        if source.endswith('9'):
            ok=A(ok,N(protected))
        else:
            ok=c.mux(protected,regular,ok)
        chosen=A(free,ok)
        free=A(free,N(ok))
        selected.append((chosen,value,bool(scaled)))
        if proof is not None:proofs[chosen,id(value)]=proof
        journal.append((regular,value,scaled,source,band))
        record(gate,chosen,scaled,value,source,band)
    for row in old:
        flag,value,units,_,name,band=row
        record(flag,A(free,base[id(row)]),units,value,name,band)
    c.audit9=audit
    c.families9=families
    return selected,proofs,journal,E['save_history8']


"""Repeat designed development exercises with both frozen models."""
from decimal import Decimal,InvalidOperation
from fractions import Fraction
from dialogue_v6 import dev_netstory, dev_accounts, dev_partitions, dev_factors
from dialogue_v6 import dev_binding,dev_rational,dev_temporal,dev_implicit,dev_conservation
from concurrent.futures import ThreadPoolExecutor
import copy
from v6_eval import save
from v5_engine import Dialogue
from v6_freeze import verify
from dialogue_v6 import dev_story6,dev_math,dev_rates6,dev_shares6,dev_enrich6

def items():
    for key,source,n in [('prior math',dev_math,3),('stories',dev_story6,2),
                         ('shares',dev_shares6,4),('rates',dev_rates6,4),
                         ('partitions',dev_partitions,4),('units and ledgers',dev_netstory,4),
                         ('pairing',dev_binding,4),('rational',dev_rational,4),('schedules',dev_temporal,4),('conversions',dev_implicit,4),('balances',dev_conservation,4)]:
        generator=source.examples if hasattr(source,'examples') else source.cases
        for kind,q,goal in generator(n):
            yield key,kind,[q],str(goal)
    for kind,turns,goal in dev_enrich6.cases():
        yield 'concepts and words',kind,turns,goal
    for q,goal in dev_factors.cases(4):
        if goal=='': # no question, expect no numeric result
            yield 'statement','statement',[q],goal
        else:yield 'comparisons','relationships',[q],str(goal)
    for q,goal in dev_accounts.cases:
        yield 'finance','money',[q],str(goal)

def main():
    verify()
    tests=list(items())
    results={}
    for profile in ('v5-500m','v6-500m'):
        net=Dialogue('models/'+profile+'.npz')
        def run(case):
            family,kind,turns,gold=case
            d=copy.copy(net)
            d.reset()
            answers=[d.reply(q) for q in turns]
            result=answers[-1]
            if family=='concepts and words':
                ok=all(w in result.lower() for w in gold) if isinstance(gold,tuple) else result.casefold()==gold
            elif family=='statement':
                try:Decimal(result)
                except (InvalidOperation,TypeError):ok=True
                else:ok=False
            else:
                try:ok=Fraction(Decimal(result))==Fraction(gold)
                except (InvalidOperation,TypeError,ValueError):ok=False
            return dict(suite=family,category=kind,turns=turns,key=gold,replies=answers,ok=ok)
        with ThreadPoolExecutor(6) as pool:
            rows=list(pool.map(run,tests))
        stats={}
        for name in sorted(set(row['suite'] for row in rows)):
            sub=[row['ok'] for row in rows if row['suite']==name]
            stats[name]=dict(n=len(sub),correct=sum(sub))
        results[profile]=dict(summary=stats,cases=rows)
        del net
        print(profile,stats,flush=True)
    save('development',results)
if __name__=='__main__':main()


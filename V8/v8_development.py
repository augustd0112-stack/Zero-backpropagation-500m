"""Repeat designed development exercises with both frozen models."""
from decimal import Decimal,InvalidOperation
from fractions import Fraction
from dialogue_v8 import dev_netstory, dev_accounts, dev_partitions, dev_factors
from dialogue_v8 import dev_binding,dev_rational,dev_temporal,dev_implicit,dev_conservation
from concurrent.futures import ThreadPoolExecutor
import copy
from v8_eval import save
from v5_engine import Dialogue
from v8_freeze import verify
from dialogue_v8 import dev_story6,dev_math,dev_rates6,dev_shares6,dev_enrich6

from dialogue_v8 import dev_timeline7,dev_rational7,dev_finance7,dev_chart7,dev_affine7,dev_scope7
from dialogue_v8 import dev_companion8,dev_logic8,dev_words8,dev_focus8,dev_continuation8
NEW=('conversational memory','inference','concept reasoning')
def items():
    for title,source in zip(NEW,(dev_companion8,dev_logic8,dev_words8)):
        for kind,turns,key in source.cases():
            yield title,kind,turns,key
    for kind,turns,key in dev_continuation8.cases():
        yield 'numeric dialogue',kind,turns,key
    for category,prompt,answer in dev_focus8.examples(3):
        yield 'focused quantities',category,[prompt],str(answer)
    for title,source in [('scopes',dev_scope7),('linear constraints',dev_affine7),('expression chart',dev_chart7),('temporal reasoning',dev_timeline7),('rational events',dev_rational7),('money flows',dev_finance7)]:
        for category,prompt,answer in source.examples(2):
            yield title,category,[prompt],str(answer)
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
    for profile in ('v7-500m','v8-500m'):
        net=Dialogue('models/'+profile+'.npz')
        def run(case):
            family,kind,turns,gold=case
            d=copy.copy(net)
            d.reset()
            answers=[d.reply(q) for q in turns]
            result=answers[-1]
            if family in NEW:
                import re
                ok=bool(re.search(r'(?<!\w)'+re.escape(gold.strip())+r'(?!\w)',result,re.I))
            elif family=='concepts and words':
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


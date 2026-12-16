"""Standalone generated development exercises. Never imported during construction."""
import random,sys,copy
from collections import Counter
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(1,str(Path(__file__).resolve().parents[1]))
from v5_engine import Dialogue

def cases(n):
    gen=random.Random(624872)
    for _ in range(n):
        a,b,d,e=[gen.randrange(4,13) for _ in range(4)]
        m=a+b+d+e
        obj=gen.choice(['shells','lanterns','bolts','bears','plants','coupons','stickers'])
        yield 'balance',f'Angus had ${m} before starting to work. He earns ${a} a day for {b} days. How much money does Angus have now?',m+a*b
        yield 'balance',f'Anika has ${m+a*b}. She buys {a} {obj} at ${b} apiece. How much change does she have left?',m
        yield 'prices',f'At a fair I bought {a} {obj} for ${b} each and {d} books for ${e} each. How much did I pay in total?',a*b+d*e
        yield 'prices',f'A vendor sold {m} {obj}. He sold {a} of them at ${d} each and the rest for ${b} each. How much money did he collect?',a*d+(m-a)*b
        yield 'prices',f'A shop purchased {a} {obj} for ${b} each and sold them for ${m} each. What was the profit?',a*(m-b)
        yield 'change',f'Rina wants a bag costing ${m+a*b}. She already has ${m}. She saves ${b} each week. How many weeks until she can afford it?',a
        yield 'change',f'My entry pass costs ${d+a*b}. I already saved ${d}. If I save ${b} a day, how many days will I need?',a
        yield 'mix',f'I started with {a*b+d*e+m} {obj}. I gave {a} people {b} each and {d} people {e} each. How many {obj} remain?',m
        yield 'mix',f'Sorin had {a} boxes of {b} {obj}. He found {d} more {obj} and donated {e} {obj}. How many {obj} does he now own?',a*b+d-e
        yield 'mix',f'An art room has {m} boxes. There are {b} packets in every box, and {d} {obj} in each packet. How many {obj} are there in total?',m*b*d
        yield 'change',f'A vendor has {m} {obj}. He gives {b} away and loses {d}. He sells the rest at ${a} each. How much does he earn?',(m-b-d)*a
        yield 'split',f'We bought {a*d+e} {obj}. After giving away {e} we divided the rest equally among {a} students. How many did each get?',d
        yield 'split',f'We have {a} boxes of {b*d} {obj}. We split them equally among {d} people. How many does each receive?',a*b
        yield 'split',f'At a dance there were {m} people in total. Of these, {b} wore red and {d} wore blue. The rest wore green. How many wore green?',m-b-d
        yield 'compare',f'Nic owns {m} {obj}. Kim owns {a} more than Nic, and Bea owns {b} fewer than Kim. How many {obj} do they have in total?',3*m+2*a-b
        yield 'compare',f'Kai has {m} {obj}. Tao has {b} times as many as Kai and Lee has {a} fewer than Tao. How many {obj} do they have altogether?',m+2*m*b-a
        yield 'compare',f'Kai has {m} {obj}. Tao has {b} more than Kai and Lee has twice as many as Tao. How many {obj} do they have altogether?',m+3*(m+b)
        yield 'compare',f'Mel is {m} years old. Jo is {a} years younger than Mel. How old will Jo be in {b} years?',m-a+b
        yield 'decimal',f'If I buy {2*a} {obj} priced at ${b}.50 each, how much do I pay?',a*(2*b+1)
        yield 'decimal',f'I paid ${m+a*(2*b+1)} for {2*a} {obj} at ${b}.50 each. How much change is left?',m
        yield 'decimal',f'A customer buys {2*a} jars at ${b}.50 each and {4*d} apples at ${e}.25 each. How much money did the customer spend?',a*(2*b+1)+d*(4*e+1)
        yield 'numeric',f'One morning I had {m*1000:,} {obj}. I donated {d*1000:,} and got {a} more. How many {obj} do I have now?',1000*(m-d)+a
        yield 'numeric',f'There are {a*1000+b:,} {obj} in storage. We have {d*1000+e:,} more in the office. How many are there altogether?',(a+d)*1000+b+e
        yield 'numeric',f'A band has ${a*1000+b:,}. One of the band members gives them ${e}. How much do they have now?',a*1000+b+e
        yield 'rates',f'I had to pack {a*b+d} {obj}. After finishing {d}, I packed the rest at a rate of {a} per hour. How many hours did the rest take?',b
        yield 'rates',f'One day a delivery truck covered {a} miles per hour for {b} hours and {d} miles per hour for {e} hours. How many miles did it travel?',a*b+d*e
        yield 'rates',f'A light flashes {b} times per minute for {a} hours. How many times does it flash in total?',60*b*a
        yield 'percent',f'A shirt costs ${20*a}. I buy {b} of them and get a 15% discount on the entire purchase. What is the total price?',17*a*b
        yield 'percent',f'A basket holds {10*m} {obj}. I gave away 20% of them and then donated half of the rest. How many {obj} do I have left?',4*m
        yield 'percent',f'A firm had {20*m} workers. It hired 10% more, and then hired {a} extra people. How many employees are there now?',22*m+a

def run(model,n=2):
    net=Dialogue(model)
    def trial(row):
        k,q,target=row
        d=copy.copy(net)
        d.reset()
        result=d.reply(q)
        return k,q,str(target),result,d.last_reasoning
    counts=Counter()
    errors=[]
    with ThreadPoolExecutor(8) as pool:
        for i,(k,q,gold,result,trace) in enumerate(pool.map(trial,cases(n))):
            if result==gold:counts[k]+=1
            else:errors.append((i,q,result,gold,trace))
    print(model,sum(counts.values()),'/',i+1,counts)
    for err in errors:
        if err[0]<30:print(*err)
if __name__=='__main__':
    for f in sys.argv[1:]:run(f)


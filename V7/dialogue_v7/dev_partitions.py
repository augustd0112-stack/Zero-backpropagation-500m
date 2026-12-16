"""Synthetic English partitions, generated independently of the builder."""
from collections import Counter
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from pathlib import Path
from random import Random
import sys


def examples(trials=3):
    rng = Random(3952481)
    for _ in range(trials):
        # Choose counts divisible by every generated subgroup size,
        # including halves of nested quarters and fifths.
        n = rng.randint(1,5)*2400
        thing = rng.choice(('scarves','stones','cups','caps','stickers','badges'))
        f = rng.choice((20,25,30,40,50,60))
        g = rng.choice((10,20,25,30))
        k = rng.randint(2,8)
        m = rng.randint(2,14)
        a,b = n*f//100,n*g//100
        paid,unpaid = a*g//100,(n-a)*g//100
        other = n-a-b
        balance = n-a-unpaid
        # Vary the requested category while holding the facts fixed.
        setup = f'In a shipment of {n} {thing}, {f}% are blue, {g}% are orange and the rest are silver. '
        for label,qty in (('blue',a),('orange',b),('silver',other)):
            yield 'category',setup+f'How many {label} {thing} arrived?',qty
        large,small = ('blue','orange') if a>=b else ('orange','blue')
        yield 'category',setup+f'How many more {large} ones than {small} ones are there?',abs(a-b)
        yield 'category',f'Of the {n} {thing}, {f}% are metallic. {g}% of the metallic {thing} are blue. How many metallic {thing} are blue?',paid
        yield 'category',f'There are {n} {thing}. {f}% are purple and {g}% of the purple ones are new. How many purple ones are not new?',a-paid
        yield 'category',f'Of the {n} {thing}, {f}% are violet. Of the violet ones, {g}% shine. How many shine?',paid
        yield 'category',f'A collection contains {n} {thing}. One third are large. Of the rest, {g}% are painted. How many are painted?',b*2//3
        yield 'category',f'In a group of {n} students, {f}% are girls and {g}% of those girls walk to class. How many girls walk to class?',paid
        yield 'combined',f'Jane used a third of her {n} {thing}, then used half of the remaining {thing}. How many {thing} did Jane use altogether?',n*2//3
        yield 'combined',f'Ben spends {f}% of his ${n} pay on rent and {g}% of the rest on food. How much does he spend on food?',unpaid
        yield 'combined',f'Ben spends {f}% of his ${n} pay on rent and {g}% of the rest on food. How much does he spend on rent?',a
        yield 'combined',f'Lee sold {f}% of {n} {thing} and donated {g}% of the rest. How many did Lee sell?',a
        yield 'combined',f'Lee sold {f}% of {n} {thing} and donated {g}% of the rest. How many did Lee donate?',unpaid
        yield 'combined',f'I gave away {f}% of {n} {thing}. Then I sold {g}% of the remainder. How many did I sell?',unpaid
        yield 'combined',f'I used {f}% of {n} {thing}, and another {g}% of the original stock. How many did I use in all?',a+b
        yield 'combined',f'The club sold {f}% of {n} {thing}, and later sold {g}% of what was left. How many did it sell in total?',a+unpaid
        yield 'several',f'We had {n} {thing} and sold {f}% of them, {g}% of the rest, and half of what remained. How many are left?',balance//2
        yield 'several',f'Our center had {n} {thing}. We used {f}% for crafts, {g}% for parties and 5% for gifts. How many are left?',n-a-b-n//20
        yield 'several',f'Out of {n} runners, {f}% are adults, {g}% of those are women and half of those run daily. How many adult women run daily?',paid//2
        yield 'inverse',f'We distributed {f}% of the {thing}, then handed out {g}% of the rest. There are {balance} left. How many did we have to begin with?',n
        yield 'inverse',f'At a fair {f}% of the {thing} are large and {g}% are small. The remaining {other} are medium. How many {thing} are there in total?',n
        yield 'inverse',f'The owners sold {f}% of all {thing}, and {g}% of the remainder. There were {balance} left. How many {thing} were there originally?',n
        yield 'inverse',f'We donated {k} {thing} and sold {f}% of the remainder. We still have {n-a} left. How many did we have at the beginning?',n+k
        yield 'inverse',f'Pip and Jo have {2*n+a} {thing} in total. Pip has {f}% more than Jo. How many {thing} does Jo have?',n
        yield 'inverse',f'Pip and Jo have {2*n+a} {thing} in total. Pip has {f}% more than Jo. How many {thing} does Pip have?',n+a
        yield 'inverse',f'Pip and Jo have {n+n//2} {thing} altogether. Pip has half as many as Jo. How many {thing} does Pip have?',n//2
        yield 'percent',f'A company ships {f}% of its orders on Monday and {g}% of the remainder the next day. What percent of the orders remain?',Fraction(balance*100,n)
        yield 'percent',f'Hiro spends {f}% of his allowance on food and {g}% on comics. What percentage does he have left?',100-f-g
        yield 'percent',f'An orchestra has {f}% string players, and {g}% of those are violinists. What percentage of musicians are violinists?',Fraction(f*g,100)
        yield 'percent',f'A laptop is marked down {f}% and then discounted by a further {g}%. What is the overall percentage decrease?',Fraction(10000-(100-f)*(100-g),100)
        yield 'pairs',f'A store sold {f}% of {n} hats and {g}% of {n*2} scarves. How many items were sold in all?',a+2*b
        yield 'pairs',f'A team collected {n} {thing}, of which {f}% were rare. Another team found {n*2} {thing}, of which {g}% were rare. How many rare {thing} were found in total?',a+2*b
        yield 'pairs',f'One third of {n} cats and three quarters of {n*2} dogs have collars. How many animals have collars altogether?',n//3+n*3//2
        yield 'pairs',f'What is three quarters plus one half?',Fraction(5,4)
        yield 'pairs',f'How much is three fourths minus one quarter?',Fraction(1,2)
        yield 'mixed',f'Leah practiced for {k} and a half hours. How many minutes did she practice?',k*60+30
        yield 'mixed',f'We bought {k} and a half yards of thread for ${m} per yard. How much did we spend?',Fraction((2*k+1)*m,2)
        yield 'mixed',f'If a van travels {m} miles per hour for {k} 1/2 hours, how far does it travel?',Fraction(m*(2*k+1),2)
        yield 'mixed',f'A tap releases {k} liters per minute for half an hour. How many liters come out?',k*30
        yield 'mixed',f'How many minutes are in a quarter of an hour?',15
        yield 'variable',f'A shop had {n} {thing}. It donated {f}% and gave away {k*100} more before selling half the remainder. How many {thing} remain?',(n-a-k*100)//2
        yield 'variable',f'I have {n} {thing}. I sold {f}%, then {g}% of what was left, then gave away {k}. How many remain?',balance-k
        yield 'variable',f'We packed {n} {thing}. We donated {k*100} and sold {f}% of the rest. How many did we donate and sell altogether?',k*100+a-k*f
        yield 'variable',f'A group sold {f}% of {n} {thing}, then donated {k}. They sold the rest at ${m} each. How much money did this last sale earn?',(n-a-k)*m
        yield 'variable',f'We have {n} {thing}. We gave {k*100} away, then donated {f}% of those remaining. We sold the rest for ${m} each. How much money did we earn?',(n-k*100-a+k*f)*m
        yield 'variable',f'I have {n*k} {thing}. I gave away {f}% and sold {g}% of the remainder. I split the rest equally among {k} people. How many does each receive?',balance
        yield 'prices',f'A ticket costs ${n}. It was discounted by {f}% and then a tax of {g}% was added. What is the final price?',n-a+unpaid
        yield 'prices',f'A coat costs ${n}. The price increased by {f}% before falling by {g}%. How much does it cost now?',n+a-b-paid
        yield 'prices',f'A bicycle priced at ${n} had {f}% off followed by another {g}% discount. How much money did I save in total?',a+unpaid
        yield 'prices',f'A store applies a {f}% discount and then adds {g}% tax. The final cost is ${n-a+unpaid}. What was the original price?',n
        yield 'prices',f'The bill was ${n}. I added a {g}% tax and a {f}% tip on the original bill. How much did I pay in total?',n+a+b
        yield 'prices',f'The list price for a camera is ${n}. It gets a {f}% discount and a further {g}% discount, then 10% sales tax. What is the final price?',Fraction(balance*11,10)
        yield 'partial',f'A shop sells {n} {thing} for ${m} each. It sells {f}% at full price and the rest at a {g}% discount. How much does it earn?',m*(n-unpaid)
        yield 'partial',f'My budget is ${n}. I buy {k} {thing} at ${m} each with a {f}% discount. How much money is left?',n-Fraction(k*m*(100-f),100)
        yield 'partial',f'A shop has {n} {thing} and gives {f}% to charity, then donates {g}% of what is left. It sells the rest at ${m} each. How much does it make?',m*balance
        yield 'partial',f'A shop purchases {n} {thing} at ${k} each. It sells {f}% at ${k+2} each and the rest for ${k+m} each. How much profit does the shop earn?',2*a+m*(n-a)
        yield 'partial',f'We purchased {k} {thing} at ${4*m} each, with a {f}% discount followed by a {g}% sales tax. What was the final price?',Fraction(k*4*m*(100-f)*(100+g),10000)
        yield 'partial',f'A carton costs ${m} and a basket costs ${k}. I get {f}% off the entire purchase. How much do I pay in total?',Fraction((k+m)*(100-f),100)


def run(model,trials):
    totals,passed = Counter(),Counter()
    misses=set()
    for group,story,truth in examples(trials):
        assert truth >= 0 and (truth*100)%1 == 0, (story,truth)
        totals[group]+=1
        model.reset()
        reply=model.reply(story)
        try: ok=Fraction(Decimal(reply))==truth
        except (InvalidOperation,ValueError): ok=False
        if ok: passed[group]+=1
        elif group not in misses or trials==1:
            print(group,story,'got',repr(reply),'wanted',truth)
            misses.add(group)
    print('Generated partition stories',sum(passed.values()),'of',sum(totals.values()))
    print('Misses by group',totals-passed)
    return passed,totals


if __name__=='__main__':
    sys.path.insert(1,str(Path(__file__).resolve().parents[1]))
    import dev_quantities
    run(dev_quantities.make_model(),3)

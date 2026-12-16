"""Vary units, actors, amounts and unknowns. Synthetic development problems."""
from random import Random
from collections import Counter
from decimal import Decimal,InvalidOperation
from fractions import Fraction
import sys

def examples(n=2):
    rng=Random(711290)
    for _ in range(n):
        x=rng.choice([120,240,360,480,600,720,840,960])
        p=rng.choice([20,25,40,50,60,75])
        a=x*p//100
        b=x-a
        y=rng.randint(2,9)*4
        m=rng.randint(3,8)
        obj=rng.choice(('cards','scarves','toys','beads','pencils','books'))
        who=rng.choice(('Lee','Viv','Eli','Carl','Ava'))
        base=f'{who} has {x} {obj}. '
        yield 'keep',base+f'After selling {p}% of them, how many {obj} does {who} have?',b
        yield 'keep',base+f'{who} keeps {p}% and gives the rest to a classmate. How many does {who} keep?',a
        yield 'keep',base+f'{who} only wants to keep one third, giving all the rest to a classmate. How many does the classmate receive?',x*2//3
        yield 'keep',base+f'A packer removes {p}% to be shipped overseas. How many {obj} are available now?',b
        yield 'keep',base+f'The teacher confiscates a quarter. How many does {who} still have?',3*x//4
        yield 'keep',base+f'Only {p}% can fit into a drawer. How many {obj} will not fit?',b
        yield 'keep',base+f'Only {p}% are small. How many more {obj} are in the larger group than the smaller group?',abs(b-a)
        yield 'reverse',f'{who} sold {p}% of an order of {obj}. Exactly {b} {obj} were left. How many {obj} did {who} sell?',a
        yield 'reverse',f'After donating a quarter of the {obj}, {who} has {x*3//4} left. How many did {who} donate?',x//4
        yield 'reverse',f'The {a} dry {obj} account for {p}% of the whole batch. How many are wet?',b
        yield 'reverse',f'If {p}% of the {obj} are red and the {b} others are green, how many are red?',a
        yield 'reverse',f'{a} {obj} out of the collection were sold. That was {p}% of the collection. How many {obj} are left?',b
        yield 'reverse',f'A gardener waters {p}% of the trees and then waters {y} more. There are still {b-y} dry trees. How many trees were there at first?',x
        yield 'compare',f'{who} can store {x} {obj}. A friend can store half that number. How many can they store together?',x+x//2
        yield 'compare',f'{who} has {x} {obj}. A friend owns a third as many. What is the difference between their collections?',2*x//3
        yield 'compare',f'{who} ran {x} meters. Alex ran {p}% as far as {who}. How far did the two people run in total?',x+a
        yield 'compare',f'Alex has {x} {obj}. {who} has {p}% fewer {obj} than Alex. How many do they own combined?',x+b
        yield 'compare',f'A worker packed {x} {obj}. A colleague packed {p}% more {obj} than the worker. How many {obj} did the colleague pack?',x+a
        yield 'compare',f'{who} had {x} {obj} and a friend had half as many. They each bought {y} more. How many {obj} do they own altogether?',x+x//2+2*y
        yield 'compare',f'Last week I made {x} {obj}. This week I made {p}% more. How many did I make over both weeks?',2*x+a
        yield 'absolute',base+f'First {who} sold {p}% and later sold another {y}. How many {obj} did {who} sell?',a+y
        yield 'absolute',base+f'{who} gave {y} of them away. A neighbor then bought {p}% of the rest. How many did the neighbor buy?',Fraction((x-y)*p,100)
        yield 'absolute',base+f'The owner kept {p}% and put {y} more aside. How many {obj} were set aside altogether?',a+y
        yield 'absolute',base+f'After donating {p}% to a library, {who} sells {y} to a friend. How many are still available?',b-y
        yield 'absolute',base+f'{who} gives away {p}% and divides what is left into groups of {b//3}. How many groups can be made?',3
        yield 'absolute',base+f'Half go into a drawer, {y} into a box. How many are in neither?',x//2-y
        yield 'absolute',base+f'After losing {y} and finding {2*y}, {who} sells {p}% of the collection. How many {obj} did {who} sell?',Fraction((x+y)*p,100)
        yield 'absolute',base+f'{who} gets another {y} and sells half of the new collection. How many remain?',(x+y)//2
        yield 'compound',f'The annual membership costs ${x}. A student gets {p}% off but also pays a ${y} registration fee. What is the total cost?',b+y
        yield 'compound',f'A coat costs ${x}. Its price rises {p}% and then drops by ${y}. What is the new price?',x+a-y
        yield 'compound',f'The bill came to ${x} before a coupon worth ${y} was deducted. Then a tip of {p}% was added on the new total. What did they pay in all?',Fraction((x-y)*(100+p),100)
        yield 'compound',f'The price of a lamp was ${x}. It was marked up {p}% and a customer paid with ${x*2}. How much change did the customer get?',b
        yield 'compound',f'A piano is on sale for {p}% off. It normally costs ${x}. If I have ${y}, how much more money do I need?',b-y
        yield 'compound',f'An instrument normally costs ${x} and is now {p}% off. If I pay ${x+y}, how much change will I receive?',a+y
        yield 'compound',f'A hotel charges ${x} a night plus a flat cleaning fee of ${y}. A group stays {m} nights and gets {p}% off the room charge only. How much do they pay?',m*b+y
        yield 'compound',f'We buy {m} items for ${x} each. A coupon saves {p}% of the subtotal. Shipping costs ${y}. What is the final cost?',m*b+y
        yield 'compound',f'A restaurant charges ${x} plus {p}% tax. The total is split evenly between four diners. How much does each pay?',Fraction(x+a,4)
        yield 'compound',f'A museum sold {x} tickets at ${y} each. It spends {p}% of its sales on lighting and ${m} on paper. How much money is left?',b*y-m
        yield 'compound',f'I earned ${x} and paid {p}% in tax. I also paid ${y} rent. How much money remains?',b-y
        yield 'units',f'How many seconds are in {m} and a half minutes?',60*m+30
        yield 'units',f'How many months are in {m} and a half years?',12*m+6
        yield 'units',f'{who} went away for {m} and a half days. How many hours is that?',m*24+12
        yield 'units',f'{who} used {m} and three quarters of a yard of rope. How many inches did {who} use?',m*36+27
        yield 'units',f'A block weighs {m} and a quarter pounds. How many ounces does it weigh?',m*16+4
        yield 'units',f'A jug contains {m} and a half liters. How many milliliters are in the jug?',1000*m+500
        yield 'units',f'We have half a dozen {obj} in each of {m} boxes. How many do we have?',6*m
        yield 'units',f'A chef needs half a cup of nuts for a recipe. If he makes {m} batches, how many cups will he use?',Fraction(m,2)
        yield 'units',f'A bag contains {m} and a half kilograms of powder. How many grams are in the bag?',1000*m+500
        yield 'units',f'{who} spends a quarter of an hour each day reading. How many minutes does {who} spend reading in {m} days?',15*m
        yield 'units',f'{who} works {m} and a half hours every day for 4 days. How many minutes did {who} work in all?',(60*m+30)*4
        yield 'units',f'A car moves {y} miles per hour over {m} and a half days of continuous travel. How far does it go?',y*(24*m+12)
        yield 'units',f'{who} reads {y} pages in half an hour. How many pages will {who} read in {m} hours?',y*2*m
        yield 'units',f'If {who} paints {y} signs per minute, how many signs can be painted in {m} and a half hours?',y*(60*m+30)
        yield 'units',f'One half of an hour is how many minutes?',30
        yield 'units',f'How many minutes make up three quarters of an hour?',45
        yield 'periods',f'A student makes ${x} each week and saves {p}% of that. How much is saved over {m} weeks?',a*m
        yield 'periods',f'Over {m} weeks I earned ${x} per week. My rent is {p}% of my earnings. How much is left after paying rent?',b*m
        yield 'periods',f'{who} earns ${x} per week. After spending {p}% of that every week, how much is left after {m} weeks?',b*m
        yield 'periods',f'A factory produces {x} {obj} every day. Of these {p}% are defective. How many good {obj} are produced in a week?',7*b
        yield 'periods',f'A club collects ${x} a month. It spends {p}% of that on supplies. How much is left after a year?',12*b
        yield 'periods',f'Each day a bakery makes {x} rolls. It sells {p}% of them in the morning. How many rolls are sold in the morning in {m} weeks?',7*a*m
        yield 'periods',f'{who} earns ${x} every month. How much is {p}% of his yearly pay?',a*12
        yield 'periods',f'A farmer picks {x} apples per tree from {m} trees. A quarter are bruised. How many apples are undamaged?',3*x*m//4
        yield 'periods',f'If I spend {p}% of a ${x} paycheck every week, how many weeks will I need to save ${b*m}?',m
        yield 'periods',f'Each month I pay {p}% of my ${x} income on rent. How much do I save over {m} months?',m*b
        yield 'periods',f'A worker earns ${y} an hour for {x} hours a month. He saves {p}% of his pay. How much does he save in a year?',12*a*y
        yield 'periods',f'Every week, I sell {x} {obj} at ${m} each. I keep {p}% of the revenue. What is my yearly share?',a*m*52

def run(model,n):
    count=Counter()
    total=Counter()
    for k,story,expected in examples(n):
        total[k]+=1
        model.reset()
        r=model.reply(story)
        try: ok=Fraction(Decimal(r))==expected
        except (ValueError,TypeError,InvalidOperation): ok=False
        if ok:count[k]+=1
        elif total[k]<=999 and n==1:print('miss',k,story,'got',r,'expected',expected)
    print(sum(count.values()),'of',sum(total.values()),count,total)

if __name__=='__main__':
    import dev_quantities,dev_partitions,dev_shares6
    model=dev_quantities.make_model()
    run(model,int(sys.argv[1]) if len(sys.argv)>1 else 1)
    dev_shares6.run(model,1)
    dev_partitions.run(model,1)


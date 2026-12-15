"""Controlled development exercises. The compiler never imports this module."""
from pathlib import Path
from random import Random
from collections import Counter
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT/('dialogue_v4' if '--v4' in sys.argv else 'dialogue_v5')))

def examples(n):
    rng=Random(401778331)
    for j in range(n):
        a,b,d,e=[rng.randint(3,10) for i in range(4)]
        a+=max(b,d,e)
        x=a*b
        it,ot=rng.sample(['bobbins','thimbles','socks','buttons','brushes','cups','pears','pinecones'],2)
        yield 'sum',f'I started with {a} {it}. During lunch I misplaced {b} of them and later picked up another {d}. How many {it} do I have?',a-b+d
        yield 'sum',f'I own {a} {it} and {d} {ot}. Yesterday I gave Kai {b} {it}. How many {it} do I own now?',a-b
        yield 'sum',f'{a} {it} were stored. {b} of these went missing. Another {d} were added. How many {it} are left?',a-b+d
        yield 'sum',f'I have {a} {it} at home, {d} {it} at work and {b} {ot} in my van. How many {it} do I own?',a+d
        yield 'sum',f'Kim owned {a} {it} but lost {b}. How many does Kim still own?',a-b
        yield 'sum',f'Rae brought in {a} {it} on Saturday. She brought in {b} more on Sunday. How many {it} did she bring in?',a+b
        yield 'sum',f'There are {a} blue {it}, {b} pink {it} and {d} gold {it}. How many {it} are there?',a+b+d
        yield 'sum',f'We ordered {a} {it}. {b} were delivered. How many do we still expect?',a-b
        yield 'inv',f'Mae gave me {b} {it}. I now have {a}. How many {it} did I have at first?',a-b
        yield 'inv',f'I gave Lea {b} {it} and still have {a}. How many did I have before?',a+b
        yield 'inv',f'I began with {a} {it}. After giving some away I had {b}. How many did I give away?',a-b
        yield 'inv',f'At the start I owned {b} {it}. Now I own {a} {it}. How many did I receive?',a-b
        yield 'inv',f'A parcel contains {a} {it}. There are {b} more {it} than {ot}. How many {ot} are there?',a-b
        yield 'inv',f'Ava has {a} {it}, {b} fewer than Bo. How many {it} does Bo have?',a+b
        yield 'inv',f'Bo owns {b} fewer {it} than Tori, who has {a} {it}. How many {it} does Bo have?',a-b
        yield 'inv',f'There are {a} purple {it} and {b} yellow {it}. How many more purple {it} are there?',a-b
        yield 'part',f'We collected {a} {it} of which {b} are purple. The rest are yellow. How many are yellow?',a-b
        yield 'part',f'The store needs {x} {it}. We have delivered {b} {it} in June and {d} in July. How many more must we deliver?',x-b-d
        yield 'part',f'An exhibit contains {x} {it}. Of these, {b} are small and {d} are large. How many are medium?',x-b-d
        yield 'part',f'Of the {x} {it}, {d} were stolen and {b} were broken. How many could we still use?',x-d-b
        yield 'part',f'We originally had {x} {it}. We sold {b} in the morning and {d} at night. How many did we sell?',b+d
        yield 'part',f'We have {x} {it}. {a} of them fit in one tub. How many tubs do we need?',b
        yield 'group',f'On each of our {a} shelves there are {b} {it}. How many {it} are on the shelves?',x
        yield 'group',f'We bought {a} bundles of {b} {it}. How many {it} did we get?',x
        yield 'group',f'Zoe packed {a} boxes. In each box she put {b} {it} and {d} {ot}. How many things did she pack altogether?',a*(b+d)
        yield 'group',f'Zoe packed {a} boxes. In each box she put {b} {it} and {d} {ot}. How many {ot} did she pack?',a*d
        yield 'group',f'Zoe made {a} rows with {b} {it} each. She took {d} rows away. How many {it} remained?',(a-d)*b
        yield 'group',f'I packed {b} piles of {a} {it}. {d} from each pile are damaged. How many good {it} do I have?',b*(a-d)
        yield 'group',f'I had {x} {it}. I handed out {b} {it} to each of {d} children. How many did I keep?',x-b*d
        yield 'group',f'I began with {x} {it}. {b} children each took {d} {it}. How many are left?',x-b*d
        yield 'group',f'Milo gave {a} people {b} {it} apiece. He had {d} {it} left. How many {it} did he have originally?',x+d
        yield 'group',f'I brought {x} {it} and Ada brought {b*d}. We divided them evenly among {b} friends. How many did each receive?',a+d
        yield 'rate',f'We put {x} {it} into {b} bags equally. How many {it} are in each bag?',a
        yield 'rate',f'We put {x} {it} into bags. Each bag has {b} {it}. How many bags are there?',a
        yield 'rate',f'Silas can read {x} pages over {b} days. How many pages could he read in {d} days?',a*d
        yield 'rate',f'A packer makes {x} {it} in {b} days. How many days does it take to make {a*d} {it}?',d
        yield 'rate',f'A baker makes {a} rolls a day. How many rolls can she make in {b} days?',x
        yield 'rate',f'Ava earns ${a} per hour. How much does she earn in {b*60} minutes?',x
        yield 'rate',f'{b} children share {x} {it} equally. How many does each child receive?',a
        yield 'rate',f'If a team uses {b} {it} a day, how many days would {x} {it} last?',a
        yield 'rate',f'I have {x} {it}. I give {b} away per day. How long will my supply last?',a
        yield 'cash',f'Kai can buy {b} badges for ${x}. How much would {d} badges cost?',a*d
        yield 'cash',f'A {b} pack of badges costs ${x}. What is the price of one badge?',a
        yield 'cash',f'We have ${x}. We spend ${b} each on {d} tickets. How much money remains?',x-b*d
        yield 'cash',f'I put aside ${a}. I get ${d} each day for {b} days. How much money will I have?',a+b*d
        yield 'cash',f'I buy {a} cards at ${b} each. I sell {d} cards at ${e} each. How much did I spend on cards?',x
        yield 'cash',f'I buy {a} cards at ${b} each. I sell {d} cards at ${e} each. How much revenue did I earn?',d*e
        yield 'cash',f'I need ${x} to buy a machine. I already have ${b} and can save ${b} a week. How many weeks do I need to save?',a-1
        yield 'cash',f'If a ticket costs ${b} and I pay ${x}, how many tickets did I buy?',a
        yield 'cash',f'I earned ${a}, paid ${b}, got ${d} and then spent ${e}. How much money is left?',a-b+d-e
        yield 'multi',f'Ada has {a} {it}. Bo has {b} more than Ada. Cris has {d} fewer than Bo. How many {it} does Cris have?',a+b-d
        yield 'multi',f'Milo owns {a} {it}. Ben owns twice as many as Milo, and Mo owns {b} more than Ben. How many {it} do they have altogether?',a*5+b
        yield 'multi',f'I bought {a} packs of {b} {it} and another {d} packs of {e} {it}. How many {it} did I buy?',x+d*e
        yield 'multi',f'I need {x} {it}. I bought {b} packs of {d} {it} and found {e} more. How many am I short?',x-b*d-e
        yield 'percent',f'{a} is 25% of what number?',4*a
        yield 'percent',f'At a shop with a 20 percent discount I bought {b} hats at ${5*a} each. How much did I pay?',x*4
        yield 'percent',f'I surveyed {10*x} visitors. 20% selected blue and 30% selected green. The rest selected yellow. How many selected yellow?',5*x
        yield 'percent',f'I picked {10*x} flowers. I gave away 10 percent, then I used {b} to make a wreath. How many flowers are left?',9*x-b
        yield 'rate',f'In total the larger and smaller bins contain {3*a} {it}. One is twice as full as the other. How many {it} are in the smaller bin?',a
        yield 'rate',f'I bought {b} {it} for ${a*b}. How much did each cost?',a
        yield 'rate',f'I bought {2*b} {it} for ${2*a*b+b}. How much did each cost?',str(a)+'.5'
        yield 'cash',f'A gym charges a flat ${a} plus ${b} per visit. How much will {d} visits cost?',a+b*d

if __name__=='__main__':
    if '--integrated' in sys.argv:
        if '--v4' in sys.argv: from v4_engine import Dialogue
        else: from v5_engine import Dialogue
        default='models/'+('v4-small' if '--v4' in sys.argv else 'v5-small')+'.npz'
        model=Dialogue(sys.argv[sys.argv.index('--model')+1] if '--model' in sys.argv else default)
    else:
        import dev_quantities
        model=dev_quantities.make_model()
    hit,allcases=Counter(),Counter()
    for k,prompt,ans in examples(3):
        model.reset()
        value=model.reply(prompt)
        allcases[k]+=1
        if value==str(ans):hit[k]+=1
        elif allcases[k]<=10: print(k,prompt,'=>',value,'expected',ans)
    print(sum(hit.values()),'/',sum(allcases.values()),hit,allcases)
    turns=[
        (['I have 34 pears.', 'I gave away 5. How many are left?'],29),
        (['I own 54 cups.', 'I lost 6 cups.', 'I bought 9 cups.', 'How many cups do I have?'],57),
        (['I started with 13 scarves.', 'I got 2 more.', 'How many do I have now?'],15),
        (['I own 11 markers.', 'How many markers do I have?'],11),
    ]
    ok=0
    for script,answer in turns:
        model.reset()
        for line in script:
            reply=model.reply(line)
        if reply==str(answer):ok+=1
        else:print(script,reply,'expected',answer)
    print('Follow-ups',ok,'/',len(turns))

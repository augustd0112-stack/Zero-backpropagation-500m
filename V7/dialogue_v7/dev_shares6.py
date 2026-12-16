"""Generated arithmetic checks of shares, rates and complements. Development only."""
from pathlib import Path
from random import Random
from collections import Counter
from decimal import Decimal, InvalidOperation
import sys

def examples(trials):
    rng=Random(7681122)
    for _ in range(trials):
        p=rng.choice([20,30,40,45,55,60,65,70])
        q=rng.choice([5,10,15,20])
        x=rng.randrange(2,9)*600
        d=rng.randint(3,9)
        b=rng.randrange(1,d)
        t=x*d
        k=rng.randint(2,12)
        m=rng.randint(2,11)
        part=x*p//100
        w=t*b//d
        kind=rng.choice(['barrels','crayons','leaves','books','gems','plates'])
        yield 'direct',f'Mina ordered {x} {kind}. Of the order, {p}% are gold. How many {kind} are gold?',part
        yield 'direct',f'If there are {t} {kind} and {b}/{d} of them are new, how many are new?',w
        yield 'direct',f'{b}/{d} of the {t} {kind} were recycled. How many were recycled?',w
        yield 'direct',f'How much is {p}% of {x}?',part
        yield 'direct',f'I brought {x} {kind}, and two thirds of them are yellow. How many yellow ones did I bring?',2*x//3
        yield 'direct',f'Half of my {x} {kind} are green. How many green {kind} do I own?',x//2
        yield 'direct',f'There are {x} {kind} and one-quarter of them are red. How many are red?',x//4
        yield 'complement',f'I have {x} {kind}. If I sell {p}% of them, how many will I have left?',x-part
        yield 'complement',f'The library orders {t} {kind}. Of those, {b}/{d} are new and the rest are old. How many old {kind} are there?',t-w
        yield 'complement',f'The room contains {x} {kind}. A third were stolen. How many remain?',x*2//3
        yield 'complement',f'If a factory has {x} {kind} and sends {p} percent to the city, how many are still at the factory?',x-part
        yield 'increase',f'A town began with {x} residents. The population grew by {p}%. How many residents are there now?',x+part
        yield 'increase',f'I paid a {p} percent tip on my {x} dollar check. How much did I pay in total?',x+part
        yield 'increase',f'Today we have {p} percent more than our previous {x} {kind}. How many do we have?',x+part
        yield 'decrease',f'A sign sold for {p}% off its price of ${x}. How much did it cost?',x-part
        yield 'decrease',f'The stock of {x} {kind} decreased by {p}%. How many {kind} are there now?',x-part
        yield 'delta',f'We were offered a {p}% discount on ${x} worth of {kind}. How much did we save?',part
        yield 'delta',f'A worker earned ${x}. Her salary increased by {p} percent. How much more does she earn?',part
        yield 'compare',f'Ben has {x} {kind}. Rio has half as many as Ben. How many do they have in all?',x+x//2
        yield 'compare',f'Ben has {x} {kind}. Rio has a third as many as Ben. How many more {kind} does Ben have?',x-x//3
        yield 'compare',f'Dria has {x} {kind} and Noa has {p}% more than Dria. How many do they have altogether?',2*x+part
        yield 'compare',f'Mai has {x} {kind} and El has {p}% fewer than Mai. How many do they have altogether?',2*x-part
        yield 'reverse',f'{part} gold {kind} represent {p}% of all {kind}. How many {kind} are there in all?',x
        yield 'reverse',f'Priya sold {p}% of her {kind} and has {x-part} left. How many did she have originally?',x
        yield 'reverse',f'A camera costs ${x-part} after a {p}% discount. What was the original price?',x
        yield 'reverse',f'Kai kept {w} {kind}, which is {b}/{d} of his entire collection. How many {kind} did he have in all?',t
        yield 'reverse',f'After giving away one third of his collection, Xavier still has {x*2//3} {kind}. How many {kind} did he start with?',x
        yield 'reverse',f'After a {p}% increase, an airline sold {x+part} tickets. How many tickets did it originally sell?',x
        yield 'groups',f'The shop stocks {t} {kind}. It sells {b}/{d} of them for ${m} each. How much does it earn?',w*m
        yield 'groups',f'We bought {k} {kind} for ${x} each with a {p}% discount. How much did we spend?',k*(x-part)
        yield 'groups',f'In my shop I have {x} {kind}. I donate {p}% of them and sell the rest for ${m} each. How much money do I earn?',(x-part)*m
        yield 'groups',f'Our club gets {k} boxes with {x} {kind} each. Half of them are blue. How many are blue?',k*(x//2)
        yield 'update',f'I gave away {b}/{d} of my {t} {kind}, then donated {m} more. How many {kind} are left?',t-w-m
        yield 'update',f'I have {x} {kind}. I gave away {p}% then bought {m} more. How many do I now own?',x-part+m
        yield 'update',f'I brought {x+m} {kind} and donated {m}. I then gave away {p}% of what I had. How many are left?',x-part
        yield 'update',f'{x} {kind} were made today, {p}% of them red. We made another {m} red ones yesterday. How many red ones are there in total?',part+m
        yield 'split',f'In a batch of {x} {kind}, {p}% are red, {q}% are blue and the rest are green. How many are green?',x-part-q*x//100
        yield 'split',f'{x} {kind} are for sale. We sell a third of them the first day and half of the remaining ones the next day. How many are left?',x//3
        yield 'split',f'We donated {p}% of our {x} {kind}, then gave away half of the remainder. How many are left?',(x-part)//2
        yield 'split',f'We have {x} {kind}. Half of them are blue and {q}% of those are large. How many are large and blue?',x*q//200
        yield 'split',f'I have {x} {kind}. I sold 1/3 of them and gave 1/4 of the rest away. How many are left?',x//2
        yield 'split',f'There are {t} {kind}. The owner sells {b}/{d} at ${k} each and the rest at ${m} each. How much does she earn in all?',k*w+m*(t-w)
        yield 'ratio',f'There are {x} {kind}. Of them, {part} are green. What percent of them are green?',p
        yield 'ratio',f'By what percentage did my supply of {kind} increase from {x} to {x+part}?',p
        yield 'ratio',f'{part} is what percentage of {x}?',p

        yield 'dynamic',f'An orchard had {x} trees last year. The number rose by {p}%. How many trees are there now?',x+part
        yield 'dynamic',f'A camera pays a fee of {p}% on the entire price of ${x}. How much is the fee?',part
        yield 'dynamic',f'A camera costs ${x} before a {p}% sales tax. How much is it after tax?',x+part
        yield 'dynamic',f'Mira owns {x} {kind} and spent {p}% of them on a trade. How many does she have now?',x-part
        yield 'dynamic',f'Mo has ${x}. He spends {p}% on rent and {q}% on food. How much does he spend altogether?',part+x*q//100
        yield 'dynamic',f'Mo spends {p}% on rent and {q}% on food. He had ${x} to start with. How much is left?',x-part-x*q//100
        yield 'nested',f'{x} {kind} are shipped. {p}% are red, and of the remaining {kind}, half are blue and the rest yellow. How many yellow {kind} are there?',(x-part)//2
        yield 'nested',f'Of {x} {kind}, {p}% are large. Of the large {kind}, half are blue. How many large blue {kind} are there?',part//2
        yield 'nested',f'I sold {p}% of my {x} {kind} on day one and then half of what was left. How many {kind} are left?',(x-part)//2
        yield 'nested',f'A club has {x} {kind}. A quarter are red. Of what remains, one third are sold. How many {kind} remain unsold?',x//2
        yield 'more',f'What number is {p}% of {x}?',part
        yield 'more',f'What percentage of {x} is {part}?',p
        yield 'more',f'What percentage of the {x} {kind} are silver if {part} are silver?',p
        yield 'more',f'There are {x} {kind}. {p}% are red, {q}% are green, and the rest blue. How many green {kind} are there?',x*q//100
        yield 'more',f'There are {x} {kind}. {p}% are red and the rest blue. How many red {kind} are there?',part
        yield 'more',f'A store sold {part} {kind} out of {x}. What percentage remain?',100-p
        yield 'more',f'What is the percent increase from {x} to {x+part}?',p
        yield 'money',f'A camera priced at ${x} has a {p}% discount followed by a {q}% sales tax. What is the final price?',Decimal((x-part)*(100+q))/100
        yield 'money',f'I donated {p}% of my ${x} savings, then spent ${m} on groceries. How much do I have left?',x-part-m
        yield 'money',f'Mike has ${x}. He uses {p}% for books, paying ${m} per book. How much money does he spend on books?',part
        yield 'money',f'Mia earns ${x} a week. She saves {p}% of it each week. How much will she save in {k} weeks?',part*k
        yield 'money',f'I buy {k} {kind} for ${x} each. I sell them at a {p}% profit. How much profit do I make?',k*part
        yield 'money',f'Mika earns ${x} a week. She spends {p}% of her earnings each week. How much does she have left after {k} weeks?',(x-part)*k
        yield 'money',f'I have ${x*k}. I give {p}% of it to charity. I divide the rest evenly among {k} friends. How much does each friend receive?',x-part
        yield 'money',f'Mel bought a car for ${x}. Over {m} years, the price fell by {p}% in total. What is the value of the car now?',x-part
        yield 'inverse',f'Mira has {x} {kind}. This is only half as many as Jo has. How many {kind} does Jo have?',2*x
        yield 'inverse',f'Lee has {part} {kind}. If this is {p}% of their combined total, how many {kind} does Sam have?',x-part
        yield 'inverse',f'Mika has {x} {kind}. She has half of what Dan has. How many {kind} does Dan have?',x*2
        yield 'inverse',f'Mika has {x} {kind}. She has half of what Dan has. How many {kind} do they have together?',x*3
        yield 'inverse',f'After eating half of his cookies and giving away {m}, Jay has {x} cookies. How many cookies did he start with?',(x+m)*2
        yield 'inverse',f'The commission for a salesperson was ${part}. Her commission rate was {p}%. What was the total cost of all items she sold?',x
        yield 'inverse',f'{part} {kind} equal {p}% of a collection. How many {kind} does the owner have?',x

        yield 'compare-chain',f'Rae owns {x} {kind}. Lisa has half as many as Rae. Tess owns twice as many as Lisa. How many do they have altogether?',2*x+x//2
        yield 'compare-chain',f'Alex has {x} {kind}. Kim has {k} times as many as Alex. Ben has a third as many as Kim. How many do they have together?',x+x*k+x*k//3
        yield 'compare-chain',f'Alex has {x} {kind}. Kim has {k} times as many as Alex. Ben has a third as many as Kim. How many does Ben have?',x*k//3
        yield 'fraction-money',f'We purchased {k} plates at ${m}.50 each. We got a 20% discount. What was the price after the discount?',Decimal((10*m+5)*k*8)/100
        yield 'fraction-money',f'What is half of ${m}.50?',Decimal(2*m+1)/4
        yield 'fraction-money',f'A bowl costs ${m}.5 before a 10% discount. What is the discounted price?',Decimal((10*m+5)*9)/100
        yield 'fraction-money',f'I bought {k} plates for ${m}.80 each. I then paid 5% tax. What is the total cost?',Decimal((100*m+80)*105*k)/10000

        yield 'interest',f'Sam has ${x} invested at {p}% simple interest per year. How much interest does he earn in {m} years?',m*part
        yield 'interest',f'I deposit ${x} at {p}% annual interest, using simple interest. How much will I have in total after {k} years?',x+k*part
        yield 'ratio',f'{x+part} is what percentage of {x}?',100+p
        yield 'ratio',f'What percentage of {x} is {x+part}?',100+p

def check_scope():
    # Install a temporary diagnostic projection in the isolated graph. It
    # records any enabled share proposal, including ones V5 would suppress.
    import dev_quantities, shares6
    original=shares6.extend
    def check(E):
        c=E['c']
        flags=[]
        def observe(test,amount):
            flags.append(c.all(test,c.inv(amount.bad)))
        n=c.params()
        original(dict(E,answer=observe,monetary=observe,rescue=observe))
        print('Shares cost without readout',c.params()-n)
        E['g'].act(c.any(*flags),'triggered')
    shares6.extend=check
    try: model=dev_quantities.make_model()
    finally: shares6.extend=original
    probes=['What is 3/4 + 5?', 'I gave half of 42 pins away.',
           'I have 8 bells. What is the third bell called?',
           'I drew 15 pictures in the third week. How many letters are in bear?',
           'What is the date 1 day after 5/6/2022?',
           'What is 9/0 of 40?', 'What is a quarter past 3?',
           'I want to talk about the first half of my 60 page book.',
           'I still have 80%. Tell me what to draw.',
           'I scored 70% on a test. Give me 3 tips.',
           'If I have 44 plates and 3 fall, how many are left?',
           'What is half past 4?', 'What is 20% of 5 + 8?',
           'How much is 1/2 of -6?', 'What is the third root of 27?',
           'I walked 7 miles. How many miles left on a 12 mile walk?',
           'How many goals did the first half of the game have after 45 minutes?',
           'How many hours did I work starting at half past 2 and ending at 7?',
           'What is the meaning of 50% of 100?', 'Which is bigger, 20% of 60 or half of 12?']
    hits=[]
    for prompt in probes:
        model.reset()
        if model.reply(prompt).casefold()=='triggered': hits.append(prompt)
    print('Negative controls without any proposal',len(probes)-len(hits),'/',len(probes),hits)
    for prompt in ['How much is a quarter of 80?', 'We have 80 plates. How many make up 50%?']:
        model.reset()
        assert model.reply(prompt).casefold()=='triggered', prompt
    return hits

def run(model,trials):
    correct,total=Counter(), Counter()
    for tag,prompt,truth in examples(trials):
        model.reset()
        answer=model.reply(prompt)
        try: ok=Decimal(answer)==Decimal(truth)
        except (InvalidOperation, TypeError): ok=False
        total[tag]+=1
        if ok: correct[tag]+=1
        elif total[tag]<=9: print('Miss',tag,prompt,'->',answer,'expected',truth)
    print(sum(correct.values()),'/',sum(total.values()),correct,total)
    return correct,total

if __name__=='__main__':
    sys.path.insert(1,str(Path(__file__).resolve().parents[1]))
    if '--negative' in sys.argv:
        sys.exit(int(bool(check_scope())))
    if len(sys.argv)>1:
        from v5_engine import Dialogue
        model=Dialogue(sys.argv[1])
    else:
        import dev_quantities
        model=dev_quantities.make_model()
    run(model,4)


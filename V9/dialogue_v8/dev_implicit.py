"""Original dimensional rescaling checks for the implicit quantity compiler."""
from random import Random
from decimal import Decimal, InvalidOperation
from fractions import Fraction

def examples(n=2):
    rng=Random(616083)
    for _ in range(n):
        a,b=rng.sample(range(3,10),2)
        for small,large,k in [('inches','feet',12),('feet','yards',3),('ounces','pounds',16),('grams','kilograms',1000),
                            ('meters','kilometers',1000),('cups','gallons',16),('quarts','gallons',4),
                            ('teaspoons','tablespoons',3),('years','decades',10),('milliliters','liters',1000)]:
            yield 'direct',f'How many {small} are there in {a} {large}?',a*k
            yield 'reverse',f'A measurement of {a*k} {small} is how many {large}?',a
            yield 'mixed',f'A total includes {a} {large} and {b} {small}. How many {small} are there altogether?',a*k+b
            yield 'rate',f'I have {a} portions of {b} {large} each. How many {small} are there in total?',a*b*k
        yield 'coins',f'I have {a} nickels, {b} dimes and {a+b} quarters. How many cents do I have?',30*a+35*b
        yield 'groups',f'There are {a} dozen muffins on a tray. How many muffins are on the tray?',12*a
        yield 'groups',f'How many pairs can I make with {a*2} socks?',a
        yield 'groups',f'A tailor has {a} pairs of gloves. How many gloves are there?',2*a
        yield 'groups',f'I have a dozen pencils and another {a} pencils. How many pencils do I have in all?',12+a
        yield 'groups',f'A teacher had a dozen pens and gave {b} to Ali. How many pens remain?',12-b
        yield 'price',f'Walnuts cost ${a} per ounce. What is the cost of {b} pounds of walnuts?',16*a*b
        yield 'price',f'We have {a} yards of fabric worth ${b} per foot. How much is it worth?',3*a*b
        yield 'price',f'A dozen hot rolls cost ${a} each. How much do they cost together?',12*a
        yield 'balance',f'A board measures {a} feet. A carpenter cut off {b} inches. How many inches remain?',12*a-b
        yield 'divide',f'Jane has {a} pounds of rice. How many full bags can be filled with {b} ounces each?',16*a//b
        yield 'share',f'We split {a*b} kilograms of clay equally among {b} people. How many grams does each receive?',1000*a

def run(model,n):
    misses=[]
    for i,(case,text,value) in enumerate(examples(n),1):
        model.reset()
        reply=model.reply(text)
        try:score=Fraction(Decimal(reply))==value
        except (ValueError,InvalidOperation):score=False
        if not score:misses.append((text,reply,value))
    print(i-len(misses),'of',i)
    for m in misses[:14]:print(*m)
if __name__=='__main__':
    from dev_quantities import make_model
    run(make_model(),2)


"""Development exercises with exact labels and randomized magnitudes."""
from fractions import Fraction
from random import Random


def examples(n=2):
    gen=Random(65180295)
    for _ in range(n):
        x=gen.randint(2,7)*1200
        a,b=gen.sample([10,20,25,30,40],2)
        f,g=gen.sample([5,7,8,9,11],2)
        r=x*a//100
        t=x*b//100
        u=x-r
        y=x//2
        m=gen.choice(['labels','folders','boats','tiles','marbles','buttons'])
        i,j,k,d=gen.sample(['Akira','Meera','Dawn','Corin','Saji','Carl','Miguel','Katherine'],4)
        yield 'named', f'{i} gathered {x} {m}. {j} gathered half as many as {i}. {k} gathered {b}% more than {j}. How many {m} did they gather in total?',x+y+y+t//2
        yield 'named', f'{i} had {x} {m}. {j} had half as many as {i}. {k} had {a}% fewer than {i}. How many did they have altogether?',x+y+u
        yield 'named', f'{i} had {x} {m}. {j} had half as many as {i}. {k} had {a}% fewer than {i}. How many {m} did {k} have?',u
        yield 'named', f'{i} collected {x} {m}. {j} collected {a}% as many as {i}. {k} collected twice as many as {j}. How many {m} did {k} collect?',2*r
        yield 'named', f'{i} finds {x} {m}. {j} finds two thirds as many as {i}. {k} finds {b}% more than {j}. How many {m} did the group find in all?',x+4*x//3+2*t//3
        yield 'named', f'{i} collected {x} {m}. {j} collected half as many as {i}. {k} collected {f} more than {j}. {d} collected twice as many as {i}. How many {m} did they collect together?',4*x+f
        yield 'named', f'{i} made {x} {m}. {j} made half as many as {i}. {k} made one third as many as {j}. {d} made triple what {k} made. How many {m} did they make together?',x+y+y//3+y
        yield 'named', f'{i} has {x} {m}. {j} has {a}% more than {i}. {k} has half as many as {j}. How many {m} does {k} have?',(x+r)//2
        yield 'named', f'{i} has {x} {m}. {j} has half as many as {i}. Both received {f} additional {m}. How many do they have together?',x+y+2*f
        yield 'reverse', f'{i} owns {a}% more {m} than {j}. They own {2*x+r} {m} in total. How many does {j} own?',x
        yield 'reverse', f'{i} has {a}% fewer {m} than {j}. If they have {x+u} {m} altogether, how many does {i} have?',u
        yield 'reverse', f'{i} has half as many {m} as {j}. The difference between their collections is {y}. How many {m} does {j} have?',x
        yield 'reverse', f'{i} sold one third of her collection and then gave away {f}. She now has {2*x//3-f} {m} left. How many did she have originally?',x
        yield 'reverse', f'{i} donated {a}% of the {m} and later used half of the remainder. If there are {u//2} left, how many {m} were there at first?',x
        yield 'reverse', f'{i} spent {a}% of a bonus and then spent ${f} on a basket. There is ${u-f} left. How much was the original bonus?',x
        yield 'reverse', f'{i} gave away half her {m}. Then {j} gave her {g} more and now she has {y+g}. How many were there initially?',x
        yield 'sequence', f'We harvested {x} apricots. We donated {a}%, ate {f}, then sold {g}. How many apricots are left?',u-f-g
        yield 'sequence', f'A warehouse stored {x} {m}. We shipped {a}% and then we donated half of the remaining {m}. Finally we sold {f} more. How many are left?',u//2-f
        yield 'sequence', f'I had {x} {m}. I gave {a}% away, then donated {b}% of the rest and then used another {f}. How many {m} do I have left?',u-u*b//100-f
        yield 'sequence', f'We started with {x} {m}. We lost {f}, then found {g} and finally sold {b}% of our stock. How many did we sell?',Fraction((x-f+g)*b,100)
        yield 'sequence', f'I owned {x} {m}. I gave {a}% away, then sold {f}, then gave away another {b}% of what was left. How many remain?',Fraction((u-f)*(100-b),100)
        yield 'sequence', f'{i} collected {x} {m}. She lost {a}% of them. Then she bought {f} more and sold half her current stock. How many remain?',Fraction(u+f,2)
        yield 'retail', f'A shop sells {x} {m}. It sells {a}% at ${f} each and the rest at ${g} each. How much money does it make?',r*f+u*g
        yield 'retail', f'We picked {x} plums and donated {a}% to charity. The rest sell for ${f} each. How much money do we make?',u*f
        yield 'retail', f'A room costs ${x} a night plus a flat cleaning fee of ${b}. A group stays {g} nights and gets {a}% off the room charge only. How much do they pay?',u*g+b
        yield 'retail', f'{i} sells {x} {m} each week at ${f} each. {i} retains {a}% of the revenue. What is the annual income?',r*f*52
        yield 'retail', f'{i} earns ${x} every week. She spends {a}% of her income. How many weeks will she need to save ${u*g}?',g
        yield 'retail', f'Every month I pay {a}% of my ${x} income on rent. How much do I save over {f} months?',u*f
        yield 'retail', f'{i} receives ${x} each month and saves {a}%. What are the annual savings?',r*12
        yield 'subset', f'Of {x} {m}, {a}% are green and all the others are blue. How many more are blue than green?',u-r
        yield 'subset', f'There are {x} shirts and {x*2} hats. Of the shirts {a}% are white, and {b}% of the hats are white. How many white garments are there?',r+2*t
        yield 'subset', f'A region grows {x} apples. Exactly {a}% are red. Out of those, {b}% are rotten. How many rotten red apples are there?',r*b//100
        yield 'subset', f'Some pupils are attending a concert. Of the {x} pupils, {a}% sit in front. How many pupils are not in front?',u


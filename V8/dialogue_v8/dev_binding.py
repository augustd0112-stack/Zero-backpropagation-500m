"""Synthetic permutations of two independent products and a quantity."""
from random import Random

def examples(n=3):
    rnd=Random(8192990)
    for _ in range(n):
        a,b=rnd.sample(['vases','feathers','candles','discs','scarves','folders','trays','clips'],2)
        x,y,u,v=rnd.sample(range(3,17),4)
        target=x*u+y*v
        for p,q,r,s,first,last in [(x,y,u,v,a,b),(y,x,v,u,b,a)]:
            yield 'assignment',f'{a.title()} cost ${u} each while {b} cost ${v} each. Tay purchases {p} {first} and {q} {last}. What is the total cost?',target
            yield 'assignment',f'An office purchased {x} {a} and {y} {b}. The {first} cost ${r} each and the {last} cost ${s} each. How much did the order cost in all?',target
            yield 'assignment',f'The {a} sell for ${u} and the {b} sell for ${v}. We need {p} {first} and {q} {last}. How much money would we spend?',target
            yield 'assignment',f'Lee needs {x} {a} and {y} {b}. Each of the {first} costs ${r} and each of the {last} costs ${s}. What is the total price?',target
        yield 'receipts',f'We have ${u*x+1} available. A shop offers {a} for ${u} each. How many can we afford?',x
        yield 'receipts',f'{a.title()} cost ${u} per box. Each box contains {v} {a}. How many {a} can we buy with ${u*x+1}?',x*v
        yield 'receipts',f'I have ${u*x+y} in my wallet. Each item costs ${u}. How much money is left after I buy {x} of them?',y
        yield 'receipts',f'We purchased {x} {b} for ${u} each and later sold all those items for ${u+v} each. How much profit did we make?',x*v
        yield 'receipts',f'I bought {x} {b} on my way to school and {y} more on the way home. Each one costs ${v}. How much did I pay altogether?',(x+y)*v
        yield 'distribution',f'{x} {a} and {y} {a} arrived in different shipments. We used {min(x,u)} of them for a display. How many remain?',x+y-min(x,u)
        yield 'distribution',f'A team made {x*v} {a} using {x} spools. At the same rate how many {a} can be made using {y} spools?',y*v
        yield 'distribution',f'Out of {x+y+v} {a}, {x} were red and {y} were green. All others were blue. How many were blue?',v
        yield 'distribution',f'Mila packed {x} boxes and Fern packed {y} boxes. Each box contains {v} {b}. How many {b} in total?',(x+y)*v


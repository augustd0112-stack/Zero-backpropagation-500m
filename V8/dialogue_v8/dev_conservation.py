"""Hand-derived conservation identities for development only."""
from random import Random
def examples(n=3):
    g=Random(1847295)
    for _ in range(n):
        k,d,t,u=g.sample(range(3,11),4)
        x=k*d+t*u+d
        obj=g.choice(('screws','orchids','markers','passes','linens'))
        role=g.choice(('people','attendees','friends','visitors','players','guests'))
        stock=f'An organizer has {x} {obj}. '
        first=f'She gives {k} to each of {d} {role}. '
        extra=f'She then gives {t} to each of {u} students. '
        last='How many does she have left?'
        for event in [first,f'She gives each of {k} {role} {d} {obj}. ',f'She handed out {k} {obj} apiece to {d} {role}. ',f'She gave {d} {role} {k} {obj} each. ']:
            yield 'recipient',stock+event+last,x-k*d
            yield 'recipient',stock+event+'How many did she give out in total?',k*d
            yield 'multiple',stock+event+extra+last,d
            yield 'multiple',stock+event+f'Then she gets {u} more. '+last,x-k*d+u
        yield 'multiple',stock+first+extra+'How many did she give out altogether?',x-d
        yield 'multiple',stock+f'She lost {t} and got {u} more. '+first+last,x-t+u-k*d
        yield 'reverse',first+f'She now has {t} {obj} left. How many did she have originally?',k*d+t
        yield 'reverse',f'Leo sold {t} {obj} and then lost {u}. He now has {x} {obj} left. How many did he start with?',x+t+u
        yield 'price',f'Sumi had {x} {obj}. She gave away {t}, broke {u}, and sold the rest for ${k} each. How much did she earn?',(x-t-u)*k


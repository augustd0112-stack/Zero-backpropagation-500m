"""Original development exercises. Never imported by the model compiler."""
from random import Random

def cases(rounds=2):
    rng=Random(147210)
    for _ in range(rounds):
        a,b,k,d=[rng.randrange(3,9) for _ in range(4)]
        m=6*(a+b)
        x,y,z,u=rng.sample(['Yuki','Adria','Val','Tomas','Mack','Darcy','Liv'],4)
        obj=rng.choice(['badges','peaches','lilies','buttons','paintbrushes'])
        start=f'{x} collected {m} {obj}. '
        times=f'{y} collected {k} times as many as {x}. '
        less=f'{z} collected {a} fewer than {y}. '
        total=f'How many {obj} did they collect altogether?'
        yield start+times+less+total,m+2*k*m-a
        yield start+times+less+f'How many {obj} did {y} collect?',m*k
        yield start+times+less+f'How many more {obj} did {z} collect than {x}?',m*k-a-m
        yield start+times+f'{z} collected twice as many as {x}. '+total,(3+k)*m
        yield start+times+f'{z} collected twice as many as {y}. '+total,(1+3*k)*m
        yield start+times+less+f'{u} collected triple the number of {obj} that {y} collected. '+total,m+5*k*m-a
        yield start+f'{y} collected twice as many as {x}. {z} collected half as many as {y}. '+total,4*m
        yield start+f'{y} collected twice as many as {x}. {z} collected triple what {y} collected. '+total,9*m
        yield start+f'{y} collected {b} more than twice as many as {x}. '+total,3*m+b
        yield f'After a day at camp, {y} had twice as many {obj} as {x}. {x} had {m}. How many did {y} have?',2*m
        yield f'{y} took home {a} fewer {obj} than {x}. In the end, {x} had {m} {obj}. How many did {y} have?',m-a
        yield f'{y} has {m} {obj}. That is {b} fewer than {x}. How many {obj} does {x} have?',m+b
        yield f'{y} has twice as many {obj} as {x}. If {y} has {m}, how many does {x} have?',m//2
        yield f'{y} collected twice as many {obj} as {x}. Together they had {3*m}. How many did {x} collect?',m
        yield f'{x} and {y} had {3*m} {obj} in all. {y} had twice as many as {x}. How many did {y} have?',2*m
        yield f'There are {m} green {obj} and {a} more yellow {obj} than green {obj}. How many yellow {obj} are there?',m+a
        yield f'There are {2*m+b} {obj} altogether. If {y} has {b} more than {x}, how many belong to {y}?',m+b
        yield f'{y} has {k} times as many {obj} as {x}. The difference between their collections is {m*(k-1)}. How many belong to {x}?',m
        yield f'{x} has {m} {obj}, {y} has {a} more than {x}, and {z} has {b} fewer than {x}. '+total,3*m+a-b
        yield f'The ratio of red to yellow {obj} is {a}:{b}. There are {(a+b)*m} {obj} altogether. How many yellow ones are there?',b*m
        yield f'For every {a} red {obj}, there are {b} blue ones. If there are {m*b} blue {obj}, how many red {obj} are there?',m*a
        yield f'The number of paper models starts at {a} and doubles every day. How many are there after {b} days?',a*2**b
        yield f'A team starts with {a} members. It triples every {b} years. How many members will it have after {k*b} years?',a*3**k
        yield f'The first day we filled {a} trays and doubled our output every day thereafter. How many trays were filled in all after {b} days?',a*(2**b-1)

        chain=f'{y} has twice as many {obj} as {x}. {z} has {b} fewer than {y}. '
        sum_given=f'Between them, they have a total of {5*m-b} {obj}. '
        yield chain+sum_given+f'How many does {z} have?',2*m-b
        yield chain+sum_given+f'How many does {x} have?',m
        yield chain+sum_given+f'How many does {y} have?',2*m
        yield f'{x} has {a} more {obj} than {y}. {y} has {b} fewer than {z}. They have {3*m+a+b} in all. How many does {z} have?',m+b
        yield f'{x} owns {k} times as many {obj} as {y}. {z} has half as many as {y}. Together they own {m*k+m+m//2}. How many belong to {y}?',m
        yield f'{x} and {y} have {m*3-b} {obj} in total. {y} has {b} fewer than twice as many as {x}. How many does {y} have?',2*m-b
        yield f'{x} is {m} years old. {y} is {a} years younger than {x}. How old will {y} be in {b} years?',m-a+b
        yield f'{x} is {m} years old. {y} is twice as old as {x}. How old was {y} exactly {b} years ago?',2*m-b
        yield f'{x} is three times as old as {y}. In {b} years {x} will be twice as old as {y}. How old is {y} now?',b
        yield f'{x} is {m} years older than {y}. In {a} years {x} will be twice as old as {y}. How old is {x} today?',2*m-a
        yield start+times+f'They sold all the {obj} for ${d} each. How much did they earn?',m*(1+k)*d
        yield start+times+f'If they gave away {b} {obj}, how many do they have left altogether?',m*(1+k)-b
        yield start+times+f'They distribute these evenly among three neighbors. How many {obj} does each receive?',m*(1+k)//3
        yield start+times+less+f'{u} collected twice as many as {x}. ',''
        yield start+times+f'{z} collected {b} {obj}. '+total,m*(1+k)+b
        yield f'{x} has {a} {obj}. {y} has {d}. {z} has twice as many as {x} and {y} combined. How many does {z} have?',2*(a+d)
        yield f'{x} has {a} {obj}, {y} has {d}, and {z} has twice as many as {x}. '+total,3*a+d
        yield f'Small {obj} cost ${a} each. Large {obj} cost twice as much. How much would {b} small and {d} large {obj} cost?',a*(b+2*d)
        yield f'We bought {m} red {obj} at ${a} each and twice as many blue ones at ${b} each. How much did we pay?',m*(a+2*b)
        yield f'The ratio of blue to green to orange is {a}:{b}:{k}. There are {m*(a+b+k)} {obj} in total. How many orange ones?',m*k
        yield f'In a bin of {m*(a+b)} {obj}, the ratio of green to red is {a} to {b}. How many green {obj} are there?',m*a
        yield f'A machine doubles its output every {k} minutes. It starts with {b} parts. How many parts after {a*k} minutes?',b*2**a
        yield f'The town had {m} trees. The number doubled once every {b} years. How many trees were there after {a*b+1} years?',m*2**a

        yield start+times+less+f'They sold everything at ${d} per item. How much did they earn?',d*(m+2*m*k-a)
        yield start+times+less+f'After they donated {b} {obj}, how many {obj} remained in total?',m+2*m*k-a-b
        yield start+times+f'{z} collected {a} {obj}. {u} collected twice as many as {z}. '+total,m+k*m+3*a
        yield start+f'{y} gathered {b} {obj} and {z} gathered {k} times as many as {x}. {u} gathered {d} more than {y}. '+total,m+b+k*m+b+d
        yield start+times+f'They lost {a} {obj} and sold the rest at ${d} each. How much did they receive?',(m+k*m-a)*d
        yield f'{x} makes {a} {obj} per day. {y} produces twice as many. They sell the lot for ${b} each. How much do they earn in {d} days?',3*a*b*d
        yield f'{x} makes {m} {obj} each day, {y} makes twice as many as {x}, and {z} makes {a} fewer than {x}. They sell every item for ${b} each. How much do they earn in {d} days?',(4*m-a)*b*d
        yield f'Small {obj} cost ${a} each. Large {obj} cost {k} times as much. How much would {b} small and {d} large {obj} cost?',a*(b+k*d)
        yield f'We bought {m} red {obj} at ${a} each and {k} times as many blue ones at ${b} each. How much did we pay?',m*(a+k*b)
        yield f'{x} collected {m} {obj}. {y} collected twice as many as {x}. {z} collected {a} more than {x}. {u} collected triple what {y} collected. A fifth friend gathered {b} fewer than {z}. '+total,11*m+2*a-b
        yield f'{x} has {m} {obj} and {y} has {a} fewer than {x}. How many {obj} do they have in all?',2*m-a
        yield f'Twice as many red {obj} as blue {obj} were packed. There are {m} blue {obj}. How many red {obj} are there?',m*2
        yield f'If there are {m} red {obj} and twice as many green {obj} as red {obj}, how many green {obj} are there?',m*2
        yield f'{x} is {b} years younger than {y}. If their ages add up to {2*m+b}, how old is {y}?',m+b
        yield f'{x} shares a collection of {m*(k+1)} {obj} with {y}. If {x} has {k} times as many as {y}, how many belong to {x}?',m*k

if __name__=='__main__':
    from dev_quantities import make_model
    net=make_model()
    errors=[]
    for i,(question,wanted) in enumerate(cases()):
        net.reset()
        actual=net.reply(question)
        if actual!=str(wanted):
            errors.append((question,wanted,actual))
    for error in errors:print(error)
    print(i+1-len(errors),'/',i+1)
    assert not errors

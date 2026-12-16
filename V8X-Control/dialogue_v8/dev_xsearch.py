"""Authored development checks for rate and expression compilation."""
def examples(n=3):
    for i in range(n):
        a=5+i
        b=7+2*i
        c=6+i
        yield 'progression',f'Mina walks {a} miles on the first day and walks {b} more each day for {c} days. How many miles does she walk in total?',str(a*c+b*c*(c-1)//2)
        yield 'end',f'A row starts with {a} trees. The count increases by {b} each row. For {c} rows, how many trees are in the last row?',str(a+b*(c-1))
        yield 'average',f'The scores are {a}, {a+4}, {a+5} and {a+7}. What is the average?',str(a+4)
        yield 'inverse mean',f'Dana scored {a+53} and {a+61} on two tests. What score does she need on her next test to reach an average of {a+63}?',str(a+75)
        yield 'parallel',f'One pipe can fill a tank in {a*3} hours. A second can fill it in {a*6} hours. Working together, how many hours do they need?',str(2*a)
        yield 'drain',f'A pipe can fill a tank in {a} hours and a drain empties it in {2*a} hours. How many hours will both take together?',str(2*a)
        yield 'profit',f'A store bought {c} lamps for ${a} each and sold them for ${b} each. How much profit did it earn?',str(c*(b-a))
        vals=[a+j for j in range(10)]
        yield 'long price list','Mira buys '+', '.join(f'{x} items at ${y} each' for x,y in zip(vals[::2],vals[1::2]))+'. How much did she spend in total?',str(sum(x*y for x,y in zip(vals[::2],vals[1::2])))
        yield 'long sum','The groups have '+', '.join(f'{x} students' for x in vals)+'. How many students are there altogether?',str(sum(vals))


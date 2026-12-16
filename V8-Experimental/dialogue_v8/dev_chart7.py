"""Independent, generated development exercises for compositional arithmetic."""
from random import Random

def examples(n=4):
    rng=Random(432761)
    for _ in range(n):
        k,m,t,p=rng.sample(range(4,12),4)
        noun=rng.choice(('markers','pins','shells','buns','notebooks','stamps','magnets'))
        a=k*m
        b=t*p
        allitems=a+b
        yield 'conservation',f'The craft shop has {allitems} {noun}. It sold {k} to each of {m} students. How many are left?',b
        yield 'conservation',f'We had {allitems} {noun}. A club took {k} and another group took {p}. How many are left?',allitems-k-p
        yield 'conservation',f'Felix began with {allitems} {noun}. He donated {k} and then donated {m} more on the weekend. How many did he donate in total?',k+m
        yield 'conservation',f'I had {a} {noun}. Then I lost {p} but found {m} more. How many do I have now?',a-p+m
        yield 'conservation',f'I started with {a} {noun}. I gave {k} to my friend and later gave {m} to my teacher. How many did I give in all?',k+m
        yield 'composition',f'A box holds {k} {noun}. Ana packs {m} boxes. Noel packs {p} boxes with {t} {noun} each. How many {noun} altogether?',allitems
        yield 'composition',f'The organizers packed {k} cartons of {m} {noun} each. Then they handed out {p} {noun}. How many remain?',a-p
        yield 'composition',f'The organizers received {k} cartons of {m} {noun} each. They bought {p} additional {noun}. How many are there now?',a+p
        yield 'composition',f'We have {k} groups, each with {m} teams. Each team needs {p} {noun}. How many {noun} do we need altogether?',a*p
        yield 'composition',f'We bought {k} bags with {m} {noun} per bag. We shared the contents equally among {m} guests. How many would each guest get?',k
        yield 'composition',f'A collection has {a} rare {noun} and {b} common {noun}. How many more are in the larger group than the smaller?',abs(a-b)
        yield 'inverse',f'We have {a+p} {noun}. Set aside {p} of them and divide the remaining ones equally among {m} friends. How many for each friend?',k
        yield 'inverse',f'We have {a+t} {noun}. How many more must we get to reach our goal of {a+b+t}?',b
        yield 'inverse',f'The project goal is {a+b+p} {noun}. Two clubs collected {a} and {b}. How many are still needed?',p
        yield 'inverse',f'After I gave away {k} {noun} and sold {m}, I had {p} left. How many did I start with?',k+m+p
        yield 'proportion',f'Kai can make {a} {noun} with {k} rolls. At the same rate, how many {noun} can Kai make with {t} rolls?',m*t
        yield 'proportion',f'Kai uses {k} pages to hold {a} {noun}. How many pages are needed for {m*p} {noun} at that rate?',p
        yield 'relevance',f'In a cabinet I counted {a} {noun}, {k} buttons and {b} {noun}. How many {noun} were in the cabinet altogether?',allitems
        yield 'relevance',f'Lee collected {a} {noun} and {m} cards. Shea collected {p} cards and {b} {noun}. How many {noun} did they collect together?',allitems
        yield 'relevance',f'For the trip we ordered {k} {noun}, {t} pencils and {p} pens. How many things did we order in all?',k+t+p
        yield 'stack',f'We had {allitems+t} {noun}. We sold {k} bags of {m} {noun} each, then gave away {p} groups of {t}. How many remain?',t
        yield 'stack',f'I ordered {k} packs of {m} {noun}, {p} boxes of {t} {noun}, and {k} more loose {noun}. How many in total?',allitems+k
        yield 'stack',f'I packed {k} bags of {m} {noun} each and {t} bags of {p} {noun} each and {p} bags of {k} {noun} each. How many {noun} were there in total?',allitems+p*k


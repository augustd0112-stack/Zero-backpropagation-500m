"""Development-only tests for independent pricing and ledger operations."""
from fractions import Fraction
from random import Random
from decimal import Decimal,InvalidOperation

def examples(n=3):
    gen=Random(817234)
    for _ in range(n):
        m,p,q=gen.sample(range(2,8),3)
        x,y,z=gen.sample(range(5,15),3)
        a,b,d=gen.sample(['lilies','magnets','envelopes','pots','socks','flowers','ribbons','postcards','brooches','cards','pins'],3)
        who=gen.choice(['Anna','David','Dani','Terra','Morgan','Shaun'])
        total=x*m+y*p+z*q
        # Receipt order is independent of the price list.
        for aa,bb,cc,xx,yy,zz in [(a,b,d,x,y,z),(b,d,a,y,z,x),(d,b,a,z,y,x),(b,a,d,y,x,z)]:
            yield 'typed',f'{a.title()} cost ${m} each, {b} cost ${p} each, and {d} cost ${q} each. {who} buys {xx} {aa}, {yy} {bb}, and {zz} {cc}. What is the total cost?',total
            yield 'typed',f'{who} bought {xx} {aa}, {yy} {bb} and {zz} {cc}. The {a} were ${m} each. The {b} were ${p} each. The {d} were ${q} each. How much did {who} pay for everything?',total
            yield 'typed',f'I have ${total+m}. The {a} cost ${m} each, {b} cost ${p} each, and {d} cost ${q} each. If I get {xx} {aa}, {yy} {bb} and {zz} {cc}, how much will be left?',m
        yield 'receipt',f'{who} buys {x} {a} for ${m} each and {y} {b} for ${p} each. Then {who} gets {z} {d} for ${q} each and pays a service fee of ${m}. What is the total cost?',total+m
        yield 'receipt',f'In room 29 there are {x} {a} worth ${p} each. There are also {y} {b} worth ${q} each. What is the total value of everything in the room?',x*p+y*q
        yield 'receipt',f'{who} is {m+10} years old. {who} buys {x} {a} for ${q} each and {z} {d} for ${p} each. How much did {who} spend?',x*q+z*p
        yield 'receipt',f'At the fair I bought {x} {a} at ${m}.25 each, {y} {b} at ${p}.15 each, and {z} {d} at ${q}.60 each. How much money did I spend?',Fraction(100*total+25*x+15*y+60*z,100)
        yield 'receipt',f'I bought {x} {a} at ${m} per item and {y} {b} at ${p} per item. The cashier gave me a coupon worth ${q}. What is the total cost?',total-z*q-q
        yield 'receipt',f'{who} has ${total+p}. They buy {x} {a} for ${m} each, {y} {b} for ${p} each and {z} {d} for ${q} each. How much money is left?',p
        yield 'receipt',f'I purchased {x} {a} at ${m} per item and {y} {b} at ${p} per item. I handed the cashier ${total}. How much change did I receive?',z*q
        yield 'inverse',f'{who} spent a total of ${total} on {x} {a} for ${m} each, {y} {b} for ${p} each, and {z} {d}. How much does each of the {d} cost?',q
        yield 'inverse',f'{who} has ${total}. They buy {x} {a} at ${m} each and {y} {b} at ${p} each. The {d} are ${q} each. How many {d} can {who} buy with the remaining money?',z
        yield 'inverse',f'{who} spends ${x*m} on {x} {a}. If the price stays the same, how much would {y} {a} cost?',y*m
        yield 'inverse',f'{who} has ${m*x+q} available and pays ${q} in shipping. Each of the {b} costs ${m}. How many {b} can {who} afford?',x
        yield 'savings',f'I need ${total} for a trip. My parents gave me ${x*m} and I saved ${y*p}. I received ${q} on my birthday. How much more money do I still need?',(z-1)*q
        yield 'savings',f'I saved ${m}. I earn ${p} per week. I want to buy a jacket that costs ${m+p*x-1}. How many more weeks do I need to work?',x
        yield 'savings',f'{who} earns ${p+q} per day but spends ${p} per day for lunch. How many days will it take {who} to save ${q*x}?',x
        yield 'savings',f'{who} earns ${p+q} every week. They spend ${p} on food every week. How much money is left at the end of {x} weeks?',q*x
        yield 'savings',f'{who} has ${total}, then spends ${p} on lunch, earns ${x}, and buys a magazine for ${m}. How much money is left?',total-p+x-m
        yield 'inventory',f'A seller makes {total} {a} every day. Every morning, the seller gives away {x}, sets aside {y}, and keeps {z}. They sell the rest for ${p} each. How much do they earn per day?',(total-x-y-z)*p
        yield 'inventory',f'A seller makes {total} {a} every morning, gives away {x}, and keeps {y}. The remaining ones are sold for ${p} each. How much does the seller earn in {z} days?',(total-x-y)*p*z
        yield 'inventory',f'{who} buys {total} {a} at ${m} each. They give away {x} to relatives and sell the remaining ones for ${m+q+p} each. How much profit do they make?',(total-x)*(m+q+p)-total*m
        yield 'inventory',f'An artist makes {total} {b} per day. The artist uses {x} in a project and sells the rest for ${p} each. How many {b} does the artist have left to sell each day?',total-x
        yield 'inventory',f'{who} collects {total} {a}, but {x} are broken and {y} are defective. The rest sell for ${m} apiece. How much revenue is collected?',(total-x-y)*m
        yield 'inventory',f'A farmer gathers {total} {a}. She sells {x} for ${m} each and the rest for ${p} each. How much did she earn in all?',x*m+(total-x)*p
        yield 'inventory',f'A wholesaler buys {x} boxes with {y} {b} in each. They give {q} away and sell the rest for ${p} each. How much is earned?',(x*y-q)*p
        yield 'investment',f'{who} buys a watch for ${total} and pays ${x} for repairs. They sell it for ${total+x+y}. How much profit did they make?',y
        yield 'investment',f'A merchant purchases {total} {a} for ${m} each. Shipping costs ${x}. They resell each one for ${m+q}. How much profit do they make?',total*q-x
        yield 'investment',f'The owner buys {a} for ${p} each and sells them for ${p+m} each. How many need to sell in order to earn a profit of ${m*x-1}?',x
        yield 'investment',f'A vendor buys {a} for ${p} each and pays a fixed rent of ${q}. They sell {a} for ${p+m} each. How many must they sell to earn ${m*x-q} in profit?',x
        yield 'investment',f'{who} invests ${total} in a small business. {who} spent ${m} on materials and ${p} on supplies, then sold the business for ${total+m+p+z}. How much was the profit?',z
        yield 'time',f'A worker receives ${m} per hour, works {x} hours per day and {y} days per week. She spends ${q} on food each day and ${p} per week on supplies. How much pay is left each week?',m*x*y-q*y-p
        yield 'time',f'{who} earns ${x} each day and gets an extra ${y} every week. They work {m} days per week for {p} weeks. How much do they earn altogether?',(x*m+y)*p
        yield 'time',f'Over {p} weeks {who} attends a class {m} days each week. The class costs ${x} per day and travel costs ${q} per day. How much is spent in total?',(x+q)*m*p
        yield 'time',f'{who} works {m} hours per day, {p} days per week, {q} weeks a year, and receives ${x} per hour. How much do they earn each year?',m*p*q*x

def run(n=2):
    from dev_quantities import make_model
    net=make_model()
    rows=list(examples(n))
    failed=set()
    count=0
    for family,query,goal in rows:
        net.reset()
        got=net.reply(query)
        try:ok=Fraction(Decimal(got))==goal
        except (ValueError,InvalidOperation,TypeError):ok=False
        if ok:count+=1
        elif family not in failed or n==1:
            print(family,query,'got',got,'expected',goal)
            failed.add(family)
    print('Finance',count,len(rows))
if __name__=='__main__':run(1)


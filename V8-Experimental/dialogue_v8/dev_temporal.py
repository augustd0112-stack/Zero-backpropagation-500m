"""Generated development tests for temporal unit cancellation and scheduling."""
from random import Random

def examples(n=2):
    rng=Random(743125)
    for _ in range(n):
        a,b,c,d,e=[rng.randint(2,6) for _ in range(5)]
        s=rng.choice(('Inez','Dana','Kai','Marie'))
        noun=rng.choice(('decals','labels','cards','copies','badges'))
        yield 'chains',f'{s} makes {a} {noun} per minute for {b} hours a day. How many {noun} in {c} days?',a*b*c*60
        yield 'chains',f'{s} paints {a} {noun} per minute for {b} hours a day. How many {noun} in a week?',a*b*60*7
        yield 'chains',f'A pump processes {a*60} gallons per hour for {b} minutes each day over {c} weeks. How many gallons total?',a*b*c*7
        yield 'chains',f'{s} reads for {a*15} minutes a day, 4 days per week. How many hours in {b} weeks?',a*b
        yield 'chains',f'{s} exercises for {a*30} minutes each day. How many hours in {b*2} weeks?',a*b*7
        yield 'chains',f'Over {a} weeks the workshop makes {c} {noun} per minute, operating {b} hours each day and {d} days each week. How many {noun}?',a*b*c*d*60
        yield 'chains',f'A shop makes {a} {noun} a minute. It runs {b} hours per day, {c} days per week. How many {noun} will it make in {d} weeks?',a*b*c*d*60
        yield 'chains',f'For {a} weeks, a class spends {b*20} minutes on drawing 3 times a day. How many hours do they spend drawing?',a*b*7
        yield 'chains',f'I walk {a} miles {b} times per day. How far will I walk in {c} weeks?',a*b*c*7
        yield 'chains',f'{s} walks {a} miles every day. How far would they travel in {b} weeks?',a*b*7
        yield 'calendar',f'{s} watches {a} videos on each weekday. How many videos in {b} weeks?',a*b*5
        yield 'calendar',f'I recycle {a} cans every weekend day for {b} weeks. How many cans do I recycle?',a*b*2
        yield 'calendar',f'I read {a} pages every Monday, Wednesday and Friday for {b} weeks. How many pages did I read?',a*b*3
        yield 'calendar',f'{s} rides {a} miles every Tuesday and Thursday. How far is that in a week?',a*2
        yield 'calendar',f'{s} paints {a} {noun} per weekday and {b} {noun} on each weekend day. How many {noun} in {c} weeks?',(5*a+2*b)*c
        yield 'calendar',f'I read {a} pages on each day of the weekend and {b} pages on weekdays. How many pages do I read in a week?',2*a+5*b
        yield 'calendar',f'{s} has practice on Mondays, Thursdays and Saturdays. How many practices are there in {b} weeks?',3*b
        yield 'calendar',f'{s} knits {a} rows every other day. How many rows during {2*b} weeks?',7*a*b
        yield 'calendar',f'{s} writes {a} lines every other day. How many lines after {2*c} days?',a*c
        yield 'calendar',f'A plant grows {a} cm per day. How many centimeters will it grow in a fortnight?',a*14
        yield 'calendar',f'A mill finishes {a} boxes per day. How many boxes over {b} fortnights?',14*a*b
        yield 'calendar',f'I walk {a} miles twice a day. How far in {b} weeks?',a*b*14
        yield 'calendar',f'I walk {a} miles each morning and each evening. How far in {b} weeks?',a*b*14
        yield 'missed',f'{s} meets {a} customers per day, works {b+1} days per week, and takes {b} days off over {c} weeks. How many customers?',a*((b+1)*c-b)
        yield 'missed',f'A machine makes {a} {noun} per hour and runs {b+1} hours every day for {c} days. If it stops for {b} hours each day, how many {noun} are made?',a*c
        yield 'missed',f'A printer produces {a} {noun} per hour for {b} hours a day, {c+1} days a week for {d} weeks. It was closed for {c} full days. How many {noun} did it produce?',a*b*((c+1)*d-c)
        yield 'missed',f'{s} reads {a} pages daily over {b} weeks but missed {c} days each week. How many pages did they read?',a*b*(7-c) 
        yield 'goals',f'{s} has {a*b*c+d} {noun}. They use {a} {noun} per day for {b} days a week. How many {noun} are left after {c} weeks?',d
        yield 'goals',f'I need {a*b*c+d} {noun}. I already have {d} and make {a} every hour for {b} hours per day. How many days do I need?',c
        yield 'goals',f'I start with {d} {noun} and print {a} per day for {b} days a week. How many {noun} will I have after {c} weeks?',d+a*b*c
        yield 'goals',f'I need {a*b*c+1} {noun} and make {a} per hour. I work {b} hours every day. How many full workdays do I need to schedule?',c+1
        yield 'goals',f'{s} has {a*b*c} pages to read. They read {a} pages an hour and spend {b} hours reading each day. How many days will it take?',c
        yield 'goals',f'A plant needs {a} gallons of water a day. How many gallons would {b} plants need for {c} weeks?',7*a*b*c
        yield 'travel',f'A cyclist rides {a*b*2} miles at {2*a} mph, then {c*b*2} miles at {2*c} mph. What was the average speed?',a+c
        yield 'travel',f'A delivery van goes out at {a*(a+b)} mph and returns along the same route at {b*(a+b)} mph. What is the average speed for the round trip?',2*a*b
        yield 'travel',f'A car travels at {2*a} mph for {b} hours and then at {2*c} mph for {b*60} minutes. What is the average speed?',a+c
        yield 'travel',f'A car travels at {2*a} mph for {b} hours and then at {2*c} mph for {d*30} minutes. How many miles does it go?',2*a*b+c*d
        yield 'travel',f'A rider goes {a*4*b} miles in {b} hours, rests {b} hours and rides {4*b*c} miles in {b*2} hours. What is the average speed including the rest?',a+c
        yield 'travel',f'A train travels {a*2*b} miles in {b} hours and {2*c*b} miles in {60*b} minutes. What was its average speed in mph?',a+c
        yield 'travel',f'The first leg of a trip took {b} hours at {a} mph. The remaining {c*d} miles were covered at {c} mph. How many hours was the trip?',b+d

def run(net,n=2):
    from collections import Counter
    from decimal import Decimal, InvalidOperation
    total=Counter()
    hits=Counter()
    failures=set()
    for i,(k,p,target) in enumerate(examples(n)):
        net.reset()
        result=net.reply(p)
        total[k]+=1
        try:ok=Decimal(result)==Decimal(str(target))
        except (InvalidOperation,ValueError,TypeError):ok=False
        if ok:hits[k]+=1
        elif i%40 not in failures:
            print(i%40,k,p,'got',repr(result),'expected',target)
            failures.add(i%40)
    print(sum(hits.values()),'/',sum(total.values()),hits,total)

if __name__=='__main__':
    import dev_quantities, dev_rates6
    net=dev_quantities.make_model()
    run(net)
    dev_rates6.run(net,2)



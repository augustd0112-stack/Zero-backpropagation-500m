"""Synthetic development identities for temporal and linked rate circuits."""
from random import Random
from fractions import Fraction
from collections import Counter
from decimal import Decimal, InvalidOperation

def examples(n=2):
    rnd=Random(531129)
    for _ in range(n):
        a,b,p,q=rnd.sample(range(3,12),4)
        x,y=rnd.sample(['Lee','Kim','Dane','Moe','Cam','Tia','Ash','Ren'],2)
        obj=rnd.choice(['cans','books','cards','fruit','jars','hats'])
        k=rnd.choice((2,3,4))
        speed=a*12
        h=b*3
        yield 'commute',f'{x} walks {a} miles to work and returns by the same way. How far in miles does {x} walk in {b} workdays?',2*a*b
        yield 'commute',f'The office is {p} km away from home. {x} travels to and from the office {a} days a week. How many kilometers does {x} travel in {b} weeks?',2*p*a*b
        yield 'commute',f'{x} drives to school and back every weekday. Home is {p} miles from school. How far does {x} drive for school in {a} weeks?',10*p*a
        yield 'commute',f'The cabin is {speed} miles away. At {a} mph, how many hours would a round trip take?',24
        yield 'commute',f'The journey to a clinic takes {a} minutes each way. How many minutes will {x} spend traveling if {x} goes there and back {b} times?',2*a*b
        yield 'commute',f'{x} takes {a} trips of {p} miles each per day on weekdays. How many miles does {x} drive in {b} weeks?',5*a*p*b
        yield 'motion',f'Two hikers walk toward each other from points {p*(a+b)} miles apart. They walk at {a} mph and {b} mph. In how many hours will they meet?',p
        yield 'motion',f'Two trains start at the same point and travel in opposite directions at {a*10} mph and {b*10} mph. How many miles apart after {q} hours?',q*(a+b)*10
        yield 'motion',f'{x} rides at {a} km per hour. {y} moves away in the opposite direction at {b} km per hour. How far apart will they be in {p} hours?',(a+b)*p
        yield 'motion',f'Two cyclists are {p*(a+b)} miles apart. They start at the same time and ride towards one another at {a} mph and {b} mph. How far apart after {p-1} hours?',a+b
        yield 'motion',f'A bus at {a} mph and a car at {a+b} mph drive in the same direction for {p} hours from the depot. How many miles apart are they?',b*p
        yield 'motion',f'A jogger has a {p*b} mile head start. She runs at {a} mph and a cyclist rides at {a+b} mph. How many hours until the cyclist catches her?',p
        yield 'motion',f'{x} traveled at {a*b} miles an hour. {p} hours later {y} started in pursuit at {a*b+b} miles an hour. How many hours did {y} need to catch up?',a*p
        yield 'motion',f'{x} drives {a*20} miles per hour for {b} hours. Then the car goes {p} more miles. How far was the entire trip?',a*20*b+p
        yield 'motion',f'{x} is going on a {p*a*10} mile trip. If {x} has covered {(p-2)*a*10} miles and must finish the rest in {a} hours, what speed in mph is required?',20
        yield 'motion',f'After {p*a} miles on a {p*(a+b)} mile route, {x} drives at {p} miles per hour. How many hours will it take to finish?',b
        yield 'motion',f'{x} must drive {a*(p+q)} miles in {p+q} hours. After driving {a*p} miles in the first {p} hours, how fast must {x} drive the remaining distance?',a
        yield 'motion',f'{y} wants to drive {a*p+(a+b)*q} miles in {p+q} hours. She drives at {a} mph for {p} hours. How fast in mph must she travel the rest of the way?',a+b
        yield 'motion',f'A boat travels {p*a} miles at {a} mph. The return trip is at {p} mph. What is the total time in hours?',a+p
        yield 'motion',f'How many minutes will a {p} mile trip take at {a*10} mph including a {q} minute break?' if p*6%a==0 else f'At {a*10} mph a driver takes a {q} minute break on a {a*p} mile trip. How many minutes will the entire journey take?',p*6//a+q if p*6%a==0 else p*6+q
        yield 'motion',f'A truck goes {a*b} miles at a speed of {a} mph and {p*q} miles at {p} mph. How many hours did it travel altogether?',b+q
        yield 'motion',f'We traveled {a} mph for {b} hours, stopped for {p} minutes, and then drove at {q} mph for {a} hours. How many miles were covered?',a*(b+q)
        yield 'motion',f'The lake is {a*b} miles away. We get there at {a} mph, spend {p} hours there, and come back at {b} mph. How many hours did we spend on travel and visiting?',b+p+a
        yield 'motion',f'A driver covers {speed} miles in {a} hours, including a break of {p} minutes. What is the average speed in mph for the whole trip?',12
        yield 'motion',f'{x} runs at {a*12} km per hour for {b*5} minutes and then walks {p} km. How many kilometers did {x} cover in total?',a*b+p
        yield 'work',f'Two hoses fill a tank in {a*(a+b)} minutes and {b*(a+b)} minutes respectively. How many minutes do they take working together?',a*b
        yield 'work',f'{x} alone can finish a task in {a*(a+b)} hours. {y} needs {b*(a+b)} hours to do it alone. If they work together for {a*b} hours, how many complete tasks are finished?',1
        yield 'work',f'A pipe fills a tank in {a*b} hours. A drain empties it in {a*(b+1)} hours. With both open, how many hours will it take to fill the tank?',a*b*(b+1)
        yield 'work',f'{x} can finish a job in {a*(a+b)} hours alone. Working together, {x} and {y} can do it in {a*b} hours. How many hours would {y} take alone?',b*(a+b)
        yield 'work',f'Together {x} and {y} can do a job in {a*b} hours. If {x} takes {a*(a+b)} hours alone, how many hours would {y} need by herself?',b*(a+b)
        yield 'work',f'{x} makes {a*b} {obj} every {b} hours. {y} can make {p*q} {obj} in {q} hours. How many {obj} can they make working together for {a} hours?',(a+p)*a
        yield 'work',f'A machine makes {a*b} {obj} in {b} minutes. A second machine makes {p*q} {obj} in {q} minutes. How many minutes will they need together to make {(a+p)*k} {obj}?',k
        yield 'work',f'It takes {a} workers {b*p} hours to finish a job. How many hours will it take {p} workers to finish the same job?',a*b
        yield 'work',f'{a} workers can produce {a*b*p} {obj} in {b} days. How many {obj} can {q} workers make in {k} days at the same efficiency?',p*q*k
        yield 'work',f'If {a} machines produce {a*b*p} {obj} in {b} hours, how many machines are needed for {k*p*q} {obj} in {q} hours?',k
        yield 'work',f'{a} workers take {b} hours to finish {a*b*p} toys. How many hours are needed to finish {k*p*q} toys with {q} workers?',k
        yield 'work',f'A machine processes {a*b} orders in {a} minutes. How many orders can {p} such machines process in {q} hours?',b*p*q*60
        yield 'goal',f'{x} needs {a*b+p} {obj}. {x} already has {p} and can produce {a} daily. How many more days will it take?',b
        yield 'goal',f'{x} already has {p} {obj} and makes {a} a day. It takes how many days to reach {a*b+p} {obj}?',b
        yield 'goal',f'A tank has {p} gallons of water at first. Water enters at {a+b} gallons per minute and leaks at {b} gallons per minute. How many minutes until there are {p+a*q} gallons?',q
        yield 'goal',f'A container holds {a*q+p} liters. We use {a+b} liters daily but add {b} liters each day. How many liters are left after {q} days?',p
        yield 'goal',f'A group must assemble {(a+b)*q} chairs. {x} finishes {a} per hour and {y} finishes {b} per hour. How many hours will they need together?',q
        yield 'goal',f'{x} types {a} words a minute and {y} types {b} words a minute. How many words will they type together in {q} hours?',(a+b)*q*60
        yield 'goal',f'{x} reads {a} pages per day. To finish a book of {a*b+p} pages he has already read {p} pages. How many more days does he need?',b
        yield 'goal',f'For {a} days, {x} made {b} {obj} every day. Then {x} made {p} {obj} daily for {q} days. What is the total number of {obj}?',a*b+p*q
        yield 'goal',f'{x} sold {a} {obj} every day for {b} days and then {p} per day for {q} days. How many more {obj} did {x} sell during the longer period than the shorter?' if (a*b-p*q)*(b-q)>0 else f'{x} sold {a} {obj} each day for {b} days, then {p} daily for {q} days. What is the difference in the totals?',abs(a*b-p*q)
        yield 'cycle',f'{x} exercises for {a*15} minutes in the morning and {b*15} minutes in the evening every day. How many hours does {x} exercise in {4*q} days?',(a+b)*q
        yield 'cycle',f'{x} reads {a} pages each morning and {b} pages each evening. How many pages does {x} read per week?',(a+b)*7
        yield 'cycle',f'{x} finishes {a} {obj} each morning, {b} in the afternoon and {p} at night. How many {obj} in {q} days?',(a+b+p)*q
        yield 'cycle',f'A family uses {a} liters per person every day for {b} people. How many liters of water are used in {q} weeks?',a*b*q*7
        yield 'cycle',f'A shop is open {a} hours each weekday and {b} hours each weekend day. How many hours is the shop open in {q} weeks?',(5*a+2*b)*q
        yield 'cycle',f'{x} practices {a} minutes twice every day. How many minutes does {x} practice in {q} weeks?',14*a*q
        yield 'cycle',f'{x} walks {a} miles daily except on Sundays. How many miles in {q} weeks?',6*a*q
        yield 'cycle',f'A family uses {a} boxes a month. There are {b} {obj} in each box. How many {obj} will the family use in {q} years?',a*b*q*12
        yield 'cycle',f'{x} reads {a} pages each day for a year. How many pages in that year? Assume 365 days per year.',a*365
        yield 'age',f'{x} is {a} years old. Her brother is {b} years older. How old will her brother be in {p} years?',a+b+p
        yield 'age',f'{x} is {a+b} years old. Her sister is {b} years younger. How old was her sister {min(a-1,k)} years ago?',a-min(a-1,k)
        yield 'age',f'{x} is {a} years old. {y} is {b} years older than {x}. How old will {x} be in {p} years?',a+p
        yield 'age',f'{x} is {a} years old and {y} is twice as old as {x}. What will the sum of their ages be in {p} years?',3*a+2*p
        yield 'age',f'In {p} years, {x} will be {a+p} years old. How old is {x} today?',a
        yield 'age',f'{x} was {a} years old {p} years ago. How old will {x} be in {q} years?',a+p+q
        yield 'age',f'When {x} was {a} years old, {y} was {a+b}. If {x} is now {a+p} years old, how old is {y} now?',a+p+b
        yield 'age',f'{x} is {a} years old and {y} is {a+b} years old. How many years until {y} is twice as old as {x}?' if b>a else f'{x} is {a} years old and {y} is {a+b} years old. How many years ago was {y} twice as old as {x}?',abs(b-a)
        yield 'age',f'When {x} was born, {y} was {a} years old. If {x} is now {p}, how old is {y}?',a+p
        yield 'age',f'{x} is {a} years old. In {p} years she will be as old as her sister is today. How old will her sister be in {q} years?',a+p+q
        yield 'age',f'The sum of their ages is {a+b+b}. {x} is {a} years older than {y}. How old will {y} be in {q} years?',b+q
        yield 'age',f'{x} is {a} years older than {y}. In {q} years the sum of their ages will be {2*(b+q)+a}. How old is {y} now?',b
        yield 'age',f'{x} is {k} times as old as {y}. Together they are {(k+1)*p} years old. How old will {x} be in {b} years?',k*p+b
        yield 'age',f'In {q} years, {x} will be {k} times as old as {y}. {x} is {a*(k-1)} years older than {y}. How old is {x} now?' if a>q else f'In {a-1} years, {x} will be {k} times as old as {y}. {x} is {a*(k-1)} years older than {y}. How old will {x} be then?',k*a-q if a>q else k*a
        year=2000+a
        yield 'age',f'{x} was born in {year}. How old will {x} turn in {year+p}?',p
        yield 'age',f'{x} will turn {a} in {year}. In what year was {x} born?',year-a

def test(net,trial=1):
    errors=[]
    counts=Counter()
    right=Counter()
    for i,(kind,prompt,answer) in enumerate(examples(trial)):
        assert answer >= 0,(i,prompt,answer)
        counts[kind]+=1
        net.reset()
        reply=net.reply(prompt)
        try:ok=Fraction(Decimal(reply))==answer
        except (InvalidOperation,ValueError):ok=False
        if ok:right[kind]+=1
        else:errors.append((i,kind,prompt,answer,reply))
    print('Total',sum(counts.values()),'Right',sum(right.values()),'Errors by type',counts-right)
    for err in errors[:25]:print(*err)


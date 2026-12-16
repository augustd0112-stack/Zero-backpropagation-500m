"""Synthetic development checks of the rate compiler.

Run from the checkout root with py -3.12 dialogue_v6/dev_rates6.py
or pass --model models/v6-small.npz to include all decoding circuits.
"""
import argparse
import sys
from pathlib import Path
from random import Random
from collections import Counter

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(1,str(ROOT))


def examples(n=2):
    rng=Random(209410)
    for j in range(n):
        a,b,c,d=[rng.randint(3,11) for _ in range(4)]
        tool,unit=rng.choice([('printer','stickers'),('machine','beads'),('device','rivets')])
        emit=f'The {tool} produces'
        yield 'convert',f'{emit} {a} {unit} every day. How many {unit} does it make in {b} weeks?',a*b*7
        yield 'convert',f'{emit} {a} {unit} per minute. How many does it produce in an hour?',a*60
        yield 'convert',f'In {b} minutes a cat runs at {a*60} miles per hour. How far does the cat go?',a*b
        yield 'convert',f'Sue earns ${a*2} an hour. How much can she earn in {30*b} minutes?',a*b
        yield 'convert',f'A glacier moves {a} meters per minute. How many seconds to move {a*b} meters?',b*60
        yield 'convert',f'A train covers {a*b} miles in {30*b} minutes. How many miles per hour is this?',a*2
        yield 'convert',f'Evan jogs for {a} minutes every day. How many minutes does he jog in {b} weeks?',a*7*b
        yield 'convert',f'Ben reads {a*60} minutes per week. How many hours does he read in {b} weeks?',a*b
        yield 'interval',f'{emit} {a*b} {unit} every {b} minutes. How many {unit} in {c} hours?',a*c*60
        yield 'interval',f'{emit} {a*b} {unit} every {b} days. How many {unit} can it produce in a week?',a*7
        yield 'interval',f'It takes {b} hours to prepare {a*b} orders. At that rate how many orders can I prepare in {c} hours?',a*c
        yield 'interval',f'A mill can grind {a*b} bags in {b} hours. How many hours will it take to grind {a*c} bags?',c
        yield 'interval',f'A robot can paint {a*b} doors in {b} minutes. How many doors can it paint in {c} hours?',a*c*60
        yield 'parallel',f'Ada draws {a} cards per day, Timo draws {b} cards per day. How many will they draw together in {c} days?',(a+b)*c
        yield 'parallel',f'Pia can clean the jars in {a*2} hours. Sid can finish in {a*2} hours. How long does it take them working together?',a
        yield 'parallel',f'A van drives at {a} mph. A separate van goes {b} mph in the opposite direction. How far apart are they after {c} hours?',(a+b)*c
        yield 'parallel',f'A worker earns ${a+b} a day and spends ${b} per day. How much can he save over {c} days?',a*c
        yield 'parallel',f'Vera reads {a} pages per minute and Don reads {b} pages per minute. Working together how long will it take to read {(a+b)*c} pages?',c
        yield 'legs',f'Bo runs at {a} mph for {b} hours then {c} mph for {d} hours. How far did Bo run?',a*b+c*d
        yield 'legs',f'Amal swims at {2*a} mph for {b} hours then at {2*c} mph for {b} hours. What is her average speed?',a+c
        yield 'legs',f'A robot is assigned {a*b+c} miles. It drives at {a} mph for {b} hours. How many miles are left?',c
        yield 'legs',f'Kim runs {a} miles in {b} hours and {c} miles in {d} hours. How far did she go?',a+c
        yield 'chain',f'Dev works {a} hours per day for {b} days. He earns ${c} per hour. How much will he make?',a*b*c
        yield 'chain',f'Alice earns ${a} per hour. She works {b} hours each day, {c} days each week, for {d} weeks. How much does Alice earn?',a*b*c*d
        yield 'chain',f'Lou runs {a} laps {b} times a week for {c} weeks. How many laps did she run?',a*b*c
        yield 'chain',f'Joel jogs for {a} minutes {b} times a week. How many minutes does he jog in {c} weeks?',a*b*c
        yield 'chain',f'In {a} weeks, {b} robots each produce {c} rings per week. How many rings will they produce?',a*b*c
        yield 'money',f'Alex has ${a}. Alex earns ${b} a day for {c} days. How much money does Alex have now?',a+b*c
        yield 'money',f'Kay has ${a+b*c}. She spends ${b} each day. How much money does she have left after {c} days?',a
        yield 'money',f'Krish needs ${a+b*c}, already has ${a} and earns ${b} per day. How many days must he work?',c
        yield 'money',f'A worker earns ${a} per hour for {b+1} hours. He takes a 60 minute break. How much does he earn?',a*b
        yield 'events',f'Sue walks around the track {a} times. Each lap takes {b} hours. How many minutes does she walk?',a*b*60
        yield 'events',f'I read for {a} hours and {b} minutes. How many minutes did I read in total?',a*60+b
        yield 'events',f'Each of {a} films takes {b} minutes. How long will it take to watch all the films?',a*b
        yield 'capacity',f'The class has {a*b+1} children. A van seats {a}. How many vans do they need?',b+1
        yield 'capacity',f'We have {a*b+c+1} bars. We already gave away {c} of them. Each crate holds {a}. How many crates are needed for the remaining bars?',b+1
        yield 'capacity',f'There are {a*b} children and {a*c-1} adults. A bus seats {a} people. How many buses are required?',b+c
        yield 'mean',f'A class of {a} students averages {b*2} points. Another {a} students average {c*2} points. What is the combined average?',b+c
        yield 'mean',f'I must average {a} points in my tests. What score do I need after {a-1} and {a+1}?',a
        yield 'mean',f'My first 3 test results are {a}, {a+3}, {a}. I need an average of {a+1}. What score do I need on the next test?',a+1
        yield 'fraction',f'A cyclist rides at {2*a} miles per hour for half an hour. How many miles does she cover?',a
        yield 'fraction',f'A cyclist rides at {2*a} miles per hour for {b} and a half hours. How many miles does she cover?',a*(2*b+1)
        yield 'fraction',f'A machine runs for {b}.5 hours and produces {a*2} bolts each hour. How many bolts will it produce?',a*(2*b+1)
        yield 'fraction',f'A boat travels at {2*a} mph, for {b}.5 hours. How far does it travel?',a*(2*b+1)
        yield 'fraction',f'A film is {a}.25 hours long. How many minutes is the film?',a*60+15
        yield 'frequency',f'A swimmer trains for {a*20} minutes 3 times a week. How many hours per week does she train?',a
        yield 'frequency',f'Tina walks {a} miles twice a day. How many miles does she walk in {b} days?',a*b*2
        yield 'frequency',f'Tina walks {a} miles twice a day. How many miles does she walk in a week?',a*14
        yield 'frequency',f'Ana reads {a} pages each hour, for {b} hours per day. How many pages does she read in a week?',a*b*7
        yield 'frequency',f'Cal works {a} hours each day for {b} days each week. How many hours does he work per week?',a*b
        yield 'calendar',f'{emit} {a} {unit} a day. During {b} weeks it was off for {c} days. How many {unit} did it make?',a*(7*b-c)
        yield 'calendar',f'Lee works for {a*30} minutes each day for {b} days. He earns ${c*2} per hour. How much will Lee earn?',a*b*c
        yield 'calendar',f'I paint {a} items every {b} hours. How many minutes to paint {a*c} items?',b*c*60
        yield 'calendar',f'Pam exercises {a*20} minutes 3 times a week for {b} weeks. How many hours will she exercise?',a*b
        yield 'sequence',f'Ari folded {a} cards the first day. She folds {b} more cards each day than the previous day. How many cards did she fold during the first {c} days?',c*(2*a+(c-1)*b)//2
        yield 'sequence',f'Vic made {a+b*c} toys the first week and makes {b} fewer each following week. In {c} weeks how many toys does he make in the final week?',a+b
        yield 'sequence',f'The first day Zoe sells {a+b*c} pears and sells {b} fewer each subsequent day. How many pears does she sell in total during {c} days?',c*(2*(a+b*c)-(c-1)*b)//2
        yield 'group',f'If {a} workers finish a job in {b*c} hours, how many hours would {a*c} workers take for the same job?',b
        yield 'group',f'It takes {a} painters {b*c} days to complete a job. How many painters must help to finish in {b} days?',a*c
        yield 'group',f'{a} printers can print {a*b*c} pages in {b} minutes. How many pages can {c} printers print in {d} minutes?',c*c*d
        yield 'group',f'{a} printers can print {a*b*c} pages in {b} minutes. How many minutes will {d} printers take to print {d*c*a} pages?',a
        yield 'capacity',f'The garage has {a*b+1} cars. {b} cars fit on one truck. How many trucks are needed?',a+1
        yield 'overtime',f'A job pays ${2*a} per hour for the first {b} hours and time and a half for overtime. How much did I earn working {b+c} hours?',2*a*b+3*a*c
        yield 'overtime',f'She worked {b+c} hours. Her pay is ${a} per hour and overtime after {b} hours is double time. How much did she earn?',a*b+2*a*c
        yield 'overtime',f'Cam earns ${a} an hour for the first {b} hours and ${d} per hour for overtime. How much does she earn for {b+c} hours?',a*b+d*c
        yield 'overtime',f'Her wage is ${a} per hour. She earns double time for overtime after {b+c} hours. How much will she get for {b} hours?',a*b


def run(model,n=2):
    stats=Counter()
    total=Counter()
    for k,p,ans in examples(n):
        model.reset()
        r=model.reply(p)
        total[k]+=1
        if r==str(ans):stats[k]+=1
        elif total[k]<=10:print(k,p,'=>',r,'expected',ans)
    print(sum(stats.values()),'/',sum(total.values()),stats,total)
    return stats,total


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--model',type=Path)
    parser.add_argument('--rounds',type=int,default=2)
    args=parser.parse_args()
    if args.model:
        from v5_engine import Dialogue
        network=Dialogue(args.model)
    else:
        import dev_quantities
        network=dev_quantities.make_model()
    run(network,args.rounds)


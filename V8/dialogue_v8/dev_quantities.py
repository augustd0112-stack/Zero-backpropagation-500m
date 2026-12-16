"""Standalone diagnostic for the quantity decoder. Run from project root."""
from io import BytesIO
from pathlib import Path
import sys
import json
from random import Random
import numpy as np
sys.path.insert(1, str(Path(__file__).resolve().parents[1]))
import chat_compile as cc
from chat_engine import Dialogue
import conversation
import quantities


def make_model():
    c = cc.TurnCircuit()
    t = cc.TurnToken(c)
    with c.phase('read'):
        s = conversation.scan(c,t)
    with c.phase('prepare'):
        present = [c.any(*key) for key in s.cues]
    recalled = c.alloc(48 * 16)
    initial = c.params()
    with c.phase('last'):
        g = conversation.Grammar(c, t)
        quantities.add(c, t, s, g)
        output = g.compile()
    print('Quantity parameters including output selection', c.params()-initial)
    data = c.pack(t, {str(i): v for i,v in enumerate(output)}, ticks=3)
    m = json.loads(data['meta'].tobytes())
    ages = np.array([48], dtype=np.uint8)
    weights = cc.bank(ages)
    m.update(recall=recalled[0], turns=1, threshold_parameters=c.params(),
             parameters=c.params()+weights.size)
    buf = BytesIO()
    data.update(meta=np.frombuffer(json.dumps(m).encode(),np.uint8),
                ages=ages, attention=weights, boundary=np.array(c.boundary,np.int32),
                persist=np.array([],np.int32), queries=np.array(s.cues,np.int32),
                present=np.array(present,np.int32), episode=np.array(s.words,np.int32))
    np.savez(buf, **data)
    buf.seek(0)
    return Dialogue(buf)


if __name__ == '__main__':
    model = make_model()
    cases = [
        ('I have 7 trays with 6 cups each and give away 4. How many cups remain?', '38'),
        ('Three bags of eight beads plus four extra. How many in total?', '28'),
        ('There are twenty two baskets with eight peaches each. How many altogether?', '176'),
        ('I have $50 and buy 3 pens for $4 each. How much is left?', '38'),
        ('I buy 4 books at $6 each and pay $30. How much change?', '6'),
        ('I buy 4 books for $9 each and 5 pens for $2 each. How much in total?', '46'),
        ('There are 8 teams with 5 people each. 3 leave and 2 more join. How many are left?', '39'),
        ('Ari has 27 boats. Jo has 12. How many more does Ari have than Jo?', '15'),
        ('How many apples each if 30 apples are split equally among 6 kids?', '5'),
        ('89 apples divided among 7 kids. What is the remainder?', '5'),
        ('How many vans are needed to seat 41 people at 6 per van?', '7'),
        ('If 3 pens cost $6, how much do 5 pens cost?', '10'),
        ('What is 17% of 35?', '5.95'),
        ('What is 25 percent of 42?', '10.5'),
        ('What is the final price of a $75 item with 20% off?', '60'),
        ('Increase 80 by 15 percent', '92'),
        ('What percent of 120 is 36?', '30'),
        ('36 is what percentage of 120?', '30'),
        ('What percent is 12 of 40?', '30'),
        ('What is the percentage increase from 40 to 60?', '50'),
        ('An item costs $70 with 20% off and then 8% tax. What is the final price?', '60.48'),
        ('Sam has 18 peaches. Myra has 5 fewer than Sam. How many peaches does Myra have?', '13'),
        ('Sam has 18 peaches. Myra has 5 more than Sam. How many in all?', '41'),
        ('There are 5 more red marbles than blue marbles. There are 25 in all. How many blue marbles?', '10'),
        ('The ratio of red to blue is 3:5. There are 40 beads total. How many red beads?', '15'),
        ('The ratio of cats to dogs is 3:7. There are 12 cats. How many dogs?', '28'),
        ('If 84 beads are split in the ratio of 3 to 4, how many are in the first part?', '36'),
        ('What is two thirds of 72?', '48'),
        ('What is 3/8 of 80?', '30'),
        ('I have 36 apples and give away 1/3. How many remain?', '24'),
        ('I have 36 apples and give away half. How many remain?', '18'),
        ('Bo has 24 blocks. Lea has half as many. How many do they have together?', '36'),
        ('Bo has 24 blocks. Lea has twice as many. How many do they have together?', '72'),
        ('Bo has 12 blocks. Lea has 3 times as many. How many does Lea have?', '36'),
        ('A bus travels 42 mph for 30 minutes. How far does it go?', '21'),
        ('A van travels 36 miles in 3 hours. What is its average speed?', '12'),
        ('A train travels at 50 miles per hour. How long will it take to go 250 miles?', '5'),
        ('I read 48 pages in 2 hours. How many pages can I read in 5 hours?', '120'),
        ('If I save $6 per day for 4 weeks, how much do I save?', '168'),
        ('I have 3 dozen eggs and use 7. How many eggs are left?', '29'),
        ('I buy 7 sandwiches at $5. How much will I pay?', '35'),
        ('How much do 5 pens cost if 3 pens cost $6?', '10'),
        ('A farmer gathers 64 plums, eats 4 and gives away 10. He sells the rest for $3 each. How much money does he make?', '150'),
        ('I baked 72 rolls and used 6, sold 12 and shared the remainder equally among 9 friends. How many rolls each?', '6'),
        ('There are 4 packages of 8 pens each, shared equally among 4 children. How many pens does each get?', '8'),
        ('What is the average of 4, 7, 10, 11?', '8'),
        ('I have $85 and spend $12 then earn $6 and pay $13. How much money is left?', '66'),
        ('I have 28 scarves, give 5 away, buy 12 more and lose 6. How many remain?', '29'),
        ('I buy 4 books at $6 and 7 pens at $2. What is the total cost?', '38'),
        ('I start with $80 and buy 3 books for $8 each and 4 pencils for $2 each. How much is left?', '48'),
        ('I buy 40 books for $3 each and sell them for $7 each. How much profit do I make?', '160'),
        ('Maya bought 6 scarves for $30. How much does each cost?', '5'),
        ('I have $45. How many hats can I buy if each costs $8?', '5'),
        ('A warehouse has 4 boxes of 5 packs of 6 cards. How many cards in all?', '120'),
        ('A van travels 40 mph for 3 hours and 20 mph for 2 hours. How far does it travel in total?', '160'),
        ('I have 24 bananas, sell 10 at $2 each and the rest at $3. How much money do I make?', '62'),
        ('Mila has 20 beads, gets 5 more, gives 4 away and 2 more, and buys 8. How many are left?', '27'),
        ('How much is 7 tickets at $3.05 each?', '21.35'),
        ('If a pencil costs $1.5 each and I buy 7, how much do I spend?', '10.5'),
        ('I have $25 and buy 7 pens at $1.25 each. How much is left?', '16.25'),
        ('Each pen costs 75 cents. How many dollars are 6 pens?', '4.5'),
        ('What is the area of a rectangle 8 meters long and 7 meters wide?', '56'),
        ('What is the perimeter of a square with side length 9 feet?', '36'),
        ('What is the area of a triangle with base 6 and height 5?', '15'),
        ('A box is 12 by 3 by 8. What is its volume?', '288'),
        ('I have a dozen rolls and eat 5. How many remain?', '7'),
        ('There are 60 cups. I sell 25% of them at $3 each. How much do I earn?', '45'),
        ('A coat costs $60 after a 25% discount. What is its original price?', '80'),
        ('I have $100 and spend 20% on fruit and 30% on books. How much is left?', '50'),
        ('I have $100 and spend 20% on fruit, then 30% of the rest on books. How much is left?', '56'),
        ('I buy 3 records at $12 each with 25% off. How much do I pay?', '27'),
        ('I have 80 pages and use 25%. How many remain?', '60'),
        ('The ratio of red beads to blue beads is 2:5. There are 42 beads total. How many blue beads?', '30'),
        ('What is 2 plus 3 times 4?', ''),
        ('What is 2 times 3?', ''),
        ('What is 7 times 8 minus 5?', ''),
        ('What is 9 times 8 divided by 6?', ''),
        ('I have 3 boxes with 0 beads each. How many beads in all?', '0'),
        ('What is 1/0 of 18?', ''),
        # V5 declined half of an odd integer. V6 can represent hundredths.
        ('What is half of 19?', '9.5'),
        ('What is half of 37?', '18.5'),
        ('What is 12.5% of 64?', '8'),
        ('What is 0.25% of 1200?', '3'),
        ('What is 120% of 25?', '30'),
        ('A badge costs $8. How much do 6 badges cost?', '48'),
        ('What are 3 good ideas for projects that take 2 hours each?', ''),
        ('I drove 90 miles in 3 hours. How fast was I going?', '30'),
        ('I have 20 apples and give 5 to Kim. How many does Kim have?', ''),
        ('How many more games can I play?', ''),
        ('Describe 3 things I can do each day for 7 days', ''),
        ('What is 5 % 2?', ''),
        ('What is 9 / 3?', ''),
        ('What is 23 + 56?', ''),
        ('How many books are there in 2147483647 groups of 9?', ''),
        ('I have 6.25 dollars. How much is 15 percent of that?', ''),
    ]
    # New operands test the same relations without giving any prompt
    # text or expected values to the circuit builder.
    rng = Random(238741)
    for _ in range(20):
        a,b,d,e = [rng.randrange(2,29) for _ in range(4)]
        cases.extend([
            (f'{a} crates contain {b} jars each. I give {b} away and receive {d}. How many remain?', str(a*b-b+d)),
            (f'We order {a} pens at ${b} each and {d} bags at ${e} each. How much is the total?', str(a*b+d*e)),
            (f'The ratio of silver caps to gold caps is {a}:{b}. There are {(a+b)*d} caps in total. How many gold caps?', str(b*d)),
            (f'How many more pebbles are in a jar of {a*d} than a jar of {b*d}?', str(abs(a*d-b*d))),
            (f'I save ${a} every week for {d} weeks. How much money do I save?', str(a*d)),
            (f'What is {a}% of {b*d}?', f'{a*b*d/100:.2f}'.rstrip('0').rstrip('.')),
        ])
    errors = []
    for case in cases:
        model.reset()
        actual=model.reply(case[0])
        if actual != case[1]: errors.append((case,actual))
    model.reset()
    turns=[('What is 19 + 2?', ''), ('Now double that', '42'),
           ('Subtract 3 from that', '39'), ('Divide it by three', '13'),
           ('What is 25% of that?', '3.25'),
           ('What do you think of my poem?', ''), ('Add 5', '')]
    for prompt, expected in turns:
        actual=model.reply(prompt)
        if actual != expected: errors.append(((prompt,expected),actual))
    for item in errors: print(item)
    assert not errors
    print('Passed', len(cases), 'isolated cases and', len(turns), 'turns')

"""Handwritten development problems for the money and wage circuits."""
cases=[
    ('A singer works 7 hours per day for 4 days. The studio pays $13.75 an hour. How much does she make?', '385'),
    ('The assistant earns $16 per hour and works 6 hours each day, 5 days a week for 3 weeks. How much money does he earn?', '1440'),
    ('Pia makes $13.60 an hour. She worked 2 hours and 15 minutes. How much did she earn?', '30.6'),
    ('A guide is paid $22 an hour. He worked 3.5 hours daily for 6 days. What is his total pay?', '462'),
    ('An employee works 4 hours on Sunday and 7 hours on Tuesday at $14.25 per hour. How much was she paid in all?', '156.75'),
    ('Eamon is paid $20 per hour and earns time and a half for overtime after 40 hours. What is his total pay if he worked 47 hours?', '1010'),
    ('A cleaner earns $18 an hour for the first 35 hours and 1.5 times this for overtime. She worked 41 hours. How much did she earn?', '792'),
    ('Vern works 23 hours at $14 per hour and 5 overtime hours at $21 per hour. How much did he earn?', '427'),
    ('Miles works 6 hours a day for 5 days, earning $14 per hour. He pays $7 each day for train tickets. How much is left after paying for transportation?', '385'),
    ('The office pays $17 an hour. Lex works 6 hours per day for 5 days and earns a $46 bonus. How much does Lex earn in total?', '556'),
    ('She earns $11 per hour and works 6 hours a day for 5 days a week. She spends $4 per day on lunch. How much money is left at the end of the week?', '310'),
    ('They have saved $64 and save $8 per week. How many more weeks do they need to afford a $125 telescope?', '8'),
    ('Each month $35 goes into the new account. How much money is saved in a year?', '420'),
    ('I write 4 articles a day for $5.20 each. How much do I earn in a week?', '145.6'),
    ('A bakery makes 130 loaves a day, gives away 11, keeps 4 for staff, and sells the rest for $2.40 each. How much money does it earn in 5 days?', '1380'),
    ('Nia bought 8 cartons with 15 juice boxes each. She donated 35 boxes and sold the rest for 80 cents apiece. How much money did she receive?', '68'),
    ('A gardener has 65 roses. She sold 20 for $3.25 each and the rest for $2 each. What was her total revenue?', '155'),
    ('A merchant purchased 60 scarves at $3 each. He sold 40 at $8 each and the remaining scarves for $6 each. How much profit did he make?', '260'),
    ('I bought 30 posters at $2.50 each and gave 4 away. I sold the remainder for $6 each. What was my profit?', '81'),
    ('Sara bought 24 lamps for $40 in total and sold them for $7.50 each. How much profit did she make?', '140'),
    ('A collector paid $1200 for a car, spent $230 on repairs, then sold it for $1700. How much profit did the collector make?', '270'),
    ('Dana spends $36 to buy 12 books, pays $8 for delivery and sells the books for $6 each. What is the net profit?', '28'),
    ('The bakery buys flour for $2 per bag and sells it for $5 per bag. They sell 30 bags a day for 6 days. How much profit do they make?', '540'),
    ('I purchase 2 cards for $1.25 each, 7 pencils at $0.35 each, and 3 pens for $1.05 each. What is the total cost?', '8.1'),
    ('Pens are $2.65 each and markers are $1.10 each. I get 3 pens and 4 markers. What is my total cost?', '12.35'),
    ('We bought 3 erasers for 25 cents each and 5 notebooks for $1.45 each. How much money did we spend?', '8'),
    ('I buy 9 stamps for 45 cents each. How many cents do I spend?', '405'),
    ('I buy 3 shirts at $11 each and 2 caps at $4.75 each plus $3.40 shipping. What is the total cost?', '45.9'),
    ('I order 5 containers for $6.50 each and 2 lids for $2 each, with a $4 coupon. How much do I pay?', '32.5'),
    ('I have $70. I buy 3 cards at $4.25 each and 5 stamps for 88 cents each. How much money is left?', '52.85'),
    ('Bri bought 2 roses at $3.25 each and 3 lilies at $4 each. She handed over $30. How much change did she receive?', '11.5'),
    ('A cab charges a flat fee of $4.50 plus $2.15 per mile. What is the cost of a 9 mile ride?', '23.85'),
    ('Kenny spent a total of $41 on 3 books costing $7 each and 5 identical pens. How much did each pen cost?', '4'),
    ('A custodian earns $13.50 per hour for 6 hours and $19.50 per hour for 3 hours. What is the total pay?', '139.5'),
    ('Three meals cost $22.50. How much would 8 meals cost at the same price?', '60'),
    ('Five friends split a bill of $67.50 plus a tip of $7.50 equally. How much does each pay?', '15'),
    ('A salesperson earns $825 plus a 5% commission on $3600 in sales. How much does she earn in total?', '1005'),
    ('An employee earns $16 per hour, works 5 hours a day for 4 days, and has 15% withheld in taxes. What is the take home pay?', '272'),
    ('The store gives a 20% discount on socks costing $4.25 per pair. What will 7 pairs cost after the discount?', '23.8'),
    ('The store offers 20% off, then charges 5% tax. If I buy 3 chairs priced at $45 each, how much do I pay in total?', '113.4'),
    ('A group orders a meal costing $64. They leave a 25% tip and split the bill equally among 4 people. How much does each person pay?', '20'),
    ('He buys an apartment for $120,000 and spends $12,000 on renovations. Its value increases by 20%. What is the profit?', '12000'),
    ('I have $54. Each bouquet costs $7, and I must spend $5 on a basket. How many bouquets can I buy?', '7'),
    ('I had $83 and spent $12 on groceries, $16 for transportation, and $4 on a book. How much money is left?', '51'),
    ('I need $275 for a new desk. I saved $89 and received $65 as a gift. How much more money do I need?', '121'),
    ('Sue works 7 hours and takes a 30 minute unpaid break. She earns $14 an hour. How much does she earn?', '91'),
    ('Overtime pays double after 40 hours. Ben earns $16 per hour and worked 32 hours. What was his total pay?', '512'),
    ('Kael buys 4 posters at $7.50 each with a 20% discount. He pays with $50. How much change does he receive?', '26'),
    ('Mae earns $55 a day and spends $8 each day for lunch. How much does she save over 11 days?', '517'),
    ('Sky earns $18 per hour and works 7 hours a day for 5 days each week for 2 weeks. Rent for a work van is $85 weekly. How much is left after paying the rent?', '1090'),
    ('A collector buys 22 prints at $6 each. He sells 11 at $8 each. How much did he spend on prints?', '132'),
    ('A collector buys 22 prints at $6 each. He sells 11 at $8 each. How much revenue did he earn?', '88'),
]
if __name__ == '__main__':
    from dev_quantities import make_model
    model=make_model()
    errors=[]
    for prompt,expected in cases:
        model.reset()
        actual=model.reply(prompt)
        if actual!=expected:
            errors.append((prompt,expected,actual))
    for err in errors:
        print(err)
    assert not errors
    print('Passed',len(cases),'financial quantity cases')

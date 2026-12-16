"""Constructed contrasts for the event chart only. No public test items."""
def examples(n=1):
    for i in range(n):
        a,b,c,d,e,f=4+i,7+i,3+i,6+i,8+i,2+i
        p,q=[("notebooks","erasers"),("socks","scarves"),("bolts","nails")][i%3]
        yield "basket",f"Zoe buys {a} {p} at ${b} each and {c} {q} at ${d} each. How much did she spend in total?",a*b+c*d
        yield "price join",f"Ada orders {a} {p} and {c} {q}. The {q} cost ${d} each. The {p} cost ${b} each. How much did she spend?",a*b+c*d
        yield "price join",f"The {p} cost ${b} each and the {q} cost ${d} each. Mina buys {a} {p} and {c} {q}. How much does Mina pay in all?",a*b+c*d
        yield "balance",f"Pia has ${e*a*b}. She buys {a} {p} at ${b} each and {c} {q} at ${d} each. How much money does she have left?",e*a*b-a*b-c*d
        yield "fee",f"A store charges ${b} for each pen plus ${c} for shipping. If I buy {d} pens, how much do I pay?",b*d+c
        yield "bundle",f"Ada has {a} boxes of {b} {p} and {c} packs of {d} {q}. How many items does Ada have in total?",a*b+c*d
        yield "assembly",f"There are {a} bags containing {b} packets each. Each packet contains {c} candies. How many candies are there in all?",a*b*c
        yield "ledger",f"Tara has {a} boxes of {b} {p}. She gave away {c} {p}. How many {p} does she have left?",a*b-c
        yield "wages",f"Max earns ${b} per hour. Max works {d} hours each day for {a} days. How much does Max earn?",a*b*d
        yield "double shift",f"Arlo works {a} hours at ${b} per hour and {c} hours at ${d} per hour. How much does he earn?",a*b+c*d
        yield "production",f"A mill makes {b} boards per hour for {a} hours and {d} boards per hour for {c} hours. How many boards does it make in total?",a*b+c*d
        yield "schedule",f"Jade reads {b} pages each day for {a} days a week for {c} weeks. How many pages does Jade read total?",a*b*c
        yield "distribution",f"Parker has {a} bags of {b*c} seeds. He divides the seeds equally among {c} friends. How many seeds does each friend get?",a*b
        yield "six operands",f"I buy {a} pens for ${b} each, {c} rulers for ${d} each and {e} cups for ${f} each. How much money do I spend?",a*b+c*d+e*f
        yield "difference",f"Lara has {a} boxes of {b} cards. Jules has {c} packs of {d} cards. How many more cards does Lara have than Jules?",abs(a*b-c*d)
        yield "shared rate",f"Ria studies {a} hours on Monday and {c} hours on Tuesday. She completes {d} tasks per hour. How many tasks does she complete in all?",(a+c)*d
        yield "exact ratio",f"Yun carries {a} boxes with {b*c} beads each. She splits them evenly among {c} friends. How many beads does each friend get?",a*b
        yield "capacity",f"The bakery makes {a} trays of {b} cookies. Each bag holds {c} cookies. How many full bags can they fill?",a*b//c
        yield "ceiling",f"The farm packed {b} baskets of {a} apples. Each box holds {c} apples. How many boxes are needed?",(a*b+c-1)//c
        yield "residue",f"The farmer has {a} crates of {b} plums. Each bag holds {c} plums. How many plums are left over after making full bags?",a*b%c
        yield "rate transfer",f"{a} pens sell for ${a*b}. How much would {c} pens cost?",b*c

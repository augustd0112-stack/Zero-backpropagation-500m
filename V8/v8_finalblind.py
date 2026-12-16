"""Independent elementary arithmetic problems. Run directly to check the bank."""

import re
from collections import Counter


def cases():
    for i in range(4):
        def problem(name, steps, answer, check, story):
            # Two independent wording choices yield four versions of each story.
            parts = re.split(r"\[([^|]+)\|([^\]]+)\]", story)
            assert len(parts) == 7
            prompt = parts[0] + parts[1 + i % 2] + parts[3] + parts[4 + i // 2] + parts[6]
            assert isinstance(answer, int) and answer >= 0 and check(answer), name
            return name, [prompt], str(answer), steps

        x,y,z = [(5,4,3), (16,9,6), (47,21,13), (125,54,32)][i]
        yield problem("inventory-pears", 2, x*y-z, lambda a: a+z == y*x,
            f"[A grocer has|A shop starts with] {x} baskets of {y} pears each. "
            f"After selling {z} pears, how many pears [are left|remain in stock]?")
        x,y,z = [(6,3,2), (18,8,12), (42,15,31), (115,36,79)][i]
        total_pens = x*y+z
        yield problem("inventory-pens", 2, (total_pens-z)//y, lambda a: a*y+z == total_pens,
            f"[Jo sets aside|Jo saves] {z} of her {total_pens} pens and shares the rest equally "
            f"among {y} clubs. How many pens [does each club get|go to one club]?")
        x,y,z,k = [(7,5,2,4), (12,10,4,6), (35,24,11,8), (132,56,29,17)][i]
        yield problem("inventory-tiles", 3, (x-z)*y+k, lambda a: a+z*y == x*y+k,
            f"[A studio receives|A potter buys] {x} boxes of {y} tiles each and {k} loose tiles. "
            f"If {z} full boxes are returned, [how many tiles remain|what is the remaining tile count]?")
        x,y,z = [(4,3,2), (15,6,9), (38,12,20), (114,24,65)][i]
        yield problem("inventory-muffins", 2, (x*y + z*y)//y, lambda a: a == x+z,
            f"[Kai baked|The bakery made] {x*y} muffins in the morning and {z*y} in the afternoon. "
            f"All were packed {y} per box. How many boxes [were filled|did this take]?")
        x,y,z,k = [(4,6,3,2), (13,8,8,5), (31,14,21,11), (104,36,87,21)][i]
        yield problem("inventory-kites", 3, x*y-z*k, lambda a: a+k*z == y*x,
            f"[A stall has|A vendor brings] {x} bundles of {y} kites each. "
            f"Each of {z} customers buys {k} kites. How many kites [are left|remain unsold]?")
        x,y,z = [(5,6,2), (14,9,5), (49,15,12), (131,32,25)][i]
        yield problem("inventory-soap", 2, x*y+z, lambda a: divmod(a,y) == (x,z),
            f"[A volunteer fills|A helper packs] {x} bags with {y} bars of soap each. "
            f"There are {z} bars left over. How many bars [were there at first|did they start with]?")
        x,y,z,k = [(5,4,3,2), (18,11,7,6), (43,26,19,12), (129,54,37,23)][i]
        yield problem("inventory-cards", 3, (x+y-z)*k, lambda a: a//k+z == x+y and a%k == 0,
            f"[Each of the|Each of these] {k} students starts with {x} cards, gets {y} more "
            f"and gives {z} away to visitors. How many cards [do the students have now in total|"
            f"remain with the whole group]?")
        x,y,z,k = [(6,4,1,3), (15,7,3,9), (35,13,9,22), (96,45,14,73)][i]
        yield problem("inventory-paint", 2, x*y+z-y*k, lambda a: a == (x-k)*y+z,
            f"[A warehouse holds|A store has] {x*y+z} cans of paint. It ships {y} cans to "
            f"each of {k} schools. How many cans [remain|are still in stock]?")
        x,y,z,k = [(7,3,2,2), (12,8,3,5), (31,19,7,11), (68,106,15,18)][i]
        yield problem("inventory-books", 3, (x*y-z*y)//y+k, lambda a: (a-k)*y+z*y == x*y,
            f"[A librarian removes|A teacher takes out] {z*y} damaged books from a set of {x*y}. "
            f"The rest go equally onto {y} shelves. Then {k} new books are added to each shelf. "
            f"How many books [are now on each shelf|does one shelf hold now]?")
        x,y,z,k = [(4,5,7,4), (12,9,26,19), (32,16,117,86), (112,27,615,391)][i]
        yield problem("inventory-aprons", 3, x*y-(z+k), lambda a: a+z+k == x*y,
            f"[A camp needs|A school needs] {y} aprons for each of {x} teams. It has {z} aprons "
            f"and receives {k} more. How many more aprons [must it buy|are still needed]?")

        x,y = [(2,8), (9,42), (24,115), (101,384)][i]
        yield problem("units-ribbon", 2, 100*x-y, lambda a: (a+y)/100 == x,
            f"[A spool holds|A tailor buys] {x} meters of ribbon. After {y} centimeters are cut off, "
            f"how many centimeters [remain|are left in the longer piece]?")
        x,y,z = [(1,8,5), (4,16,21), (13,28,35), (36,54,87)][i]
        yield problem("units-clock", 3, 60*x+y-z, lambda a: divmod(a+z,60) == (x,y),
            f"[A recording lasts|A video runs for] {x} hours and {y} minutes. An editor removes "
            f"a {z}-minute section. How many minutes [remain|does the edited version last]?")
        y,z = [(3,2), (11,5), (32,8), (112,11)][i]
        yield problem("units-eggs", 2, 12*y+z, lambda a: a-z == y*12,
            f"[A farmer packed|A cook bought] {y} dozen eggs plus {z} extra eggs. "
            f"How many individual eggs [were there in all|were there altogether]?")
        x,y = [(6,5), (18,9), (38,27), (146,82)][i]
        yield problem("units-wheels", 3, 2*x+3*y, lambda a: a-2*(x+y) == y,
            f"[A shed contains|A park rents out] {x} bicycles and {y} tricycles. "
            f"How many wheels [do they have in all|are on these vehicles altogether]?")
        x,y,z,k = [(5,4,3,2), (16,9,6,4), (47,21,13,8), (125,54,32,17)][i]
        yield problem("units-seats", 3, k*z*y-x, lambda a: (a+x)/(y*z) == k,
            f"[A theater has|A cinema has] {k} rooms with {z} rows of {y} seats in each room. "
            f"Only {x} seats in the entire building are empty. How many seats [are taken|are occupied]?")
        x,y,z = [(4,3,2), (11,6,4), (28,13,7), (64,31,19)][i]
        yield problem("units-socks", 3, (x+y)*2-z, lambda a: a+z == 2*x+2*y,
            f"[Lee owns|Lee has] {x} pairs of green socks and {y} pairs of gray socks. "
            f"After losing {z} individual socks, how many individual socks [remain|does Lee still have]?")
        x,y,z = [(2,7,9), (13,82,33), (45,165,192), (152,472,839)][i]
        yield problem("units-water", 3, 1000*x+y-z, lambda a: divmod(a+z,1000) == (x,y),
            f"[A tank holds|A barrel contains] {x} liters and {y} milliliters of water. "
            f"After {z} milliliters leak out, how many milliliters [remain|are left inside]?")
        x,z = [(3,2), (12,3), (47,5), (125,6)][i]
        yield problem("units-days", 2, 7*x+z, lambda a: (a-z)/7 == x,
            f"[A project lasts|A research study runs for] {x} weeks plus {z} additional days. "
            f"How many days [is that in all|does that cover altogether]?")
        x,y = [(4,5), (14,9), (42,23), (124,69)][i]
        yield problem("units-coins", 3, 25*x+10*y, lambda a: (a-10*y)/25 == x,
            f"[Sam collects|Sam counts] {x} coins worth 25 cents each and {y} coins worth 10 cents each. "
            f"How many cents [is the collection worth|do the coins add up to]?")
        x,y,z,k = [(5,4,3,2), (16,9,6,4), (47,21,13,8), (125,54,32,17)][i]
        yield problem("units-pages", 3, x*y*z+k, lambda a: (a-k)/(y*z) == x,
            f"[A printer makes|A shop prints] {x} sets of {y} booklets each. Each booklet has {z} pages. "
            f"An additional {k} test pages are printed in total. How many pages [were printed|came out altogether]?")

        x,y = [(6,2), (13,7), (37,11), (104,43)][i]
        yield problem("mixed-race", 2, x+(x-y), lambda a: a+y == 2*x,
            f"[Mia ran|Mia jogged] {x} laps. Ben ran {y} fewer laps than Mia. "
            f"How many laps [did they run together|did the two finish in all]?")
        x,y = [(5,4), (16,9), (47,21), (125,54)][i]
        yield problem("mixed-park", 2, 2*(x+y), lambda a: a == x+y+x+y,
            f"[A rectangular park is|A rectangular garden is] {x} meters long and {y} meters wide. "
            f"How many meters [is one trip around its edge|would you walk along all four sides]?")
        x,y,z,k = [(5,7,6,3), (16,12,57,34), (35,25,351,165), (105,83,938,619)][i]
        yield problem("mixed-art", 3, x*y-z-k, lambda a: (a+z+k)/y == x,
            f"[A mural has|A mosaic has] {x} rows of {y} squares. There are {z} red squares and "
            f"{k} yellow squares. The rest are blue. "
            f"How many [squares are blue|blue squares are there]?")
        x,y,z,k = [(7,3,4,6), (23,8,7,17), (89,26,16,45), (271,52,41,173)][i]
        yield problem("mixed-savings", 3, x+y*z-k, lambda a: (a+k-x)/z == y,
            f"[Ari starts with|Ari has saved] {x} dollars and then saves {y} dollars each week for "
            f"{z} weeks. After spending {k} dollars, how many dollars [remain|does Ari have left]?")
        x,y,z = [(7,4,5), (19,8,11), (45,23,19), (103,71,34)][i]
        yield problem("mixed-bus", 2, x-y+z, lambda a: a+y == x+z,
            f"[A bus carries|A bus starts with] {x} passengers. At one stop {y} get off and {z} board. "
            f"How many passengers [are aboard now|continue on the bus]?")
        x,y,z,k = [(5,6,3,2), (18,14,6,4), (45,26,13,8), (103,56,32,16)][i]
        total_pages = y*k+x
        yield problem("mixed-reading", 3, (total_pages-x)//k-z, lambda a: (a+z)*k+x == total_pages,
            f"[Nia plans to read|Nia wants to finish] a book of {total_pages} pages. She reads {x} pages "
            f"today and splits the rest equally over {k} more days. After reading {z} pages tomorrow "
            f"morning, how many more pages [must she read tomorrow|remain for tomorrow]?")
        x,y,z,k = [(5,4,3,2), (16,9,6,4), (47,21,13,8), (125,54,32,17)][i]
        yield problem("mixed-points", 3, x*y+z*k, lambda a: (a-x*y)/k == z,
            f"[A team earns|A player scores] {x} points per red flag and {z} per gold flag. "
            f"With {y} red flags and {k} gold flags, how many points [are earned|are scored in total]?")
        x,y,k = [(3,4,2), (15,7,8), (40,24,16), (134,75,39)][i]
        yield problem("mixed-distance", 3, (x+y)*2+k, lambda a: a-k == x+y+y+x,
            f"[A driver goes|A courier travels] {x} miles to a lake and another {y} miles to a farm. "
            f"After returning by the same route and driving {k} extra miles, how many miles "
            f"[has the driver covered|were traveled in all]?")
        x,y,z = [(6,4,7), (17,14,19), (53,39,46), (225,136,147)][i]
        total_votes = x+y+z
        yield problem("mixed-votes", 2, total_votes-x-y, lambda a: a+x+y == total_votes,
            f"[An election has|A contest receives] {total_votes} votes split among three choices. "
            f"The first gets {x} and the second gets {y}. How many votes [go to the third|does the last choice get]?")
        x,y,z = [(5,4,3), (16,9,6), (47,21,13), (125,54,32)][i]
        yield problem("mixed-practice", 3, x*3-y-(x+z), lambda a: (a+y+(x+z))/3 == x,
            f"[A pianist practices|A drummer practices] for an average of {x} minutes a day over "
            f"three days. The first two practice sessions lasted {y} and {x+z} minutes respectively. "
            f"How many minutes [were spent practicing on day three|did practice take on the last day]?")


if __name__ == "__main__":
    rows = list(cases())
    assert rows == list(cases())
    assert len(rows) == len({p[0] for _, p, _, _ in rows}) == 120
    families = Counter(name for name, *_ in rows)
    assert set(families.values()) == {4}
    assert Counter(n.split("-")[0] for n in families) == dict(inventory=10, units=10, mixed=10)
    assert all(len(p) == 1 and gold.isdigit() and 2 <= steps <= 4 for _, p, gold, steps in rows)
    print("Validated 120 unique, deterministic cases in 30 families.")

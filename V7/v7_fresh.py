"""Independent arithmetic stories. Each family has four deterministic instances."""

from fractions import Fraction as F
from math import ceil


def _case(name, prompt, answer, depth):
    answer = F(answer)
    if answer.denominator != 1:
        raise ValueError((name, prompt, answer))
    return name, [prompt], str(answer.numerator), depth


def cases():
    """Yield a family, one question in a list, exact answer text, and operation count."""
    for i in range(4):
        a, b, c = [(6, 8, 2), (7, 4, 5), (8, 7, 3), (5, 3, 4)][i]
        yield _case("seed_drawer",
            f"A drawer held {a} rows of 12 seed packets. Mo took out {b} packets and put {c} new ones in. How many are in the drawer now?",
            a * 12 - b + c, 3)
        yield _case("stage_seats",
            f"The hall has {a + 8} rows of {b + 8} seats. Two entire rows are closed for repairs. If {c * 4} seats in the open rows are empty, how many people are seated?",
            (a + 8 - 2) * (b + 8) - c * 4, 3)
        yield _case("trim_cord",
            f"From a cord {a} meters long, Liv cuts {b} pieces of {c * 5} centimeters each. How many centimeters are left?",
            a * 100 - b * (c * 5), 3)
        yield _case("transfer_wait",
            f"A bus leaves at 8:{b * 5:02d} a.m. and takes {a * 4} minutes to reach a ferry. The ferry sails at 9:{c * 6:02d} a.m. How many minutes does the rider wait at the dock?",
            60 + c * 6 - b * 5 - a * 4, 3)
        yield _case("tile_mix",
            f"A mosaic has {a * (b + 2)} tiles. For every {b} amber tiles there are 2 blue tiles, and no other colors are used. How many tiles are blue?",
            F(a * (b + 2), b + 2) * 2, 3)
        yield _case("oat_scoops",
            f"Each tub takes {b} and a half cups of oats. Rae fills {2 * a} tubs and has {c} cups left. How many cups did she start with?",
            (b + F(1, 2)) * (2 * a) + c, 2)
        yield _case("bike_rebate",
            f"A shop reduces a bike's original price of ${20 * a} by 15%. A coupon takes another ${b} off. What is the final price in dollars before tax?",
            20 * a - F(15, 100) * (20 * a) - b, 3)
        yield _case("saving_gap",
            f"Ori has ${a * 8}. Mei has ${b} less than Ori. How many more dollars do they need between them to buy a ${a * 20 + c} tent?",
            a * 20 + c - (a * 8 + (a * 8 - b)), 3)
        yield _case("missing_roster",
            f"After {b} students left a club and {c} joined, the club had {a * 5} students. How many students were in it before these changes?",
            a * 5 - c + b, 2)
        yield _case("plot_perimeter",
            f"A rectangular plot has area {a * (b + 1)} square meters and width {b + 1} meters. How many meters of fence are needed around it if a {c}-meter opening is left for a gate?",
            2 * (F(a * (b + 1), b + 1) + b + 1) - c, 4)

        a, b, c = [(10, 7, 3), (5, 6, 4), (7, 3, 5), (6, 8, 2)][i]
        yield _case("april_span",
            f"An exhibit opens April {20 + a} and closes at the end of May {b}. It runs every day, including both dates. For how many days is it open?",
            30 - (20 + a) + 1 + b, 3)
        yield _case("weekly_practice",
            f"For {a} weeks, Lee plans {b} practices a week, each lasting {c * 10} minutes. Lee misses exactly two practices in total. How many minutes does Lee practice?",
            (a * b - 2) * (c * 10), 3)
        yield _case("fruit_weight",
            f"A full basket weighs {a} kilograms and {b * 100} grams. The empty basket weighs {c * 50} grams. How many grams does the fruit alone weigh?",
            a * 1000 + b * 100 - c * 50, 3)
        yield _case("banner_cost",
            f"A printer charges ${b} per banner plus one setup fee of ${c + 10}. A team paid ${a * b + c + 10} for its order. How many banners did it buy?",
            F(a * b + c + 10 - (c + 10), b), 2)
        yield _case("last_score",
            f"The mean of three quiz scores was {a + 10}. The first two scores were {a + 8} and {a + b + 8}. What was the third score?",
            3 * (a + 10) - (a + 8) - (a + b + 8), 3)
        yield _case("bottle_trays",
            f"A cafe has {a * b + c} bottles. It sets {c} aside and packs the rest evenly on {b} trays. Each tray weighs 90 grams empty. How many bottles go on each tray?",
            F(a * b + c - c, b), 2)
        yield _case("library_return",
            f"Of {12 * a} borrowed books, a third came back Monday. A quarter of the books still out came back Tuesday. How many were still out after Tuesday?",
            12 * a * F(2, 3) * F(3, 4), 4)
        yield _case("relay_laps",
            f"A relay team runs {a} kilometers on a 250-meter track. The first runner covers {b} laps and the second covers {c}. How many laps must the third runner cover to finish?",
            F(a * 1000, 250) - b - c, 4)
        yield _case("photo_pages",
            f"An album holds {b} photos per page. Sam has {a * b + 1} photos. How many pages will still be blank in a new {a + c + 3}-page album if Sam fills each page before starting another?",
            a + c + 3 - ceil(F(a * b + 1, b)), 3)
        yield _case("cooking_scale",
            f"A recipe for {b * 2} rolls uses {a * 2} ounces of flour. How many ounces of flour will {b * c} rolls take at the same rate?",
            F(a * 2, b * 2) * (b * c), 2)

        a, b, c = [(7, 5, 6), (6, 8, 2), (9, 6, 7), (10, 3, 5)][i]
        yield _case("train_cars",
            f"A train starts with {a} cars carrying {b * 8} passengers each. At a stop {c * 3} passengers leave and {b + 7} board. How many passengers are now aboard?",
            a * (b * 8) - c * 3 + b + 7, 3)
        yield _case("coin_jar",
            f"A jar holds {a} quarters, twice as many dimes as quarters, and {b} nickels. What is the total value in US cents?",
            a * 25 + (2 * a) * 10 + b * 5, 6)
        yield _case("gear_rate",
            f"Every {b} turns of a crank make a small wheel turn {c + 2} times. The crank turns {a * b} times each minute. How many times does the wheel turn in 4 minutes?",
            F(a * b, b) * (c + 2) * 4, 3)
        yield _case("age_split",
            f"Now Nora is {b} years older than Cal. Their ages now add up to {2 * (a + 6) + b} years. How old will Cal be in {c} years?",
            F(2 * (a + 6) + b - b, 2) + c, 3)
        yield _case("reservoir",
            f"A tank contains {50 * a} liters. Each minute {b + 10} liters flow in and {c} liters drain out. How many liters are in it after {a + 2} minutes if it never overflows?",
            50 * a + (b + 10 - c) * (a + 2), 3)
        yield _case("kit_shortfall",
            f"Each of {a + 6} craft kits needs {b + 3} buttons. Jo has {c} bags of 5 buttons and {b} loose buttons. How many more buttons are needed?",
            (a + 6) * (b + 3) - (c * 5 + b), 4)
        yield _case("lemonade_dilution",
            f"A jug contains {a * 3} cups of lemonade, one third of which is lemon juice. After {b} more cups of pure lemon juice are added, how many cups of lemon juice does the jug contain?",
            F(a * 3, 3) + b, 2)
        yield _case("vendor_change",
            f"A customer pays with a $100 bill for {a} notebooks at ${b} each and two folders at ${c} each. How many dollars in change are due if there is no tax?",
            100 - (a * b + 2 * c), 4)
        yield _case("orchard_rows",
            f"An orchard has {a + 3} rows of {b + 5} trees. All trees in the first row and {c} trees in the second row are pears. The others are plums. How many plum trees are there?",
            (a + 3 - 1) * (b + 5) - c, 3)
        yield _case("string_quarters",
            f"A kite maker uses {b} 3/4 meters of string per kite. How many meters remain from a spool of {4 * a * (b + 1) + c} meters after making {4 * a} kites?",
            4 * a * (b + 1) + c - (b + F(3, 4)) * (4 * a), 2)

        a, b, c = [(5, 6, 4), (10, 5, 8), (6, 8, 2), (9, 3, 5)][i]
        yield _case("clock_repair",
            f"A slow clock loses {b} minutes per day. It was already {c} minutes behind when checked. How many minutes behind will it be {a} days later if left alone?",
            c + a * b, 2)
        yield _case("pair_count",
            f"At a meeting of {a + 5} people, each pair exchanges one greeting. If {b} greetings have already happened, how many remain?",
            F((a + 5) * (a + 4), 2) - b, 4)
        yield _case("milk_cartons",
            f"A bakery pours {a} liters of milk from full 250-milliliter cartons. The cartons come in boxes of {b}. How many individual cartons are left from a stock of {a + 5} full boxes?",
            (a + 5) * b - F(a * 1000, 250), 4)
        yield _case("sticker_trade",
            f"Ada and Kit each start with {a * 6} stickers. Ada gives Kit {b} stickers. Kit then gives {c} of his stickers to a neighbor. How many more stickers does Kit now have than Ada?",
            (a * 6 + b - c) - (a * 6 - b), 4)
        yield _case("sandwich_cut",
            f"A cook cuts each of {a + b} sandwiches into 4 equal triangles. After {c} triangles are eaten, how many complete servings of 3 triangles can be made?",
            ((a + b) * 4 - c) // 3, 3)
        yield _case("data_allowance",
            f"A monthly plan includes {a * 500} megabytes. Pat used {b * 100} megabytes in week one and twice that in week two. How many megabytes remain after those two weeks?",
            a * 500 - (b * 100 + 2 * b * 100), 3)
        yield _case("rigid_frame",
            f"A square photo has sides of {a + 4} centimeters. A straight border {b} centimeters wide is added on all four sides, making a larger square. What is the area of the border alone in square centimeters?",
            (a + 4 + 2 * b) ** 2 - (a + 4) ** 2, 5)
        yield _case("packed_lunch",
            f"A field trip has {a * b} children and {c} teachers. Each child gets 2 apples and each teacher gets one. The trip lasts {b} hours. How many apples are needed?",
            2 * (a * b) + c, 2)
        yield _case("rental_duration",
            f"A canoe rental costs ${a + 10} for the first hour and ${b} for each additional hour. The bill for a whole number of hours was ${a + 10 + b * c}. How many hours was the canoe rented?",
            F(a + 10 + b * c - (a + 10), b) + 1, 3)
        yield _case("festival_share",
            f"A festival sold {10 * a} tickets. Adults bought 60% of them. Children bought all the rest for ${b} each. How many dollars came from children's tickets?",
            (10 * a - 10 * a * F(60, 100)) * b, 3)

        a, b, c = [(9, 3, 4), (10, 6, 7), (7, 4, 5), (6, 8, 2)][i]
        yield _case("book_progress",
            f"On Monday, Jin read {a * 4} pages. On Tuesday, Jin read {b} more pages than on Monday. On Wednesday, Jin read {c} fewer than on Tuesday. How many pages did Jin read over those three days?",
            a * 4 + (a * 4 + b) + (a * 4 + b - c), 4)
        yield _case("walking_route",
            f"Kim walks for {b * 15} minutes at 4 kilometers per hour, then cycles for {a * 10} minutes at 12 kilometers per hour. How many kilometers does Kim travel altogether?",
            F(b * 15, 60) * 4 + F(a * 10, 60) * 12, 5)
        yield _case("delivery_week",
            f"A bakery delivers {a + 7} loaves each weekday and {b} loaves each Saturday and Sunday. How many loaves does it deliver in {c} full weeks?",
            (5 * (a + 7) + 2 * b) * c, 4)
        yield _case("odd_share",
            f"Two teams share {a * 3 + b} pencils. The larger team gets {b} extra pencils first. It then gets twice as many of the remaining pencils as the smaller team. How many pencils does the larger team get in all?",
            F(a * 3 + b - b, 1 + 2) * 2 + b, 5)
        yield _case("elevator_levels",
            f"An elevator starts on floor {a + 2}, goes down {a + b + 2} floors, then rises {b + c} floors. The ground floor is 0 and basement floors are negative. What floor does it reach?",
            a + 2 - (a + b + 2) + b + c, 2)
        yield _case("paving_strip",
            f"A rectangular path is {a} meters by {b} meters. Each square paving slab is half a meter on each side. How many slabs are needed to cover the path without gaps or overlaps?",
            F(a * b, F(1, 2) * F(1, 2)), 3)
        yield _case("concert_profit",
            f"A school concert sells {a * 10} regular tickets at ${b} each and {c * 5} student tickets at $2 each. The hall costs ${a * 9} and printing costs $15. How many dollars remain after these expenses?",
            (a * 10) * b + (c * 5) * 2 - (a * 9 + 15), 5)
        yield _case("remaining_fraction",
            f"A potter sold two fifths of a batch of mugs, then gave away {b} more mugs. There were {3 * a - b} mugs left. How many mugs were in the original batch?",
            F(3 * a - b + b, 1 - F(2, 5)), 3)
        yield _case("stack_height",
            f"One empty cup is {a + 8} centimeters tall. Each extra cup nested in the stack adds {b} centimeters. How many cups are in a stack {a + 8 + b * (c + 3)} centimeters tall?",
            F(a + 8 + b * (c + 3) - (a + 8), b) + 1, 3)
        yield _case("postage_batches",
            f"A club mails {a} batches of {b + 4} letters. Each letter needs two stamps. After using the {c + 5} stamps on hand, the club buys stamps in sheets of 10. What is the fewest number of sheets it must buy?",
            ceil(F(a * (b + 4) * 2 - (c + 5), 10)), 5)

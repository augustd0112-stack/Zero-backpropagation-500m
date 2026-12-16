"""Original elementary arithmetic stories. Each family has four fixed variants."""

import re
from collections import Counter


def _question(i, category, steps, answer, story):
    def choose(match):
        options = match[1].split("|")
        assert len(options) == 4
        return options[i]

    question, count = re.subn(r"\[([^\[\]]+)\]", choose, story)
    assert count and type(answer) is int and answer >= 0
    return category, [question], str(answer), steps


def cases():
    """Yield (family, single-message list, decimal answer, arithmetic step count)."""
    # 01
    for i, (b, n, d) in enumerate([(7, 12, 23), (9, 8, 15), (6, 18, 49), (11, 6, 24)]):
        a = b * n - d
        assert (a + d) // b == n and (a + d) % b == 0
        yield _question(i, "pantry", 2, a,
            f"A pantry [received|unpacked|was given|started the day with] {b} cartons of soup, "
            f"each containing {n} cans. [After handing out|After donating|After using|After distributing] "
            f"{d} of the cans, how many cans did the pantry have left from this shipment?")

    # 02
    for i, (b, s, k, t) in enumerate([(3, 44, 112, 7), (4, 36, 123, 9), (5, 28, 125, 11), (2, 52, 87, 8)]):
        a = b * s - k - t
        assert k + t + a == sum([s] * b)
        yield _question(i, "coach_seats", 3, a,
            f"For a [museum trip|farm visit|science fair|choir festival], {k} children and {t} adults "
            f"took {b} buses with {s} passenger seats each. Each person used one seat. "
            "[How many passenger seats went unused|How many passenger seats were empty|"
            "How many more people could have sat on the buses|How many spare passenger seats were there] in all?")

    # 03
    for i, (n, c, m) in enumerate([(8, 3, 40), (6, 2, 54), (12, 5, 48), (10, 4, 70)]):
        a = m // n * c
        assert a * n == m * c
        yield _question(i, "baking_ratio", 2, a,
            f"A recipe for {n} [rolls|muffins|scones|flatbreads] calls for {c} cups of flour. "
            f"[To make|If I bake|If I want|To prepare] {m} of the same size using this recipe, "
            "how many cups of flour will I need?")

    # 04
    for i, (n, p, k, q, cash) in enumerate([(4, 6, 3, 5, 50), (5, 7, 6, 3, 60), (3, 9, 7, 2, 50), (2, 8, 4, 4, 40)]):
        a = cash - (n * p + k * q)
        assert cash == sum([p] * n + [q] * k, a)
        yield _question(i, "cashier", 4, a,
            f"[Luz|Tia|Bea|Joy] buys {n} sketchbooks at ${p} each and {k} markers at ${q} each. "
            f"These are the final prices. She [hands the cashier|pays with|gives the clerk|hands over] "
            f"${cash}. How many dollars should she get back?")

    # 05
    for i, (r, n, waste, k) in enumerate([(3, 85, 15, 8), (4, 69, 12, 6), (5, 76, 20, 9), (6, 72, 12, 7)]):
        a = (r * n - waste) // k
        assert a * k + waste == n * r
        yield _question(i, "cord_length", 3, a,
            f"A [weaver|camper|craft teacher|costume maker] joins {r} pieces of cord, each {n} cm long. "
            f"The knots take up {waste} cm in total. The finished cord is cut into {k} equal lengths. "
            "[How many centimeters long is each piece|How many centimeters long is one section|"
            "What is the length of one section in cm|How many centimeters does each cut section measure]?")

    # 06
    for i, (n, d, used) in enumerate([(72, 3, 15), (80, 4, 22), (90, 5, 17), (84, 6, 26)]):
        a = n - n // d - used
        assert (a + used) * d == n * (d - 1)
        yield _question(i, "picnic", 3, a,
            f"Of the {n} sandwiches packed for a picnic, [one third|one quarter|one fifth|one sixth] "
            f"were eaten on the way there. The group [ate|shared and finished|then ate|finished] "
            f"{used} more at lunch. How many sandwiches were still left after lunch?")

    # 07
    for i, (kids, need, size) in enumerate([(29, 3, 12), (17, 4, 10), (35, 2, 8), (23, 5, 9)]):
        a = -(-(kids * need) // size)
        assert (a - 1) * size < kids * need <= a * size
        yield _question(i, "whole_packs", 3, a,
            f"Each of {kids} [artists|students|campers|club members] needs {need} pencils. "
            f"The shop sells pencils only in packs of {size}. Starting with none, "
            "[what is the minimum number of packs they need|"
            "how many packs must they buy at a minimum|what is the smallest number of packs that will do|"
            "what is the least number of whole packs they must buy]?")

    # 08
    for i, (x, y, g) in enumerate([(24, 15, 3), (36, 19, 4), (42, 28, 5), (17, 12, 2)]):
        a = 2 * (x + y) - g
        assert a + g == x + y + x + y
        yield _question(i, "fence_gap", 3, a,
            f"A rectangular [garden|pasture|play yard|orchard] measures {x} meters by {y} meters. "
            f"A fence will follow the entire boundary except for [a gate|an opening|an entrance|a gateway] "
            f"{g} meters wide. How many meters of fencing are needed?")

    # 09
    for i, (goal, length, m, n) in enumerate([(5, 400, 4, 5), (3, 250, 5, 4), (6, 500, 6, 3), (4, 300, 3, 8)]):
        a = goal * 1000 - (m + n) * length
        assert a + m * length + n * length == goal * 1000
        yield _question(i, "track_goal", 4, a,
            f"[Leo|Raj|Ben|Max] plans to [run|walk|jog|skate] {goal} kilometers today on a "
            f"{length}-meter track. He completes {m} laps before breakfast and {n} more after school. "
            "How many more meters does he need to cover to reach his goal?")

    # 10
    for i, (h, start, end, pause) in enumerate([(2, 45, 12, 10), (3, 35, 15, 12), (4, 20, 5, 15), (5, 50, 25, 8)]):
        a = 60 - start + end - pause
        assert 60 * h + start + pause + a == 60 * (h + 1) + end
        yield _question(i, "practice_clock", 3, a,
            f"[Violin|Piano|Soccer|Dance] practice began at {h}:{start:02d} p.m. and ended at "
            f"{h+1}:{end:02d} p.m. There was one break of {pause} minutes. "
            "[How many minutes were spent practicing|How many minutes of actual practice were there|"
            "Excluding the break, how many minutes did the group practice|How many minutes did they practice, leaving out the break]?")

    # 11
    for i, (n, extra) in enumerate([(38, 9), (46, 7), (52, 8), (68, 12)]):
        a = n + n // 2 + extra
        assert (a - extra) * 2 == n * 3
        yield _question(i, "collectors", 3, a,
            f"Ada has {n} [stamps|postcards|stickers|trading cards]. Ben has {extra} more than half as many as Ada. "
            "[How many do they own together|What is their combined total|How many are in the two collections combined|How many do the two have in all]?")

    # 12
    for i, (n, d, r, last) in enumerate([(214, 6, 22, 19), (350, 8, 31, 23), (199, 5, 29, 14), (416, 9, 37, 38)]):
        a = n - d * r - last
        assert a + last + sum([r] * d) == n
        yield _question(i, "novel", 3, a,
            f"[Zoe|Mai|Liv|Kim] read {r} pages a day for {d} days from the start of a {n}-page novel. "
            f"[The next day|On the following day|A day later|On her next reading day] she read another {last} pages. How many pages were still unread?")

    # 13
    for i, (w, e) in enumerate([(18, 32), (25, 45), (14, 19), (31, 56)]):
        a = 5*w + 2*e
        assert a == 7*w + 2*(e-w)
        yield _question(i, "weekly_sales", 3, a,
            f"A bakery sold {w} [bagels|pies|loaves|cakes] each weekday and {e} per day on weekends. "
            "[How many did it sell in one full week|What was the total sold over seven consecutive days|How many did it sell from Monday through Sunday|How many were sold during a whole week]?")

    # 14
    for i, (goal, saved, per) in enumerate([(120, 28, 9), (200, 46, 12), (175, 62, 10), (90, 31, 8)]):
        a = -((saved-goal)//per)
        assert saved + per*(a-1) < goal <= saved + per*a
        yield _question(i, "saving_goal", 3, a,
            f"A [bike|keyboard|telescope|tent] costs ${goal} in all. I have ${saved} and add ${per} every Friday starting next Friday. "
            "[How many more Friday deposits do I need|After how many deposits will I first have enough|How many Fridays must pass before I can afford it|What is the minimum number of deposits I need]?")

    # 15
    for i, (avg, x, y, z) in enumerate([(83, 79, 87, 81), (90, 86, 92, 85), (75, 78, 72, 77), (87, 90, 84, 82)]):
        a = 4*avg-x-y-z
        assert (x-avg)+(y-avg)+(z-avg)+(a-avg)==0 and a <= 100
        yield _question(i, "missing_score", 4, a,
            f"My first three [quiz|test|round|performance] scores were {x}, {y}, and {z}. All four scores count equally. "
            f"[What fourth score will give me|What score do I need next for|What must my fourth score be for|What final score will yield] an average of exactly {avg}?")

    # 16
    for i, (total, b, tare, n) in enumerate([(950, 5, 30, 8), (768, 4, 12, 9), (900, 6, 10, 7), (840, 3, 40, 12)]):
        a = (total//b-tare)//n
        assert (a*n+tare)*b == total
        yield _question(i, "packing_weight", 3, a,
            f"Together, {b} identical filled boxes weigh {total} grams. Each box weighs {tare} grams when empty. Inside each box are "
            f"{n} identical [beads|magnets|erasers|marbles] with nothing else inside. How many grams does one [bead|magnet|eraser|marble] weigh?")

    # 17
    for i, (n, each, left, used) in enumerate([(7, 9, 3, 8), (6, 13, 5, 9), (8, 16, 4, 11), (9, 7, 2, 5)]):
        a = n*each + left + used
        assert divmod(a-used, n)==(each,left)
        yield _question(i, "original_supply", 3, a,
            f"A teacher took {used} [buttons|counters|tokens|wooden shapes] from a jar for a demonstration. "
            f"From the remaining supply she gave {each} to each of {n} groups, leaving {left} in the jar. "
            "[How many were there at first|How many were in the jar before the lesson|What was the starting number in the jar|How many did the jar contain originally]?")

    # 18
    for i, (base, rate, dist, share) in enumerate([(5, 3, 9, 4), (6, 2, 12, 3), (8, 4, 10, 6), (7, 5, 7, 3)]):
        a = (base+rate*dist)//share
        assert a*share-base == rate*dist
        yield _question(i, "shared_ride", 3, a,
            f"A [shuttle|taxi|cab|minibus] charges ${base} per trip plus ${rate} per mile for the whole group. "
            f"If {share} [friends|neighbors|travelers|teammates] split the cost of a {dist}-mile ride evenly, how many dollars does each pay?")

    # 19
    for i, (n, k, p, q) in enumerate([(86, 24, 9, 4), (65, 31, 7, 5), (103, 45, 8, 3), (92, 38, 11, 6)]):
        a = (n-k)*p + k*q
        assert a + k*(p-q) == n*p
        yield _question(i, "admission", 4, a,
            f"The [zoo|aquarium|museum|theater] sold {n} tickets, of which {k} were child tickets at ${q} each. "
            f"The rest were adult tickets at ${p} each. [How many dollars came in from all tickets|What were total ticket sales in dollars|How many dollars did the ticket desk collect|How much did all the tickets cost together in dollars]?")

    # 20
    for i, (x, y, z) in enumerate([(7, 4, 9), (12, 5, 8), (9, 6, 11), (16, 3, 4)]):
        a = 2*x + 3*y + z
        assert a == 2*(x+y)+y+z
        yield _question(i, "basketball", 4, a,
            f"The [Falcons|Owls|Tigers|Sparks] scored on {x} two-point shots, {y} three-point shots and {z} one-point free throws. "
            "[How many points did those plays earn|How many points did those baskets and free throws add up to|What was the point total for these plays|How many points did the team get from these shots and free throws]?")


    # 21
    for i,(n,out,new,k) in enumerate([(65,8,7,8),(43,7,9,5),(91,9,8,6),(51,8,5,4)]):
        a=(n-out+new)//k
        assert a*k+out==n+new
        yield _question(i,"regroup",3,a,
            f"Of {n} [players|musicians|dancers|volunteers], {out} left and {new} newcomers joined. "
            f"Everyone now splits evenly into {k} [teams|bands|groups|crews]. How many people are in each?")

    # 22
    for i,(n,m,t) in enumerate([(7,4,300),(9,5,400),(6,7,320),(8,3,350)]):
        a=(t-25*n-10*m)//5
        assert 5*n+2*m+a==t//5 and t%5==0
        yield _question(i,"coin_count",5,a,
            f"A [purse|tin|wallet|jar] holds {t} cents in U.S. coins. There are {n} quarters, {m} dimes and only nickels besides those. "
            "[How many nickels are there|What is the number of nickels|How many of the coins are nickels|How many nickels does it hold]?")

    # 23
    for i,(r,n,b) in enumerate([(9,14,2),(12,18,3),(15,11,4),(8,20,5)]):
        a=r*(n-b)
        assert a+r*b==r*n
        yield _question(i,"planting",2,a,
            f"A gardener laid out {r} rows of {n} planting spots each. In each row {b} spots stayed empty. "
            f"The gardener planted one [lily|rose|tulip|daisy] in each remaining spot. How many [lilies|roses|tulips|daisies] were planted?")

    # 24
    for i,(x,y,t) in enumerate([(120,90,15),(180,140,20),(240,150,30),(200,125,25)]):
        a=x*y//(t*t)
        assert x%t==y%t==0 and a==(x//t)*(y//t)
        yield _question(i,"square_tiles",3,a,
            f"A rectangular [wall|floor|mosaic|patio] measures {x} cm by {y} cm. "
            f"How many square tiles [of side length|with sides of|with an edge length of|with each edge measuring] {t} cm will cover it without gaps, cuts or overlaps?")

    # 25
    for i,(front,rear) in enumerate([(14,23),(9,16),(32,15),(18,27)]):
        a=front+1+rear
        assert a-rear==front+1
        yield _question(i,"queue",2,a,
            f"[Ivy|Ana|Eva|Mia] is waiting in line with {front} people ahead of her and {rear} behind her. "
            "[How many people are in line altogether|Counting her as well, how many people are in line|How many people are in the entire line|How many people are waiting, including her]?")

    # 26
    for i,(n,g) in enumerate([(6,11),(9,13),(11,22),(15,26)]):
        a=n*2*2*2-g
        assert a+g==8*n
        yield _question(i,"doubling",4,a,
            f"A [game|puzzle|number challenge|math game] starts with {n} tokens. The number doubles each round. "
            f"After three rounds, {g} tokens are [removed|taken away|set aside|discarded]. How many remain in play?")

    # 27
    for i,(n,x,y,b) in enumerate([(35,18,16,6),(49,28,22,9),(40,21,19,7),(52,33,24,12)]):
        a=n-(x+y-b)
        assert a+(x-b)+(y-b)+b==n and min(x,y)>=b
        yield _question(i,"two_clubs",3,a,
            f"Among {n} [students|campers|neighbors|classmates], {x} play chess and {y} play tennis. These counts include {b} who play both. "
            "[How many play neither|How many play neither game|How many do not play either game|How many play neither chess nor tennis]?")

    # 28
    for i,(n,b) in enumerate([(21,7),(34,19),(29,11),(42,23)]):
        a=2*b+4*(n-b)
        assert a==4*n-2*b
        yield _question(i,"animal_legs",4,a,
            f"A [farm|barnyard|meadow|field] has {n} animals. There are {b} two-legged [ducks|geese|chickens|turkeys] and the rest are four-legged sheep. "
            "How many legs do all the animals have altogether?")

    # 29
    for i,(lead,v,w) in enumerate([(12,16,10),(18,15,9),(20,14,9),(15,13,10)]):
        a=lead//(v-w)
        assert a*v==lead+a*w
        yield _question(i,"catch_up",2,a,
            f"Two cyclists [ride|pedal|travel|move] in the same direction on a long straight road. The leader is {lead} km ahead and rides at {w} km per hour. "
            f"The other rides at {v} km per hour. At these steady speeds, how many hours until they [meet|are level|are side by side|draw even]?")

    # 30
    for i,(n,x,y,d) in enumerate([(42,8,6,7),(64,9,7,6),(35,12,9,5),(81,13,8,8)]):
        a=n-(x-y)*d
        assert a+x*d==n+y*d
        yield _question(i,"reading_gap",3,a,
            f"[Sam|Eli|Jon|Kai] is {n} pages behind Lina in the same book. He reads {x} pages per day and she reads {y}. "
            f"Both have hundreds of pages left. [After|In|At the end of|Once they have read for] {d} more days, how many pages behind will he be?")


    # 31
    for i,(h,m,r) in enumerate([(3,24,12),(4,44,14),(6,36,18),(5,12,16)]):
        a=(h*60-m)//r
        assert a*r+m==h*60
        yield _question(i,"battery",3,a,
            f"A fully charged [music player|portable speaker|tablet|audio player] lasts {h} hours of continuous playback. "
            f"After {m} minutes of play, how many complete {r}-minute [tracks|recordings|episodes|lessons] can it still play without recharging?")

    # 32
    for i,(price,off,fee) in enumerate([(80,25,6),(150,20,8),(90,30,7),(120,15,4)]):
        a=price-price*off//100+fee
        assert (a-fee)*100==price*(100-off)
        yield _question(i,"sale_price",4,a,
            f"A [jacket|desk|lamp|rug] normally costs ${price}. A store [takes|knocks|is taking|is knocking] {off}% off that price. "
            f"Delivery then adds ${fee}. With no other charges, how many dollars do I pay altogether?")

    # 33
    for i,(liters,lost,size) in enumerate([(5,200,300),(8,500,250),(9,600,350),(4,400,150)]):
        a=(liters*1000-lost)//size
        assert size*a+lost==liters*1000
        yield _question(i,"juice",3,a,
            f"Of {liters} liters of [apple|pear|grape|orange] juice, {lost} milliliters are used for a recipe. "
            f"The rest fills {size}-milliliter [bottles|cups|jars|glasses] exactly. How many does it fill?")

    # 34
    for i,(start,low,rise,fall) in enumerate([(12,5,11,3),(16,9,8,6),(8,10,13,4),(21,7,6,9)]):
        a=start-low+rise-fall
        assert a+low+fall==start+rise
        yield _question(i,"temperature",3,a,
            f"At [a campsite|a weather station|the harbor|a mountain cabin], the temperature was {start} degrees Celsius. "
            f"It [fell|dropped|went down|decreased] by {low} degrees, rose by {rise} degrees, then fell by {fall} degrees. What was the final temperature in degrees Celsius?")

    # 35
    for i,(final,incoming,out) in enumerate([(142,39,17),(127,48,31),(93,24,13),(186,65,28)]):
        a=final-incoming+out
        assert a-out+incoming==final and a>=out
        yield _question(i,"opening_inventory",2,a,
            f"A shop sold {out} [notebooks|backpacks|mugs|umbrellas], then received {incoming} more. "
            f"That left {final} in stock. [How many did it have before the sale|How many were there at the start|What was its opening stock in units|How many did it have to begin with]?")

    # 36
    for i,(n,b,s,r) in enumerate([(80,4,8,6),(98,5,6,4),(90,3,10,5),(112,6,12,8)]):
        a=(n-b*s)//r
        assert b*s+r*a==n
        yield _question(i,"seating",3,a,
            f"At a [luncheon|school dinner|reunion|banquet], {n} guests sat at tables. Each of {b} large tables seated {s} guests. "
            f"The rest sat {r} to a small table, with every small table full. How many small tables [did they use|were needed|were occupied|did the guests fill]?")

    # 37
    for i,(n,p,c,f) in enumerate([(44,6,2,25),(70,5,3,16),(52,7,4,31),(39,9,5,18)]):
        a=n*p-n*c-f
        assert a+f==n*(p-c)
        yield _question(i,"fair_profit",4,a,
            f"A club made and sold {n} [key rings|bracelets|bookmarks|toy boats] at ${p} each. Each cost ${c} to make, and the stall cost ${f} for the day. "
            "[How many dollars were left after these costs|What was the profit in dollars|How many dollars did the club earn after expenses|How many dollars did the club clear after both expenses]?")

    # 38
    for i,(t,d) in enumerate([(58,12),(73,15),(90,16),(107,23)]):
        a=(t-d)//2
        assert a+(a+d)==t
        yield _question(i,"smaller_collection",2,a,
            f"Two boxes contain {t} [shells|blocks|markers|pebbles] between them. The blue box has {d} more than the red one. "
            "[How many are in the red box|How many does the red box contain|What is the count in the red box|How many are in the box with fewer items]?")

    # 39
    for i,(n,t,w,pause) in enumerate([(96,4,13,3),(75,5,19,5),(108,6,21,4),(56,7,16,2)]):
        a=n//t*(w-pause)
        assert a*t==n*w-n*pause
        yield _question(i,"printer",3,a,
            f"A printer turns out {n} [pages|labels|flyers|postcards] every {t} minutes at a steady rate when running. "
            f"It [pauses|stops|is idle|rests] for {pause} minutes total during a {w}-minute period and runs the rest of the time. How many does it print in that period?")

    # 40
    for i,(up,down,n) in enumerate([(8,3,6),(7,2,8),(9,4,5),(6,1,9)]):
        a=(up-down)*(n-1)+up
        assert a==n*up-(n-1)*down
        yield _question(i,"snail_climb",4,a,
            f"A snail starts at ground level at dawn and climbs {up} cm each day on a tall [post|tree|pole|wall]. "
            f"Each night it slides down {down} cm. After {n} days of climbing, [before the next slide|just before that night's slide|before sliding that night|just as the sun sets and before it slides], how many cm above ground is it?")


    # 41
    for i,(b,n,used,k) in enumerate([(7,18,11,12),(9,16,17,10),(8,15,13,6),(11,14,19,8)]):
        a=(b*n-used)%k
        assert 0<=a<k and (b*n-used-a)%k==0
        yield _question(i,"eggs_left",3,a,
            f"A farmer collected {b} baskets with {n} eggs each. After [using|selling|donating|giving away] {used} eggs, "
            f"the farmer packed as many full cartons of {k} eggs as possible. How many eggs [were left loose|remained unpacked|did not fit in a full carton|were left outside the cartons]?")

    # 42
    for i,(t,r) in enumerate([(84,3),(90,4),(126,5),(117,2)]):
        a=t//(r+1)*r
        assert a==r*(t-a)
        yield _question(i,"shelf_ratio",3,a,
            f"Two shelves hold {t} [books|magazines|comics|binders] in all. The top shelf holds {r} times as many as the bottom shelf. "
            "[How many are on the top shelf|How many does the upper shelf hold|What is the number on the top shelf|How many are stored on the higher shelf]?")

    # 43
    for i,(first,inc,n) in enumerate([(9,3,12),(7,4,9),(14,2,15),(12,5,8)]):
        a=first+inc*(n-1)
        assert list(range(first,first+inc*n,inc))[-1]==a
        yield _question(i,"growing_rows",3,a,
            f"The first row in a [hall|theater|stadium|concert venue] has {first} seats. Every row after that has {inc} more seats than the one before it. "
            f"[How many seats are in row|How many seats does the venue have in row|What is the number of seats in row|How many people can sit in row] {n}?")

    # 44
    for i,(n,skip,wrong,p) in enumerate([(30,4,5,3),(25,2,6,4),(40,7,8,5),(50,6,9,2)]):
        a=(n-skip-wrong)*p-wrong
        assert a+(p+1)*wrong+p*skip==n*p
        yield _question(i,"quiz_rules",4,a,
            f"A [quiz|contest|test|challenge] has {n} questions. Each correct answer earns {p} points, each wrong one loses one point and blanks count zero. "
            f"I [skipped|did not answer|did not attempt|passed over] {skip} questions, got {wrong} wrong and answered the rest correctly. Starting from zero, what was my score?")

    # 45
    for i,(km,m) in enumerate([(2,50),(3,75),(4,125),(6,80)]):
        a=km*1000//m+1
        assert (a-1)*m==km*1000
        yield _question(i,"markers",3,a,
            f"A straight path is {km} kilometers long. There is [a flag|a marker|a post|a sign] at the start and one every {m} meters up to and including the end. "
            "How many [flags|markers|posts|signs] are on the path in all?")

    # 46
    for i,(n,p) in enumerate([(240,15),(180,10),(320,5),(150,12)]):
        a=n-n*p//100
        assert a*100==n*(100-p)
        yield _question(i,"attendance",3,a,
            f"Of {n} registered [singers|runners|swimmers|speakers], {p}% [were absent|did not show up|stayed home and missed the event|missed the event]. "
            "How many of those registered attended?")

    # 47
    for i,(d,n,extra) in enumerate([(7,4,9),(12,3,14),(5,6,11),(8,5,13)]):
        a=d*2*n+extra
        assert a-extra==sum([d,d]*n)
        yield _question(i,"round_trips",3,a,
            f"I live {d} miles from the [lake|pool|park|library]. I made {n} round trips by bike along that route last week. "
            f"I also cycled {extra} miles [on other errands|on a separate outing|on a different ride|on a trail ride]. How many miles did I cycle on all these trips?")

    # 48
    for i,(x,y) in enumerate([(64,28),(93,51),(74,42),(108,56)]):
        a=(x-y)//2
        assert x-a==y+a
        yield _question(i,"equalize",2,a,
            f"One basket has {x} [oranges|apples|peaches|pears] and a second has {y}. "
            "[How many must be moved|How many should I transfer|How many do I need to shift|How many pieces of fruit should go] from the first basket to the second so both have the same number?")

    # 49
    for i,(n,k,c) in enumerate([(17,4,3),(23,5,4),(26,3,5),(31,6,2)]):
        a=(n-n//k)*c
        groups,extra=divmod(n,k)
        assert a==groups*(k-1)*c+extra*c
        yield _question(i,"free_items",3,a,
            f"A shop charges ${c} per [pen|badge|patch|pin]. In each complete group of {k} items, one is free. Any leftover items cost full price. "
            f"If I [take home|choose|pick out|buy] {n} items in total, how many dollars do I pay before tax?")

    # 50
    for i,(x,y,z,s) in enumerate([(12,8,6,2),(18,12,9,3),(24,20,8,4),(30,15,10,5)]):
        a=(x//s)*(y//s)*(z//s)
        assert x%s==y%s==z%s==0 and a*s**3==x*y*z
        yield _question(i,"cube_storage",5,a,
            f"The inside of a rectangular [crate|box|container|case] is {x} cm long, {y} cm wide and {z} cm high. "
            f"How many solid cubes with edges of {s} cm will [fill it exactly|fit inside with no empty space|pack it completely|fill the entire space without gaps]?")


if __name__ == "__main__":
    rows = list(cases())
    assert rows == list(cases())
    counts = Counter(category for category, *_ in rows)
    assert len(counts) == 50 and set(counts.values()) == {4}
    assert len({messages[0] for _, messages, _, _ in rows}) == len(rows) == 200
    for _, messages, answer, steps in rows:
        assert len(messages) == 1 and messages[0].endswith("?")
        assert messages[0].count('?') == 1 and '  ' not in messages[0]
        assert not set("[]|{}").intersection(messages[0])
        assert answer.isdecimal() and 2 <= steps <= 6
    print("Passed deterministic generation, arithmetic, uniqueness, and format checks.")


"""Independent English evaluation. Start a clean session for each row."""


def cases():
    """Yield (category, chronological user turns, expected last answer)."""
    # The manually computed key is checked by substituting it back into
    # the constraints of each story. Check every row before yielding any.
    rows = []

    def math(question, answer, check):
        if type(answer) is not int or answer < 0 or not check(answer):
            raise ValueError(question)
        rows.append(("math", [question], str(answer)))

    # Inventories and changes
    math("Nadia bought 7 sheets of 12 stamps each. She used 19 stamps on invitations. How many stamps does Nadia have left?",
         65, lambda x: x + 19 == 7 * 12)
    math("A ferry had 86 passengers. At the island, 29 people got off and 17 got on. How many passengers were aboard when it left the island?",
         74, lambda x: x - 17 + 29 == 86)
    math("A gardener planted 5 rows of 18 beans. Of the beans, 14 failed to sprout. Birds ate 9 of the sprouts. How many sprouts survived?",
         67, lambda x: x + 14 + 9 == 5 * 18)
    math("A library had some folding chairs. After it lent 24 to a school and received 15 new ones, it had 63 chairs on hand. How many chairs did it start with?",
         72, lambda x: x - 24 + 15 == 63)
    math("Theo has 38 postcards. His sister has 12 more than he does. How many postcards do they have together?",
         88, lambda x: x - 38 - 12 == 38)
    math("A food pantry received 8 cartons of 15 cans and 5 cartons of 12 cans. It gave out 73 cans. How many of the donated cans remain?",
         107, lambda x: x + 73 - 5 * 12 == 8 * 15)
    math("Of the 156 notebooks on a shelf, 36 have plain pages. The rest are divided equally among 4 classes. How many notebooks does each class get?",
         30, lambda x: 4 * x + 36 == 156)
    math("In the morning, Mei sold half of her oranges. She sold another 16 in the afternoon and had 23 left. How many oranges did she bring to market?",
         78, lambda x: x % 2 == 0 and x // 2 - 16 == 23)
    math("A tank held 210 liters of water. A farmer filled 6 buckets of 8 liters each from the tank, then added 35 liters to the tank. How many liters are in it now?",
         197, lambda x: x - 35 + 6 * 8 == 210)
    math("A theater has 14 rows with 16 seats in each row. The first 3 rows are closed for repairs. If 151 people sit in the open rows, how many open seats are still empty?",
         25, lambda x: x + 151 + 3 * 16 == 14 * 16)

    # Prices, income and budgets
    math("Zara paid for 4 rolls of ribbon at 6 dollars each with a 50 dollar bill. How many dollars did she get back?",
         26, lambda x: 50 - x == 4 * 6)
    math("A stall sold 9 bowls of soup at 5 dollars each and 12 sandwiches at 7 dollars each. The ingredients cost 48 dollars in total. How many dollars were left from sales after paying for ingredients?",
         81, lambda x: x + 48 - 9 * 5 == 12 * 7)
    math("Ravi earned 14 dollars an hour for 5 hours on Friday and 3 hours on Saturday. He spent 27 dollars of his earnings. How many dollars did he keep?",
         85, lambda x: x + 27 - 14 * 3 == 14 * 5)
    math("A shop takes 25 percent off the price of an 80 dollar coat. Delivery costs another 6 dollars. How many dollars does the buyer pay in all?",
         66, lambda x: (x - 6) * 4 == 80 * 3)
    math("Four friends split the cost of a camping trip equally. Their campsite cost 84 dollars and their food cost 56 dollars. How many dollars did each friend pay?",
         35, lambda x: 4 * x - 84 == 56)
    math("Omar has 95 dollars for a bicycle that costs 215 dollars. He saves 15 dollars each week. How many weeks will it take him to afford the bicycle?",
         8, lambda x: 95 + 15 * x == 215)
    math("A group bought 3 adult tickets at 18 dollars each and 6 child tickets. The total was 108 dollars. Each child ticket cost the same. How many dollars did one child ticket cost?",
         9, lambda x: 3 * 18 + 6 * x == 108)
    math("Lin bought 30 blank cards for 2 dollars each. She painted them and sold 24 of them at 5 dollars each. How many dollars more did she receive from sales than she paid for all the blank cards?",
         60, lambda x: x + 30 * 2 == 24 * 5)
    math("A bike rental costs 8 dollars to start and 4 dollars for each hour. Jules paid 36 dollars altogether. How many hours did Jules rent the bike?",
         7, lambda x: 8 + 4 * x == 36)
    math("Dara had 2 dollars in quarters. She added 6 more quarters and then spent 75 cents. How many quarters does she have left?",
         11, lambda x: x * 25 + 75 == 200 + 6 * 25)

    # Rates, elapsed time and distance
    math("An express bus travels at 64 miles per hour for 3 hours and then at 48 miles per hour for 2 hours. How many miles does it travel?",
         288, lambda x: x - 48 * 2 == 64 * 3)
    math("An editor reads 18 pages in 6 minutes. At this pace, how many pages can she read in 25 minutes?",
         75, lambda x: 6 * x == 18 * 25)
    math("A pump pours 13 liters per minute into an empty pool while a drain lets out 4 liters per minute. How many minutes will it take to collect 108 liters?",
         12, lambda x: 13 * x == 108 + 4 * x)
    math("Elias has to walk 15 miles. He walks at 3 miles per hour for 2 hours and then at 1 mile per hour for the rest of the trip. How many hours does the whole walk take?",
         11, lambda x: 2 * 3 + (x - 2) * 1 == 15)
    math("A train leaves at 9:35 in the morning. The trip includes 45 minutes of travel, a 12 minute stop and another 38 minutes of travel. How many minutes after 11 in the morning does it arrive?",
         10, lambda x: 11 * 60 + x == 9 * 60 + 35 + 45 + 12 + 38)
    math("A printer makes 42 labels per minute. A second printer makes 28 labels per minute. If both run together for 6 minutes, how many labels do they produce?",
         420, lambda x: x - 42 * 6 == 28 * 6)
    math("Two hikers start at the same point and walk in opposite directions along a straight trail. One walks 4 kilometers per hour and the other walks 5 kilometers per hour. How many kilometers apart are they after 3 hours?",
         27, lambda x: x - 4 * 3 == 5 * 3)
    math("At a steady pace, Jo swims 10 laps in 15 minutes. How many minutes does it take Jo to swim 36 laps at that pace?",
         54, lambda x: 10 * x == 15 * 36)
    math("A delivery van gets 24 miles per gallon. It starts with 12 gallons and travels 168 miles. How many gallons are left?",
         5, lambda x: (12 - x) * 24 == 168)
    math("A radio show lasts 2 hours. It has 6 interviews lasting 14 minutes each and 4 music breaks lasting 5 minutes each. How many minutes remain for news?",
         16, lambda x: x + 6 * 14 + 4 * 5 == 2 * 60)

    # Ratios, shares and averages
    math("A bead pattern uses 3 white beads for every 5 purple beads. If the pattern uses 40 purple beads, how many beads does it use altogether?",
         64, lambda x: (x - 40) * 5 == 40 * 3)
    math("A choir has 56 singers. The ratio of altos to sopranos is 3 to 4, and every singer is in one of those two groups. How many singers are altos?",
         24, lambda x: 4 * x == (56 - x) * 3)
    math("A recipe uses 6 cups of oats for 24 bars. Priya wants 40 bars and already has 3 cups of oats. How many more cups of oats does she need?",
         7, lambda x: (x + 3) * 24 == 6 * 40)
    math("In a class of 35 students, two fifths ride the bus. Of the others, 9 walk and the rest cycle. How many students cycle?",
         12, lambda x: (35 - x - 9) * 5 == 35 * 2)
    math("A museum had 120 visitors on Friday. On Saturday it had 20 percent more visitors than on Friday. How many visitors did it have over both days?",
         264, lambda x: (x - 2 * 120) * 5 == 120)
    math("Noah and Kai shared 84 stickers. Noah received twice as many stickers as Kai. How many more stickers did Noah get than Kai?",
         28, lambda x: (84 + x) == 2 * (84 - x))
    math("The average of four quiz scores is 83. Three of the scores are 75, 89 and 81. What is the fourth score?",
         87, lambda x: x + 75 + 89 + 81 == 4 * 83)
    math("A farmer packed a third of her apples into a crate. She put half of the remaining apples into a basket and had 26 apples left on the table. How many apples did she have to begin with?",
         78, lambda x: x % 3 == 0 and x - x // 3 == 26 * 2)
    math("A paint mix contains 2 parts blue, 3 parts yellow and 1 part white. How many liters of yellow paint are needed for 42 liters of the mix?",
         21, lambda x: x * (2 + 1) == 3 * (42 - x))
    math("An orchard has 180 trees. Of these, 40 percent are apple trees. A quarter of the apple trees are newly planted. How many apple trees are older?",
         54, lambda x: 100 * 4 * x == 180 * 40 * 3)

    # Work, grouping and discrete choices
    math("Six workers each pack 9 parcels an hour. They work for 4 hours. How many parcels do they pack in total?",
         216, lambda x: divmod(x, 6 * 4) == (9, 0))
    math("Five equally fast painters can paint a hall in 12 hours. How many hours would 3 of those painters need for the same job?",
         20, lambda x: 3 * x == 5 * 12)
    math("A team must assemble 360 kits. Four workers each assemble 12 kits per hour for 5 hours. How many kits are still unfinished?",
         120, lambda x: x + 4 * 12 * 5 == 360)
    math("A bakery has an order for 146 muffins. It has already baked 32. Its oven can bake at most 24 muffins at a time. What is the minimum number of additional batches needed?",
         5, lambda x: 32 + 24 * (x - 1) < 146 <= 32 + 24 * x)
    math("A camp needs to transport 83 children and 9 counselors. Each bus holds 30 passengers. What is the fewest buses the camp can use for a single trip?",
         4, lambda x: 30 * (x - 1) < 83 + 9 <= 30 * x)
    math("A lunch includes one of 4 soups, one of 3 breads and one of 2 fruits. How many different lunches can be made?",
         24, lambda x: x == sum(1 for s in range(4) for b in range(3) for f in range(2)))
    math("Eight teams enter a tournament. Each team plays every other team exactly once. How many games are played?",
         28, lambda x: x == sum(range(8)))
    math("A florist has 63 roses and 52 daisies. Each bouquet requires 5 roses and 4 daisies. What is the greatest number of complete bouquets the florist can make?",
         12, lambda x: 5 * x <= 63 and 4 * x <= 52 and (5 * (x + 1) > 63 or 4 * (x + 1) > 52))
    math("A club needs one president and one secretary. There are 7 candidates willing to do either job. Nobody may hold both jobs. How many different assignments of the two jobs are possible?",
         42, lambda x: x == sum(i != j for i in range(7) for j in range(7)))
    math("A craft shop fills 9 jars with 16 buttons each. It repacks all the buttons into bags of 6 and gives 7 bags away. How many full bags remain?",
         17, lambda x: (x + 7) * 6 == 9 * 16)

    # Measurement and geometry
    math("A rectangular garden is 19 meters long and 11 meters wide. A gate takes up 3 meters of the boundary. How many meters of fencing are needed for the rest of the boundary?",
         57, lambda x: x + 3 == 19 + 11 + 19 + 11)
    math("A square courtyard has a perimeter of 36 meters. What is its area in square meters?",
         81, lambda x: 16 * x == 36 ** 2)
    math("A rectangular floor is 12 meters long and 8 meters wide. A rug covers 5 square meters of it. How many square meters of floor are uncovered?",
         91, lambda x: x + 5 == 12 * 8)
    math("A box is 8 centimeters long, 5 centimeters wide and 6 centimeters high on the inside. How many cubic centimeters of space are in 3 such boxes combined?",
         720, lambda x: divmod(x, 3 * 8 * 5) == (6, 0))
    math("A rectangle has an area of 96 square feet and a width of 8 feet. What is its perimeter in feet?",
         40, lambda x: (x - 2 * 8) * 8 == 2 * 96)
    math("A triangular sign has a base of 14 inches and a perpendicular height of 9 inches. How many square inches of material are needed for 4 such signs with no waste?",
         252, lambda x: 2 * x == 14 * 9 * 4)
    math("A rectangular patio is 10 meters long and 6 meters wide. Square paving stones have sides of 2 meters. How many stones exactly cover the patio without gaps?",
         15, lambda x: x * 2 * 2 == 10 * 6)
    math("A jogger completes 7 laps around a rectangular field that measures 90 meters by 60 meters. How many meters does the jogger run?",
         2100, lambda x: divmod(x, 7) == (90 + 60 + 90 + 60, 0))
    math("A rectangular photograph is 12 centimeters wide and 18 centimeters tall. A frame adds a border 2 centimeters wide on all four sides. What is the area of the photograph and frame together in square centimeters?",
         352, lambda x: x == 12 * 18 + 2 * 2 * 18 + 2 * 2 * (12 + 4))
    math("A 5 meter cord is cut into three pieces. The first is 125 centimeters long and the second is 180 centimeters long. How many centimeters long is the last piece?",
         195, lambda x: x + 125 + 180 == 5 * 100)


    def logic(prompt, key):
        instruction = "Use only the given facts. Answer yes, no, or unknown if the facts do not decide. "
        rows.append(("logic", [instruction + prompt], key))

    logic("Every cedar in the park has a tag. Tree K is a cedar in the park. Does tree K have a tag?", "yes")
    logic("Marta finished before Ken. Ken finished before Ira. Did Ira finish before Marta?", "no")
    logic("Every choir member has a badge. Tomas has a badge. Is Tomas a choir member?", "unknown")
    logic("No ceramic cups are allowed in the hall. This cup is ceramic. Is it allowed in the hall?", "no")
    logic("The key is in either the desk or the cupboard. It is not in the cupboard. Is the key in the desk?", "yes")
    logic("Both Dina and Omar are taller than Tess. Is Omar taller than Dina?", "unknown")
    logic("All the red folders are sealed. No sealed folder is empty. Is any red folder empty?", "no")
    logic("Every pilot on the crew is trained in first aid. All crew members trained in first aid carry a card. Ana is a pilot on the crew. Does Ana carry a card?", "yes")
    logic("Some books in the box are dictionaries. A green book is in the box. Is the green book a dictionary?", "unknown")
    logic("If the shop opens, the blue flag goes up. The blue flag did not go up. Did the shop open?", "no")
    logic("Luz is west of the tower. The tower is west of the river. Is Luz west of the river?", "yes")
    logic("The doors are numbered 1 through 6. Only doors with even numbers are unlocked. Is door 3 unlocked?", "no")
    logic("If the river rises, the trail closes. The trail closed. Did the river rise?", "unknown")
    logic("Exactly one of Bea and Jin is on duty. Bea is off duty. Is Jin on duty?", "yes")
    logic("Every box on the top shelf is full. Box R is not on the top shelf. Is box R full?", "unknown")
    logic("The pear is heavier than the lime. The peach weighs the same as the pear. Is the peach lighter than the lime?", "no")
    logic("Some dolls are wooden. Every wooden toy in the shop is painted. All the dolls are toys in the shop. Is at least one doll painted?", "yes")
    logic("No violinist in the band plays drums. Kim plays drums in the band. Is Kim a violinist in the band?", "no")
    logic("One of the two lamps is broken and the other works. Both lamps are white. Is the lamp on the left broken?", "unknown")
    logic("The parcel arrived after the letter but before the flowers. Did the letter arrive before the flowers?", "yes")

    def memory(key, *turns):
        rows.append(("memory", list(turns), key))

    memory("Lena", "My name is Lena.", "What is my name?")
    memory("Pip", "My rabbit is called Pip.", "My neighbor has a dog called Max.", "What is my rabbit's name?")
    memory("green", "I picked a yellow scarf.", "I changed my mind and chose a green scarf instead.", "What color did I finally choose?")
    memory("Friday", "Let's meet on Tuesday.", "Move our meeting to Friday.", "Which day are we meeting now?")
    memory("Oslo", "I grew up in Oslo and now live in Rome.", "Where did I grow up?")
    memory("17", "Remember that my locker number is 17.", "My desk number is 42.", "Which number is on my locker?")
    memory("mango", "I packed a mango, a pear and an apple, in that order.", "Which fruit did I pack first?")
    memory("chess", "Nora likes chess and Ivan likes tennis.", "Whose hobby is tennis?", "What game does Nora like?")
    memory("violet", "Please remember the word violet.", "What is two plus three?", "What word did I ask you to remember?")
    memory("Leah", "I share a studio with Leah.", "She paints landscapes.", "Who paints landscapes?")
    memory("piano", "My brother plays the flute. I play the piano.", "Which instrument do I play?")
    memory("August", "The trip was planned for August.", "We postponed it until October.", "What month was originally planned?")
    memory("Paris", "What is the capital of Italy?", "And what is the capital of France?")
    memory("cold", "Give me the opposite of tall.", "Now do the same for hot.")
    memory("mice", "What is the plural of child?", "How about mouse?")
    memory("12", "I have 9 marbles.", "My cousin gave me 3 more.", "How many marbles do I have now?")
    memory("south", "I am facing north.", "I turn around to face the opposite direction.", "Which direction am I facing now?")
    memory("river", "The first clue is cloud.", "The second clue is river.", "The third clue is stone.", "What was the second clue?")
    memory("tea", "I prefer tea to coffee.", "My friend prefers coffee.", "Which drink do I prefer?")
    memory("Basil", "My two cats are Basil and Pepper.", "Pepper is asleep and the other cat is awake.", "Which cat is awake?")

    def language(prompt, key):
        rows.append(("language", [prompt], key))

    language("Write the plural of goose.", "geese")
    language("What is the singular form of knives?", "knife")
    language("Give the simple past tense of swim.", "swam")
    language("Complete the sentence with the correct form of be. The puppies ___ hungry right now.", "are")
    language("Which word is the adjective in 'The narrow bridge shook'?", "narrow")
    language("Identify the adverb in 'Ava quietly closed the gate.'", "quietly")
    language("Which word is the verb in 'The owls hunt at night'?", "hunt")
    language("What is the subject noun in 'The kitten chased a leaf'?", "kitten")
    language("Write the opposite of asleep.", "awake")
    language("Which word means the same as tiny, small or loud?", "small")
    language("Which word rhymes with train, rain or tree?", "rain")
    language("Correct the spelling of 'recieve'.", "receive")
    language("Write the contraction of cannot.", "can't")
    language("Expand the contraction 'they're'.", "they are")
    language("Which comes first alphabetically, blanket, blade or bloom?", "blade")
    language("What is the last letter of the word bicycle?", "e")
    language("How many times does the letter r appear in the word mirror?", "3")
    language("Write the word drawer backwards.", "reward")
    language("Join sun and flower into one word.", "sunflower")
    language("Fill the blank with a or an. I saw ___ owl.", "an")

    yield from rows

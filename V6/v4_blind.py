"""Fixed English holdout. Depth estimates the number of reasoning steps."""


def cases():
    def group(label, *rows):
        for depth, key, *turns in rows:
            yield label, turns, str(key), depth

    yield from group("household",
        (3, 19, "Our linen closet held 27 clean towels. I took 4 out for each of three bathrooms and put 4 freshly washed ones in the closet. How many clean towels are in the closet now?"),
        (3, 34, "I baked five trays of 9 rolls apiece. Two stuck to each tray and I ate one of the loose ones. How many loose rolls remain?"),
        (2, 7, "I have 46 buttons. Each shirt takes six buttons. How many whole shirts can I finish?"),
        (3, 16, "The pantry had two dozen cans. I used a quarter of them, then donated two more. How many cans stayed in the pantry?"),
        (3, 13, "My cat eats 2 scoops a day. I had 31 scoops of food and fed her for 6 days, then spilled 6 scoops. How many scoops are left?"),
        (3, 42, "I cut 3 equal strips from a 150 cm ribbon after trimming 24 cm off one end. How many cm long is each strip?"),
        (2, 21, "I want 8 matching pairs of socks plus 5 singles for crafts. How many individual socks is that?"),
        (3, 6, "A stack of 41 plates needs packing. I set 5 plates aside for lunch. Each box fits 7 plates. What's the fewest boxes for the rest?"),
        (3, 17, "There are 6 hooks in each of four closets. I hang one coat per hook and leave 7 hooks empty in total. How many coats did I hang?"),
        (3, 9, "The pot held 36 cups of soup. Lunch used half, and dinner used half of what was left. How many cups remain?"),
        (3, 62, "One drawer holds 17 pencils and the second holds twice as many. I add 11 to the first drawer. How many pencils are in both drawers together?"),
        (2, 11, "I packed 72 crackers evenly into 8 bags. If I add 2 more crackers to each bag, how many crackers will each bag have?"),
    )
    yield from group("rates",
        (2, 35, "Four scarves need 20 balls of yarn. At that rate how many balls do seven scarves need?"),
        (3, 24, "A tap fills 6 liters per minute and a leak lets 2 liters out per minute. Starting empty, how many liters collect in 6 minutes?"),
        (2, 18, "One batch makes 12 muffins. How many muffins will a batch and a half make?"),
        (3, 60, "A printer makes 15 labels in 3 minutes. It runs at that pace for 8 minutes, pauses, then runs for 4 more minutes. How many labels did it print?"),
        (2, 8, "My paint covers 27 square feet per can. How many full cans do I need to buy to cover 194 square feet?"),
        (3, 28, "I walk 3 km each weekday and 6.5 km each weekend day. How many km do I walk in a seven-day week?"),
        (2, 75, "A model train travels 25 cm in 4 seconds. How many cm will it travel at that speed in 12 seconds?"),
        (2, 12, "Two identical pumps together fill a pool in 6 hours. How many hours would one of them need on its own at the same steady rate?"),
        (3, 32, "I sew 7 patches an hour for 2 hours, then 6 patches an hour for 3 hours. How many patches do I sew altogether?"),
        (2, 16, "A recipe needs 10 cups of water for 25 servings. How many cups would I use for 40 servings?"),
        (3, 45, "Three workers each sort 5 envelopes per minute. How many envelopes can they sort together in 3 minutes?"),
        (3, 7, "My battery started at 89 percent. It loses 8 percentage points every hour. After how many hours will it reach 33 percent?"),
    )
    yield from group("money",
        (3, 14, "I paid with a 50 dollar bill for three 12 dollar tickets. How many dollars in change did I get?"),
        (3, 36, "A lamp costs 48 dollars before a 25 percent discount. What's the sale price in dollars?"),
        (3, 23, "Three friends split a 60 dollar meal and a 9 dollar tip equally. How many dollars does each pay?"),
        (3, 85, "I have 2 quarters worth 25 cents each, 3 dimes worth 10 cents each and one nickel worth 5 cents. What's my total in cents?"),
        (3, 8, "I had 65 dollars saved toward a 121 dollar bike. I save 7 more dollars a week. How many weeks until I can afford it?"),
        (1, 11, "My movie ticket was 9 dollars. I also bought snacks and spent 20 dollars in all. How many dollars went to snacks?"),
        (3, 27, "A shop charges 6 dollars a notebook with 3 dollars off the whole order. What do five notebooks cost in dollars?"),
        (3, 44, "I sold 8 handmade cards for 7 dollars each. Supplies cost 12 dollars total. What's my profit in dollars?"),
        (3, 18, "I bought two packs of pens at 125 cents each. I paid 268 cents including tax. How many cents was the tax?"),
        (3, 5, "I can spend 41 dollars. After a 6 dollar entry fee, how many rides at 7 dollars each can I afford?"),
        (1, 90, "A jacket was marked down by 15 dollars to 75 dollars. What was its original price in dollars?"),
        (3, 4, "A dozen pears cost 12 dollars, or I can buy bags of six for 4 dollars each. How many dollars do I save on twelve pears by buying bags?"),
    )
    yield from group("clock",
        (2, 35, "I started reading at 8:47 in the morning and stopped at 9:22 that morning. How many minutes did I read?"),
        (3, "14:15", "The bus leaves at 13:35 and takes 28 minutes. I then walk 12 minutes. What time do I arrive in HH:MM?"),
        (2, "06:48", "I need to leave at 07:20 and want 32 minutes to get ready. What time should my alarm go off in HH:MM?"),
        (3, 65, "Practice ran from 4:10 pm to 5:30 pm with a 15 minute break. How many minutes did we actually practice?"),
        (2, 25, "My download began at 11:52 pm and ended at 12:17 am the next day. How many minutes did it take?"),
        (3, "17:50", "A concert scheduled for 16:30 starts 20 minutes late and lasts one hour. When does it finish in HH:MM?"),
        (3, 12, "My watch is 7 minutes fast and shows 3:15 pm. How many minutes until the real time reaches 3:20 pm?"),
        (3, "10:05", "The cake needs 45 minutes in the oven and 20 minutes to cool. When should I put it in to finish cooling at 11:10? Use HH:MM."),
        (3, 18, "A shuttle leaves every 25 minutes starting at 8:00 am. I get there at 8:32 am. How many minutes until the next one?"),
        (2, 135, "I sleep for two and a quarter hours. How many minutes is that?"),
        (3, "12:40", "The timer had 50 minutes left at 12:05. At 12:10 I shortened it by 15 minutes. When will it ring in HH:MM?"),
        (3, 6, "I have half an hour before class. Each puzzle takes 4 minutes and I want to save 6 minutes to walk there. How many puzzles can I finish?"),
    )
    yield from group("calendar",
        (2, "Thursday", "Today is Tuesday. Which day of the week is nine days from today?"),
        (2, "Sunday", "If tomorrow is Wednesday, what day of the week was it two days ago?"),
        (3, "Wednesday", "The first of the month is a Friday. What weekday is the 13th of that month?"),
        (2, 4, "We spent Monday, Tuesday and Wednesday nights at camp, then one night at a motel. How many nights were we away?"),
        (1, "Saturday", "My lesson is always two days after Thursday. Which day is my lesson?"),
        (2, "June", "The club meets every other month. It met in February and will meet twice more. In which month is the last meeting?"),
        (3, 11, "The first watering is on May 2. I water every third day after that. What day number in May is the fourth watering?"),
        (3, "Monday", "I'm leaving on a Wednesday and coming back 12 days later. What day of the week will I return?"),
        (2, 8, "The hall is closed from July 14 through July 21, including both dates. For how many days is it closed?"),
        (3, "Tuesday", "A parcel takes three business days after Friday to arrive. Only Monday through Friday count. There are no holidays. What day does it arrive if it comes one business day early?"),
        (2, "August", "We're in November. Which month was three months ago?"),
        (3, 5, "A 30 day month begins on a Sunday. How many Mondays does it contain?"),
    )
    yield from group("ordering",
        (2, "Kit", "Kit crossed the line before Opal. Bram finished after Opal. Who came first of the three?"),
        (3, "June", "A line goes from front to back as Saul, June, Paco, Isla. Saul moves to the back. Who is at the front now?"),
        (1, 6, "Five runners finished ahead of me and eight behind me. No ties. What was my finishing position as a number?"),
        (3, "green", "From left to right I see a green, a gold and a blue cup. I swap the first two and then the last two. Which color ends up on the far right?"),
        (2, "pepper", "I add pepper after garlic but before lime. Which ingredient goes in second among these three?"),
        (3, "Dina", "Dina sits immediately to the right of Elio. Mo sits immediately to the right of Dina. Who is between Elio and Mo?"),
        (3, 12, "I'm fourth from the front and ninth from the back of one line. How many people are in it?"),
        (3, "violin", "The drums play after the flute. The flute plays after the violin. The horn plays before the violin. Which instrument plays second?"),
        (2, "Pia", "Pia was third in a race. She passed the runner in second place just before the finish. Nobody passed anyone after that. Who finished second?"),
        (3, "oak", "From top to bottom the labels read ash, elm, oak, fir. I remove elm. Which label is second from the top now?"),
        (3, "Ravi", "Four people arrived separately. Bess was last. Hal came before Ravi, and Uma came before Hal. Who came third?"),
        (3, 7, "There are 18 lockers in a row numbered 1 to 18. How many lockers are strictly between lockers 4 and 12?"),
    )
    yield from group("comparison",
        (2, "Noel", "Tess is taller than Noel but shorter than Arlo. Who is shortest?"),
        (3, 9, "Cleo has 23 glass beads. Yan has 7 fewer than Cleo. Sam has 2 fewer than Yan. How many more beads does Cleo have than Sam?"),
        (2, "cedar", "The pine plank is lighter than the cedar plank and heavier than the birch plank. Which wood is the heaviest of these three planks?"),
        (3, "west", "The east trail is 900 meters. The west trail is 80 meters shorter. The north trail is 850 meters. Which trail is shortest? Reply with its direction."),
        (1, 15, "I'm 11 and my brother is 4 years older. How old is he now?"),
        (3, "Luz", "Luz scored 6 points twice. Reid scored 11 points once. Who scored more in total?"),
        (3, "equal", "Jae has 18 tokens, and Mira has 10. Jae gives Mira 4. Who now has more tokens? Say equal for a tie."),
        (2, "river", "The lake is deeper than the pond. The river is deeper than the lake. Which of the three is deepest?"),
        (3, 8, "One basket has 45 peaches and another has 29. How many peaches must I move from the fuller one to the other to make them even?"),
        (3, "C", "Route A takes 23 minutes, B takes 19, and C takes 21. A detour adds 5 minutes to B alone. Which route is fastest now? Give its letter."),
        (3, "paper", "My paper kite flew higher than my silk kite. My nylon kite flew lower than the silk one. Which kite flew highest? Name the material."),
        (3, 14, "A small box weighs 6 kg. A large box weighs three times that plus 2 kg. How many kg heavier is the large one?"),
    )
    yield from group("family",
        (2, "aunt", "My mother's younger sister runs a bakery. What is her family relationship to me?"),
        (2, "grandson", "Nora has a daughter called Bea. Bea has a son called Felix. What is Felix to Nora?"),
        (2, "cousin", "Mason's father and Ivy's mother are siblings. What is Ivy to Mason? Give the ordinary one-word relationship."),
        (2, "niece", "I'm visiting my brother's daughter. What is she to me?"),
        (2, "grandfather", "Lio is the father of Amy's dad. What is Lio to Amy?"),
        (1, 3, "I'm one of four children in my family. We all share the same parents. How many siblings do I have?"),
        (2, "uncle", "The man in this photo is my dad's only brother. Who is he to me?"),
        (2, "nephew", "Owen is the son of Kira's sister. How is Owen related to Kira?"),
        (3, "mother", "I'm an only child. My father's only child has a daughter, Nell. I'm a woman. What am I to Nell?"),
        (3, 5, "A family has three daughters. All three share the same two brothers. There are no other children. How many children are there?"),
        (3, "granddaughter", "Selma's son is the father of a girl named Alix. How is Alix related to Selma?"),
        (2, "brother", "My parents have two sons, Luis and me. What is Luis to me?"),
    )
    yield from group("tracking",
        (2, "drawer", "I take a pouch out of the closet, tuck my pass inside the pouch and drop the pouch into a desk drawer. Where is the pass now? Answer drawer or closet."),
        (3, "Wes", "Mia hands her sketchbook to Wes. Wes hands his pencil to Anu. Anu gives the pencil to Mia. Who is holding the sketchbook?"),
        (3, "sink", "I took the mug from the shelf to the desk. Later I carried it to the sink and returned to the desk empty-handed. Where is the mug?"),
        (3, "blue", "A coin is under the red cup. I slide the coin under the blue cup and swap the positions of two empty cups, red and white. Which color cup covers the coin?"),
        (4, "Eli", "Eli lends his scarf to Liv. Liv passes it to Tao. Tao gives it back to Eli. Liv keeps Tao's gloves. Who has the scarf now?"),
        (1, 2, "I carry 5 oranges into the kitchen, leave 2 there and take the rest outside. How many oranges did I leave in the kitchen?"),
        (3, "attic", "All the letters are in a tin in the garage. I leave the full tin in the attic, then go to the porch. In which room are the letters now?"),
        (3, "A", "Bin A has the gears, bin B has the clips. I exchange the contents of A and B and then empty B. Which bin still holds the clips? Give its letter."),
        (4, "Lena", "Lena gives Bo the red badge and keeps the yellow one. Bo trades the red badge to Kai for a pin. Kai gives the red badge to Lena. Who now holds both badges?"),
        (1, "open", "The kitchen window starts closed. I open it, close the bedroom window, and lock the front door. Is the kitchen window open or closed?"),
        (3, "bench", "I left a jacket on the bench with my bus card in a pocket. I moved the card to my wallet and went home. Where did I leave the jacket?"),
        (4, "orange", "My orange folder holds a map and my gray one holds a bill. I swap their contents and mail the map. Which color folder still has the bill?"),
    )
    yield from group("spatial",
        (3, "east", "Facing west, I turn left twice. Which compass direction am I facing?"),
        (3, 3, "I walk 8 blocks north and 5 blocks back south. How many blocks from where I started am I?"),
        (2, "south", "The well is north of the barn. In what direction is the barn from the well?"),
        (3, "west", "A bakery sits directly west of a park. The park sits directly west of a school. Which direction is the bakery from the school?"),
        (3, "north", "I face east, turn right, then make a half turn. Which way am I facing now?"),
        (4, 4, "I move four squares up, three right, then three left. How many squares above the starting square am I?"),
        (3, "right", "Facing the same way as me, Jo stands to my left. I turn around in place. Which side of me is Jo on now, left or right?"),
        (3, "below", "The blue shelf is above the white shelf. The white shelf is above the black shelf. Is the black shelf above or below the blue shelf?"),
        (3, 5, "At the corner I walk three meters east and four meters north. How many meters is the straight-line distance back to the corner?"),
        (4, "south", "I walk 2 steps east, 6 south, 2 west, then 1 north. Which compass direction am I from my starting point?"),
        (3, "inside", "A marble is inside a box and that box is inside a suitcase. Is the marble inside or outside the suitcase?"),
        (3, 6, "I'm on floor 7. I ride the elevator down 4 floors and up 3. Which floor do I reach?"),
    )
    yield from group("reference",
        (2, "Fern", "Our two rabbits are Fern and Milo.", "The first one loves hiding under the couch. Which rabbit is that?"),
        (3, "violet", "Zara brought a violet umbrella. Nina brought a green umbrella.", "Nina borrowed Zara's when hers broke.", "What color was the umbrella Nina borrowed?"),
        (3, 13, "I put 16 stickers on a page and 5 on my water bottle.", "Three of the ones on the page peeled off.", "How many are still on the page?"),
        (2, "train", "I'm deciding between the bus and the train.", "I'll take the latter. What will I ride?"),
        (3, "Rosa", "Rosa fixed the bicycle. Hugo fixed the radio.", "The person who worked on the bicycle also checked the tires.", "Who checked the tires?"),
        (3, 14, "The small jar holds 7 shells. The tall jar holds twice as many.", "I'm going to empty the taller one into a bag.", "How many shells will go into the bag?"),
        (3, "kitchen", "The broom is in the hall. The mop is in the kitchen.", "The dustpan is in the same room as the mop.", "Which room is the dustpan in?"),
        (3, "piano", "My Monday lesson is piano and my Friday lesson is flute.", "I missed the earlier lesson this week.", "Which instrument was that lesson for?"),
        (3, "blue", "At the market I picked out a blue bowl, a pink one and a tan one, in that order.", "I kept only the first and last.", "Which color did I keep besides tan?"),
        (3, 27, "Order A needs 9 chairs and order B needs 15.", "Please triple the smaller order only.", "How many chairs does the changed order need now?"),
        (3, "Gus", "Gus drew a castle. Fran drew a boat.", "The castle drawing won a prize.", "What's the name of the artist who won?"),
        (3, "copper", "The long cord is silver. The short cord is copper.", "I used the shorter of the two for my project.", "What color cord did I use?"),
    )
    yield from group("correction",
        (3, 32, "I thought I packed four boxes of 6 apples each.", "Actually each of those boxes had 8 apples.", "How many apples did I pack?"),
        (2, "Thursday", "The rehearsal is on Tuesday.", "Sorry, it got moved two days later.", "What day is rehearsal now?"),
        (3, "Cora", "I told you Finn was feeding my fish.", "Turns out Cora's doing it. Finn is watering the plants.", "Who's feeding my fish?"),
        (3, 12, "I started with 19 stamps and mailed 4 letters using a stamp each.", "Wait, it was 7 letters altogether.", "How many stamps do I have left?"),
        (3, "09:35", "The train arrives at 09:50.", "I read the wrong line. It arrives 15 minutes earlier than that.", "What's the corrected time in HH:MM?"),
        (4, 22, "I bought 3 bowls at 5 dollars each and one tray for 6 dollars.", "I misread the tray price. It cost 7 dollars.", "How many dollars was the total?"),
        (3, "silver", "The team shirts will be black with gold lettering.", "Change the lettering to white.", "One last change, use silver for the lettering instead. What color is the lettering now?"),
        (3, 6, "My notebook has 40 pages and I've used 28 of them.", "I forgot the six pages I used today. Add those to the used count.", "How many pages are still blank?"),
        (3, "south", "The picnic is by the north gate.", "Correction, we're meeting at the south gate. Parking is still at the north gate.", "Which gate is the picnic by? Give the direction only."),
        (4, 18, "I need 2 meters of fabric for each of 7 costumes.", "Make that 9 costumes.", "The fabric per costume stays the same. How many meters do I need?"),
        (3, "Leo", "Leo and Ava are both coming to lunch.", "Ava just canceled. Pat will join by video only.", "Who's still coming in person?"),
        (4, 10, "We have 8 guests and 2 hosts coming to dinner.", "Two guests canceled.", "Now two more guests have joined. Including the hosts, how many people are coming?"),
    )
    yield from group("logic",
        (2, "yes", "Every box in the loft is labeled. The blue box is in the loft. Is the blue box labeled? Answer yes or no."),
        (2, "unknown", "Some members of a band can read music. Morgan is a member. Can Morgan read music? Answer yes, no or unknown based only on this information."),
        (3, "no", "Only registered runners get a number. Dax never registered. Can Dax get a number under this rule? Say yes or no."),
        (3, "pear", "One basket holds exactly one of an apple, a pear or a plum. It has neither an apple nor a plum. What fruit is in it?"),
        (3, "yes", "All wugs are plins. All plins are soft. Must every wug be soft? Answer yes or no."),
        (3, "no", "No red tile is round. The tile in my hand is round. Could it be red? Answer yes or no."),
        (3, "Ben", "Exactly one of Ada, Ben and Cam is awake. Ada is asleep. If Cam were awake, Ada would be awake too. Who is awake?"),
        (3, "unknown", "If the fountain runs, the stones get wet. The stones are wet. Is the fountain necessarily running, necessarily off or unknown? Reply running, off or unknown."),
        (3, 8, "Every one of 19 children chose at least one of art or music. Twelve chose art and fifteen chose music. How many chose both?"),
        (3, "blue", "One card is red on both sides and the other is blue on both sides. I put the red card away. Which color is on the hidden side of the remaining card?"),
        (3, "yes", "Either the fan or the lamp is on, possibly both. The lamp is off. Is the fan on? Reply yes or no."),
        (3, 3, "A bag contains only green and yellow beads, with ten of each. How many beads must I take without looking to guarantee at least two of one color?"),
    )
    yield from group("conditions",
        (3, "no", "A package qualifies for free delivery if and only if it weighs under 5 kg and costs at least 30 dollars. Mine is 5 kg and costs 42 dollars. Does it qualify? Say yes or no."),
        (3, "inside", "Our picnic plan is inside if it rains or if it's too windy, outside otherwise. It's dry but too windy. Where do we eat, inside or outside?"),
        (3, 6, "A class awards 2 stars per finished task, with a daily maximum of 6 stars. I finish five tasks today. How many stars do I earn?"),
        (3, "B", "A parcel measures 12 cm by 8 cm. Flat tray A is 11 by 8, B is 12 by 9 and C is 14 by 7, all in cm. It must fit flat with edges aligned. Which tray works? Give one letter."),
        (3, "yes", "The club admits anyone with either a pass or an invitation, provided they arrive before noon. I have an invitation and arrive at 11:59 am. Am I admitted? Say yes or no."),
        (3, "hold", "I was told to send a file if both editors approve, otherwise hold it. One approves and the other hasn't replied. Should I send or hold?"),
        (3, "quiet", "A room is marked quiet if fewer than 4 people are talking and busy otherwise. Six people are there, three are silent and all the others are talking. Is it quiet or busy?"),
        (3, 3, "Parking costs one token per started hour. I park for 2 hours and 1 minute. How many tokens do I owe?"),
        (3, "large", "Use a small van for up to 8 boxes and a large one for more. I have 12 boxes, but 3 are staying here. Which van do I need, small or large?"),
        (3, "no", "To join the choir you must attend at least 3 practices and submit a form. I attended 4 and haven't submitted the form. Do I meet the requirements? Reply yes or no."),
        (3, "A", "Switch A turns on the light only, B turns on the fan only, C turns on both. Both are off. Which single switch gives me light while leaving the fan off? Give its letter."),
        (3, 16, "My library charges 4 cents per late day after two free late days. I return a book 6 days late. What's the fee in cents?"),
    )
    yield from group("practical",
        (3, 4, "We need to transport 23 guests. Each car seats six guests plus a driver. What's the minimum number of cars to move everyone at once?"),
        (3, 5, "I need a 32 cm strip and a 23 cm strip from a 60 cm length of felt. How many cm will be left if cutting wastes none?"),
        (3, 18, "I have 20 guests. Two guests bring their own plates. If everyone needs one plate, how many must I supply?"),
        (3, 3, "I have four clean glasses. Seven guests will each need a glass at the same time. How many more glasses should I wash?"),
        (3, 15, "Two loads of laundry take 35 and 50 minutes in separate washers. They start together. How many minutes will the first washer sit idle before the second finishes?"),
        (3, "train", "I need to arrive by 9:00 am. The bus reaches my stop at 8:54 am, the train at 8:47 am. Both stops are a 10 minute walk away. Which option gets me there on time?"),
        (3, 7, "I want to hang 6 sheets side by side on one line. Each sheet needs a clip on each end, and each neighboring pair shares a clip at the join. How many clips do I need?"),
        (3, 30, "I cook rice for 25 minutes and beans for 30 minutes on separate burners. If I start both together, how many minutes until both are ready?"),
        (3, 2, "A shelf is 92 cm wide. Each crate is 31 cm wide and cannot be turned or stacked. How many fit side by side?"),
        (3, 14, "I've read through page 36. I need to finish through page 50 tonight. How many new pages must I read?"),
        (3, 10, "A room has four tables with six seats per table. Fourteen seats are occupied. How many more people can sit down?"),
        (3, 1, "Two matching gloves make a pair. I have three left gloves and one right glove of the same size and style. How many complete pairs can I wear?"),
    )


def dialogues():
    yield "rainy weekend", [
        "the picnic got rained out and now all my friends are coming here in an hour",
        "There are six of us and the living room is tiny. Any game ideas?",
        "Oh and we have to keep it quiet while my sister naps.",
        "Can you write the group text? Keep it casual and mention the change of plans.",
    ]
    yield "music nerves", [
        "i messed up the first few notes at rehearsal and now that's all i can think about",
        "Everyone just kept playing, which somehow felt worse.",
        "What can I do in the ten seconds before my solo tomorrow?",
        "Give me one line I can actually remember on stage.",
    ]
    yield "stray mitten", [
        "Found a tiny yellow mitten on a fence. Can we make up a story about it?",
        "The mitten should be the narrator. It thinks it's a detective.",
        "Make the mystery about a missing button and give me one clue.",
        "Okay now solve it in exactly two sentences.",
    ]
    yield "leftovers", [
        "Any ideas for leftover rice and some peas?",
        "I also have eggs and a lemon. I'd like something warm.",
        "Actually my roommate used up the eggs. No shopping today.",
        "What's the simplest version using only the stuff I still have and water?",
    ]
    yield "friendship", [
        "my friend keeps finishing my sentences and it's getting on my nerves",
        "They're usually trying to help, I think.",
        "How could I tell them privately without making it a whole thing?",
        "Could you make it sound like a text I'd send, one sentence?",
    ]
    yield "weekend project", [
        "I'm making a cardboard city with my little brother.",
        "He wants a river and I want a train station. We have one shoebox lid to build on.",
        "It all has to fit back inside the box.",
        "Where would you put the bridge so the two ideas feel connected?",
    ]
    yield "mistaken date", [
        "Help me keep my week straight. Art club is Monday and tutoring is Thursday.",
        "Add a choir practice the day before tutoring.",
        "Wait, tutoring is Friday now. Choir is still on the day we first picked.",
        "Can you list the three things in order with their days?",
    ]
    yield "science explanation", [
        "How come my shadow looks so long in the evening?",
        "I get that the sun looks lower. I'm stuck on how that makes the shadow longer.",
        "Could I show it with a flashlight and a toy dinosaur?",
        "Which part of the setup should stay still so I can compare?",
    ]
    yield "lost sketchbook", [
        "I think I lost my sketchbook on the bus.",
        "Last time I remember having it was at the library, right before the bus stop.",
        "It's green and has a sticker of a sleepy moon. Can you draft a lost and found note?",
        "Leave out the sticker so I can use that detail to prove it's mine.",
    ]
    yield "quiet company", [
        "Today was kind of rough.",
        "I'm okay. I just really miss my old neighborhood.",
        "Could we talk about something small? I used to watch sparrows by the steps there.",
        "Ask me just one question about the steps.",
    ]
    yield "naming a plant", [
        "My cactus grew a little crooked and now I want to give it a name.",
        "Something that sounds like a retired librarian.",
        "Give me three options with the last name Prickle.",
        "What would the second one say if I returned a book a day late?",
    ]
    yield "study routine", [
        "I have 40 minutes tonight and I keep putting off my geography homework.",
        "There's a map to label and a paragraph to write. The map stresses me out more.",
        "Can we fit in a five minute break somewhere?",
        "Actually I lost ten minutes looking for my notes. How would you divide up the time now?",
    ]
    yield "plain language", [
        "Can you help me understand what 'take it with a grain of salt' means?",
        "So if my cousin says his dog can count, would that fit?",
        "How do I say I doubt it without sounding mean?",
        "Give me a playful version with no food metaphors.",
    ]
    yield "false premise", [
        "I heard every animal that flies has feathers. Is that true?",
        "What about a bat?",
        "My little cousin says that means bats are birds. How do I explain the difference?",
        "Could you turn it into one true or false question and give the answer separately?",
    ]
    yield "book choice", [
        "I'm picking a book for a long drive. Someone else is driving.",
        "The choices are a mystery in short chapters and a huge fantasy novel.",
        "I usually only get ten quiet minutes at a time. What would you pick for me?",
        "What might make the other one a better choice?",
    ]
    yield "apology", [
        "I accidentally threw out the paper airplane my brother was saving.",
        "He spent all afternoon folding it and I thought it was scrap paper.",
        "I can help him make another one, but he might want some space first.",
        "Write what I could say to him. Don't make any excuses for me.",
    ]
    yield "silly debate", [
        "Settle a debate. Is a bowl of cereal a soup?",
        "Argue the yes side like you're a very serious judge.",
        "Now switch sides and make the strongest case you can.",
        "Which definition did you change between the two arguments?",
    ]
    yield "directions", [
        "I'm trying to describe how to get from the elevator to my classroom.",
        "You turn left at the elevator, pass the office, then turn right by a mural.",
        "Room 8 is the second door on the left after that.",
        "Can you write the directions in three steps for a new student?",
    ]
    yield "poster wording", [
        "We need a sign asking people to rinse their paintbrushes.",
        "The sink is down the hall. The brushes go back in the blue cup.",
        "It's for a room full of tired people so the shorter the better.",
        "Try again in twelve words or fewer and include both places.",
    ]
    yield "memory test", [
        "For this chat my imaginary boat is called Pebble. Its sail is striped.",
        "The captain is a duck named Dot. What's a fun job for a mouse on board?",
        "I've decided the mouse will be the cook. Let's rename the boat Clover.",
        "Remind me of the captain, the cook, the boat's current name and what the sail looks like.",
    ]
    yield "photos", [
        "I'm taking a photo of my Lego garden and it looks flat.",
        "All I have is a phone and some light from a window.",
        "The tallest flower keeps hiding the little pond.",
        "What single change would you try first if I can't move any of the pieces?",
    ]
    yield "respectful disagreement", [
        "My partner wants every slide in our project to have a different font.",
        "I think it'll be hard to read, but I do like their idea of making it colorful.",
        "Can you suggest a compromise we could test on one slide?",
        "How would I pitch that to them without sounding like I'm in charge?",
    ]
    yield "new hobby", [
        "I want a hobby I can do on the bus that won't bother anyone.",
        "I get dizzy if I read in a moving car.",
        "I have headphones but no internet on the ride.",
        "What's a tiny challenge I could do tomorrow with one song I already have saved?",
    ]
    yield "ambiguous invitation", [
        "A friend wrote 'come by after practice' and I'm confused.",
        "We both have practice at different times. Mine ends at four, theirs ends at six.",
        "Would it be weird to ask which one they meant?",
        "Write a quick question that includes both times and doesn't assume either one.",
    ]
    yield "creative constraint", [
        "Can we make a tiny poem about a train at night?",
        "I want all the sounds to come from things inside the train.",
        "Include a spoon tapping a mug somewhere.",
        "Give me the finished poem in four short lines. No rhymes please.",
    ]
    yield "small win", [
        "I finally got my first tomato to grow!",
        "It's about the size of a grape. My grandpa gave me the seeds.",
        "I want to send him a picture with a funny caption.",
        "Can you work in a thank you and keep the joke about how tiny it is?",
    ]
    yield "honest uncertainty", [
        "My neighbor left a folded paper crane on my porch.",
        "Do you think it was a thank you for bringing their bin in?",
        "I guess I have no way of knowing for sure.",
        "Help me write a friendly note back without guessing why they left it.",
    ]
    yield "explaining a mistake", [
        "I got 24 when I added 8 and 4 and then doubled it. My friend says 16.",
        "Oh, the worksheet actually says 8 + 4 × 2.",
        "How could I write it so my first answer would be right?",
        "Can you show both expressions side by side with their totals?",
    ]
    yield "playing a role", [
        "Pretend you're a museum guide and I'm looking at a very ordinary sock.",
        "Tell me why the museum went to so much trouble to display it.",
        "Now a visitor has spotted a hole in the heel. Stay in character.",
        "Okay, out of character, what was the funniest detail of the tour?",
    ]
    yield "moving day", [
        "I'm packing for a move and my desk is a mess.",
        "I have two boxes, one for things I'll need tonight and one for later.",
        "There's a charger, a stack of old postcards and the notebook I need for class tomorrow morning.",
        "How would you sort those if I won't open the later box until next week?",
    ]

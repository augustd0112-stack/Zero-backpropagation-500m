"""Sealed V9 test items. Every row starts a new conversation."""


def cases():
    """Yield the category, raw user turns, and the final expected answer."""
    rows = []

    def add(category, answer, *prompts):
        rows.append((category, list(prompts), str(answer)))

    def quantity(question, expected, condition):
        if not condition(expected):
            raise ValueError("Arithmetic check failed at item %d" % (len(rows) + 1))
        add("math", expected, question)

    # Tier I
    quantity("A farm stand starts with 57 ears of corn and sells 18 before lunch and 22 after lunch. How many ears remain?",
             17, lambda x: x + 22 + 18 == 57)
    quantity("Each set of stage lights needs 6 bulbs. How many bulbs are needed for a pair of sets plus 5 spares?",
             17, lambda x: x - 5 == 6 * 2)
    quantity("Kavi folded 72 paper stars. He keeps 8 and divides the rest equally among 8 cousins. How many stars does each cousin get?",
             8, lambda x: 8 + 8 * x == 72)
    quantity("A pond held 35 goldfish until 11 were moved to an aquarium. The caretaker then added 16 goldfish to the pond. How many goldfish are in the pond?",
             40, lambda x: x - 16 + 11 == 35)
    quantity("One blanket takes 4 balls of yarn. I have 3 balls and need to make 7 blankets. How many more balls must I buy?",
             25, lambda x: x + 3 == 4 * 7)
    quantity("A pianist rehearses for 35 minutes each weekday and takes the weekend off. How many minutes does she rehearse in two full weeks?",
             350, lambda x: x == 35 * (14 - 4))
    quantity("The first chapter ends on page 29. The second chapter runs from page 30 through page 53. How many pages are in the second chapter?",
             24, lambda x: x == len(range(30, 54)))
    quantity("A tunnel is 280 meters long. A cyclist has covered three quarters of it. How many meters remain to the far end?",
             70, lambda x: 4 * (280 - x) == 3 * 280)
    quantity("A chef divides 3 kilograms of flour into equal portions of 150 grams. How many portions can she make?",
             20, lambda x: 150 * x == 3000)
    quantity("A pet shelter has 14 kittens and 6 more puppies than kittens. How many animals are there if these are the only two groups?",
             34, lambda x: x - 14 - 6 == 14)
    quantity("My watch says 2:48 pm. It runs 9 minutes fast. What is the actual number of minutes past 2 pm?",
             39, lambda x: x + 9 == 48)
    quantity("A box contains 54 colored pencils, including 16 green ones and 21 orange ones. All others are blue. How many are blue?",
             17, lambda x: x + 16 + 21 == 54)
    quantity("A photo print costs 35 cents. I buy 12 prints and pay with a 5 dollar bill. How many cents should I get back?",
             80, lambda x: 500 - x == 12 * 35)
    quantity("A staircase rises 180 centimeters in 12 equal steps. How many centimeters does it rise in 7 steps?",
             105, lambda x: 12 * x == 180 * 7)
    quantity("I split a pile of 95 tiles into groups of 9. After I make as many full groups as possible, how many tiles are left over?",
             5, lambda x: 0 <= x < 9 and (95 - x) % 9 == 0)
    quantity("There are 28 kids on the playground. Fifteen of them are wearing hats. If 6 of the kids without hats leave, how many kids without hats are still playing?",
             7, lambda x: x + 6 + 15 == 28)
    quantity("One kind of seed takes 13 days to sprout, another takes 5 days longer. I plant both today. In how many days will the slower kind sprout?",
             18, lambda x: x - 5 == 13)
    assert len(rows) == 17

    # Tier II
    quantity("A music teacher gives 5 lessons of 40 minutes each with a 10 minute break between consecutive lessons. How many minutes elapse from the first start to the last finish?",
             240, lambda x: x + 10 == 5 * (40 + 10))
    quantity("A rail pass costs 84 dollars for a month. Without it a round trip costs 6 dollars. How many round trips would make the pass cost exactly 12 dollars less than paying separately?",
             16, lambda x: x * 6 - 84 == 12)
    quantity("A rescue center needs to feed 16 seals. Each seal eats 3 kilograms per day. Fish comes in 20 kilogram boxes. What is the minimum number of boxes needed for 4 days?",
             10, lambda x: 20 * (x - 1) < 16 * 3 * 4 <= 20 * x)
    quantity("Every three minutes a machine fills 8 jars. A second machine fills 5 jars in that same time. Both run together for 24 minutes. How many jars have been filled?",
             104, lambda x: 3 * x == 24 * 8 + 24 * 5)
    quantity("A tailor pays 144 dollars for 12 identical scarves and sells 9 of them for 19 dollars each. How many dollars is the profit on just the sold scarves?",
             63, lambda x: (9 * 19 - x) * 12 == 144 * 9)
    quantity("Shay's reading goal is 360 pages. She reads 70 pages on Monday and twice that many on Tuesday. She finishes the rest in 3 equal daily amounts. How many pages does she read on Friday?",
             50, lambda x: 3 * x + 3 * 70 == 360)
    quantity("In a garden, tulips outnumber irises by 18. There are 92 flowers in all and no other kinds. How many tulips are there?",
             55, lambda x: x - (92 - x) == 18)
    quantity("A 12 meter by 9 meter stage has a square hole with side length 3 meters for a lift. How many square meters of stage floor are outside that hole?",
             99, lambda x: x + 3**2 == 12 * 9)
    quantity("A truck's cargo weighs 650 kilograms. There are 10 identical crates and a separate pallet weighing 90 kilograms. How many kilograms does each crate weigh?",
             56, lambda x: 10 * x + 90 == 650)
    quantity("At a volunteer fair, 120 people sign up. Two fifths choose cleanup and 25 percent choose tutoring. No person signs up twice. How many choose other jobs?",
             42, lambda x: 20 * x == 120 * (20 - 8 - 5))
    quantity("In a wildlife count, each heron was seen twice and each goose once. There were 51 sightings and 35 different birds, all herons or geese. How many geese were there?",
             19, lambda x: 2 * (35 - x) + x == 51)
    quantity("A seller raises a 60 dollar price by 20 percent and then reduces the new price by 25 percent. What is the final price in dollars?",
             54, lambda x: x * 10000 == 60 * 120 * 75)
    quantity("A marathon relay has four sections. The first is 8 kilometers long, the second is twice that length, and the last two are each 5 kilometers shorter than the second. What is the total length in kilometers?",
             46, lambda x: x + 2 * 5 == 8 + 3 * 16)
    quantity("A theater sells half of its tickets on Wednesday and a third of the original supply on Thursday. It has 26 tickets left. How many tickets were available before Wednesday?",
             156, lambda x: x - x // 2 - x // 3 == 26 and x % 6 == 0)
    quantity("A crew lays 90 meters of cable in 5 hours. At the same speed, how many additional hours will it take to reach a total of 234 meters?",
             8, lambda x: (x + 5) * 90 == 234 * 5)
    quantity("A town has 7 public gardens. Each garden has 4 benches, and each bench seats 3 people. If 11 seats are empty across the town, how many are occupied?",
             73, lambda x: x + 11 == 7 * 4 * 3)
    quantity("Fifty riders start a race. A fifth stop before halfway, and 15 percent of those reaching halfway do not finish. How many riders finish?",
             34, lambda x: x * 500 == 50 * 4 * 85)
    assert len(rows) == 34

    # Tier III
    quantity("A bakery bakes one batch containing 60 rolls. After discarding 6, the baker sets aside a third of the good rolls. The rest go in packs of 4 sold for 7 dollars a pack. How many dollars do the packs bring in?",
             63, lambda x: x * 4 * 3 == (60 - 6) * 2 * 7)
    quantity("A kayak travels 36 kilometers downstream in 3 hours and returns over the same route in 6 hours. Assuming constant paddling speed in still water and a steady current, what is the speed of the current in kilometers per hour?",
             3, lambda x: 36 // 3 - x == 36 // 6 + x)
    quantity("A photographer offers folders containing either 4 prints or 7 prints. An order has 23 folders holding exactly 128 prints. How many folders contain 7 prints?",
             12, lambda x: 7 * x + 4 * (23 - x) == 128)
    quantity("To build a fence along a straight 45 meter path, posts are set at both ends and every 3 meters in between. Each post costs 8 dollars. What is the bill for the posts alone in dollars?",
             128, lambda x: (x // 8 - 1) * 3 == 45 and x % 8 == 0)
    quantity("A print shop runs 3 presses, each printing 25 sheets a minute. After 8 minutes one press stops and the other two run for 6 more minutes. If 37 sheets are spoiled, how many usable sheets remain?",
             863, lambda x: x + 37 == 2 * 14 * 25 + 8 * 25)
    quantity("An athlete's average score after 5 events is 72. Her lowest score, 48, is dropped, and a new event with score 93 is included. What is her new average over the 5 counted scores?",
             81, lambda x: x * 5 - 93 + 48 == 72 * 5)
    quantity("A reading club offers three books in April and five in May. A member reads one from each month. Exactly two of the April books have sequels among May's five, one sequel each. How many possible pairs do not match a book to its sequel?",
             13, lambda x: x + 2 == 3 * 5)
    quantity("One bus runs every 12 minutes and another every 18 minutes. They leave together at 8 am. How many times do they leave together after 8 am up to and including 11 am?",
             5, lambda x: x == sum(t % 12 == t % 18 == 0 for t in range(1, 181)))
    quantity("A fish tank measures 50 centimeters by 40 centimeters at its base. A stone raises the water level by 3 centimeters when fully submerged. How many liters of water does the stone displace?",
             6, lambda x: x * 1000 == 50 * 40 * 3)
    quantity("My uncle is 42 and I am 12. In how many years will his age be exactly twice mine?",
             18, lambda x: 42 + x == 2 * (12 + x))
    quantity("A food delivery costs 8 dollars plus 2 dollars per kilometer for the first 5 kilometers and 1 dollar per kilometer thereafter. A bill comes to 29 dollars. How many kilometers was the delivery?",
             16, lambda x: x > 5 and 8 + 5 * 2 + x - 5 == 29)
    quantity("The number of red buttons in a tin is twice the number of black ones. White buttons number 5 fewer than red. If the three colors account for 80 buttons in all, how many are white?",
             29, lambda x: x + (x + 5) + (x + 5) // 2 == 80 and (x + 5) % 2 == 0)
    quantity("A coat costs 96 dollars after the store takes 20 percent off. The buyer uses a 15 dollar gift card on that discounted price. How many dollars less than the original price does the buyer pay out of pocket?",
             39, lambda x: (x + 96 - 15) * 80 == 96 * 100)
    quantity("A cyclist rides a loop twice. She covers the first lap at 15 kilometers per hour and the second at 10 kilometers per hour without stopping. What is her average speed in kilometers per hour?",
             12, lambda x: x * (15 + 10) == 2 * 15 * 10)
    quantity("Two boxes contain 94 markers altogether. Moving 11 markers from the first box to the second leaves both boxes equally full. How many markers were in the first box before the move?",
             58, lambda x: x - 11 == 94 - x + 11)
    quantity("A field trip has 8 adult helpers and 76 students. Vans each hold 10 passengers and require at least one adult helper per van. If all helpers ride and drivers are separate, how many additional adult helpers are needed at minimum?",
             1, lambda x: (8+x) * 9 >= 76 > (7+x) * 9)
    quantity("A weaving pattern cycles through 3 blue threads, 2 gold threads and 1 green thread, always in that order. How many gold threads occur in its first 101 threads?",
             34, lambda x: x == sum(i % 6 in (3, 4) for i in range(101)))
    assert len(rows) == 51

    # Tier IV
    quantity("A student was supposed to average 6 test scores. She divided their sum by 5 and reported 96. If the lowest score is 55, what is the true average of the other 5 scores?",
             85, lambda x: 5 * x + 55 == 96 * 5)
    quantity("Five friends shake hands once with each of the others. Then two more people arrive, each shaking hands once with everyone including the other newcomer. How many new handshakes occur after the arrivals?",
             11, lambda x: x + 5 * 4 // 2 == 7 * 6 // 2)
    quantity("A row of 9 hooks holds 4 identical coats, one per hook. The coats must hang together on consecutive hooks. How many different sets of hooks can be occupied?",
             6, lambda x: x == len([i for i in range(1, 10) if i + 3 <= 9]))
    quantity("A rectangular yard is 18 meters by 12 meters. A path of uniform width runs all the way around the inside edge, leaving a lawn of 112 square meters. How wide is the path in meters?",
             2, lambda x: 0 < 2*x < 12 and (18 - 2*x) * (12 - 2*x) == 112)
    quantity("A store packs notebooks in bundles of 6. For every 4 bundles paid for, the customer gets a fifth bundle free. How few bundles must be paid for to receive at least 130 notebooks?",
             18, lambda x: (x-1+(x-1)//4)*6 < 130 <= (x+x//4)*6)
    quantity("A mosaic is a square grid of 15 by 15 tiles. All tiles along the outer border are black. Of the interior tiles, 9 are yellow and the rest are white. How many more white tiles than black tiles are there?",
             104, lambda x: x == 13**2 - 9 - (4 * 15 - 4))
    quantity("There are 20 liters of juice in a jug. Someone replaces a quarter of the contents with water, mixes well and then replaces a fifth of the new mixture with water. How many liters of the original juice are still in the jug?",
             12, lambda x: x * 4 * 5 == 20 * 3 * 4)
    quantity("A stack contains some books, each of the same thickness. With 4 books removed the stack is 21 centimeters tall. With 2 books added to the original stack it is 39 centimeters tall. How many books were in the original stack?",
             11, lambda x: 21 * (x + 2) == 39 * (x - 4))
    quantity("At a fair, 74 people visited the science tent and 58 visited the art tent. Of 120 visitors in total, 14 went to neither tent. How many visited both tents?",
             26, lambda x: 74 + 58 - x + 14 == 120)
    quantity("Three fountains fill a pool at constant rates. The first fills it alone in 6 hours, the second in 12 hours, and the third in 4 hours. Starting empty with all three running, how many minutes until it is full?",
             120, lambda x: x * (2 + 1 + 3) == 12 * 60)
    quantity("Rosa labels the pages of a booklet consecutively starting with 1. How many individual digits does she write for all the page numbers through page 125?",
             267, lambda x: x == sum(len(str(i)) for i in range(1,126)))
    quantity("At sunrise a snail starts at the bottom of a 23 meter post. Every day it climbs 5 meters and every night it slips 2 meters. On which day does it first reach the top?",
             7, lambda x: 5 + 3 * (x - 2) < 23 <= 5 + 3 * (x - 1))
    quantity("The first of three consecutive even numbers is added to twice the largest. The result is 98. What is the middle number?",
             32, lambda x: x % 2 == 0 and x - 2 + 2 * (x + 2) == 98)
    quantity("A parcel goes through three warehouses. At each warehouse the number of items inside is doubled, then 3 items are removed. It leaves the last warehouse with 75 items. How many items started the journey?",
             12, lambda x: ((2*x-3)*2-3)*2-3 == 75)
    quantity("A train 180 meters long takes 24 seconds to pass entirely through a 420 meter tunnel. At that same speed, how many seconds will it take to pass entirely over a 320 meter bridge?",
             20, lambda x: x * (420 + 180) == 24 * (320 + 180))
    quantity("A teacher can seat the class in rows of 5 with 3 students left over, or in rows of 7 with 1 left over. There are between 30 and 60 students. How many students are in the class?",
             43, lambda x: [x] == [n for n in range(31,60) if n%5 == 3 and n%7 == 1])
    quantity("A clock loses exactly 3 minutes every real hour. It is set correctly at noon. How many real minutes will have passed when it first shows 4:45 pm?",
             300, lambda x: x * 57 == (4 * 60 + 45) * 60)
    assert len(rows) == 68

    def entail(text, answer):
        instruction = ("Take the following statements as facts. Answer yes if the claim must be true, "
                       "no if it must be false, and unknown otherwise. ")
        add("logic", answer, instruction + text)

    entail("The orchid is in the lobby. Is the orchid in the lobby?", "yes")
    entail("Every item on this tray is square. The blue tile is on this tray. Is the blue tile square?", "yes")
    entail("The pet in the kitchen is not a bird. Is the pet in the kitchen a bird?", "no")
    entail("Rufus can juggle. Nori can swim. Can Nori juggle?", "unknown")
    entail("No festival stall sells clothing. Stall C is a festival stall. Does stall C sell clothing?", "no")
    entail("Some painted stones are smooth. Is every painted stone smooth?", "unknown")
    entail("All zans are feps. All feps are druls. No drul is orange. Can a zan be orange?", "no")
    entail("If a package is taped then it is secure. The package is secure. Was the package taped?", "unknown")
    entail("If the bell rings then a light flashes. If a light flashes then the door opens. The door stayed closed. Did the bell ring?", "no")
    entail("At least one gardener is a poet. Every poet writes. Does at least one gardener write?", "yes")
    entail("Jane owns a map or a camera or both. Jane owns a camera. Does she own a map?", "unknown")
    entail("At most one of these three signs is lit. The center sign is lit. Is the sign on the right lit?", "no")
    entail("In a race with no ties, Arden finished ahead of Ivo and behind Noor. Did Noor finish ahead of Ivo?", "yes")
    entail("The kite is above the roof. The roof is above the hedge. The hedge is above the bench. Is the bench above the kite?", "no")
    entail("The church is north of the cafe. The gallery is east of the cafe. Nothing specifies the gallery's north-south position. Is the gallery north of the church?", "unknown")
    entail("The drum is inside the case. The case is entirely inside the van. The van is entirely inside a garage. Is the drum inside the garage?", "yes")
    entail("Whenever both sails are raised, the boat moves. The front sail is raised and the boat is stationary. Is the rear sail raised?", "no")
    entail("There is a striped basket that is heavy and a heavy basket that is empty. Is there a striped basket that is empty?", "unknown")
    entail("If the code is valid, the lamp is green or blue. The code is valid. The lamp is not blue. Is it green?", "yes")
    entail("Anyone who enters the archive must be a member. Every member is a resident. Pia is a resident. Did Pia enter the archive?", "unknown")
    entail("Milo, Tao and Una each chose a different fruit from pear, plum and fig. Milo chose plum. Tao did not choose pear. Did Una choose pear?", "yes")
    entail("The concert is on Monday or Wednesday. It cannot be on Wednesday if the conductor is away. The conductor is away. Is the concert on Wednesday?", "no")
    entail("Every moonstone is pale. No pale stone is brittle. No facts establish that moonstones exist. Does at least one non-brittle moonstone exist?", "unknown")
    entail("If Sal visits, then Kim visits. If Kim visits, then Jo visits. Suppose Sal visits even though nothing else was known about the schedule. Under that supposition, does Jo visit?", "yes")
    assert len(rows) == 92

    def language(question, answer):
        add("language", answer, question)

    language("Give the singular of teeth.", "tooth")
    language("What is the comparative form of gentle ending in er?", "gentler")
    language("What is the past participle of break?", "broken")
    language("Which word is the opposite of scarce, abundant or rare?", "abundant")
    language("Complete the sentence with their, there, or they're. The travelers left ___ luggage upstairs.", "their")
    language("Write the contraction of would not.", "wouldn't")
    language("What prefix changes legal to illegal? Give the prefix letters only.", "il")
    language("Name the direct object in 'Several children carried lanterns.' Give only the noun.", "lanterns")
    language("Choose was or were for the blank. Neither of the bicycles ___ new.", "was")
    language("Which word is the preposition in 'A small frog jumped across the path'?", "across")
    language("Write just the word that would come second in a dictionary among tract, track, trade and trace.", "track")
    language("Finish the analogy with one word. A poet writes a poem and a composer writes a symphony. Poem is to poet as symphony is to what?", "composer")
    language("What 3-letter word sounds like sea and means to perceive with your eyes?", "see")
    language("From the word playfulness, remove the suffix ness. What remains?", "playful")
    language("Write the first letters of the words 'Misty Air Keeps Everything Soft' together as one lowercase string.", "makes")
    language("Starting with the word stain, move its first letter to the end. What string results?", "tains")
    language("Delete all vowels from the word notebook and return the remaining letters in order.", "ntbk")
    language("In the word Mississippi, how many letters occur exactly twice? Count distinct letters only.", "1")
    language("Reverse the order of the words in 'stone over still water' without reversing any letters. Use lower case.", "water still over stone")
    language("Join the final two letters of wagon to the first two letters of cello, in that order. What word results?", "once")
    language("Find the word shared by the phrases 'a river ___' and 'a savings ___'. Use the financial institution meaning for the second phrase.", "bank")
    language("Take letters 2, 4 and 6 of the word garden, counting the first letter as 1. Return the three letters without spaces.", "adn")
    language("Give the past tense of the verb that means to make a choice and begins with ch. Use one word.", "chose")
    language("Change 'The owls catch mice' to the simple past and return just the new verb.", "caught")
    assert len(rows) == 116

    def recall(answer, *turns):
        add("memory", answer, *turns)

    recall("Kestrel", "Our robotics team goes by Kestrel.", "What is our team called? Just give the name.")
    recall("52", "I parked in space 52.", "Which parking space did I use? Give the number.")
    recall("Thursday", "I normally go skating on Thursday.", "What day do I normally skate?")
    recall("saffron", "Remember my color choice, saffron.", "Please tell me the color I chose.")
    recall("Hana", "Hana teaches pottery. Yusuf teaches drama.", "Which teacher handles pottery?")
    recall("Bruno", "I call my cello Bruno.", "I used to have a violin called Ava.", "What did I name the cello?")
    recall("guitar", "My usual instrument is a banjo.", "Actually I switched to guitar last month.", "Which instrument do I usually play now?")
    recall("April", "My workshop was booked for April.", "I moved it to June, then to September.", "What was the first month I booked?")
    recall("lime", "The first basket holds a peach, the second holds a lime and the third holds a kiwi.", "What does the third basket hold?", "And the second?")
    recall("Lima", "Our first stop was Lima. From there we went to Quito.", "We flew from Quito to Bogota.", "Where did our journey begin?")
    recall("19", "Nell scored 13 points and Rico scored 21.", "Nell earned 6 more and Rico earned 4 more.", "How many points does Nell have now?")
    recall("basement", "The extendable ladder is in the basement.", "I keep the short ladder upstairs.", "Where did I say the extendable one was?")
    recall("drew", "Give me just the past tense of throw.", "Do the same for draw.")
    recall("feet", "Please give me the plural of tooth.", "And of foot?")
    recall("Tokyo", "What is the capital of Spain?", "And Japan? Just the city name.")
    recall("east", "The gate is to the east of the fountain.", "What direction is the fountain from the gate?", "Now reverse that question. Give the direction only.")
    recall("16", "Multiply any number I give you by four and return just the result.", "7", "4")
    recall("silver", "The bronze key fits the old desk. The silver key fits the front door.", "The old desk is now gone.", "Which key still fits the front door? Give its color.")
    recall("tulip", "My list in order is fern, tulip, cedar, moss.", "Swap the first and last entries.", "What is second now?")
    recall("winter", "My favorite season is winter. Jay likes autumn best.", "I have a new favorite fruit, plum.", "What is my favorite season?")
    recall("Niko", "Niko gave Bea a compass. Bea passed it to Sol.", "Sol lent the compass to June.", "Who originally gave it to Bea?")
    recall("27", "The pin on the red map marks trail 27 and the pin on the blue map marks trail 44.", "Switch the two pins between maps, keeping each pin's number.", "Which trail number is now on the blue map?")
    recall("Tess", "Tess and Yara work for Olan.", "Tess designs sets while Yara manages lighting.", "Olan's assistant is called Nia.", "Who designs the sets?")
    recall("copper", "Keep this sequence in mind, copper, ash, slate, frost.", "Which entry comes right after ash?", "Replace that entry with salt.", "Which word still comes immediately before ash?")
    assert len(rows) == 140
    yield from rows

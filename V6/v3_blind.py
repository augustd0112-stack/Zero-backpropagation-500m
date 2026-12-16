"""Sealed evaluation prompts. Depth counts relevant reasoning or recall steps."""


def dialogues():
    """Return fresh lists of user turns, with no assumptions about prior replies."""
    yield "the last ride", [
        "My grandpa sold his little blue truck today. I learned to drive in it.",
        "Weird part is, I hated that truck. The heater smelled like toast.",
        "I want to text him something about it without sounding like somebody died.",
        "Could we work the toast in and keep it to one line?",
    ]
    yield "weeknight plans", [
        "My friends want a weekly game night and somehow I'm organizing it lol",
        "One of us works till eight and another has a train home at ten.",
        "Actually we could meet at the cafe inside the station. What's the catch?",
        "Give me a short message proposing a trial run on Thursday.",
    ]
    yield "a small mystery", [
        "For three mornings there's been a single walnut on my windowsill.",
        "Third floor, no tree nearby. What would you guess?",
        "Okay I just saw a crow drop another one. That feels like a story.",
        "Write the opening two sentences from the crow's point of view.",
    ]
    yield "making the team", [
        "I got picked for the relay team!",
        "My best friend didn't though. We've trained together since September.",
        "She just texted 'congrats' and now I'm overthinking the lack of exclamation marks.",
        "What can I say back that sounds like a friend?",
    ]
    yield "kitchen rescue", [
        "Trying to use up a ridiculous amount of carrots. Any ideas?",
        "My oven's broken and I don't feel like soup.",
        "Wait, I also have leftover rice and a lime.",
        "What's the first thing you'd do if you've got just one pan?",
    ]
    yield "a change of subject", [
        "Help me think of a name for my new orange cat. He's very dignified.",
        "I'm going with Professor Bean. Anyway why do cats like boxes so much?",
        "Unrelated, what does 'revised edition' mean on a book cover?",
        "Back to the cat. What was his full name again?",
    ]
    yield "the spare hour", [
        "I keep getting an hour to myself before everyone wakes up and just scrolling through it.",
        "I used to draw comics. Feels awkward starting again.",
        "I'm tempted to buy fancy pens first, which is probably me stalling.",
        "Can you give me a tiny comic idea I can draw tomorrow in pencil?",
    ]
    yield "rainy trip", [
        "We're taking my little cousins to the coast this weekend and it looks like rain.",
        "They're six and nine and would happily spend all day looking for weird rocks.",
        "What if we're stuck inside the rental for a whole afternoon?",
        "Make up a game we can play using the rocks we found and a towel.",
    ]
    yield "feedback", [
        "Someone in class said my short film was 'interesting' and immediately changed the subject.",
        "Honestly I know the ending drags. I just love that last shot of the empty pool.",
        "Is there a way to keep it and still speed things up?",
        "How could I ask that person for more specific feedback without cornering them?",
    ]
    yield "two invitations", [
        "I said I'd go to my neighbor's piano recital on Saturday.",
        "Now my brother has a spare ticket to see my favorite band that same night.",
        "The recital ends at seven and the band goes on at eight, a forty minute drive away.",
        "Would you try to do both? Tell me what would make you change your mind.",
    ]
    yield "under the city", [
        "Let's invent a town where everybody lives underground.",
        "Nobody there has seen the sky, but they have a word for blue. How come?",
        "I like the idea that they get blue from a mineral in the walls.",
        "Write a kid's question that would make a grown-up in this town uncomfortable.",
    ]
    yield "moving day", [
        "I'm packing up my room and just found a shoebox labeled DO NOT OPEN UNTIL 2030.",
        "It's my own handwriting. I have zero memory of making it.",
        "I think I'll wait. Different question, how do you pack a desk lamp?",
        "Before I forget, what year was I supposed to open that box?",
    ]
    yield "learning drums", [
        "I can play a beat with my hands or with my feet, then the second I try both it falls apart.",
        "My teacher says slow down. How slow is slow?",
        "I can get through four bars now but I freeze when someone watches.",
        "What's one little thing I can try at my next lesson?",
    ]
    yield "a quiet place", [
        "Do you think a place can feel like home even if you've only been there once?",
        "There's a train station in a town I passed through where I felt that way.",
        "It had these yellow lamps and somebody was playing chess with the ticket clerk.",
        "How would you describe that feeling in a few words without using 'home'?",
    ]
    yield "the group project", [
        "We split our science project three ways. I'm doing the slides, Priya has the data, Leon's presenting.",
        "Leon just lost his voice and the presentation is tomorrow.",
        "Priya's comfortable talking but she still needs to finish those graphs.",
        "Give us a fair way to reshuffle the jobs. Use our names where you know them.",
    ]
    yield "bicycle hunt", [
        "I'm torn between getting a used bike now or saving for a new one.",
        "Most of my riding would be a flat mile to the library.",
        "Oh and I'd have to carry it up two flights of stairs every day.",
        "What would you pay the most attention to when trying one out?",
    ]
    yield "museum of small things", [
        "Imagine a museum of stuff people accidentally leave in pockets. What's the prize exhibit?",
        "My nomination is a movie ticket that's been through the washing machine twice.",
        "Can you write one of those very serious museum labels for it?",
        "Now do it as if the museum got the date wrong by a thousand years.",
    ]
    yield "after the final", [
        "We lost the final by a point and I'm still replaying the last minute.",
        "I made the pass that got intercepted. Everyone keeps saying it wasn't just me.",
        "I'm kind of tired of being cheered up honestly.",
        "Could you just ask me one question about the game?",
    ]
    yield "balcony garden", [
        "I call my balcony the farm. So far the entire harvest is two strawberries.",
        "The mint is thriving though. It's practically paying rent.",
        "Switching gears, what's the difference between a pun and a metaphor?",
        "Can you use something from my farm to show me one of each?",
    ]
    yield "family recipe", [
        "My aunt measures everything with the same chipped mug. I'm trying to write down her bread recipe.",
        "She says 'add flour until it feels right' which is not helping me much.",
        "I'll get to watch her make it on Sunday. What should I pay attention to?",
        "I want to keep a bit of her voice on the recipe card too. Any ideas?",
    ]
    yield "cancelled plans", [
        "Is it weird that I'm relieved my birthday party got cancelled?",
        "I wanted to see my friends. I just didn't want to be the center of attention.",
        "A couple of them offered to come over with a puzzle instead.",
        "How do I say yes and make it clear I really don't want a surprise party?",
    ]
    yield "stargazing", [
        "Why does the moon sometimes look huge when it's low in the sky?",
        "Would it look bigger in a photo too if I used the exact same camera settings and lens?",
        "My sister thinks I'm making up the whole thing.",
        "What's a simple way we could check it together next time?",
    ]
    yield "lost and found", [
        "I found a tiny knitted dinosaur on the bus and handed it to the driver.",
        "It had a little red scarf. I keep thinking about whoever made it.",
        "Could you help me write a found notice that leaves one detail out so the owner can identify it?",
        "Which detail should I ask them to describe?",
    ]
    yield "future letters", [
        "If you could put a question in a time capsule for someone a hundred years from now, what would you ask?",
        "I'd ask what ordinary sound they never hear anymore.",
        "For me it's the squeak of our old screen door. Dad fixed it last summer.",
        "Help me turn my question and that memory into a little note for the capsule.",
    ]


def cases():
    """Yield category, user turns, exact final answer and positive integer depth."""
    for category, rows in _bank():
        for answer, depth, turns in rows:
            yield category, turns.split("|"), str(answer), depth


def _bank():
    yield "quantities", [
        (4 * 7 - 9, 2, "Four trays hold seven rolls each. We sell nine rolls. How many are left?"),
        ((36 - 6) // 5, 2, "Davi keeps six of his 36 stickers and divides the rest equally among five friends. How many does each friend get?"),
        (3 * 8 + 2 * 5, 3, "We packed three large boxes and two small ones.|A large box fits eight mugs and a small one fits five. If all the boxes are full, how many mugs did we pack?"),
        ((17 + 13) // 3, 2, "Nell has 17 shells and I have 13. We pool them and make three equal piles. How many shells per pile?"),
        (2 * 11 + 11 - 4, 3, "Tavi picked 11 plums. Rin picked twice as many.|We ate four of the plums. How many are left altogether?"),
        ((47 + 5) // 6, 2, "A van seats six passengers. What's the fewest vans needed to move 47 passengers in one trip?"),
        (53 % 8, 2, "With 53 beads I make as many complete bracelets of eight beads as I can. How many loose beads remain?"),
        (5 * 12 - 3 * 4, 3, "I bought five dozen eggs.|Three batches of dough used four eggs each. How many eggs are left?"),
        ((84 // 7) * 3, 2, "A printer prints 84 pages in seven minutes at a steady rate. How many pages does it print in three minutes?"),
        (6 * (9 - 2), 2, "There are six rows of nine chairs. Two chairs in every row are broken. How many chairs work?"),
        (4 * 3 * 5, 2, "Each of four cabinets has three shelves, each with five jars. How many jars in all?"),
        ((70 - 2 * 9) // 4, 3, "I've got 70 tiles.|I use nine for each of two borders.|The rest go into four equal panels. How many tiles per panel?"),
        (90 - 25 - 18, 2, "A tank held 90 liters. We drained 25 liters in the morning and 18 at night. How many liters remain?"),
        ((48 // 2 - 6) // 3, 3, "Half of 48 pears were ripe. We ate six ripe pears and split the other ripe ones equally between three bowls. How many ripe pears in each bowl?"),
        (12 + (12 + 5) + (12 + 5 - 3), 4, "I read 12 pages on Monday and five more than that on Tuesday.|On Wednesday I read three fewer than on Tuesday. How many pages over the three days?"),
        (45 - (19 + 8 - 12), 3, "A bus starts with 19 people. Eight get on, then 12 get off. The bus has 45 seats. How many seats are empty if everyone sits?"),
        (2 * (9 + 6), 2, "A rectangular garden is nine meters long and six meters wide. How many meters of fence go all the way around it?"),
        ((20 - 8) * 2, 2, "I need 20 paper birds. I've made eight.|Each remaining bird takes two minutes. How many minutes of work are left?"),
        (7 * 4 + 3 - 5, 3, "Seven teams have four players each. Three more players join, then five go home. How many players are still there?"),
        (96 // (4 * 6), 2, "Four kids each feed six fish. Each fish gets the same number of pellets. If they use 96 pellets altogether, how many pellets per fish?"),
    ]
    yield "money_and_percentages", [
        (50 - 3 * 12, 2, "I pay with $50 for three tickets at $12 each. How many dollars in change do I get?"),
        (80 * 75 // 100, 2, "A jacket costs $80 before a 25 percent discount. What's the sale price in dollars?"),
        (60 * 110 // 100, 2, "A $60 order has a 10% delivery fee added. How many dollars is the total?"),
        (120 * 20 // 100, 1, "There are 120 trees in our park. Twenty percent are oaks. How many oaks is that?"),
        ((48 - 8) // 5, 2, "The bill came to $48 including an $8 service fee.|The rest was for five identical lunches. How many dollars did each lunch cost?"),
        (100 - (4 * 9 + 2 * 7), 4, "Four adults pay $9 each and two children pay $7 each.|If I pay the whole bill with $100, how many dollars do I get back?"),
        (200 * 90 // 100 * 80 // 100, 4, "A $200 desk gets a 10% discount, then 20% off the reduced price. How many dollars does it cost now?"),
        (15 * 100 // 60, 1, "I finished 15 of the 60 puzzles. What percentage did I finish? Give just the number."),
        (90 * 100 // 75, 2, "A backpack costs $90 after 25% off. What was its original price in dollars?"),
        ((6 * 5 + 12) // 3, 3, "We ordered six sandwiches at $5 each and a $12 fruit platter. Three of us split the bill equally. How many dollars did each pay?"),
        (150 - 150 * 40 // 100 - 16, 3, "There were 150 cupcakes. We sold 40% of them.|Then we gave away 16 of the unsold ones. How many remain?"),
        (25 * 4 - 72, 2, "I saved $25 a week for four weeks.|Then I spent $72 on shoes. How many dollars of those savings are left?"),
        (5 * 250 - 3 * 125, 3, "I have five coins worth 250 cents each. I buy three items at 125 cents each. How many cents do I have left?"),
        (40 * 125 // 100 - 8, 3, "Club membership grew by 25% from 40 people. Eight members then left. How many members are there now?"),
        (3 * (14 - 2), 2, "A book normally costs $14. Today every copy is $2 cheaper. How many dollars for three copies?"),
        (64 * 50 // 100 * 50 // 100, 2, "Half of our 64 tickets went to students. Half of those student tickets were free. How many free student tickets were there?"),
        ((75 - 45) // 6, 2, "My goal is $75 and I already have $45. If I save $6 every week, how many more weeks do I need?"),
        ((8 * 6 - 8) // 2, 3, "Eight friends buy a shared gift. Each puts in $6.|The gift costs $8 less than they collected. Two siblings split the cost of an identical gift equally. How many dollars does each sibling pay?"),
        (120 * 25 // 100 + 4, 2, "A museum has 120 paintings. A quarter are portraits.|Four more portraits arrive. How many portraits are there now?"),
        (90 - 6 * 10 - 3 * 5, 4, "I have $90 for supplies. I buy six pads at $10 each and three pens at $5 each. How many dollars remain?"),
    ]
    yield "deduction", [
        ("yes", 2, "Every fep is a lom. All loms glow. If Nemi is a fep, does Nemi glow?"),
        ("no", 2, "No wooden toy floats in this game. The boat is a wooden toy. Does the boat float in this game?"),
        ("green", 2, "The marble is red, blue or green. It isn't blue.|It isn't red either. What color is the marble?"),
        ("no", 1, "All poets in the room wear hats. Nilo wears a hat. Does that prove Nilo is a poet?"),
        ("yes", 2, "If the bell rings, the dog always wakes up. If the dog wakes up, it barks.|The bell rang. Did the dog bark?"),
        ("no", 2, "Every member has a badge. Jora has no badge. Is Jora a member?"),
        ("Daro", 2, "Exactly one of Daro, Leni and Ovi has the key. Leni doesn't have it and Ovi doesn't either. Who has it?"),
        ("no", 3, "Every wug is a dax. No dax can swim.|Kavi is a wug. Can Kavi swim?"),
        ("yes", 2, "If the gate opens, a light flashes. The gate opened. Did a light flash?"),
        ("blue", 3, "Vera and Miko each have a different pen, one red and one blue. Miko's pen isn't blue. What color is Vera's pen?"),
        ("no", 2, "Every red box contains a coin. This box is empty. Can it be a red box?"),
        ("yes", 2, "You need both a pass and a stamp to enter, and that's all you need.|Oren has a stamp and a pass. Can Oren enter?"),
        ("east", 2, "One exit is open. The only exits are east and west.|The west exit is closed. Which exit is open?"),
        ("no", 2, "Some musicians are painters. Ruli is a musician. Must Ruli be a painter?"),
        ("yes", 3, "Every glim is a plin. Every plin is a zed. Every zed can sing. Is a glim able to sing?"),
        ("pear", 3, "I packed exactly two different fruits from apple, pear and plum. One was an apple.|I didn't pack a plum. What was the other fruit?"),
        ("no", 2, "If the alarm sounds, the screen always turns orange. The screen never turned orange. Did the alarm sound?"),
        ("yes", 2, "At least one of the two lamps is on. The left lamp is off. Is the right lamp on?"),
        ("Toma", 3, "Toma, Zeri and Fenn each play one different instrument from flute, harp and drum. Fenn plays harp.|Zeri plays flute. Who plays drum?"),
        ("yes", 2, "In this puzzle a door opens if either button is pressed.|I press only the second button. Does the door open?"),
    ]
    yield "ordering", [
        ("Eli", 2, "Eli is taller than Nara. Nara is taller than Vito. Who is tallest?"),
        ("Mira", 2, "Mira arrived before Juno but after Pax. Who arrived second?"),
        ("no", 2, "A cedar is shorter than an oak. A birch is taller than the oak. Is the cedar taller than the birch?"),
        ("silver", 2, "The silver box weighs less than the gold one.|The gold box is lighter than the copper box. Which box is lightest?"),
        ("yes", 3, "Suli is older than Buna. Buna is older than Ivo. Ivo is older than Tev. Is Tev younger than Suli?"),
        ("Rae", 2, "Rae finished behind Mo and ahead of Kim. Who finished between Mo and Kim?"),
        ("tea", 2, "The coffee costs more than the tea but less than the juice. Which drink is cheapest?"),
        ("Piri", 3, "Ola stands ahead of Nox in line. Piri stands ahead of Ola.|Zim stands behind Nox. Who is first among the four?"),
        ("no", 2, "The green car is faster than the black car. The white car is slower than the black one. Is white faster than green?"),
        ("Joss", 3, "Lio scored 20 points. Joss scored four more than Lio. Anu scored two fewer than Joss. Who scored the most?"),
        ("plum", 2, "Reading from left to right, the pear is before the plum, and the peach comes after the plum. Which fruit is in the middle?"),
        ("Neri", 2, "The four runners finished in this order, first to last. Ava, Neri, Pavo, Ilan.|Ava was disqualified and removed from the results. Who is now first?"),
        ("yes", 2, "The library opens earlier than the bakery.|The bakery opens before the cafe. Does the cafe open later than the library?"),
        ("gray", 3, "The gray book is on top of the pink book. The pink book is on top of the tan one. The tan book is on top of the blue one. Which book is highest?"),
        ("Kiro", 2, "Yara is younger than Kiro but older than Luma. Who is oldest?"),
        ("no", 2, "The train leaves after the bus. The ferry leaves before the bus. Does the train leave before the ferry?"),
        ("Dena", 3, "Dena got 16 votes. Pella got three fewer votes than Dena.|Rafi got two more than Pella. Who won the most votes?"),
        ("math", 2, "Art is right after math. Music is right before math. Which class is between the other two?"),
        ("Zuri", 3, "Zuri is slower than Pio. Kemi is faster than Pio.|Nash is faster than Kemi. Who is slowest?"),
        ("west", 2, "The east trail is longer than the north trail. The west trail is longer than the east trail. Which trail is longest?"),
    ]
    yield "location", [
        ("kitchen", 2, "I put my keys in a bag. I carried the bag to the kitchen. In which room are the keys?"),
        ("garden", 3, "Lari is in the office with a kite.|Lari takes the kite to the garden and leaves it there.|Lari goes back to the office. Where is the kite?"),
        ("south", 2, "I face north and make two right turns of 90 degrees each. Which way am I facing?"),
        ("west", 2, "Pia walks three blocks west and one block east. In which direction is she from her start?"),
        ("desk", 3, "The coin is in a cup on the desk. I take the coin out and set it on the desk.|I move the empty cup to the shelf. What is the coin resting on?"),
        ("attic", 3, "There is a note in a tin. The tin is in a trunk.|I move the trunk to the attic. In which room is the note?"),
        ("east", 2, "The cafe is east of the bank. The school is east of the cafe. Which direction is the school from the bank?"),
        ("hall", 2, "Vana leaves a scarf in the hall and goes to the garden.|Beri joins Vana there. Where is the scarf?"),
        ("north", 3, "I start facing west.|I turn left, then turn around. Which compass direction am I facing?"),
        ("garage", 3, "Neko puts a ball in a basket in the yard. Pavi carries the basket into the kitchen.|Then Pavi moves it to the garage. Where is the ball now?"),
        (4, 3, "I walk seven steps north, five south and two more north. How many steps north of my starting point am I?"),
        ("yard", 3, "The dog follows Remi everywhere. Remi goes from the yard to the shed.|Remi returns to the yard. Where is the dog now?"),
        ("bedroom", 2, "The notebook was on the couch. I took it into the bedroom.|I took my phone to the kitchen and left the notebook where it was. Which room has the notebook?"),
        ("south", 2, "The pond is north of the cabin. The barn is south of the cabin. Which direction is the barn from the pond?"),
        ("drawer", 3, "I move a ring from a drawer into a box.|Then I put the ring back where I found it. Where is the ring?"),
        ("west", 3, "I face east, turn right, then turn right again. Which way do I face?"),
        ("red", 3, "I hide a bead under a red cup. A blue cup is next to it.|I slide both cups so they swap positions, keeping the bead under its cup. What color cup covers the bead now?"),
        ("park", 3, "Fira gives her backpack to Hugo at school.|Hugo walks with it to the park while Fira goes home. Where is the backpack?"),
        ("station", 2, "The train travels from the station to the harbor.|It goes back to its starting point. Where is it now?"),
        ("east", 3, "I go five blocks east, two north and two south. What direction am I from where I began?"),
    ]
    yield "references", [
        ("lime", 2, "Mavi has a rabbit named Tobo. Tobo likes lime best of all colors.|What's the favorite color of Mavi's rabbit?"),
        ("Ceri", 2, "The editor is Ceri. The editor picked the cover.|Who picked the cover?"),
        ("violet", 3, "Halu owns a bike called Arrow. Arrow has a violet frame.|Halu lends the bike to Bex. What color is the frame of the bike Bex borrowed?"),
        ("Mora", 3, "My sister's name is Rika. Her coach is Mora.|Rika practices on Fridays. Who coaches my sister?"),
        ("piano", 2, "Ena plays piano. Voll plays cello.|My neighbor is Ena. What instrument does my neighbor play?"),
        ("Wren", 3, "Rovo's dog is called Wren. Nessa's dog is called Puck.|The first dog I mentioned won a ribbon. What's the winning dog's name?"),
        ("blue", 3, "My old tent was orange. I replaced it with a blue tent.|I lent the new one to Kela. What color tent did Kela borrow?"),
        ("Lumi", 3, "Ami gave a map to Theo.|Theo handed it to Lumi. Who has the map now?"),
        ("rice", 3, "At lunch, Sora ordered rice and Meli ordered soup.|They swapped meals before eating. What did Meli eat?"),
        ("maple", 3, "The little cabin is made of pine. The big cabin is made of maple.|Gavi stayed in the larger one. What wood was Gavi's cabin made of?"),
        ("Naya", 2, "Taro's mother is Naya. Taro has a daughter named Omi.|Who is Omi's paternal grandmother if Taro is her father?"),
        ("Tuesday", 2, "My lesson was set for Monday.|We moved it one day later. What day is it now?"),
        ("Zeno", 3, "Sela paints. Zeno sings. Kori dances.|The singer is also our driver. Who drives us?"),
        ("Pepper", 3, "Our two cats are Pepper and Mint. Mint is the younger cat.|The older cat sleeps on my bed. Which cat sleeps there?"),
        ("drums", 3, "I wanted to learn violin, but I signed up for drums instead.|My friend joined the same class as me. What instrument is my friend learning?"),
        ("peach", 3, "The jars marked A and B hold peach jam and fig jam respectively.|Zala opened the first jar. What fruit was in the jam she opened?"),
        ("Runi", 3, "Ado and Runi are twins. Runi wears glasses and Ado doesn't.|I lent a pencil to the twin with glasses. Who borrowed my pencil?"),
        ("green", 3, "My dog has a green leash and my cat has a yellow collar.|My dog is named Zib. What color is Zib's leash?"),
        ("Mako", 3, "I thought our guide was Bina.|Correction, our guide is Mako. Bina is our cook.|Who's showing us around?"),
        ("honey", 3, "Jani likes tea with honey. Peli drinks it with lemon.|I made the same tea as Jani. What did I add to it?"),
    ]

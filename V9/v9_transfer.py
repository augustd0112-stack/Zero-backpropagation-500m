"""Independent targeted V9 probes. Each case starts a fresh conversation."""


def cases():
    """Yield (category, user turns, expected final response)."""
    def group(category, rows):
        for *turns, answer in rows:
            yield category, turns, answer

    yield from group("math_transfer", [
        ("Iris has 28 pins. She gives 9 to Kit and gets 4 from Dax. How many pins does Iris have now?", "23"),
        ("At first Mo had 15 beads and Jo had 24. Jo handed Mo 7 beads. How many beads ended up with Mo?", "22"),
        ("Rae receives 13 tickets from Bo, then passes 6 to Val. She started with 8 tickets. How many does Rae have left?", "15"),
        ("Tia gave Max 4 of her 19 shells. Max then gave 2 shells to Leo. How many shells does Tia still own?", "15"),
        ("A bin held 40 blocks. Lou moved 16 of them to a box. Pia put 9 of those back in the bin. How many blocks are in the bin now?", "33"),
        ("Nia had 12 marbles and Eli had 8. After Nia hands Eli 5 of hers, how many marbles do they have between them?", "20"),
        ("Ava sent 11 postcards to Gus and 8 to Ren from a stack of 32. How many postcards remained in her stack?", "13"),
    ])
    yield from group("math_distractor", [
        ("Cal packed 14 pears and 5 plums. He ate 3 pears on the way. How many of his pears remain?", "11"),
        ("There are 18 red cups on a shelf. On a different shelf are 26 blue cups. After 7 more red cups join the first shelf, how many red cups are there?", "25"),
        ("Uma, age 12, had 21 stickers. Her brother took 6, then returned 2 of them. How many stickers does Uma have now?", "17"),
        ("At stop 3, a tram carrying 36 passengers lets 8 off and takes 5 on. How many passengers ride away?", "33"),
        ("Zed had 50 coins. He spent 13 on lunch. His friend spent 9 of her own coins. How many coins does Zed have left?", "37"),
        ("A box held 23 pencils and 17 pens. Bea removed 8 pens and added 4 pencils. How many pens are in the box now?", "9"),
    ])
    yield from group("math_prior", [
        ("After giving 12 badges to Ari, Tess had 31 left. How many badges did Tess have before the gift?", "43"),
        ("Ben now has 42 cards, including 16 just given to him by Lex. How many did Ben have immediately before that?", "26"),
        ("Some ducks sat on a pond. Nine more landed, bringing the total to 27. How many ducks were there at first?", "18"),
        ("A shop sold 17 kites and received a shipment of 6. With no other changes, it now has 20. How many kites did it start with?", "31"),
        ("Liv had 46 stamps before she gave some to Pat. She kept 29. How many stamps went to Pat?", "17"),
        ("A jar held 65 buttons. After a handful was removed and 7 buttons were added, it held 48. How many were removed?", "24"),
        ("Ken picked up 8 stones and then gave away half of all his stones. He kept 14. How many stones had he started with?", "20"),
    ])

    yield from group("math_price", [
        ("Packs of 6 clips cost 4 dollars per pack. What is the cost in dollars of buying 30 clips in full packs?", "20"),
        ("I buy 4 boxes of 3 rolls each at 2 dollars per roll. How many dollars do I spend?", "24"),
        ("Six identical notebooks cost 42 dollars altogether. What would 9 notebooks cost in dollars at the same price each?", "63"),
        ("The bill for 5 scarves and one hat was 53 dollars. The hat cost 18 dollars. How many dollars did each equally priced scarf cost?", "7"),
        ("A ticket costs 8 dollars. A group buys 7 tickets and gets a single 10 dollar discount on the whole order. How many dollars do they pay?", "46"),
    ])
    yield from group("math_rate", [
        ("A pump fills 15 buckets every 3 minutes. At this rate how many buckets does it fill in 14 minutes?", "70"),
        ("At a steady 12 miles per hour, how many minutes does a cyclist need to ride 9 miles?", "45"),
        ("Each of 4 printers prints 6 pages a minute. Working together, how many pages do they print in 5 minutes?", "120"),
        ("A tap supplies 11 liters each minute while a drain removes 3 liters each minute. Both run for 6 minutes. How many liters does the tank gain?", "48"),
        ("A machine makes 84 parts in 7 hours. If it keeps the same pace, how many hours will it take to make 108 parts?", "9"),
    ])
    yield from group("math_difference", [
        ("Noa has 35 tokens, which is 8 fewer than Kit has. How many tokens does Kit have?", "43"),
        ("There are 9 more oaks than maples in the park. If 52 trees are oaks, how many are maples?", "43"),
        ("Luz ran 6 laps more than Hal. Hal ran 4 laps fewer than May. May ran 19 laps. How many laps did Luz run?", "21"),
        ("Two shelves hold 74 books in all. The top shelf holds 12 more than the bottom one. How many books are on the bottom shelf?", "31"),
        ("Al spent 31 dollars. Wen spent 12 dollars less than Al. How many dollars did they spend altogether?", "50"),
    ])
    yield from group("math_ratio", [
        ("A basket has red and green apples in the ratio 3 to 5. There are 40 apples in all. How many are green?", "25"),
        ("For every 4 white tiles there are 7 blue tiles. If there are 28 white tiles, how many tiles are blue?", "49"),
        ("A rope is cut into two pieces. The longer piece is 3 times as long as the shorter. Together they measure 64 feet. How many feet long is the shorter piece?", "16"),
        ("A recipe uses 2 cups of rice for every 5 cups of broth. With 20 cups of broth, how many cups of rice should go in?", "8"),
        ("Faye has twice as many flags as Sam. She has 13 more flags than Sam. How many flags does Faye have?", "26"),
    ])

    yield from group("bool_direct", [
        ("If Jana is early, she gets a seat. Jana is early. Does Jana get a seat?", "yes"),
        ("Anyone who wears a silver badge can enter. Kofi wears a silver badge. Can Kofi enter?", "yes"),
        ("If Lee holds the key then Lee is not locked out. Lee holds the key. Is Lee locked out?", "no"),
        ("No drummer in this band sings. Jo is a drummer in this band. Does Jo sing?", "no"),
        ("Each swimmer on the team has a locker. Mina is a swimmer on the team. Does Mina have a locker?", "yes"),
        ("Whenever Orin waves, Petra stops. Orin is waving now. Is Petra stopping?", "yes"),
    ])
    yield from group("bool_chain", [
        ("If Fay calls, Sol leaves. If Sol leaves, Ren locks the door. Fay calls. Does Ren lock the door?", "yes"),
        ("All pilots here are members and no member pays admission. Jules is a pilot here. Does Jules pay admission?", "no"),
        ("Nell gets a ribbon if she wins. Anyone who gets a ribbon joins the parade. Nell wins. Does Nell join the parade?", "yes"),
        ("If Arun cooks, Eve rests. If Eve rests, Eve does not paint. Arun cooks. Does Eve paint?", "no"),
        ("Only students may use this lab. Mira is not a student. May Mira use this lab?", "no"),
        ("If Tom is in the hall then Ali is in the garden. Ali is not in the garden. Is Tom in the hall?", "no"),
        ("If both Vera and Dan attend, Pia hosts. Vera attends and Dan attends. Does Pia host?", "yes"),
    ])
    yield from group("bool_undetermined", [
        ("If Gia studies, Gia passes. Gia passes. Did Gia study?", "unknown"),
        ("If Finn is a baker, he owns an apron. Finn is not a baker. Does he own an apron?", "unknown"),
        ("Every scout in town can swim. Lex is a scout in town. Can Uma swim?", "unknown"),
        ("If Kai arrives and Rui arrives, Len dances. Kai arrives. Does Len dance?", "unknown"),
        ("If Joy opens the box then Tim claps. Tim claps. Did Joy open the box?", "unknown"),
        ("By rule, every guide has a map. Asa has a map. Is Asa a guide?", "unknown"),
        ("If Inez travels today she takes a coat. Inez does not travel today. Does she take a coat today?", "unknown"),
    ])

    yield from group("word_kinship", [
        ("Lina is Teo's mother.", "Teo is Arlo's father.", "Who is Arlo's paternal grandmother?", "Lina"),
        ("Maya is the daughter of Noor.", "Noor is the son of Vera.", "What is the name of Maya's father?", "Noor"),
        ("Dev is the brother of Rose.", "Rose has a daughter named Nell.", "Which named person is Nell's uncle?", "Dev"),
        ("Ari is the father of Cass.", "Cass is the mother of Remy.", "How is Ari related to Remy? Give one word.", "grandfather"),
        ("Paz has a sister named Ana.", "Paz is the father of Leo.", "What is Ana to Leo? Answer in one word.", "aunt"),
        ("Omar's only son is Jay.", "Jay has one daughter, Cleo.", "Who is Omar's granddaughter?", "Cleo"),
        ("Tori is Max's mother.", "Max is Ben's brother. They have the same parents.", "Who is Ben's mother?", "Tori"),
    ])
    yield from group("word_reference", [
        ("Etta brought a lantern.", "She put it in the attic.", "Where is the lantern?", "attic"),
        ("Nick owns a blue bicycle.", "He left it beside the fountain.", "What color is the bicycle by the fountain?", "blue"),
        ("A fox found a feather.", "It carried the feather to a cave.", "What animal carried it there?", "fox"),
        ("Sana gave a compass to Bill.", "He placed it in a drawer.", "Who put the compass away?", "Bill"),
        ("Theo met a woman named Jane.", "She was holding a violin.", "Who had the violin?", "Jane"),
        ("The crate contains a vase.", "The vase is wrapped in silk.", "What material surrounds the item inside the crate?", "silk"),
    ])
    yield from group("word_correction", [
        ("My dog's name is Pip.", "Correction, my dog's name is Kip.", "What is my dog's name?", "Kip"),
        ("The parcel is in the lobby.", "I moved it from the lobby to the garage.", "Where is the parcel now?", "garage"),
        ("Our team wears orange.", "We changed to purple.", "What color did the team wear originally?", "orange"),
        ("Milo likes pears. Vera likes grapes.", "I got Milo wrong. His favorite fruit is mango.", "What fruit does Vera like?", "grapes"),
        ("I left the scarf in the kitchen.", "Actually, I left the scarf in the study.", "The gloves are in the kitchen.", "Where did I leave the scarf?", "study"),
        ("The chosen word is maple.", "Replace maple with willow.", "Now replace willow with cedar.", "Which word is chosen now?", "cedar"),
        ("The captain is Tess and the cook is Ian.", "Ava replaced Tess as captain.", "Who was captain before Ava?", "Tess"),
    ])

    yield from group("seq_reverse", [
        ("Reverse the order of these words: fern cloud bell", "bell cloud fern"),
        ("My list is oak pine ash elm.", "Write my list in reverse word order.", "elm ash pine oak"),
        ("Reverse the letters in comet.", "Do the same to velvet.", "tevlev"),
        ("Read these words: brick star pond", "Put them in the opposite order, keeping each word intact.", "pond star brick"),
        ("Take the word garden.", "Reverse its letters and use uppercase.", "NEDRAG"),
    ])
    yield from group("seq_sort", [
        ("Sort these words alphabetically: tulip rose daisy iris", "daisy iris rose tulip"),
        ("Here are three words: kite ant map", "Write them in alphabetical order, separated by spaces.", "ant kite map"),
        ("Alphabetize the words: pearl plum peach", "peach pearl plum"),
        ("List these in alphabetical order: bus fan axe", "Now add cat and sort the whole list again.", "axe bus cat fan"),
        ("Keep this list for my next question: fox bear wolf hare", "Give the words in reverse alphabetical order.", "wolf hare fox bear"),
    ])
    yield from group("seq_select", [
        ("Keep only the words starting with b: boat door blue bat stone", "boat blue bat"),
        ("Here are the words: wet sand dry clay", "Return just the second and fourth words, in that order.", "sand clay"),
        ("Remove every occurrence of red from this list: red lime red gold red", "lime gold"),
        ("Remember this list: dog sun dog tree sun", "Remove duplicates and keep the first occurrence of each word in order.", "dog sun tree"),
        ("Take the first letter of each word and join the letters without spaces: silver moon over green", "smog"),
    ])
    yield from group("seq_edit", [
        ("Write this in uppercase: quiet river", "Now do the same for distant hills.", "DISTANT HILLS"),
        ("Our phrase is soft rain falls.", "Replace rain with snow and repeat the updated phrase.", "soft snow falls"),
        ("Change these words to lowercase: WIND LAKE SKY", "wind lake sky"),
        ("Start with the list: pond gate roof", "Swap the first and last words.", "Append hill to that result and give the new list.", "roof gate pond hill"),
        ("Join these words with a single hyphen between adjacent words: stone reed glass", "stone-reed-glass"),
    ])

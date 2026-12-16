"""Fixed English holdout. Depth estimates the number of reasoning steps."""


def cases():
    def group(label, *rows):
        for depth, key, *turns in rows:
            yield label, turns, str(key), depth

    yield from group("household",
        (2, 26, "We used all but 9 of the 35 napkins at breakfast. How many did we use?"),
        (3, 17, "There are four full rows of six jars in my cupboard. I empty one row and take one more jar. How many jars stay in the cupboard?"),
        (2, 52, "After I gave away a dozen eggs I still had 40. How many eggs did I start with?"),
        (3, 13, "I found 22 puzzle pieces under the couch and half that many under the rug. I need 46 to finish. How many am I still missing?"),
        (2, 4, "We have 49 photos for the album. Each page holds nine. Once I've filled as many pages as possible, how many photos are left over?"),
        (3, 21, "There are 7 forks in the dishwasher. That's one third of all our forks. How many forks do we own?"),
        (3, 12, "A bowl held 20 cherries. I ate five, then set aside one fifth of the remaining cherries for my sister. How many are left for everyone else?"),
        (1, 8, "I put away 3 stacks of dinner plates and 5 stacks of saucers. How many stacks did I put away in all?"),
        (3, 15, "I had 38 seed packets. I used eight and split the rest evenly between two drawers. How many went into each drawer?"),
        (1, 33, "A laundry basket and its contents weigh 37 pounds together. The empty basket weighs 4 pounds. How many pounds of laundry are in it?"),
        (4, 27, "I made 11 little gift bags with 4 sweets apiece. I set three bags aside for neighbors, then put one of those back with mine. I ate a sweet from each bag I kept. How many sweets remain in the bags I kept?"),
        (3, 5, "We need 28 matching tiles. We have 11 and can buy more only in packs of 4. How many packs should we buy at minimum?"),
    )
    yield from group("rates",
        (2, 56, "A ferry makes eight crossings a day. How many crossings does it make in a week?"),
        (3, 42, "I'm 18 pages into a novel. If I read 8 pages every 10 minutes for half an hour, how many pages will I have read in all?"),
        (3, 9, "A machine seals 72 envelopes in 6 minutes. At that pace, how many minutes will it need to seal 108?"),
        (3, 5, "I use 2 scoops of cocoa for every 3 cups of milk. How many scoops go with seven and a half cups at that ratio?"),
        (3, 14, "A candle started at 30 cm tall. It gets 4 cm shorter every two hours. How tall in cm is it after eight hours?"),
        (3, 54, "Two artists work for an hour. One draws 5 faces every ten minutes and the other draws 4 in the same time. How many faces do they draw altogether?"),
        (2, 35, "We went 140 miles in 4 hours, stops included. What was our average speed in miles per hour?"),
        (3, 11, "A robot scans 9 shelves per minute. How many more shelves can it scan in four minutes than another robot that scans 25 shelves total in that time?"),
        (3, 8, "Each of three matching sprinklers uses 2 liters a minute. How many minutes can I run all three on a 48 liter tank?"),
        (2, 16, "I use a quarter cup of oats per serving. How many servings can I make with four cups?"),
        (4, 40, "A cart moves 3 meters a second for 8 seconds. It then doubles its speed for 3 seconds and rolls back 2 meters. How many meters ahead of the start is it?"),
        (3, 6, "The line for the slide has 17 people. Every minute exactly five leave and three join. After how many minutes will just five people be in line?"),
    )
    yield from group("money",
        (2, 13, "My wallet has two five dollar bills and three singles worth one dollar each. How many dollars is that?"),
        (3, 17, "The bookstore took 5 dollars off my order and charged me 46 dollars for three equally priced books altogether. What was the original price per book in dollars?"),
        (3, 40, "A bag of five oranges costs 2 dollars. What's the price of one orange in cents at that rate?"),
        (3, 28, "A backpack normally costs 35 dollars. The shop is taking 20 percent off. How many dollars will I pay before tax?"),
        (3, 6, "It costs 9 dollars to rent the skates and 4 dollars for each hour on the ice. How many full hours does a 34 dollar budget allow?"),
        (3, 19, "Three of us share a taxi equally. The fare is 50 dollars and we tip 7 dollars total. How many dollars is my share?"),
        (2, 65, "I gave the cashier a dollar for a postcard costing 35 cents. How many cents should come back?"),
        (4, 24, "We sold 12 programs at 3 dollars each and 5 posters at 4 dollars each. Printing everything cost 32 dollars. How many dollars did we clear?"),
        (2, 8, "A pair of shoes dropped from 54 dollars to 46. How many dollars did the price fall?"),
        (3, 14, "For a 60 dollar day trip, I already have 18 dollars. If I save the rest evenly over three weeks, how many dollars must I save per week?"),
        (3, 2, "Cafe A wants 7 dollars per sandwich. Cafe B offers three for 19 dollars. How many dollars cheaper is buying three at B than at A?"),
        (3, 45, "Dad paid half of a 74 dollar repair bill. I paid the other half plus the entire 8 dollar delivery charge. How many dollars did I spend?"),
    )
    yield from group("clock",
        (2, "00:18", "It's 23:53 and my timer has 25 minutes left. When will it go off? Use 24-hour HH:MM."),
        (3, 43, "My class starts at 10:05 and ends at 11:00. We spend the last 12 minutes cleaning up. How many minutes do we have before cleanup?"),
        (2, "16:45", "How would a clock set to 24-hour time display a quarter to five in the afternoon? Use HH:MM."),
        (3, 20, "The last tram left at 6:48 pm. They run every half hour. If I reach the stop at 6:58 pm, how many minutes will I wait?"),
        (3, "07:42", "My shift starts at 08:15. I need 25 minutes to cycle there and 8 to change. What's the latest I can set off in HH:MM?"),
        (3, 85, "We listened to a podcast from 11:40 am to 1:15 pm with one ten minute pause. How many minutes of audio did we hear?"),
        (3, "12:04", "At noon my wall clock was running six minutes slow. Ten minutes later, what did it show? Give HH:MM."),
        (2, 150, "My playlist is two and a half hours long. How many minutes is that?"),
        (4, "19:10", "The first act starts at 17:50 and runs for 35 minutes. After a 15 minute interval the second act runs for half an hour. Give the finish time in HH:MM."),
        (2, 17, "I finished at 5:13 pm and was due at 5:30 pm. How many minutes early was I?"),
        (3, 4, "There are 70 minutes left in the session. With 14 minute interviews and two minutes between interviews, how many complete interviews can I fit in?"),
        (3, "09:25", "I set a 40 minute timer at 08:55. Halfway through, I cut the remaining time in half. What time will it ring in HH:MM?"),
    )
    yield from group("calendar",
        (1, "April", "Which month comes right before May?"),
        (2, "Friday", "Our flight is two weeks and one day after a Thursday. What day of the week will we fly?"),
        (3, 17, "If the first Sunday in March falls on the 3rd, what day number in March is the third Sunday?"),
        (3, "Tuesday", "Yesterday was the day before Monday. What day of the week is tomorrow?"),
        (3, 6, "A fair opens on April 28 and closes at the end of May 3. April has 30 days. Counting both dates, how many days does the fair run?"),
        (2, "February", "The first rehearsal was in October. The show took place four months later. Which month was the show in?"),
        (3, "Wednesday", "My package is due on Monday. If it takes two extra working days, which day will it arrive? We work Monday through Friday with no holidays."),
        (3, 4, "A 31 day month starts on a Wednesday. How many Saturdays are in it?"),
        (2, "Saturday", "I have a lesson every six days. The next one is Friday. On what day of the week was the previous one?"),
        (3, 9, "I post a photo on June 1 and every four days after that. What day number in June is my third post?"),
        (3, "Sunday", "We arrive Friday afternoon and stay nine nights. What day of the week is checkout the morning after our last night?"),
        (2, 28, "It's March 1 in a year with no leap day. What was yesterday's day number in February?"),
    )
    yield from group("ordering",
        (2, "Nia", "The final three speakers were Cam, Nia and Al, in that order. Who spoke just before Al?"),
        (3, 8, "Twelve people are waiting at the counter. I'm fifth from the back. What number am I from the front?"),
        (3, "rose", "Left to right, the pots hold mint, rose, fern and basil. I reverse the whole row. Which plant is third from the left now?"),
        (3, "Omar", "Bev finished later than Omar. Cal finished before both of them but behind Lin. Who took third place among the four?"),
        (2, 5, "My name is seventh on a list. Two names above mine get erased. What's my position now as a number?"),
        (3, "story", "We have a song, a story and a dance. The story can't be first or last, and the song opens the show. What follows the song?"),
        (3, "Kai", "In line from front to back are Max, Lou, Kai and Jo. Lou steps out. Jo walks to the front. Who's at the back now?"),
        (3, "blue", "A red book sits immediately above a blue one in a stack. A green book is immediately under the blue one. Which color lies between red and green?"),
        (2, 3, "I'm on the ninth step from the bottom. My friend is on the thirteenth. How many steps lie strictly between us?"),
        (4, "Wren", "The race order was Sol, Pat, May, Wren, from first to last. Wren passed May, then Pat passed Sol. Nobody else changed places. Who came third?"),
        (2, "toast", "The words are tower, toast and today. Which comes first in alphabetical order?"),
        (3, "museum", "I stop at the library before the museum and after the cafe. The park comes after the museum. Which of those four stops is next to last?"),
    )
    yield from group("comparison",
        (2, "Tia", "Tia woke up earlier than Clem. Bo slept later than Clem. Who woke up first?"),
        (3, 7, "The red jar has 12 more coins than the blue one. The green jar has 5 more than the blue one. How many more coins does red have than green?"),
        (3, "shorter", "My first route was 2 km. The second was 1800 meters. Was the second route longer or shorter?"),
        (3, "equal", "Hal collected 9 cards on each of four days. Zoe collected 40 and lost four. Who has more of those cards now? Answer Hal, Zoe or equal."),
        (2, 6, "My sister is 16 and I'm 10. How many years older than me will she be in five years? Use whole years."),
        (3, "B", "Store A charges 18 dollars for 6 pens, B charges 10 for 5 and C charges 20 for 8. Which has the lowest price per pen? Give its letter."),
        (3, 4, "I have 28 beads and Val has 20. How many should I hand Val so we'll have the same number?"),
        (3, "tan", "The tan rug is wider than the gray one. The white rug is narrower than the gray one but wider than the black one. Which color rug is widest?"),
        (3, "Jill", "Ivy ran the course in 96 seconds, Jill took a minute and a half, and Zac took 98 seconds. Who finished in the least time?"),
        (1, 11, "Today's high was 23 degrees and yesterday's was 12. How many degrees warmer was today's high?"),
        (4, 3, "One tank holds 60 liters and is half full. A second holds 44 liters and is three quarters full. How many more liters of water are in the second?"),
        (2, "bass", "The drum is louder than the flute but quieter than the bass. Which instrument is loudest?"),
    )
    yield from group("family",
        (2, "grandmother", "I call my father Dad. What's the standard one-word relationship of Dad's mother to me?"),
        (2, "nephew", "Drew and I are sisters. Drew has a son called Tom. Tom is my what?"),
        (3, "aunt", "Fay is Ed's sister and Ed is the father of twins. What do we call Fay's relationship to either twin?"),
        (2, 4, "I'm the youngest of five children and we all share the same parents. How many older siblings do I have?"),
        (3, "daughter", "I'm a girl with one brother. We're our parents' only children. What am I to my brother's father?"),
        (2, "grandson", "A man points to a boy and says, 'His mother is my daughter.' What is the boy to the man?"),
        (3, "cousin", "Rae's mom and my dad are sister and brother. In one common word, what is Rae to me?"),
        (3, 2, "My parents have three sons and four daughters. I'm one of the boys. How many brothers do I have?"),
        (2, "uncle", "What is the usual family term for the brother of my mother?"),
        (3, "niece", "Ada is Rob's daughter. Mel is Rob's sister. Which word describes Ada's relationship to Mel, niece or aunt?"),
        (2, "sister", "We have the same parents, and Jill is their only daughter. I'm their son. What is Jill to me?"),
        (3, "grandfather", "The man waving is the father of the woman who is my mother. What's the standard one-word relationship of that man to me?"),
    )
    yield from group("tracking",
        (3, "porch", "I leave a parcel in a basket by the stairs. Mom carries the whole basket to the porch and brings just the empty basket back. Where's the parcel, stairs or porch?"),
        (2, "Tim", "Sue passes a microphone to Tim and a book to Ray. Ray gives Sue the book back. Who has the microphone?"),
        (3, "green", "I store my key in the red bag. I move everything from red to green and put my phone in the red bag. Which color bag holds the key?"),
        (4, 3, "Five lamps are off. I turn them all on, switch off two, then turn one of the two back on and a different lit one off. How many are lit?"),
        (1, "closed", "I close both doors to the garage and reopen only the small one. Is the big one open or closed?"),
        (4, "C", "Boxes A, B and C hold a ring, a pin and a watch respectively. I trade the contents of A and B, then of B and C. Which box holds the ring now? Give its letter."),
        (3, "Maya", "Maya gives Len her blue cap in exchange for Len's white cap. Len hands the blue cap to Kim. Who's wearing or holding the white one now?"),
        (2, "hall", "My suitcase is in the hall with my sweater inside. I take out the sweater and hang it in the bedroom. Where's the suitcase?"),
        (3, "off", "The sign starts lit. Each tap of the button switches it between on and off. I tap twice, wait a minute, then tap once more. Is it on or off?"),
        (3, "desk", "I move my stamp from a desk to a tray. I leave the stamp on the desk again before carrying the empty tray to the kitchen. Where did the stamp end up?"),
        (3, 7, "My backpack has six books. I take out two, put three new ones in and move the backpack upstairs. How many books are inside?"),
        (4, "Paz", "Lee hands a baton to Paz, who passes it to Ari. Ari hands it back to Lee, who hands it to Paz again. Who has it now?"),
    )
    yield from group("spatial",
        (2, "west", "I'm facing south. Which compass direction is on my right?"),
        (3, 7, "My marker starts on square 10 of a number line. I slide it five units left and two right. Which number is under it?"),
        (3, "east", "The store is directly west of the inn, which is directly west of the pond. Which direction is the pond from the store?"),
        (3, "left", "My bike is on my right as I face the street. I turn to face the opposite way without moving my feet. Which side is my bike on now? Say left or right."),
        (3, 12, "The lift goes from floor 3 up 11 floors, then down 2. The floors are numbered consecutively. Where does it stop? Give the floor number."),
        (3, "north", "I face west and turn a quarter turn clockwise. I walk backward a few steps without turning. Which direction am I facing?"),
        (3, "above", "My photo is hung lower than the clock but higher than the mirror. Is the clock above or below the mirror?"),
        (4, 9, "I walk five blocks east and four north. Going home, I can walk only along north-south or east-west streets on the same grid. What's the fewest blocks back?"),
        (2, "outside", "A box sits entirely inside a tent. A shoe lies outside the tent. Is the shoe inside or outside the box?"),
        (3, "south", "A robot moves 6 tiles north, 8 south and 1 north. In which compass direction is it from its starting tile?"),
        (3, 10, "A garden is 6 meters by 8 meters with four right angles. How long is the straight diagonal path between opposite corners in meters?"),
        (4, "west", "I start facing north, turn right, turn right again and make a final quarter turn clockwise. All three turns are right angles. Which direction am I facing?"),
    )
    yield from group("reference",
        (2, "plum", "I could have a plum or a peach.", "I went with the former. Which fruit did I choose?"),
        (3, "Moss", "Moss is my dog and Flax is my cat.", "The dog knocked a pillow off the couch.", "Which pet did it? Give the name."),
        (3, 18, "There are two ropes, one 36 meters long and the other 24.", "I cut the longer one exactly in half.", "How many meters is either new piece?"),
        (3, "rain", "Here's a sentence to remember. 'Soft rain fell overnight.'", "Which single word in that sentence is the noun?"),
        (3, "Monday", "I have tennis on Monday and swimming on Thursday.", "The one that involves a racket got canceled.", "What day was the canceled lesson scheduled for?"),
        (2, "gold", "We picked red, gold and navy in that order.", "What was the middle color again?"),
        (3, "Dana", "Dana called Tess to ask for directions.", "The caller couldn't find the park.", "Who couldn't find the park?"),
        (3, 11, "My first sketch took 9 minutes and my second took 15.", "The next one took four minutes less than the second.", "How many minutes did the third one take?"),
        (3, "shed", "I keep my rake in the shed and my boots in the cellar.", "The spade goes where the rake is.", "Where should I put the spade?"),
        (3, "flew", "The verbs I'm practicing are jump, fly and sing.", "Take the second verb.", "What's its simple past tense for a bird in flight?"),
        (3, "Ada", "Ada chose a striped scarf. Bo chose a plain one. Vic picked a spotted one.", "The person who chose stripes got a matching hat.", "Who got the hat?"),
        (4, 35, "The window table seats 3. The table by the door seats 5.", "We're using seven tables of the larger kind.", "Every seat has a napkin. How many napkins for those seven tables, one per seat?"),
    )
    yield from group("correction",
        (3, 13, "I checked out 15 books and brought 4 back.", "Oops, I only returned two of them.", "How many of those books do I still have?"),
        (3, "June", "The festival was planned for August.", "They moved it two months earlier.", "Which month is it in now?"),
        (3, "blue", "The invitations have blue borders and green stars.", "Please switch the stars to purple.", "What color should the borders be?"),
        (4, 31, "I need four tickets at 6 dollars each and one program at 5 dollars.", "Actually it's five tickets and the program costs just a dollar.", "What's the new total in dollars?"),
        (3, "Hall", "My teacher's last name is Hill.", "I got the vowel wrong. Replace the i with an a.", "How do I spell the corrected last name?"),
        (3, "14:03", "Our plane was due at 13:45.", "There's an 18 minute delay.", "Give me the new arrival time in HH:MM."),
        (3, "Liam", "I wrote down Liam for drums and Sara for guitar.", "Swap those two assignments.", "Who is playing guitar now?"),
        (4, 20, "I thought we'd need eight napkins for each of three tables.", "Make it five tables instead.", "Wait, four napkins per table will do. How many napkins total now?"),
        (3, "east", "I'll wait at the west end of the field.", "Actually, meet me at the opposite end.", "Which end is that? Give the compass direction."),
        (2, "kiwi", "My shopping list has milk, oats and apples.", "Cross off the apples and add a kiwi. What's the only fruit on my list now?"),
        (3, 8, "I had 45 minutes for the test.", "The teacher added five minutes.", "I've used 42 minutes so far. How many are left?"),
        (4, "Thursday", "Our play was going to open on Saturday.", "It moved one day earlier.", "It moved up another day after that.", "What day of the week does it open now?"),
    )
    yield from group("logic",
        (2, "yes", "Every visitor signed the book. Joe was a visitor. Did Joe sign? Answer yes or no."),
        (3, "unknown", "Only members can borrow a canoe. I am a member. Based on that rule alone, am I definitely allowed to borrow one, definitely barred, or is it unknown? Answer allowed, barred or unknown."),
        (3, "no", "Every tulip in the vase is yellow. One flower in the vase is pink and has no yellow. Could it be one of those tulips? Say yes or no."),
        (3, "Kim", "Kim, Nat and Phil each picked a different number from 1, 2 and 3. Nat picked 2. Phil picked the smallest. Who picked 3?"),
        (3, 6, "In a class of 24, all students play soccer or tennis or both. If 13 play soccer and 17 play tennis, how many play both?"),
        (3, "yes", "All zibs are flims. No flim has a tail. Must every zib be tailless? Answer yes or no."),
        (3, "unknown", "At least one book on the desk is in Spanish. There are five books there, including a novel. Is that novel in Spanish? Give yes, no or unknown using only these facts."),
        (3, 4, "I have lots of socks in each of three colors. What's the fewest socks I must pull out without looking to be sure two are the same color?"),
        (3, "no", "Exactly one of the two bells rang at noon. The small bell rang at noon. Did the large bell also ring then? Reply yes or no."),
        (3, "lime", "The only possible flavors are peach, lime and cherry. Mine has four letters and ends in e. Which flavor is it?"),
        (4, 7, "In a group of 20 people, 8 like jazz and 9 like folk. Four like both. How many like neither?"),
        (3, "yes", "Whenever the red light flashes, the bell rings. Whenever the bell rings, the dog barks. The red light just flashed. Do the rules imply the dog barks? Say yes or no."),
    )
    yield from group("conditions",
        (3, "yes", "To earn a patch you need at least 12 points and two completed hikes. I've got exactly 12 points and finished two hikes. Do I qualify? Say yes or no."),
        (3, "B", "I need a pencil longer than 10 cm but no longer than 14 cm. A measures 10, B measures 14 and C measures 15, all in cm. Which one works? Give its letter."),
        (3, 12, "At the rink the first 30 minutes are free. Each additional 15 minutes costs 3 dollars. How many dollars is a 90 minute visit?"),
        (2, "cold", "Serve the fruit warm only if the oven is free. Otherwise serve it cold. The oven is busy. Should I serve it warm or cold?"),
        (3, "no", "A ticket is valid only on weekdays before 5 pm. It's exactly 5 pm on Wednesday. Is the ticket valid now? Answer yes or no."),
        (3, 8, "Every full set of three finished puzzles earns two points. How many points do 14 finished puzzles earn?"),
        (3, "slow", "The machine goes fast when just one button is pressed and slow otherwise. Both buttons are pressed. Is it fast or slow?"),
        (3, "yes", "We go for a walk if it's dry and either Pat or Lee can come. It's dry, Pat is busy and Lee can come. Do we go? Reply yes or no."),
        (3, 7, "I get a stamp for every lap, up to seven stamps per day. I run five laps in the morning and four that afternoon. How many stamps do I get today?"),
        (3, "van", "For up to five travelers we take a car. For more we take a van. Two of our eight travelers cancel. Should we take the car or van?"),
        (3, "no", "A password in my word puzzle must begin and end with the same letter and have exactly six letters. Does the word level qualify? Say yes or no."),
        (4, "C", "I need a room with at least 20 seats and a screen, for under 50 dollars. A has 24 seats and no screen for 35 dollars. B and C both have screens. B has 28 seats for 50 dollars, C has 20 for 45. Which room works? Give the letter."),
    )
    yield from group("practical",
        (3, 6, "A coach has 40 seats. Two are for teachers and 32 for students. How many seats are still free?"),
        (3, 5, "I'm making kits with two pencils and three markers each. I have 14 pencils and 16 markers. How many full kits can I make?"),
        (2, 8, "To divide one long sandwich into nine pieces, how many straight cuts do I need if each cut divides one piece into two?"),
        (3, 4, "I need 25 printed pages. My printer puts two pages on each side of a sheet and prints on both sides. I have three sheets already. How many more sheets do I need?"),
        (3, "bike", "There's a 25 minute gap until class. The bus takes 19 minutes after a 9 minute wait. I can bike there in 22 minutes. Which gets me there in time, bike or bus?"),
        (3, 15, "I want a post at each end of a straight 42 meter fence and one every 3 meters along it. How many posts is that?"),
        (3, 19, "Toast takes four minutes and eggs take nine. I start both together and then spend ten minutes eating once both are done. How many minutes from starting until I'm done eating?"),
        (2, 7, "Each row of my garden has room for 8 plants. How many rows must I use to fit 51 plants?"),
        (3, 3, "A shelf has 86 cm of space. Each pot takes 25 cm and I want a 4 cm gap between neighboring pots. What's the largest number I can fit in one row?"),
        (3, 14, "We lay 5 rows of 6 floor mats. I already own 16 mats. How many more should I borrow?"),
        (3, 28, "I need to copy pages 14 through 41 of a manual. Including the first and last, how many pages is that?"),
        (4, 10, "My box holds 50 craft sticks. I use six for each of four model houses and four for each of four fences. How many sticks remain?"),
    )


def dialogues():
    yield "first broadcast", [
        "i somehow volunteered to read the school announcements tomorrow",
        "I'm fine with the microphone. It's the long names I'm worried about.",
        "I can talk to the people on the list at lunch today. What do I ask them?",
        "Give me one casual sentence I could use with someone I've never met.",
    ]
    yield "rooftop tale", [
        "I want to write about a rooftop garden that only appears in the fog.",
        "A kid finds it while looking for a kite. What might they hear first?",
        "Let's have the sound come from under a flowerpot.",
        "Write the first three sentences and stop just before the kid lifts it.",
    ]
    yield "snack table", [
        "Help me plan snacks for the last day of book club.",
        "Eight of us are coming. I'd like two small things per person.",
        "I've got ten little rolls and a bag of apples. Each apple makes two snack portions.",
        "How many apples should I cut if all the rolls go out too? Show me how you got it.",
    ]
    yield "different takes", [
        "My friend and I saw the same movie and she loved the ending.",
        "I thought it was rushed. I don't want to ruin the fun for her though.",
        "She just texted asking what I thought. I did love the chase on the roof.",
        "Help me answer honestly in two short sentences, ending with a question.",
    ]
    yield "logo sketch", [
        "We're drawing a logo for a club called Night Readers.",
        "I like the idea of an open book that looks a little like an owl.",
        "It has to work as a tiny black stamp. What details would you leave out?",
        "Talk me through sketching a simpler version in three steps.",
    ]
    yield "weather mixup", [
        "How can it be winter here and summer somewhere else?",
        "I used to think Earth just got closer to the sun in summer.",
        "Can I use a ball and a lamp to picture what's really going on?",
        "As I move the ball around the lamp, which way should its axis point?",
    ]
    yield "two favors", [
        "I promised to water Nina's plants and feed Jay's rabbit on Saturday.",
        "The plants are in the morning and the rabbit gets fed at dusk.",
        "Jay will be back early so he's handling the rabbit. Nina also needs her mail brought in.",
        "Can you make me a checklist of just the things I still have to do?",
    ]
    yield "puzzle clue", [
        "What's a good way to give someone a hint without spoiling a riddle?",
        "The answer to mine is an echo. The person guessing keeps thinking of a shadow.",
        "They're getting closer. They just guessed a recording.",
        "Write one gentle hint without using echo, sound or voice.",
    ]
    yield "bad day on the court", [
        "We lost the final by one point and I'm still annoyed.",
        "I actually played pretty well. I just don't want to hear about next season yet.",
        "Can you help me think of something to say to our captain? She looked crushed.",
        "Keep it about how she made everyone feel included this year.",
    ]
    yield "pocket dictionary", [
        "What does it mean if someone says they're on the fence?",
        "Is it basically the same as saying no?",
        "I'm deciding whether to be in the school play or help backstage.",
        "Show me how I'd use that phrase in a sentence about my choice.",
    ]
    yield "new address", [
        "In my comic there's a town called Pine Bay with a post office in a tree.",
        "The postmaster is a crow named Ink. Who could deliver mail underwater?",
        "I'll use a turtle named Pearl. Actually, let's call the town Reed Bay.",
        "Can you recap the town name, where the post office is and who does each job?",
    ]
    yield "drum practice", [
        "I'd like to get better at keeping a steady beat.",
        "I can tap on my knees but I don't have drums or a metronome.",
        "I do have a clock that ticks every second.",
        "What's a one minute exercise I could try right now with that clock?",
    ]
    yield "trail choice", [
        "My cousin and I have an hour for a walk before lunch.",
        "The hill loop takes 55 minutes and the lake loop takes 35.",
        "We want to stop somewhere for 15 minutes to draw.",
        "Which loop fits, and how much time would we have to spare?",
    ]
    yield "tiny review", [
        "Can you help me review a game where you play as a lost suitcase?",
        "The puzzles are clever but the airport music repeats every twenty seconds.",
        "I want the review to sound like the suitcase wrote it.",
        "Give me a two sentence version with a compliment and a complaint.",
    ]
    yield "recipe notes", [
        "I want to write down my aunt's pancake recipe but she measures everything by eye.",
        "She'll let me watch the next batch. What's worth writing down?",
        "She doesn't want to pause to measure things for me.",
        "Can you make a blank note template I can fill in as she cooks? Four lines max.",
    ]
    yield "misread text", [
        "My teammate replied with just 'fine' and now I think he's mad.",
        "We were talking about switching which part of the presentation we each do.",
        "Maybe he was in a hurry. I really can't tell.",
        "What could I text to check that the switch works for him without guessing his mood?",
    ]
    yield "word lengths", [
        "I keep mixing up the mean and the median.",
        "Say I have three words with lengths 2, 3 and 10.",
        "Could you find both values and show me where each comes from?",
        "What if that last word had 16 letters instead? Which value stays the same and why?",
    ]
    yield "radio drama", [
        "Can we do a scene set in an elevator stuck between the moon and Earth?",
        "You're the operator and I'm the passenger. Tell me why we've stopped.",
        "I press the button marked Tuesday. Stay in character and tell me what happens.",
        "Pause the scene. Suggest two possible titles that refer to that button.",
    ]
    yield "shoe mixup", [
        "I came home from practice with somebody else's sneakers by mistake.",
        "They're white with a green stripe. Mine look the same but have blue laces.",
        "I'll bring them back to the gym before tomorrow's practice.",
        "Write a short team chat message that says sorry and explains how to tell the pairs apart.",
    ]
    yield "window seat", [
        "I'm trying to make a reading spot in my room.",
        "I can use the chair next to the window or the beanbag by the door.",
        "There's good light by the window, but I keep looking out and losing my place.",
        "What's one small change I can try with the chair before giving up on it?",
    ]
    yield "art swap", [
        "We're doing a postcard exchange in art class.",
        "My partner likes sea creatures and I can barely draw a fish.",
        "I've got a blue marker, a pencil and a round lid to trace.",
        "Could you talk me through a jellyfish design using just those things?",
    ]
    yield "unlikely headline", [
        "My cousin says goldfish forget everything after three seconds. Really?",
        "How could anyone even tell what a fish remembers?",
        "Suppose a fish learned to go to a certain color for food.",
        "What would you look for the next day to see if it remembered the color instead of the location?",
    ]
    yield "credit where due", [
        "Our teacher loved my poster and I forgot to mention Sam helped.",
        "Sam came up with the title and I did the artwork.",
        "It feels awkward bringing it up a day later.",
        "Draft a quick note to the teacher that gives Sam credit for the right part.",
    ]
    yield "sound poem", [
        "Help me write a little poem about a laundromat.",
        "I want it to sound like the machines going round.",
        "There's also a single red sock thumping against the glass.",
        "Try four lines with the same first and last line. Include the sock.",
    ]
    yield "deciding what to keep", [
        "I have a whole drawer full of birthday cards.",
        "I don't want to throw away the ones with little stories written inside.",
        "I have room for about ten and maybe thirty have stories. I can take photos.",
        "How could I pick the ten originals to keep without reading everything three times?",
    ]
    yield "late start", [
        "Can you plan a quick warmup for our drawing group?",
        "We have 12 minutes, six people and a pile of old magazines.",
        "Actually we started late, so now we have seven minutes including cleanup.",
        "Give me a schedule I can read out loud with no cutting or gluing.",
    ]
    yield "happy news", [
        "My photo made it into the school calendar!",
        "It's a closeup of a snail and they picked it for March.",
        "I want to tell my grandma. She's the one who noticed the snail first.",
        "Can you make it a playful thank you that mentions which month to look for?",
    ]
    yield "quiet invitation", [
        "I'm inviting the new kid to eat lunch with us.",
        "Our usual table gets pretty loud and he said he likes quiet places.",
        "A couple of us could sit out in the courtyard instead.",
        "How can I offer that option without making him feel like he's putting us out?",
    ]
    yield "mystery box", [
        "Let's play a guessing game. I have something in a box.",
        "It's smaller than a tennis ball, made of metal and has a hole in it.",
        "I just realized 'metal' was wrong. It's plastic, and I use it when I sew.",
        "Give me your best guess and one question that would help check it.",
    ]
    yield "field notes", [
        "I'm keeping a notebook of birds I see from my kitchen.",
        "This morning there were three crows at eight and two robins at nine.",
        "One correction, those first birds were ravens. At noon I saw another robin.",
        "List the sightings in time order and give me a total count of birds seen, counting each sighting.",
    ]

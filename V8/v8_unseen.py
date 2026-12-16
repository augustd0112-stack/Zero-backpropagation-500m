"""Independent, deterministic short-answer probes. Numeric answers use the requested units."""


def cases():
    """Yield category, user utterances, exact answer, and arithmetic step count."""
    words = "zero one two three four five six seven eight nine ten eleven twelve".split()

    def problem(group, question, value, steps):
        assert type(value) is int and value > 0
        return "math-" + group, [question], str(value), steps

    for name, a, b, c, d in (
        ("Rina", 4, 9, 3, 2),
        ("Mateo", 7, 6, 5, 4),
        ("Kim", 5, 8, 4, 3),
        ("Owen", 8, 11, 6, 5),
    ):
        yield problem("stock", f"Of the {a*b+12} books on a cart, {b} went to the library. A teacher then added {c} stacks of {a} books apiece. How many are on the cart now?",
                      a*b+12-b+c*a, 3)
        yield problem("stock", f"A baker filled {b} trays with {a} rolls each. After setting {c} rolls aside for lunch, the baker sold all but {d} of the rest. How many rolls did customers buy?",
                      b*a-c-d, 3)
        yield problem("stock", f"Yesterday a shelter used {a} cans of food in the morning and {c} that evening. It has used that same amount every day for {b} days, including yesterday. How many cans has it used in those {b} days?",
                      (a+c)*b, 2)
        yield problem("stock", f"After {name} donated {c} puzzles and received {d+6} new ones, the collection stood at {a*b}. How many puzzles did {name} start with?",
                      a*b-d-6+c, 2)

        yield problem("cash", f"{name} pays with a $100 bill for {a} notebooks at ${b} each and one pen for ${c}. With no tax, how many dollars in change should come back?",
                      100-(a*b+c), 3)
        yield problem("cash", f"At a produce stand, four pears cost ${4*d}. {name} buys {b} pears at that rate and a melon for ${a}. How many dollars is the bill?",
                      d*b+a, 3)
        yield problem("cash", f"A school play sold {b} adult seats for ${a+5} each and {a} child seats for ${c} each. After paying ${b+10} to rent the room, how many dollars remained?",
                      b*(a+5)+a*c-b-10, 4)
        yield problem("cash", f"{name} saved ${a} a week for {b} weeks, then spent ${c} on a snack. A cousin matched every dollar left in the savings jar. How many dollars are in the jar after the match? It started empty.",
                      (a*b-c)*2, 3)

        yield problem("time", f"A ferry pulls out at 8:{10+a:02d} a.m. and docks at 9:{20+b:02d} a.m. It spends {c} minutes of the trip stopped at a second pier. For how many minutes is it moving?",
                      70+b-a-c, 3)
        yield problem("time", f"Practice lasts {d} hours and {a+10} minutes. Warmups take {b} minutes, and the team spends another {c} minutes cooling down. How many minutes are left for drills?",
                      d*60+a+10-b-c, 4)
        yield problem("time", f"A podcast has {a} episodes lasting {b+10} minutes each. {name} listens to all of them in order, pausing for {d} minutes between consecutive episodes, then plays a {c}-minute bonus clip immediately after the last episode. How many minutes pass from start to finish, including the bonus clip?",
                      a*(b+10)+(a-1)*d+c, 5)
        yield problem("time", f"A clock is {a} minutes fast. It shows 3:{b+20:02d} p.m. The bus is due at 4:00 p.m. sharp, by the correct time. How many more minutes until the bus is due?",
                      60-(b+20-a), 2)

        yield problem("length", f"A {a}-meter ribbon is trimmed by {b} centimeters at each end. What length in centimeters remains?",
                      a*100-2*b, 3)
        yield problem("length", f"{name} walks {a} full laps of a track that measures {b*50} meters per lap, then walks {c*10} meters farther. How many meters short of 5000 meters is that?",
                      5000-(a*b*50+c*10), 3)
        yield problem("length", f"A trail is {a} kilometers long. The first {b*100} meters are paved. The rest is divided into {d} equal dirt sections. How many meters long is each dirt section?",
                      (1000*a-b*100)//d, 3)
        yield problem("length", f"Each shelf needs two side strips {a*10} cm long and one back strip {b*10} cm long. How many centimeters of strip material are needed to build {c} shelves, with no waste?",
                      (2*a*10+b*10)*c, 3)

        yield problem("fraction", f"A class picked {a*12} plums. They gave one third of the plums to the cafeteria and ate half of what was left. How many plums did they have after that?",
                      a*4, 4)
        yield problem("fraction", f"Three quarters of the {b*8} seats in a hall were occupied. Then {a} people left and {c} others took seats. How many seats were occupied at the end?",
                      b*6-a+c, 4)
        yield problem("fraction", f"{name} has finished two fifths of a book. The {a*3} pages still unread will be split evenly over three nights. How many pages are in the whole book?",
                      a*5, 3)
        yield problem("fraction", f"A jug held {b*6} cups of water. {name} poured out 1/3 of the original amount for herbs and 1/6 of the original amount for flowers. How many cups remain?",
                      3*b, 4)

        yield problem("percent", f"A ${a*12} backpack is marked down 25%. Shipping adds a flat ${d}. What is the final cost in dollars?",
                      a*9+d, 3)
        yield problem("percent", f"A choir had {b*10} members in March. Membership grew by 20% in April. In May, {c} singers left and nobody joined. How many members did the choir have at the end of May?",
                      b*12-c, 3)
        yield problem("percent", f"In a batch of {a*20} tiles, {a*c} were chipped and another {a} were cracked. No tile had both defects. What percentage had either defect? Give just the number.",
                      5*(c+1), 3)
        yield problem("percent", f"After a 10% discount, a jacket costs ${9*b}. How many dollars would two jackets have cost at the original price?",
                      20*b, 3)

        yield problem("comparison", f"Lane collected {b} shells. {name} collected {c} more than Lane, and Jay collected twice as many as {name}. How many shells did the three collect altogether?",
                      b+3*(b+c), 4)
        yield problem("comparison", f"The red team scored {a*8} points. That was {b} fewer than the blue team scored. The green team scored {c} fewer than blue. How many points did green score?",
                      a*8+b-c, 2)
        yield problem("comparison", f"Two boxes hold {2*b+c} markers altogether. The larger box has {c} more markers than the smaller one. How many markers are in the smaller box?",
                      b, 2)
        yield problem("comparison", f"{name} has three times as many beads as Pat. If Pat has {b} beads and {name} passes {c} beads to Pat, how many more beads does {name} have than Pat now?",
                      3*b-c-(b+c), 4)

        yield problem("ratio", f"The ratio of red marbles to white marbles in a bag is 2 to 3. There are {5*a} marbles in all. How many white ones are there?",
                      3*a, 3)
        yield problem("ratio", f"A recipe calls for {d} cups of rice for every {b} cups of broth. With {b*c} cups of broth, how many cups of rice will keep the same proportions?",
                      c*d, 2)
        yield problem("ratio", f"For every three oak trees, a park has five maples. There are {2*b} more maples than oaks. How many of these trees are there in total?",
                      8*b, 4)
        yield problem("ratio", f"A printer makes {a*6} labels in {a} minutes at a steady pace. If it runs for {b} minutes and {d} labels come out smudged, how many clean labels does it print?",
                      6*b-d, 3)

        yield problem("words", f"{name} opened {words[a]} packets of {words[b]} stickers apiece and gave {words[c]} stickers to a friend. How many of the new stickers did {name} keep?",
                      a*b-c, 2)
        yield problem("words", f"A farmer packed {words[a]} dozen eggs. After {words[c]} eggs broke, the farmer added {words[b]} more eggs. How many intact eggs were there then?",
                      12*a-c+b, 3)
        yield problem("words", f"Each of {words[b]} tables seats {words[a]} guests. If {words[c]} tables are completely empty and the others are full, how many guests are seated?",
                      (b-c)*a, 2)
        yield problem("words", f"A yard has {words[a]} bicycles and {words[d]} tricycles. Each has its usual number of wheels. How many wheels are there in all?",
                      2*a+3*d, 3)

        yield problem("relevance", f"Bus {a+20} has {b*6} passengers as it reaches 12th Street. At that stop {c} get off and {a} board. How many passengers leave the stop on the bus?",
                      b*6-c+a, 2)
        yield problem("relevance", f"In room {100+a}, each of {b} students needs {c} sheets of blue paper. The teacher has {d} blue sheets and 40 yellow sheets. How many additional blue sheets are needed?",
                      b*c-d, 2)
        yield problem("relevance", f"A museum opened in 1984. On Monday it welcomed {a*20} visitors, including {b} teachers. Tuesday brought {c} fewer visitors than Monday. How many visits were recorded over both days?",
                      40*a-c, 2)
        yield problem("relevance", f"{name}, age {a+8}, has a goal of reading {b*20} pages this week. After reading {c*5} pages on each of the first two days, how many more pages are needed?",
                      b*20-c*10, 2)

        yield problem("geometry", f"A rectangular garden measures {b+6} meters by {a} meters. A gate fills {d} meters of its boundary. How many meters of fencing would cover the rest of the boundary?",
                      2*(b+6+a)-d, 3)
        yield problem("geometry", f"A square mat is {a} feet on each side. A rectangular rug is {b+10} feet long and {a} feet wide. By how many square feet does the rug exceed the mat in area?",
                      (b+10)*a-a*a, 3)
        yield problem("geometry", f"A rectangular box is {b} cm long, {a} cm wide and {c} cm tall inside. If {d} cubic centimeters of its interior are occupied, how many cubic centimeters are empty?",
                      b*a*c-d, 3)
        yield problem("geometry", f"A rectangular playground has a perimeter of {2*(a+b+10)} meters. Its width is {a} meters. How many meters long is it?",
                      b+10, 2)

    for topic, question, answer in (
        ("vocabulary", "Which means the same as tiny, small or loud?", "small"),
        ("vocabulary", "Choose the opposite of narrow from wide and short.", "wide"),
        ("vocabulary", "A path was damp after a shower. Was it wet or dusty?", "wet"),
        ("vocabulary", "If Amy borrows Ben's pencil from Ben, who lends the pencil?", "Ben"),
        ("vocabulary", "Which word names a sound, whisper or velvet?", "whisper"),
        ("knowledge", "What planet do humans live on?", "Earth"),
        ("knowledge", "What is frozen water called?", "ice"),
        ("knowledge", "What shape has exactly three straight sides?", "triangle"),
        ("knowledge", "What is the first month of the year?", "January"),
        ("knowledge", "Which organ pumps blood around the human body?", "heart"),
        ("logic", "Nia is older than Lee. Lee is older than Al. Who is youngest?", "Al"),
        ("logic", "If today is Wednesday, what day was the day before yesterday?", "Monday"),
        ("logic", "A spoon is in a cup. I carry the cup with the spoon inside to the kitchen. Which room is the spoon in?", "kitchen"),
        ("logic", "All the badges in this box are round. Can a square badge be in this box? Answer yes or no.", "no"),
        ("logic", "The blue car finished ahead of the red car but behind the gold car. Which color car finished second among these three?", "blue"),
    ):
        yield topic, [question], answer, 0
    for dialogue, answer in (
        (["My dog's name is Bean.", "What is my dog's name?"], "Bean"),
        (["I put my keys in the drawer.", "I moved them to my bag.", "Where are my keys now? Answer with one noun."], "bag"),
        (["Nell likes pears. Bo likes apples.", "Who likes pears?"], "Nell"),
        (["Remember the word coral.", "My jacket is gray.", "Which word did I ask you to remember?"], "coral"),
        (["I live in Lima.", "My cousin lives in Quito.", "Which city do I live in?"], "Lima"),
    ):
        yield "memory", dialogue, answer, 0

"""Additional semantic clauses for the technology inventory, in topic order."""


def details():
    for block in (_COMPUTING, _PROGRAMS, _INTELLIGENCE, _MAKING, _GAMES, _TRANSPORT):
        for row in block.strip().splitlines():
            yield tuple(row.split("|"))


_COMPUTING = """
new technology|a familiar shape can tell you how to use a brand new tool|a new gadget had to explain itself without a screen
computers|the same bits can represent a sound or a picture depending on their interpretation|your computer turned the colors in a drawing into musical notes
computer hardware|moving data between parts can take longer than the calculation itself|each transfer left a glowing trail between the parts
desktop computers|a removable side panel turns a closed box into a visible map of connections|the case unfolded into a diagram of every part inside
laptops|the hinge determines both the viewing angle and how the machine folds away|the screen could slide sideways to reveal a second workspace
processors|a calculation can finish early and still have to wait for an earlier result|every instruction carried a list of the results it needed
graphics cards|many pixels in a picture can be shaded independently at the same time|each pixel could ask only its four nearest neighbors for help
graphics memory|doubling both dimensions of an image gives it four times as many pixels|a game had to fit an entire city into one sheet of textures
computer memory|two open documents can share the same copy of a font|each open window showed the space occupied by its contents
data storage|a tiny thumbnail can save a gallery from opening every full sized picture|opening a folder revealed a miniature landscape of its contents
motherboards|a tiny connector can carry signals between several much larger components|the board had to fold along the spaces between components
computer cooling|a stack of thin fins exposes more surface to moving air|warm air became visible as colored ribbons inside the case
computer benchmarks|two computers with identical average speeds can have very different pauses|a benchmark showed every pause as a gap in a melody
computer displays|two screens can show the same number of pixels at very different physical sizes|one window stretched continuously across a watch and a wall
frame rates|evenly spaced frames can make a slow pan feel remarkably steady|the time between frames followed the beat of a song
keyboards|the raised marks on two home keys help fingers find their way without looking|each key changed shape to suggest its current function
pointing devices|a cursor can move farther for a fast swipe than a slow one of equal length|the cursor grew larger whenever it approached a tiny target
game controllers|a brief vibration can give a virtual button a convincing physical click|you could tell which surface a character crossed by touch alone
headphones|a tiny difference between the two channels can shift the apparent location of a sound|each instrument seemed to move around a room as it played
document printers|a pattern of separate black dots can look gray from a distance|a page revealed a second image when viewed from across the room
smartphones|a small change in thumb position can hide the very button being pressed|the controls moved to whichever side your thumb approached
tablets|a floating toolbar can cover exactly the part of a drawing being edited|the empty space around your sketch became the toolbar
wearable technology|a short pattern of taps can convey a message without a visible screen|your watch described the passage of time through changing textures
handheld computers|the same fingers often have to hold the device and reach its controls|the back of a handheld became a second touch surface
game consoles|one shared screen can show several views of the same game world|the screen split only when the players wandered apart
retro computing|one tiny tile can become a floor or a wall by changing its colors|an entire town had to fit into eight repeating tiles
operating systems|a single processor can give several programs turns so quickly that they seem simultaneous|you could slow time to watch each app take its turn
linux|the desktop and the underlying operating system can be changed separately|each project opened into a desktop built specifically for its tools
windows computers|a window can keep its place in a layout while its contents change completely|your windows arranged themselves according to which files belonged together
mac computers|one trackpad gesture can reveal windows hidden behind the current one|each desktop looked like a separate page in a giant notebook
android devices|a widget can bring one useful part of an app onto the home screen|the home screen held miniature tools instead of app icons
web browsers|the same page can rearrange its contents as a window becomes narrower|tabs formed branches showing how you reached each page
internet connections|a long delay before the first reply can coexist with a very fast download|you could watch every message take its own path across a map
cloud computing|a small device can display the result of a calculation performed somewhere else|a cloud workspace followed a project from a tablet to a wall display
computer servers|a short request can wait behind a much longer job in the same queue|each waiting job could display its progress as a moving dot
virtual machines|two virtual computers can share one physical processor while running different operating systems|you could pause a whole computer and resume it on another desk
"""


_PROGRAMS = """
programming|a tiny change in the order of two instructions can reverse the result|a program had to explain every choice using a little drawing
python programming|a change in indentation can move a calculation into a loop|every repeated line left a visible mark in the margin
javascript programming|a button can respond to a click long after the page first appears|every click left a trail showing which parts of the page changed
webpage structure|a heading can serve as both a title and a navigation landmark|a page could be explored using only its headings
web styling|one style rule can reshape hundreds of elements at once|the whole layout followed the proportions of a single letter
java programming|different classes can offer the same action while carrying it out in different ways|a drawing program could add new shapes without changing its tools
rust programming|borrowing a value lets a function inspect it without taking ownership|each borrowed value left a temporary thread back to its owner
lua scripting|a small script can change how an object responds without changing its appearance|a game changed one object rule every time the sun rose
block programming|the shape of a block can show where an instruction fits|you could fold a group of blocks into a new piece
systems programming|two layouts for the same records can require different amounts of empty space|every unused byte appeared as a gap on a shelf
building software with reusable components|two clocks can share a display while measuring entirely different things|every component included a miniature demonstration of its controls
low level programming|a single instruction can move a value without changing its bits|each instruction had its own sound in a slow motion program
software automation|a repeated action can behave differently once its first pass has changed the starting point|a repeating routine had to recognize when its work was already done
programming functions|a function can return another function with a detail already filled in|a recipe could produce a smaller recipe tailored to one ingredient
recursion|each nested call can pause while a smaller version solves part of the problem|each branch of a tree contained a miniature copy of the tree
algorithms|a good first question can remove half the possible answers|you had to find a hidden number using only comparisons
sorting algorithms|two correct sorting methods can leave equal items in different relative orders|every card had a secret color visible only after sorting
pathfinding|a route with more steps can cost less when some tiles are slower than others|each tile on a map took a different amount of time to cross
data structures|the last item added to a stack is the first one available|a bookshelf could only be reached from one end
debugging|the first visible symptom can appear many steps after the original mistake|you could rewind a program to the first unexpected change
software testing|an empty list can reveal a hidden assumption that every collection has a first item|every feature had to work with exactly one item and with none
code organization|a name can reveal the purpose of several lines before you read them|someone had to understand your program from its function names alone
compilers|a constant expression can be calculated before the program ever runs|the compiler highlighted everything it could work out in advance
program interpreters|an interpreter can show a changing variable after each instruction|a tiny program played like an animation you could pause anywhere
code editors|matching highlights can reveal which closing bracket belongs to a distant opening bracket|related lines pulled closer together whenever you selected a variable
terminal interfaces|the text produced by one tool can become the input to another|a row of small text tools could rearrange a story
building websites|the first visible link can shape how visitors understand the rest of a site|every page had to be reachable with just two choices
app design|an undo button can change how willing people are to try an unfamiliar feature|every action showed a tiny preview before it took effect
software interfaces|two services can exchange information without sharing the same internal design|every request had to fit on a postcard
data formats|a small change in nesting can move a value under an entirely different heading|one file had to make sense as both a table and a tree
databases|a matching field can connect two tables without copying all their contents|a library catalog could show every path between two books
interface design|a group of closely spaced controls can look related without any visible border|the interface had to communicate groups using only empty space
accessible design|a label and a shape can preserve meaning after every color disappears|every action had to make sense through sound alone
open source projects|a small example can show newcomers exactly where a feature begins|each contributor added one tiny demonstration alongside each change
version control|two versions of a project can share a long history before taking different directions|you could explore every abandoned idea as a branch on a tree
software performance|speeding up a rare operation may barely change the overall waiting time|every pause in an app appeared as a colored stripe
caching|remembering just the last result can help when the same request repeats|a tiny cache could keep only three objects from a changing collection
parallel computing|the last worker to finish can determine when the whole group moves on|each worker could trade unfinished tasks with an idle neighbor
computer simulations|a small change in the starting arrangement can produce a different pattern much later|two imaginary cities began with the same streets but different daily schedules
"""


_INTELLIGENCE = """
artificial intelligence|a task that looks simple can depend on a surprising amount of background knowledge|an assistant had to learn the rules of a fictional world from a map
machine learning|a pattern can fit every example so far and still miss the next one|the examples followed two different rules that agreed until the final case
neural networks|a few simple threshold units can combine signals into an exclusive choice|each neuron lit up whenever its favorite combination of signals appeared
language models|the word following a blank can change which earlier word makes sense there|a missing word had to satisfy two different meanings at once
building models|a useful map can preserve connections while distorting the distances between stops|the model could keep only three features of the original system
conversational software|a short reply can refer to a choice mentioned several turns earlier|two characters remembered different parts of the same conversation
text tokenization|two words of equal length can break into very different numbers of pieces|a tiny vocabulary had to describe a city using reusable word fragments
context in language models|a name near the beginning can decide who a later pronoun refers to|one earlier clue changed the meaning of the final line
semantic representations|two words can be close in meaning even when they share no letters|words moved closer together whenever they appeared in similar situations
attention in neural networks|one word can draw information from several distant places in a passage|you could follow a glowing line from each word to its strongest clue
collections of examples|a hundred copies of one example add no new situations to the collection|one rare example revealed a whole missing category
model construction|one set of connections can carry out the same operation at several different steps|a tiny circuit could solve a longer problem by revisiting its own output
generative models|a small change in an early choice can alter every later detail|three imaginary worlds had to grow from the same first sentence
machine reasoning|a clue that rules out one possibility can make a different clue decisive|every conclusion had to point back to the clues it used
compact neural models|rounding can collapse two slightly different numbers into the same stored value|a network had to make decisions using only three possible connection strengths
local computing|a device can finish a local calculation while its network connection is completely absent|a pocket computer had to help organize an expedition without a connection
writing prompts|changing the intended audience can change which details deserve an explanation|the same explanation had to work for a beginner and an inventor
software agents|a plan can become unnecessary when an earlier step already achieves the goal|a virtual helper had to check the room before choosing its next move
factual accuracy in language models|a fluent explanation can still contain a date that contradicts its own timeline|each claim had to fit on a timeline beside its supporting evidence
computer vision|two very different objects can cast almost identical silhouettes|a camera could see only outlines until it chose a second viewpoint
speech recognition|the sounds around a word can blur the boundary between it and the next word|a listener had to locate every word boundary without hearing any pauses
recommendation systems|two people can like the same game for completely different reasons|a recommendation had to introduce something unfamiliar while keeping one favorite feature
evaluating intelligent systems|renaming every character in a puzzle can reveal dependence on familiar names|all the same clues appeared in a completely different setting
understanding neural networks|changing one input at a time can reveal which differences affect a decision|each hidden unit could show the input that changed its response most
"""


_MAKING = """
creative engineering|one folded edge can make a sheet of paper much harder to bend|a single sheet had to become both a container and its lid
building personal projects|the first working version can reveal a more interesting problem than the original one|your project had to serve a second purpose when folded away
prototyping|a paper button can reveal an awkward reach before any electronics exist|someone had to use a mockup while you moved the paper screens
robotics|a robot can use the same wheel motion to move and estimate distance|a tiny robot had to navigate a room using only floor patterns
robot grippers|a soft surface can touch more of an uneven object than a rigid one|a robot had to carry a sponge and a marble together
robot movement|a walking pattern can keep several feet planted while the others move|a robot had to leave a repeating pattern of footprints
collective robotics|a shared pattern can emerge even when each robot sees only its nearest neighbors|a group of robots had to form a circle without a leader
embedded computing|one button can trigger different actions depending on how long it stays pressed|a tiny clock had to communicate using just one blinking light
arduino projects|a changing sensor reading can control the interval between two flashes|a model garden turned imaginary rainfall into a pattern of light
raspberry pi projects|a small computer can turn an ordinary display into a dedicated information board|a desk display showed an entire week as a miniature landscape
connected gadgets|the same signal can start several different responses around a room|all the lights in a model house followed one imaginary sunrise
electronic circuits|two simple switches can represent a choice between either input and both together|a paper diagram had to show every possible position of three switches
sensor design|an average can smooth out random variations while making sudden changes less visible|a sensor showed both its newest reading and a fading history
programmable lights|a moving dot can be an illusion made by stationary lights taking turns|a row of lights had to suggest a wave moving through water
electronic paper displays|a page can remain visible after the display stops updating|a wall calendar changed only the tiny part showing the current day
computer aided design|a shared dimension can change a lid and its matching box together|every part of a model resized when you moved one corner
printing solid objects|a curved surface can be built from many thin flat outlines|a staircase gradually turned into a smooth arch as the layers became thinner
building with interlocking bricks|turning one piece sideways can change which directions the rest can grow|an entire skyline had to use only two shapes of brick
gear mechanisms|two touching gears turn in opposite directions when their outer teeth mesh|a row of gears made three tiny dancers turn at different speeds
moving mechanisms|a point near a pivot travels less distance than a point near the tip|one turning wheel had to draw a flower with a moving pencil
"""


_GAMES = """
video games|the same jump can feel different when the camera follows it differently|a game rewarded noticing small changes instead of moving quickly
game development|a temporary block can test whether a jump feels right before any artwork exists|the whole game grew from one satisfying movement
minecraft|the same blocks can form a landmark above ground and a guide through tunnels below|a village grew vertically around a waterfall instead of spreading across a plain
redstone builds|a short delay can turn simultaneous signals into a visible sequence|a single button started a wave of lamps through an underground station
game mods|changing how one object behaves can give familiar rooms a new purpose|every ordinary doorway opened onto the same room at a different time
building games in roblox|a checkpoint can make a difficult jump feel like an invitation to experiment|two players had to build each other a path across a gap
terraria|a vertical tunnel can connect places with completely different surroundings|a town continued underground with a different neighborhood at every depth
farming games|one crop can connect a daily routine to a whole season of planning|each season revealed a different path through the same farm
creature collecting games|a habitat can hint at a creature before the player ever sees it|every creature left a different kind of track after rain
sandbox games|a simple interaction between two materials can become the basis of an elaborate machine|every object remembered the last surface it touched
multiplayer games|two players with different views can each hold half of a useful clue|one player could move the platforms while another could see the destination
single player games|returning to the same place can reveal how much the character has changed|the opening room became the final puzzle after a long journey
strategy games|an apparently useless move can leave more choices available on the next turn|every move changed which tiles would be available two turns later
platform games|the shape of a jump can matter as much as its maximum height|every platform shifted a little whenever the character landed
puzzle games|a single fixed tile can remove several possible solutions at once|the first puzzle taught a rule that became the final puzzle itself
rhythm games|a silent beat can be just as important to a pattern as a loud one|the player controlled the pauses while the game supplied the notes
games with changing runs|the order of familiar rooms can change which abilities are useful early on|one room stayed exactly the same through every changing journey
adventure games|a small object found early can gain a different meaning much later|two towns told completely different stories about the same statue
city building games|a bridge can turn the edge of a neighborhood into its busiest meeting place|the entire city grew around a train station on an island
speedrunning|a route with fewer movements can take longer if it includes a forced wait|the quickest route changed each time a clock struck a new hour
game characters|a small recurring routine can make a place seem active between visits|a shopkeeper changed the window display after each of your discoveries
game level design|a distant tower can guide someone through a maze of narrow streets|the destination stayed visible even while the path kept changing
building fictional worlds|a worn path can reveal a daily ritual without a line of dialogue|every town marked its oldest memory with the same mysterious color
procedural worlds|a shared starting value can recreate a landscape without storing every hill|each island had a different shape but shared the same winding river
teaching a game|the shape of the first room can suggest which movement to try|the opening challenge explained every control without a single word
game engines|the same scene can be viewed from several cameras without copying its objects|the player could switch between the views of every moving object
computer graphics|a flat image can suggest depth through overlap and relative size alone|a whole landscape had to feel deep using only flat paper shapes
shaders|a surface can appear bumpy even when the underlying shape is perfectly flat|the same object changed from glass to velvet as you walked around it
virtual lighting|a shadow can reveal an object that lies outside the camera view|the only clue to a hidden room was a patch of reflected light
game artwork|a character can remain recognizable after every interior detail disappears|each character could be distinguished by its outline in a tiny window
visual effects in games|the fading trail behind an object can reveal its previous direction|every footstep left a tiny constellation that slowly disappeared
virtual reality|a familiar object can give an otherwise empty room a sense of scale|you could explore the same room at the size of a small beetle
augmented reality|a label can stay visually attached to an object as the viewpoint changes|every book on a shelf revealed a tiny scene above its cover
"""


_TRANSPORT = """
cars|the shape of a window changes how much of the surroundings passengers can see|the back seats faced a panoramic window overlooking the passing landscape
electric cars|a flat cabin floor can leave more room for bags between seats|a parked car could unfold into a tiny reading room
racing games|a familiar track can feel completely different when approached from the opposite direction|the same fictional course had a different finish line every lap
trains|the front and back of a long train can occupy two different curves|you could see an entire mountain railway through a transparent model hillside
urban transit|a transit diagram can stretch a short distance to make a busy junction readable|the map showed travel time instead of physical distance
bus routes|two routes can share a street for several stops before reaching different neighborhoods|every bus route met another one beside a public garden
traffic flow|a moving queue can travel backward while every individual vehicle moves forward|a miniature city showed each waiting minute as a colored dot
transport networks|one new connection can shorten several journeys between places far from either endpoint|a ferry route linked two railway lines on opposite sides of a lake
airplanes|a row of small windows can turn a wide landscape into separate framed views|the cabin ceiling showed a moving map of the clouds above
airports|one large hall can bring together people headed toward completely different time zones|each departure area displayed the changing daylight at its destination
boats|a floating dock can rise with the water while staying beside the same shore|a floating library visited a different canal neighborhood each morning
space exploration vehicles|a distant rover can finish a short observation before a reply arrives from home|a rover had to choose one picture to explain an unfamiliar landscape
moving people through buildings|skipping intermediate floors can shorten the journey for people heading to the top|a tall building had a tiny central station halfway up
"""

"""Manually authored technology concepts for the conversational compiler.

Each row links lexical cues to a topic, two dimensions, a plausible causal
pair and an activity. The compiler supplies discourse structure and grammar.
"""


def topics():
    for group in (_COMPUTING, _PROGRAMS, _INTELLIGENCE, _MAKING, _GAMES, _TRANSPORT):
        for line in group.strip().splitlines():
            yield tuple(line.split("|"))


_COMPUTING = """
tech technology technologies gadgets gadget|new technology|everyday usefulness|the surprise of a new idea|a simpler interface|a much wider audience|redesign a favorite gadget around a single button
computer computers computing pc pcs|computers|speed|room to experiment|a better balance between parts|smoother performance across several tasks|sketch a computer for someone with a tiny desk
hardware components component|computer hardware|raw performance|how well the parts work together|one slow component|a queue of waiting tasks|trace a picture from storage to the screen
desktop desktops workstation workstations|desktop computers|a compact case|space for upgrades|a roomier layout|easier access to individual parts|draw two layouts for the same collection of parts
laptop laptops notebookcomputer ultrabook ultrabooks|laptops|portability|a comfortable workspace|a thinner design|less space for cooling|design a laptop around your most common daily task
processor processors cpu cpus|processors|single task speed|doing several things at once|more independent cores|shorter waits for parallel tasks|divide a stack of puzzles among imaginary workers
gpu gpus graphicscard graphicscards radeon nvidia geforce rtx|graphics cards|smooth motion|fine visual detail|more parallel arithmetic|faster work on large batches of pixels|draw a picture by shading several rows in parallel
vram framebuffer|graphics memory|detailed textures|space for larger scenes|reusing the same texture|more room for other visual details|build a tiny landscape from three repeating patterns
ram dram ddr sdram|computer memory|fast access|room for more open applications|a larger working area|less swapping between memory and storage|model open apps with cards on a small table
ssd ssds nvme hdd disks disk storage|data storage|quick loading|space for a growing collection|grouping related files|fewer separate reads during startup|choose which files a game should load first
motherboard motherboards mainboard chipset|motherboards|a tidy layout|room for extra connections|more space between connectors|easier access to neighboring parts|map the connections between five imagined computer components
cooling thermals heatsink heatsinks airflow|computer cooling|quiet operation|steady performance|a clearer path for air|less heat collecting in one spot|draw the airflow through two imaginary computer cases
benchmark benchmarks benchmarking|computer benchmarks|typical speed|the slowest moments|a longer test|a clearer picture of sustained performance|compare two imaginary machines using both average and worst times
monitor monitors display displays screens screen ultrawide|computer displays|sharp text|smooth movement|a wider workspace|fewer switches between windows|arrange three windows for a task you do often
refresh framerate fps hertz|frame rates|steady motion|the highest possible peak|more consistent frame timing|a smoother sense of motion|compare evenly spaced dots with a clustered row of dots
keyboard keyboards keycaps keycap keypress keypresses|keyboards|the feel of each key|the layout|moving common keys closer together|shorter finger movements|design a keyboard for typing one favorite phrase
mouse mice trackpad trackpads touchpad|pointing devices|precision|quick movement|a larger target|fewer missed clicks|sketch two menus for someone using a tiny trackpad
controller controllers gamepad gamepads joystick joysticks|game controllers|comfortable controls|precise feedback|a consistent button layout|faster switching between games|map a favorite game onto four buttons
headphones earbuds headset headsets|headphones|clear detail|a sense of space|slightly different timing in each ear|a stronger sense of direction|draw where each sound belongs in a virtual room
printer printers inkjet|document printers|crisp detail|fast output|a simpler page layout|a more readable print|redesign a busy page using only black and white
phone phones smartphone smartphones iphone iphones mobile mobiles|smartphones|a compact shape|a large screen|placing frequent actions near the bottom|easier use with one hand|rearrange a home screen for one everyday task
tablet tablets ipad ipads stylus|tablets|a responsive pen|room for several windows|a smaller gap between pen and cursor|a more direct drawing experience|sketch a workspace for comparing notes and diagrams
smartwatch smartwatches wearable wearables|wearable technology|quick information|a subtle design|fewer words on each screen|faster reading at a glance|reduce a daily schedule to three tiny symbols
handheld handhelds|handheld computers|pocket size|comfortable controls|a wider grip|more space around the buttons|draw a handheld computer that folds into a square
console consoles playstation xbox nintendo switch|game consoles|ease of use|a varied game library|a shared hardware design|more predictable performance across games|design a home screen for a shared family console
retrocomputing retrocomputer emulation emulator emulators|retro computing|original hardware quirks|easy access to old software|a strict memory limit|more inventive reuse of small patterns|design an icon with only sixteen squares
os operating systemsoftware|operating systems|easy navigation|control over the details|a consistent set of shortcuts|less time searching through menus|invent three shortcuts for a task you repeat
linux ubuntu fedora debian archlinux|linux|the freedom to customize|a simple default setup|a lightweight desktop|more resources for other programs|sketch a desktop with only the tools you use daily
windows microsoft|windows computers|familiar controls|flexible window layouts|grouping windows by task|fewer distractions during a project|plan separate desktop layouts for building and playing
macos macbook macbooks macintosh|mac computers|the hardware design|how the apps fit together|shared controls across apps|less time figuring out a new tool|design one shortcut that works across three different apps
android|android devices|a personalized home screen|a consistent app layout|a useful widget|fewer steps to check something quickly|design a widget that makes sense without a title
browser browsers firefox chrome chromium safari|web browsers|quick navigation|keeping lots of tabs organized|grouping related tabs|a clearer path back to unfinished work|organize a pretend research session into three tab groups
internet broadband wifi wireless connectivity|internet connections|low delays|steady throughput|many requests arriving together|longer waits in a shared queue|compare two imaginary connections with different delays and speeds
hosting hosted cloudcomputing|cloud computing|access from different devices|flexible computing power|moving work to a distant machine|extra waiting for each round trip|choose which parts of a drawing app should run locally
server servers datacenter datacenters|computer servers|quick responses|handling many requests together|a separate queue for short jobs|less waiting for small requests|schedule five pretend requests across two workers
virtualization vm vms hypervisor|virtual machines|keeping projects separate|recreating an exact setup|a shared starting image|more consistent workspaces|list the smallest set of tools for a virtual workshop
"""


_PROGRAMS = """
code coding programming programmer programmers coder coders software developer developers dev|programming|solving a tricky problem|building something useful|a small working example|a clearer idea of the next step|describe a tiny program using only inputs and outputs
python pythonic|python programming|readable code|quick experiments|a descriptive variable name|a clearer explanation of a calculation|describe a list transformation in three plain steps
javascript js typescript|javascript programming|instant interaction|a tidy flow of data|one shared source of state|fewer disagreements between views|map what changes after a single button press
html markup|webpage structure|clear organization|easy navigation|descriptive headings|a page that makes sense without styling|outline a page using headings alone
css stylesheets flexbox|web styling|visual rhythm|layouts that adapt|a flexible grid|fewer awkward gaps on narrow screens|redraw one layout at three different widths
java jvm kotlin|java programming|clear interfaces|reusable components|a smaller public interface|fewer details to remember|define three actions shared by several imaginary devices
rust rustlang|rust programming|predictable memory use|expressive types|clear ownership of a value|fewer surprises when data changes|trace the owner of an object through three functions
lua luau|lua scripting|small scripts|quick changes inside a game|one adjustable rule|many variations of the same game mechanic|invent an object with three behaviors controlled by one number
scratch blockcoding|block programming|seeing the logic|instant visual feedback|a repeated block sequence|a pattern from a few simple actions|arrange paper arrows into a repeating movement
cpp cplusplus|systems programming|close control over memory|making reusable tools|storing related values together|more useful work per memory access|compare two layouts for storing the positions of moving dots
csharp dotnet|building software with reusable components|clear types|flexible building blocks|a shared interface|an easier way to swap one component for another|design two clocks that share the same controls
assembly assembler bytecode|low level programming|precise control|understanding each instruction|a smaller instruction set|more steps for complex operations|invent four instructions for a paper computer
script scripts scripting automation automate automated|software automation|saving time|making a process consistent|a reliable stopping condition|fewer unnecessary repetitions|turn a repeated task into a checklist with one decision
function subroutine subroutines|programming functions|a clear purpose|reuse in different projects|a narrowly defined input|simpler ways to check the result|describe a function without mentioning how it works
recursion recursive|recursion|a compact rule|a clear stopping point|a smaller version of the same problem|a shorter explanation of a complex pattern|trace a branching shape down to its smallest twig
algorithm algorithms algorithmic|algorithms|a clever shortcut|a method that always works|a better order of operations|fewer repeated calculations|find two ways to arrange a shuffled stack of cards
sorting sorted sort|sorting algorithms|few comparisons|few movements|a nearly sorted input|a shortcut for some sorting methods|compare sorting numbered cards one at a time and in pairs
pathfinding pathfinder routing|pathfinding|the shortest route|finding a good route quickly|a useful estimate of remaining distance|fewer places to explore|draw a maze where the obvious shortcut takes longer
stack stacks queue queues arrays array hashmap|data structures|fast lookup|easy changes|a different arrangement of data|fewer steps for a common operation|organize the same names for searching and for adding entries
debug debugged debugging bug glitches glitch|debugging|finding the cause|making the problem easy to reproduce|a smaller failing example|a clearer view of the broken assumption|remove one step at a time from a pretend failing recipe
unittest testing testcase testcases|software testing|unusual edge cases|realistic everyday examples|a carefully chosen boundary case|an unexpected difference between two implementations|invent three inputs that barely fit a rule
refactoring refactor maintainability|code organization|short functions|names that explain the design|grouping related decisions|fewer places to change a rule|rewrite a messy checklist into three named stages
compiler compilers compilation compiling|compilers|fast translation|efficient output|recognizing repeated expressions|less work in the resulting program|translate a short arithmetic expression into stack operations
interpreter interpreters runtime|program interpreters|immediate feedback|seeing each step|a visible execution trace|a clearer explanation of an unexpected result|play the role of a computer following five instructions
ide editor editors vscode vim|code editors|keyboard shortcuts|a clear view of the project|a quieter workspace|more attention on the current function|design an editor with only three visible controls
terminal commandline shell cli|terminal interfaces|short commands|clear feedback|a helpful example beside each option|less guesswork when trying a command|invent a command language for organizing imaginary books
websites website webpage webpages frontend webdesign|building websites|the look of the page|how quickly visitors find things|one clear starting point|less confusion on the first visit|redesign a homepage around one visitor goal
app apps application applications|app design|a polished first impression|ease of daily use|a shorter path to a frequent action|less friction on repeat visits|sketch an app that works in two screens
api apis backend backenddevelopment|software interfaces|predictable behavior|flexibility for different callers|a precise description of each input|fewer mismatched expectations|design three requests for a pretend library service
json yaml xml serialization|data formats|human readability|compact storage|consistent field names|easier comparison between records|represent the same board game position in two formats
database databases sql sqlite postgres|databases|quick searches|clean organization|a well chosen index|fewer records to examine|design a tiny catalog for finding forgotten projects
ui ux interface interfaces usability|interface design|a clean appearance|obvious next steps|a clear visual hierarchy|less searching for the primary action|draw a screen that explains itself without instructions
accessibility accessible|accessible design|clear visual cues|multiple ways to interact|pairing colors with distinct shapes|a more readable message in grayscale|redesign a color coded menu using shapes alone
opensource github contributions contributors|open source projects|sharing ideas|building things together|a short example of the main feature|an easier start for new contributors|outline a tiny project someone else could extend
git commits branches versioning|version control|a clear history|the freedom to experiment|smaller focused changes|an easier explanation of how a project evolved|split a design change into three named revisions
optimization optimizing optimize performance latency profiling|software performance|quick responses|efficient use of resources|measuring individual stages|a clearer picture of the slowest step|compare two workflows by counting repeated actions
cache caches caching|caching|instant reuse|keeping results current|saving a frequent result|less repeated work later|choose three items to keep near a pretend workbench
thread threads threading concurrency parallelism parallel|parallel computing|speed on big tasks|coordination between workers|splitting work into independent pieces|less waiting between workers|divide a drawing task so two people never overlap
simulation simulations simulate simulator|computer simulations|realistic behavior|fast experiments|a simpler model|more chances to explore different starting conditions|model a queue with coins and one changing rule
"""


_INTELLIGENCE = """
ai artificial intelligence|artificial intelligence|creative possibilities|careful reasoning|a clearer description of the goal|a more useful result|invent a task where an unexpected answer would be useful
ml machinelearning learningmodels machine machines|machine learning|finding patterns|handling unfamiliar examples|a more varied set of examples|better coverage of unusual cases|invent a pattern that works until one surprising example
neural neurons neuron neuralnet neuralnets|neural networks|the connections between parts|the behavior of the whole network|combining simple detectors|recognition of a more complicated pattern|draw a network that recognizes a corner from two lines
llm llms gpt chatgpt claude gemini llama mistral qwen model models openai|language models|natural conversation|accurate reasoning|a small change in the surrounding words|a different interpretation of an ambiguous phrase|put one ambiguous word into two very different short stories
modeling modelling modeler modeller|building models|capturing important details|keeping the design understandable|leaving out a minor detail|a simpler explanation of the main pattern|describe a familiar system with only three moving parts
chatbot chatbots assistant assistants|conversational software|a distinctive voice|remembering the thread of a conversation|a well timed follow up|a better understanding of the original request|give two fictional assistants different ways to express uncertainty
token tokens tokenizer tokenization tokenizers|text tokenization|short representations|handling unfamiliar words|reusing common word fragments|a smaller vocabulary for many related words|split five related words into the fewest reusable pieces
context contextwindow|context in language models|recalling earlier details|staying focused on the latest question|a compact summary of earlier events|more room for new information|condense an imaginary conversation into three details worth remembering
embeddings embedding vectors|semantic representations|matching related ideas|keeping subtle distinctions|grouping words by several different traits|unexpected connections between familiar concepts|draw a map where similar words become neighbors
transformer transformers attention|attention in neural networks|nearby details|connections across a long passage|a stronger link between distant words|a clearer reference for an ambiguous pronoun|connect each pronoun in a paragraph to its likely subject
dataset datasets exampleset|collections of examples|variety|careful organization|too many similar examples|a misleading impression of how common a pattern is|invent three examples missing from a collection of ordinary shapes
pretraining finetuning training weights parameters|model construction|a compact design|flexible behavior|sharing a useful operation across several stages|fewer separate parameters|describe a tiny machine that reuses one rule in several ways
generative generation diffusion imagegen|generative models|unusual combinations|control over details|a tighter creative constraint|a more consistent style across variations|describe three imaginary objects that share one visual rule
deduction inference|machine reasoning|a correct conclusion|a clear path to the answer|checking an intermediate assumption|earlier discovery of a flawed argument|invent two clues that only work when combined
quantization quantized gguf precision|compact neural models|a small memory footprint|preserving fine distinctions|rounding values more aggressively|less space needed for each number|round a handful of close numbers and compare their order
ollama lmstudio localai offline|local computing|working without a connection|control over available resources|keeping a small model nearby|shorter waits for repeated requests|design a useful assistant for a device without internet access
prompts prompt prompting|writing prompts|creative freedom|a predictable format|a concrete description of the audience|a more suitable level of detail|describe the same imaginary invention to two different audiences
agent agents agentic|software agents|independent planning|clear limits on each action|an explicit stopping rule|fewer unnecessary steps|plan a virtual helper that sorts books in five moves
hallucination hallucinations factuality|factual accuracy in language models|reliable details|honest uncertainty|separating observations from guesses|an easier way to spot unsupported claims|mark each detail in a fictional report as observed or inferred
vision recognition computervision|computer vision|recognizing objects|understanding where things are|seeing an object from another angle|a better clue about its shape|draw the same object as three different silhouettes
transcription dictation|speech recognition|handling different voices|understanding the surrounding words|a strong clue in the previous phrase|fewer mistakes between words that sound alike|invent a phrase where context resolves two similar sounds
recommendations recommender personalization|recommendation systems|finding familiar favorites|discovering something unexpected|an occasional suggestion outside a familiar category|a more varied set of choices|design a recommendation rule that always leaves room for surprise
evaluation evaluations eval evals generalization|evaluating intelligent systems|measurable accuracy|success on unfamiliar problems|a genuinely different test setting|a clearer picture of what transfers|change the setting of a puzzle while preserving its logic
interpretability explainability|understanding neural networks|what each part does|how the parts cooperate|a small change to one input|a clue about which features matter|draw a diagram linking one decision to its possible causes
"""


_MAKING = """
engineering invention inventions invent engineeringdesign|creative engineering|finding an elegant solution|making something people can use|a tighter design constraint|an unexpectedly simple mechanism|design a paper organizer that folds flat
makers maker tinkering diy workbench|building personal projects|trying unusual ideas|finishing something useful|a smaller first version|a quicker way to discover missing pieces|sketch a version you could explain in thirty seconds
prototype prototypes prototyping|prototyping|quick feedback|a realistic first version|a rough paper model|earlier discovery of awkward controls|turn a tiny gadget idea into a paper mockup
robot robots robotics robotic|robotics|lifelike movement|solving practical tasks|one extra way to sense the surroundings|a wider choice of useful actions|design a robot that sorts socks by shape alone
gripper grippers roboticarm|robot grippers|a gentle touch|handling many different shapes|a flexible contact surface|a better fit around uneven objects|sketch a gripper for both a cube and a ball
locomotion walkingrobot quadruped|robot movement|smooth turns|getting over uneven ground|a wider stance|steadier movement during a turn|draw the footprints of a robot crossing a checkerboard
swarm swarms|collective robotics|simple individual rules|complex group behavior|a small change in local spacing|a different pattern across the whole group|move paper dots using only their nearest neighbors
microcontroller microcontrollers mcu embedded firmware|embedded computing|quick responses|doing more with limited space|a shorter loop of repeated tasks|faster reactions to a button press|design a tiny device with one button and three states
arduino|arduino projects|a physical interface|a clever response to a sensor|one changing input|a surprising variety of visual patterns|sketch a light pattern that follows an imaginary dial
raspberry pi raspbian|raspberry pi projects|building a small computer|connecting software to everyday objects|a dedicated display|a more useful place for a tiny computer|design a miniature desk display for three useful facts
esp espressif iot smarthome|connected gadgets|simple controls|coordination between devices|a shared signal|several devices changing together|draw a room where three imaginary lights follow one cue
electronics circuits circuit breadboard|electronic circuits|following a signal|combining small parts into a system|a clear diagram of connections|an easier way to trace each output|draw a pretend circuit where two buttons control one indicator
sensor sensors sensing|sensor design|noticing small changes|ignoring random fluctuations|averaging several readings|a steadier estimate of a changing value|compare raw and averaged readings from an imaginary sensor
led leds rgb pixels|programmable lights|color combinations|the rhythm of changing patterns|a slight timing offset between neighboring lights|the illusion of a moving wave|draw six frames of a traveling light pattern
eink epaper|electronic paper displays|readability in bright places|keeping a page visible for hours|a mostly static layout|fewer distracting screen updates|design a desk calendar that changes just once a day
cad modelingsoftware freecad fusion|computer aided design|precise dimensions|easy revisions|a shared measurement between related parts|more consistent changes across a design|draw a box whose lid always matches its width
filament slicer additiveprinting printing|printing solid objects|surface detail|the time needed for each layer|a different orientation of the model|a smoother surface on a chosen side|sketch how a small arch divides into horizontal layers
lego bricks technic|building with interlocking bricks|a realistic shape|clever moving parts|using the same small module repeatedly|a larger structure with fewer unique pieces|design a creature using only three kinds of pieces
gear gears gearing gearbox|gear mechanisms|the speed of movement|the way parts fit together|a larger driven gear|slower rotation at the output|draw two linked wheels and label their turning directions
mechanisms mechanism linkage linkages hinges hinge|moving mechanisms|a surprising motion|a small number of parts|moving a pivot point|a different path for the end of a linkage|trace the tip of a paper strip around two pivots
"""


_GAMES = """
game games gaming gamer gamers videogames videogame gameplay|video games|exploring a world|mastering a challenge|a small choice with a visible consequence|a stronger sense of involvement|invent a game where the goal changes halfway through
gamedev gamejam|game development|creating a world|making the first minute fun|a playable version of one mechanic|a clearer sense of what deserves more work|design a complete game that uses only one button
minecraft mc minecrafter|minecraft|building ambitious structures|exploring unfamiliar terrain|a limit on the available blocks|a more distinctive building style|design a village around a single unusual landform
redstone repeater repeaters piston pistons|redstone builds|compact circuits|visible moving parts|a delayed signal|a sequence of movements from one switch|plan a doorway that opens in three distinct stages
mod mods modded modding modpack modpacks|game mods|new features|a fresh use for familiar mechanics|a small change to a familiar rule|a completely different way to play|invent a mod that changes just one everyday object
roblox obby obbies|building games in roblox|playing with friends|designing new challenges|a shared obstacle|a reason for players to coordinate|sketch an obstacle course where players take turns helping
terraria|terraria|discovering underground spaces|building a home base|a useful landmark near each entrance|easier navigation through a large cave system|design a tiny town built into a cliff
stardew stardewvalley|farming games|planning a cozy farm|getting to know the characters|a seasonal change|a new reason to revisit a familiar place|sketch a farm that looks different in every season
pokemon|creature collecting games|discovering new creatures|finding a balanced team|a distinctive habitat|a more memorable creature design|invent a creature whose appearance changes with the weather
sandbox sandboxes|sandbox games|building freely|discovering unexpected interactions|a few rules that work together|more possibilities than the designer expected|combine water and wind in a tiny imaginary world
multiplayer coop cooperative|multiplayer games|coordinating with friends|friendly competition|different abilities for each player|more reasons to communicate|design a puzzle where each player sees half the clues
singleplayer solo|single player games|following a story|setting your own pace|an optional side path|a more personal route through the story|give a familiar location two different reasons to return
strategy rts tactics|strategy games|planning several turns ahead|adapting to surprises|a limited number of moves|more interesting choices about timing|design a three turn puzzle about routing resources
platformer platformers platforming|platform games|precise movement|discovering hidden routes|a slightly longer jump|new ways to reach familiar platforms|draw one room with three possible paths across it
puzzler puzzlegame puzzlegames|puzzle games|a satisfying insight|a gradual rise in difficulty|a single surprising rule|several different kinds of puzzles|invent three challenges using the same movable tile
beatmap beatmaps rhythmgame rhythmgames|rhythm games|the feel of the beat|the challenge of a complex pattern|a short pause before a repeated phrase|a stronger sense of anticipation|design a pattern that changes only on every fourth beat
roguelike roguelikes roguelite|games with changing runs|fresh layouts|gradually mastering the rules|a different starting ability|a new route through familiar rooms|draw three versions of a maze using the same rooms
rpg rpgs adventure quest quests|adventure games|the characters|the freedom to choose a path|a decision with a delayed consequence|a more memorable return to a familiar town|invent a quest with two equally kind solutions
tycoon citybuilder citybuilding|city building games|beautiful neighborhoods|efficient connections|a new route between two districts|a shift in where the busiest streets are|design a town where every neighborhood shares a central station
speedrun speedruns speedrunning|speedrunning|finding shortcuts|getting a route consistent|a slightly longer but reliable route|fewer interrupted runs|compare two imaginary routes using both time and consistency
npc npcs|game characters|believable routines|interesting reactions to the player|a small daily habit|a stronger sense of personality|give a shopkeeper a routine that changes when it rains
level levels leveldesign|game level design|clear directions|the thrill of getting lost|a landmark visible from several paths|a stronger sense of where you are|draw a winding route with a tower always in sight
lore fantasyworld|building fictional worlds|a rich history|details that players can discover|a repeated symbol in distant places|a hint of shared history|invent a landmark that means different things to two towns
procedural procgen seed seeds|procedural worlds|unexpected variety|places that feel deliberately designed|a few fixed landmarks|a more coherent world around random details|draw three islands that all follow one terrain rule
difficulty tutorial tutorials onboarding|teaching a game|a gentle introduction|room to discover things alone|a safe place to try a new move|more confidence in the next challenge|design a first level that teaches without written instructions
engine engines unity godot unreal|game engines|quick experiments|control over how everything works|a reusable scene element|less repeated setup across levels|break a tiny game into reusable objects and behaviors
graphics rendering renderer render blender|computer graphics|a distinctive visual style|realistic detail|a consistent lighting direction|a stronger sense of depth|sketch a scene using only three shades of gray
shader shaders shading|shaders|realistic surfaces|unusual visual effects|a subtle change in reflected light|a stronger impression of surface texture|describe how one object would look as glass and clay
raytracing reflections raytraced|virtual lighting|believable shadows|interesting reflections|a wider virtual light source|softer edges on nearby shadows|sketch the shadows of a cube under two different lights
texture textures sprites sprite pixelart|game artwork|a detailed surface|a readable silhouette|a limited palette|a more unified look across different objects|design three recognizable items on tiny square grids
particles particle effects vfx|visual effects in games|a clear signal to the player|a sense of spectacle|a brief trail of fading particles|a clearer impression of speed|sketch how a glowing trail fades over five frames
vr virtualreality|virtual reality|the feeling of being somewhere else|natural interactions|familiar objects at the right scale|a more convincing sense of space|design a virtual room where every object has a purpose
ar augmented|augmented reality|useful information|playful changes to familiar surroundings|placing a label beside its object|less effort matching a description to a thing|imagine a desk that reveals the story of each object
"""


_TRANSPORT = """
cars car automobile automobiles automotive vehicles vehicle|cars|the shape of the design|how the interior feels|a lower window line|a more open feeling inside the cabin|sketch a car interior for a long scenic trip
electric ev evs tesla|electric cars|quiet movement|how the space inside is used|a flat floor|more ways to arrange the interior|draw two seating layouts for the same electric car
racetrack racetracks motorsport racinggame racinggames|racing games|the design of the track|the feel of the controls|a sequence of different curve shapes|a more distinctive rhythm to each lap|draw a fictional track that looks different in reverse
railways locomotive locomotives rail|trains|the design of the vehicles|the routes they connect|a direct link between busy stations|fewer transfers for regular passengers|sketch a railway linking four towns around a lake
subwaymap metro transit tram trams|urban transit|short trips|a map that makes sense at a glance|a clearly marked transfer station|an easier choice between routes|redraw a transit map with only three line colors
bus buses busses|bus routes|frequent service|stops close to every destination|fewer stops on an express route|shorter journeys between distant neighborhoods|design local and express routes for one fictional town
traffic intersections intersection roads|traffic flow|short waiting times|enough space for different kinds of travel|several trips starting at the same time|a queue at a shared crossing|move paper dots through a grid with two different schedules
transport transportation logistics delivery deliveries|transport networks|short routes|reliable connections|a central transfer point|fewer separate routes between distant places|link six islands with the fewest ferry routes you can
aircraft plane aviation jet jets|airplanes|the shape of the wings|the experience inside the cabin|a larger window|a wider view of the landscape below|draw a passenger cabin designed around a panoramic view
airports|airports|easy navigation|watching different journeys connect|a clear view of the next sign|less time searching for the right path|sketch a terminal where every gate faces a central garden
boat boats ship ships ferry ferries|boats|the shape of the hull|how the deck is arranged|a wider deck|more room for shared spaces|design a tiny ferry for a town built on canals
spacecraft spaceship spaceships rover rovers|space exploration vehicles|exploring distant places|clever use of limited resources|a long communication delay|more decisions made by the vehicle itself|plan three observations for an imaginary rover on an icy moon
elevator elevators escalator escalators|moving people through buildings|short waits|simple navigation|separate lifts for different groups of floors|fewer stops on a long trip|schedule two pretend elevators for a busy morning
"""

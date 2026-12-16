"""Small event ontology for common consequences and predictable information gaps.

Columns describe retrieval features, a subject phrase, a possible outcome,
and two distinct questions about missing event arguments. Slashes mark
alternatives. Pipes separate utterance-independent semantic fields.
"""
DATA="""
missed the bus;missed my bus;missed the train;late for;running late|a few minutes of delay|throw off the rest of the day|did you make it there in the end|how did you get around the delay
miss her;miss him;miss them;miss my;missing my;miss you|missing someone|show up most in the little routines you shared|when do you notice it most|what would you most like to tell them
moving away;moved away;moving out;moved out;moving to;leaving town;leaving for;switching schools;moving schools|a move|feel exciting and sad at the same time|what part of the change feels biggest|what would you like to keep the same
bad news;passed away;died;lost my friend;lost my dog;lost my cat|a loss like that|make even ordinary moments feel different|would you like to talk about it|what would you like to remember
fight/fighting/argument/argued/arguing/disagreement/disagree/argue/disagreed|an argument|leave two people remembering different parts of the same conversation|what started it|what do you wish they understood
apology/apologize/apologized/apologise/apologised/sorry;made up with|an apology|matter even when things still feel awkward|how did the conversation go|is there anything that still feels unresolved
ignored/ignoring/ghosted;left out;left on read;didn t invite|feeling left out|hurt even if nobody meant it that way|did anyone explain what happened|is this a new thing with them
embarrassed/embarrassing/awkward/mortified/cringe|an awkward moment|feel much bigger to you than to anyone watching|how did everyone react|does it feel any different now
teased/teasing/mocked;laughed at|being laughed at|land differently depending on who said it|did it feel like a joke to you|what happened afterwards
worried/worry/worrying/anxious/nervous/scared/afraid/stressed/panicking|the wait before something difficult|be as stressful as doing it|which part worries you most|would it help to make a plan or just talk
overwhelmed/exhausted/drained/tired/sleepy/burnt;no energy;worn out;long day|a day like that|leave very little energy for anything else|what took the most out of you|do you have a chance to slow down now
lonely/alone/isolated|loneliness|creep in even when there are people around|when do you feel it most|who would you like to spend more time with
frustrated/frustrating/annoyed/annoying/irritated/upset/mad/angry|a string of small frustrations|add up quickly|what was the part that got to you|are you still dealing with it
sad/unhappy/rough/awful/horrible/miserable;bad day;tough day;not great|a rough day|be a lot to carry|do you want to tell me what happened|what would make the next hour a little easier
proud/accomplished/finally;managed to;figured it out;got it working;did it|getting past something that took effort|make the work feel worth it|what was the turning point|which part took the most work
won/victory/beat/winning/champion/trophy/medal;first place;personal best|a win|feel very different when you know how close it was|was it close|what do you think made the difference
lost/losing/defeat;came last;almost won|a close loss|stick with you for a while|was there a moment when it shifted|would you try anything differently next time
competition/contest/tournament/championship/finals/race/match|a competition|bring out a side of people you rarely get to see|how did it go|what was the closest moment
practice/practicing/practising/practiced/rehearsal/training|doing one small part slowly|make the tricky bit easier to spot|which part are you working on|can you tell what has changed since you started
team/teammate/teammates/coach/football/basketball/soccer/volleyball/baseball/hockey|one well timed pass|change the whole pace of a game|what part do you usually play|do you like the competition or the teamwork more
concert/gig/show/band/performing/performed/performance/stage/audition|hearing a crowd react|change how a performance feels|which moment stands out|was it how you imagined it
presentation/speech/presented/presenting/presentations|the first few seconds of speaking in front of people|feel much longer than they are|how did the audience react|was there a moment when you started to relax
test/exam/quiz/grade/grades/midterm/final/score|one score|hide which parts you really understood|how did it compare with what you expected|which part caught you off guard
homework/assignment/studying/study/revision/deadline/due|a lot of work all at once|make getting started the hardest part|what still needs doing|what is due first
school/class/classroom/teacher/classes/classmate/classmates/college|the people in a class|make as much difference as the subject|what was class like today|is that typical for your school
lesson/lessons/learning/learned/learn/learnt/beginner|trying something for yourself|reveal a gap that watching someone else misses|what has been hardest to get the hang of|what clicked first
new friend;met someone;met a;making friends;made a friend;met this|a shared interest|turn an awkward introduction into a real conversation|how did you meet|what did you end up talking about
friend/friends/buddy/bestie/roommate/cousin/sister/brother/neighbor/neighbour|knowing someone well|make even an ordinary story funny|what was their reaction|do you two do that often
birthday/birthdays/gift/gifts/present/surprise/surprised|a small personal detail|make a surprise memorable|what was the reaction|what made you think of that
grandpa/grandma/grandfather/grandmother/grandparents/childhood/nostalgia/nostalgic/memories;reminds me;reminded me;used to;years ago;when i was|a tiny detail|bring back a whole scene from years ago|what do you remember most clearly|do you still do anything like that now
lost my;can t find;missing my;misplaced|replaying the last time you had it|help narrow down where to look|where do you remember seeing it last|have you checked the places you stopped on the way
found/discovered/spotted/stumbled;came across|an unexpected find|make you wonder how it got there|where did you find it|what caught your eye first
broke/broken/glitch/crash/crashed/glitched/error/bug/bugs/debugging;stopped working;doesn t work;won t work;keeps crashing|the last change before a failure|give you a clue about the cause|what was happening just before it went wrong|can you make it happen again
fixed/solved/repaired;working again;works now|the last small fix|be the most satisfying part|what turned out to be wrong|how did you track it down
forgot/forget/forgotten/forgetting;blanked out|the pressure of trying to remember|make it harder to think|did it come back to you later|how did you handle it in the moment
procrastinating/motivation/motivated/distracted/distracting/focus;putting off;keep starting|getting the first few minutes out of the way|make it easier to keep going|what keeps pulling your attention away|what would count as a tiny bit of progress
finished/completed/done/finish/complete|finishing something you spent time on|feel a little strange after the initial relief|how do you feel about the result|what would you keep if you did it again
started/starting/began/trying/tried;first time;my first;getting into|a first attempt|tell you what you want to try differently next time|what surprised you about it|would you do it again
drawing/draw/drew/sketch/sketching/painting/painted/paint/artwork/portrait/art|changing the light source|give the whole image a different mood|what are you trying to capture|which detail took the longest
song/songs/music/melody/chorus/track/playlist/album/lyrics/listening|a few notes|bring back the exact place you first heard them|is it the sound or the words that stick with you|is there a part you keep replaying
guitar/piano/drums/violin/flute/keyboard/instrument/instruments|playing a difficult passage slowly|make it easier to hear where the rhythm slips|what are you playing at the moment|which part feels natural to play
story/stories/storyline/novel/character/characters/plot/comic/writing/wrote/fiction/book/worldbuilding|one choice a character regrets|give a whole story momentum|what does the main character want|what could get in their way
book/books/reading/read/chapter/chapters/library|a good opening line|make you forget how long you have been reading|what has kept you reading|does it remind you of another book
movie/movies/film/series/episode/episodes/ending/season/tv/watching/watched|a good ending|change how you see the beginning|was there a scene that stayed with you|would you watch it again knowing what happens
photography/photo/picture/camera/photos/pictures/photograph/photographs|a small change in where you stand|give a photo a completely different story|what caught your attention in the scene|how was the light
cooked/cooking/recipe/recipes/baking/baked/bake/cook/bread/cake/cookies/pancakes/pasta/dough|changing just one ingredient|make a familiar recipe feel new|how did it turn out|would you change anything next time
dinner/breakfast/lunch/food/eating/snack/pizza/flavor/flavour/taste/tasted/delicious/hungry|texture|matter just as much as flavor|what did it taste like|would you have it again
cat/kitten/cats/kittens/purring/meow|a cat|turn the least convenient spot into a favorite bed|does your cat do that often|what is it like the rest of the time
dog/dogs/puppy/puppies/barking|a dog|pick up on a routine before anyone says a word|is that typical for your dog|what usually gets that reaction
pets/pet/hamster/rabbit/bunny/parrot/turtle/horse|a pet with strong opinions|change the routine of a whole household|when did you first notice that|what else do they do
bird/birds/duck/ducks/crow/crows/squirrel/squirrels/animal/animals/wildlife|standing still for a minute|let you notice behavior you usually miss|what was it doing|did it seem to notice you
plant/plants/garden/gardening/tree/trees/flowers/seed/seeds/growing|the first sign of new growth|make a long wait worthwhile|what are you growing|how has it changed lately
rain/rainy/raining/rained/storm/stormy/thunder/lightning/pouring|a sudden downpour|change the mood of a whole day|were you indoors when it started|did it change your plans
snow/snowing/snowy/cold/winter/freezing|a fresh layer of snow|make familiar streets look completely different|what does it look like outside|do you like the cold
sunset/sunrise/sky/clouds/weather/sunshine/sunny/fog/foggy|a change in the light|make the same place feel completely different|what does it look like where you are|do you get that kind of weather often
moon/stars/planet/planets/space/galaxy/astronomy/universe/telescope|light from a distant star|spend years traveling before you see it|what do you look for first in the night sky|what would you want to see up close
trip/travel/traveling/travelling/vacation/trip/journey/flight/visiting/visited|a small detour|become the part of a trip you remember best|where are you headed|what made you pick that place
hike/hiking/walk/walking/trail/park/woods/forest/mountain/mountains|walking a familiar path in the opposite direction|reveal details you have always passed by|what did you see along the way|would you take that route again
beach/ocean/sea/lake/river/swimming/pool|the sound of water|change how busy a place feels|what was the water like|did you get to spend much time there
bike/biking/cycling/ride/riding/skateboard/skating|a good stretch of smooth ground|make the rest of the ride worth it|where do you usually go|what is your favorite part of the route
minecraft/build/builds/building/built/lego/model/design/designing/project/projects/robot/robotics|a rough first version|show you what needs changing before you commit to the details|how far along are you|which part are you most excited to see working
gaming/game/games/playing/played/level/levels/videogames|one small rule|change how people play the whole game|what is the part that keeps you coming back|do you usually play on your own or with friends
code/coding/program/programming/app/software/website/python/javascript|building the smallest working version|help separate a design problem from a coding problem|what should it do first|what part are you working on now
gpu/gpus/cpu/computer/pc/computers/laptop/hardware/ram/fps|the slowest part of a system|limit the benefit of upgrading everything else|what are you running on it|what kind of performance are you getting
ai/llm/robot/chatbot/models;neural network;language model;artificial intelligence|using the same task with different wording|reveal whether a model follows the idea or just the phrasing|what would you want it to handle on its own|how would you test that
puzzle/puzzles/riddle/chess/strategy|looking at what the other side can do next|rule out a tempting move|how did you approach it|did you find another way to solve it
knit/knitting/sewing/sew/crochet/pottery/craft/crafts/woodworking|a small handmade imperfection|give a piece its character|what are you making|which part needs the most patience
dream/dreamed/dreamt/dreams/dreaming/nightmare|a dream|make something impossible feel completely ordinary|which part do you remember most clearly|what did it feel like when you woke up
sleep/slept/bedtime/awake/nap/sleeping;stayed up|a strange night of sleep|throw off the whole next day|how do you feel now|was something keeping you up
weekend/saturday/sunday/tomorrow/holiday/plans/planning|leaving a little time unplanned|make a day feel more like a break|what are you most looking forward to|is the plan still flexible
joke/joking/jokes/laugh/laughed/laughing/hilarious/funny/lmao/lol|the timing of a joke|be funnier than the joke itself|did anyone else see the funny side|what happened right after that
"""
def read():
    for row in DATA.strip().splitlines():
        pattern,subject,outcome,query,second=row.split('|')
        yield tuple(pattern.split(';')),subject,outcome,query,second


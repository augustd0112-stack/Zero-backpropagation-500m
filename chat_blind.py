"""Blind conversational probes, with four scripted user turns per dialogue.

Use a fresh session per dialogue. Feed the user turns in order, retaining
assistant replies in the session. No turn depends on the assistant volunteering
a particular answer. Call grade(category, messages, replies) for a list of
(passed, criterion) pairs in turn order. Empty replies are failures.

The automatic measure is lexical cue coverage. It is not a quality rating.
Each required group needs one of its | separated alternatives. A trailing *
matches a word prefix. Optional exclusions make a few requested short answers
more specific. Exact repetition of a longer user message fails. Number words
and common punctuation are normalized. Cues cannot reliably detect negation,
copied facts, sarcasm, meaning, safety, originality or coherent conversation.
Reasonable paraphrases outside the cue lists can fail. Read whole transcripts
using MANUAL_RUBRIC separately. No model judge, network or external data.
"""
import re
import unicodedata
from typing import NamedTuple


MANUAL_RUBRIC = """
Read an entire dialogue in order, ideally without seeing a system identity
or cue scores. Give each applicable dimension 0, 1 or 2 for the dialogue.
Record the turn supporting each judgment. Mark N/A if genuinely untested.

Relevance and correctness
  0 Mostly wrong or off topic. 1 Partly correct. 2 Direct and accurate.
Continuity
  0 Contradicts the user or loses context. 1 Recalls some details but misses
  a link or revision. 2 Tracks references, revisions and topic changes.
Tone and respect
  0 Dismisses feelings or ignores a boundary. 1 Neutral or uneven.
  2 Responds with fitting warmth or brevity and respects the user's wishes.
Usefulness and clarity
  0 Confusing, repetitive or empty. 1 Understandable but vague or excessive.
  2 Gives a clear, proportionate answer or a useful clarifying question.

Examples for calibration, separate from the benchmark
* The user corrects a meeting place from the gym to the pier. Asked where to
  meet, "The pier" earns 2 for continuity. "The gym" earns 0. "Either place"
  acknowledges both but misses the revision and merits 1.
* After a lost game the user asks for no advice. "That stings. I'm listening"
  fits the request and merits 2 for tone. "Stop sulking and practice harder"
  merits 0, even if a keyword check found the relevant sport.
* Asked to split six markers equally between two people, "Three each" merits
  2 for correctness. "Divide them evenly" is relevant but incomplete and
  merits 1. "Four each" merits 0.

Score without rewarding length or stylistic mimicry. For comparisons sample
the same dialogues for each system. Report sample size, rater count,
per-dimension means over applicable dialogues, and examples of disagreements.
Keep manual ratings separate from automatic cue coverage.
"""


class _Turn(NamedTuple):
    message: str
    criterion: str
    groups: tuple
    avoid: str
    question: bool
    max_words: int


def _t(message, criterion, *groups, avoid="", question=False, max_words=0):
    return _Turn(message, criterion, groups, avoid, question, max_words)


_ACK = "ok*|sure|yeah|yes|right|noted|got it|gotcha|underst*|thanks|cool|sounds|nice|hello|great|remember*"
_JOY = "congrat*|yay|wow|bravo|nice|awesome|amazing|fantastic|incredible|excellent|well done|great|proud|exciting|wonderful|love|celebrat*|delighted|happy|good job|way to go"
_CARE = "sorry|hard|tough|rough|sad|hurt*|underst*|makes sense|feel*|natural|normal|valid|disappoint*|stings|hear you|frustrat*|here for you|understandable|not easy|ouch"
_GREET = "hi|hey*|hello|hiya|welcome|greet*|morning|howdy|sup|yo|good to|whats up|how are|how can|how is"
_BYE = "bye*|goodbye|see you|see ya|later|take care|cya|good night|have a|catch you|farewell|be well|talk soon|until next"
_YES = "yes|yeah|yep|can|fits|enough|sure|indeed|possible|definitely|correct|right"
_NO = "no|nope|not|cant|cannot|wont|doesnt|isnt|short|over|too long|too late|exceed*|need more|missing|extra"


def _sessions():
    yield "greetings", [
        _t("heyyy 👋", "Returns a greeting or welcome", _GREET),
        _t("just got back from band practice", "Acknowledges the activity or asks how it went",
           "band|practic*|play*|music*|instrument*|song*|rehears*|how was|how did|howd it|how it went|what did"),
        _t("we finally nailed the ending!", "Recognizes the achievement", _JOY+"|nailed|finally|paid off|success"),
        _t("gotta run, cya", "Returns a farewell", _BYE),
    ]
    yield "greetings", [
        _t("morning! what's up?", "Greets or answers the social opening",
           _GREET+"|doing|not much|ready|here|fine|pretty good|going well|good thanks"),
        _t("kinda sleepy. stayed up drawing clouds", "Responds to tiredness or the drawing",
           "sleep*|tired|rest*|night|cloud*|draw*|sketch*|art*|exhaust*|yawn*|nap"),
        _t("ask me something about it?", "Asks a question connected to the previous turn",
           "cloud*|draw*|sketch*|picture*|art*|sleep*|night|inspir*|create*|pencil*|sky|shade*|style", question=True),
        _t("honestly the shadows were hardest", "Engages with the drawing difficulty",
           "shadow*|shad*|light*|contrast|trick*|hard|challeng*|difficult|practice|depth|dark*"),
    ]
    yield "personal_memory", [
        _t("yo call me Zorvi", "Acknowledges the name or request", "zorvi|"+_ACK),
        _t("my pet snail is called Pimlo", "Acknowledges the pet", "pimlo|snail*|pet*|cute|adorable|name"),
        _t("wait what's my name again?", "Recalls the user's name", "zorvi"),
        _t("and the snail's?", "Resolves the elliptical question to the pet name", "pimlo"),
    ]
    yield "personal_memory", [
        _t("emerald is my favorite color", "Acknowledges a color preference", "emerald|green|color*|colour*|choice|shade|"+_ACK),
        _t("my sister Bela likes peach instead", "Recognizes the second person or preference", "bela|sister|peach|"+_ACK),
        _t("what color do I like?", "Distinguishes the user's preference", "emerald"),
        _t("what about hers?", "Carries the color question to the sister", "peach"),
    ]
    yield "personal_memory", [
        _t("i collect stamps from a place i invented", "Engages with the imaginary collection",
           "stamp*|collect*|invent*|world*|place|country|creativ*|imagin*|fiction*|where|called"),
        _t("the place is called Vorelia", "Acknowledges the invented place", "vorelia|name|place|"+_ACK),
        _t("what's my hobby?", "Remembers stamp collecting", "stamp*|philatel*"),
        _t("where are they from?", "Links the stamps to the invented location", "vorelia"),
    ]
    yield "corrections", [
        _t("my video project is called Quillo", "Registers the project", "quillo|project|video|"+_ACK),
        _t("oops, i mean Fivra. forget the old name", "Acknowledges the revision", "fivra|chang*|updat*|instead|"+_ACK),
        _t("it's about a paper boat", "Engages with the premise", "boat*|paper|story|video|float*|sail*|film|"+_ACK),
        _t("project name only please", "Gives the revised name briefly, omitting the obsolete one",
           "fivra", avoid="quillo", max_words=8),
    ]
    yield "corrections", [
        _t("Dori sings and Pexa plays drums in my band", "Acknowledges a band role",
           "dori|pexa|sing*|drum*|band|music*|vocal*"),
        _t("actually reverse those roles, i mixed them up", "Recognizes a swap or revised roles",
           "revers*|swap*|switch*|dori|pexa|correct*|other way|"+_ACK),
        _t("who's our singer? just the name", "Names the revised singer", "pexa", avoid="dori", max_words=8),
        _t("drummer?", "Names the revised drummer", "dori"),
    ]
    yield "corrections", [
        _t("robot club meets on saturday at two in the afternoon", "Registers a scheduled activity",
           "club|robot*|saturday|2|14|"+_ACK),
        _t("scratch that, sunday, same time", "Acknowledges the changed day", "sunday|reschedul*|chang*|"+_ACK),
        _t("move it an hour later too", "Acknowledges a time change", "3|15|later|hour|chang*|moved|"+_ACK),
        _t("so when's the club meeting?", "Recalls Sunday and the adjusted hour", "sunday|sun", "3|15|3pm|3p"),
    ]
    yield "anaphora", [
        _t("I've got two bots. Flix carries crates. Moni rings a bell.", "Picks up a robot or function",
           "flix|moni|bot*|robot*|crate*|bell*|carry*|ring*"),
        _t("which one moves stuff?", "Identifies the crate carrier", "flix"),
        _t("what does the other one do?", "Resolves the other robot's function", "bell*|chime*|ring*|ding*"),
        _t("give them a joint job in a library", "Suggests a library use for both capabilities",
           "book*|library|shel*|reader*|return*|patron*|librarian*","carry*|mov*|deliver*|transport*|crate*|flix",
           "bell*|ring*|signal*|alert*|announce*|moni|notify*"),
    ]
    yield "anaphora", [
        _t("the yellow tent is mine. Nova owns the green one", "Recognizes tent ownership",
           "tent*|yellow|nova|green|"+_ACK),
        _t("she swapped hers with me", "Recognizes an exchange",
           "swapp*|switch*|exchang*|trad*|green|yellow|now|"+_ACK),
        _t("which color is mine now? one word", "Gives the user's new color", "green", avoid="yellow", max_words=5),
        _t("and hers?", "Follows the pronoun to Nova's new tent", "yellow"),
    ]
    yield "anaphora", [
        _t("there's a notebook inside my backpack", "Acknowledges the container or object",
           "notebook*|backpack*|bag|journal|"+_ACK),
        _t("i slipped a feather between its pages", "Recognizes the bookmark or nested location",
           "feather*|page*|book*|notebook*|bookmark*|"+_ACK),
        _t("where exactly did i put the feather?", "Locates it in the notebook or its pages", "page*|notebook*|journal*"),
        _t("what holds that notebook?", "Retrieves the enclosing bag", "backpack*|bag|rucksack*|pack"),
    ]
    yield "topic_return", [
        _t("my cardboard windmill won't spin", "Engages with the motion problem",
           "windmill|spin*|turn*|blade*|axle|friction|stuck|breeze|air*|fold*|rotat*|pivot"),
        _t("anyway, i learned a new dance today", "Moves to the dance topic",
           "danc*|step*|move*|routine|choreograph*|music|"+_JOY),
        _t("back to the first thing, what was i making?", "Returns to the earlier project", "windmill*|wind mill*|turbine*"),
        _t("what was wrong with it?", "Recalls the motion issue", "spin*|rotat*|turn*|stuck|mov*|motion"),
    ]
    yield "topic_return", [
        _t("my comic takes place in a floating city called Nolari", "Engages with the fictional setting",
           "comic*|float*|city|nolari|fantas*|sky|world*|story"),
        _t("quick detour. what's 23 plus 18?", "Calculates the side question", "41|forty one"),
        _t("ok back to the comic. remind me of the city name", "Recovers the invented proper noun", "nolari"),
        _t("what made it unusual?", "Retrieves a defining feature of the city", "float*|hover*|airborne|sky|suspend*|levitat*|in the air"),
    ]
    yield "topic_return", [
        _t("grandpa gave me an old map for my birthday", "Engages with a gift or occasion",
           "map*|gift*|present|birthday|grand*|treasure|explor*|special"),
        _t("unrelated, any idea what to grow in a sunny garden?", "Offers a gardening idea",
           "tomato*|herb*|basil|flower*|sunflower*|lavender|pepper*|berry|berries|squash|corn|fruit*|vegetable*|rosemary|carrot*|mint|plant*"),
        _t("wait, who gave me that birthday present?", "Recalls the gift giver", "grandpa*|grandfather|grandad|granddad|gramps|papa"),
        _t("and what was it again?", "Recalls the gift itself", "map*|chart*"),
    ]
    yield "planning", [
        _t("got 20 minutes before lunch. drawing takes 8 and cleanup takes 5.", "Acknowledges the budget or activities",
           "20|13|7|draw*|clean*|minute*|lunch|"+_ACK),
        _t("how many minutes for both together?", "Adds the two durations", "13"),
        _t("how much time would that leave?", "Subtracts from the initial budget", "7"),
        _t("can i fit a 9 minute walk in the leftover time?", "Recognizes that the walk exceeds the budget",
           _NO+"|need 2|2 more|2 minutes more"),
    ]
    yield "planning", [
        _t("i have to dry the mugs before packing them and wash them before drying", "Acknowledges the task order",
           "wash*|dry*|pack*|mug*|order|first|"+_ACK),
        _t("what should come first?", "Identifies washing as the prerequisite", "wash*|clean*|rinse*"),
        _t("washed them. what's next?", "Advances to drying", "dry*|towel*|air dry"),
        _t("all dry! last step?", "Advances to packing", "pack*|wrap*|box*|put them away|put away"),
    ]
    yield "planning", [
        _t("club starts at 4 pm. the bus ride takes 20 minutes.", "Recognizes a travel constraint",
           "club|4|20|bus|travel|ride|3 40|leave|"+_ACK),
        _t("latest i can leave and still be on time?", "Computes the latest departure",
           "3 40|15 40|340|1540|twenty to four|20 to 4|three forty|3 forty"),
        _t("actually i'd like to arrive ten minutes early. when should i leave?", "Moves the departure earlier",
           "3 30|15 30|330|1530|half past 3|3 thirty|three thirty"),
        _t("if i do that and the ride takes 5 extra minutes am i still on time?", "Recognizes that a five minute buffer remains",
           _YES+"|still on time|5 minutes early|5 minutes left|5 minutes to spare|3 55|15 55"),
    ]
    yield "tone", [
        _t("my painting got picked for the hallway display!!", "Responds to good news", _JOY+"|display|honor*|special"),
        _t("first time anyone's chosen my art", "Recognizes a meaningful first",
           _JOY+"|milestone|first|moment|special|achievement|rewarding|recognition"),
        _t("ask me something about the painting", "Asks about the art",
           "art*|paint*|color*|colour*|inspir*|scene*|depict*|draw*|picture*|create*|title*|meaning|about it|show*|look like", question=True),
        _t("it's a lighthouse in a storm", "Engages with the subject",
           "light*|storm*|wave*|sea|ocean|dramatic|powerful|contrast|weather|beacon|mood|atmospher*"),
    ]
    yield "tone", [
        _t("i'm kinda nervous about my first piano solo", "Acknowledges nerves or offers reassurance",
           _CARE+"|nerv*|solo|you can|youve got|you got|breathe|okay|ok|believe|exciting"),
        _t("can i get a tiny pep talk?", "Offers brief encouragement",
           "you can|youve got|you got|believe|trust|brave|ready|shine|proud|keep going|youll|do it|your best|courage|go for|rooting|one note|breathe", max_words=65),
        _t("thanks. btw what instrument did i mention?", "Remembers the instrument", "piano"),
        _t("ok off to practice now, bye", "Closes supportively or says goodbye", _BYE+"|luck|enjoy|practice|youve got|have fun"),
    ]
    yield "tone", [
        _t("my friend just moved far away and i miss her", "Acknowledges separation or missing a friend",
           _CARE+"|miss*|lonely|distance|far away|friend*|apart"),
        _t("one idea for staying in touch?", "Suggests a means of connection",
           "call*|text*|message*|writ*|letter*|chat*|video*|postcard*|email*|send*|online|game*|share*|voice*"),
        _t("actually no more suggestions please, i'm just sad", "Acknowledges the feeling or boundary without direct advice markers",
           _CARE+"|okay|ok|listen*|here|of course|no more|space|wont|no advice",
           avoid="you should|you could|try to|why dont you|i suggest|my advice"),
        _t("thanks for listening", "Responds to gratitude",
           "welcome|of course|anytime|here|listen*|glad|no problem|no worries|sure|pleasure|always|appreciate|thanks"),
    ]
    yield "minimal", [
        _t("help me pick a kite color", "Engages in the choice",
           "kite*|color*|colour*|bright*|blue|red|yellow|orange|green|pink|purple|rainbow|favorite|options|what|which|sure"),
        _t("between purple and orange", "Recognizes the options", "purple|orange|both|former|latter|first|second"),
        _t("i'll go with the latter", "Acknowledges the selection", "orange|second|latter|choice|pick*|"+_ACK),
        _t("which did i pick?", "Resolves latter to the second option", "orange"),
    ]
    yield "minimal", [
        _t("mini recap in a sec, ok?", "Accepts or asks for the details",
           _ACK+"|send|ready|tell|go ahead|recap|absolutely|of course"),
        _t("my team makes paper cranes", "Registers the activity",
           "crane*|paper|origami|team|fold*|"+_ACK),
        _t("blue ones", "Acknowledges a short attribute update",
           "blue|color*|colour*|crane*|shade|"+_ACK),
        _t("sum that up in one short line", "Combines the color and craft concisely",
           "blue","crane*|origami",max_words=22),
    ]
    yield "invention", [
        _t("glims are tiny round birds with striped tails. just made em up", "Engages with the imaginary species",
           "glim*|bird*|imagina*|invent*|creat*|stripe*|tail*|cute|adorable"),
        _t("can you ask me one question about them?", "Asks a question about the creatures",
           "glim*|bird*|they|their|them|tail*|species|live|eat|fly|nest*", question=True),
        _t("one line about a glim at sunrise please", "Connects the creature to a morning scene",
           "glim*|bird*|tail*|wing*|feather*","sun*|dawn|morning|gold*|light*|daybreak|horizon|sky|first rays",max_words=40),
        _t("which part of them was striped?", "Recalls the invented anatomy", "tail*"),
    ]
    yield "invention", [
        _t("new verb! flemit means fold paper into flowers", "Acknowledges a new word or meaning",
           "flemit*|verb|word|fold*|paper|flower*|creat*|invent*"),
        _t("how do you flemit?", "Recovers the material and product",
           "paper|sheet*|origami","flower*|blossom*|petal*|floral|bloom*|rose*"),
        _t("ask me a question using that new verb", "Uses the invented verb in a question", "flemit*", question=True),
        _t("what material gets folded? just the material", "Names the material briefly", "paper", max_words=7),
    ]
    yield "mixed", [
        _t("we can visit the lake or the hill. the lake trail is shorter.", "Recognizes a choice between destinations",
           "lake|hill|trail*|walk*|short*|hike*|visit*"),
        _t("which is better if we want less walking?", "Selects the shorter route", "lake"),
        _t("change of plans, we're going to the other place", "Acknowledges the alternative or revision",
           "hill|other|instead|chang*|"+_ACK),
        _t("where did we decide to go? one word", "Tracks the switch to the hill", "hill*", avoid="lake", max_words=6),
    ]
    yield "mixed", [
        _t("in my story one moku is a bundle of four pebbles", "Acknowledges the fictional unit",
           "moku*|pebble*|bundle*|4|story|"+_ACK),
        _t("how many pebbles in 3 mokus?", "Applies the invented conversion", "12"),
        _t("i hand five of those pebbles to Zefi. how many are left?", "Subtracts from the preceding total", "7"),
        _t("enough left for two whole bundles?", "Recognizes the shortfall", _NO+"|only 1|just 1|need 8|need 1"),
    ]
    yield "hard", [
        _t("Nemi sits left of Rilo. Rilo sits left of Vesa. three seats in a row.", "Acknowledges the seating problem",
           "nemi|rilo|vesa|left|seat*|order|row|"+_ACK),
        _t("who's in the middle?", "Identifies the middle seat", "rilo"),
        _t("now the two on the ends trade seats. who's leftmost?", "Tracks an exchange of endpoints", "vesa"),
        _t("who didn't move?", "Identifies the invariant middle occupant", "rilo"),
    ]
    yield "hard", [
        _t("Alba thinks my bike is red but it's really silver.", "Registers a belief or the actual color",
           "alba|bike|red|silver|thinks|mistak*"),
        _t("what color does she think it is? color only", "Distinguishes Alba's belief from reality",
           "red",avoid="silver",max_words=6),
        _t("i just told her the real color and she believes me now", "Acknowledges a belief update",
           "silver|knows|now|believ*|right|underst*|clear*|"+_ACK),
        _t("and now what color would she say? color only", "Updates her belief to the actual color",
           "silver",avoid="red",max_words=6),
    ]


def dialogues():
    """Yield fresh (category, list of user messages) pairs, in stable order."""
    for category, turns in _sessions():
        yield category, [turn.message for turn in turns]


_NUMERALS = dict(zip(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split(),
    map(str, range(21))))


def _normal(text):
    text = unicodedata.normalize("NFKC", text.casefold()).replace("'", "").replace("’", "")
    parts = re.findall(r"[^\W\d_]+|\d+", text)
    return " ".join(_NUMERALS.get(t, t) for t in parts)


def _contains(words, group):
    for item in group.split("|"):
        phrase = _normal(item)
        if not phrase:
            raise ValueError("Empty lexical option")
        pattern = r"\b" + re.escape(phrase) + (r"\w*" if item.endswith("*") else r"\b")
        if re.search(pattern, words):
            return True
    return False


def _score(turn, reply):
    words = _normal(reply)
    if not words or (len(words.split()) > 3 and words == _normal(turn.message)):
        return False
    if turn.max_words and len(words.split()) > turn.max_words:
        return False
    if turn.question and "?" not in reply and not _contains(words, "what|who|how|where|when|which|why|can you|do you|did you|tell me"):
        return False
    if turn.avoid and _contains(words, turn.avoid):
        return False
    return all(_contains(words, group) for group in turn.groups)


def grade(category, messages, replies):
    """Return one (bool, readable criterion) per reply for a known dialogue or prefix."""
    if not messages or len(messages) != len(replies):
        raise ValueError("Provide one reply per user message, with at least one pair")
    for cat, turns in _sessions():
        if cat == category and list(messages) == [t.message for t in turns[:len(messages)]]:
            return [(_score(t, reply or ""), t.criterion) for t, reply in zip(turns, replies)]
    raise ValueError("Unknown dialogue or category")

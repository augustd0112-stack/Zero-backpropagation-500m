"""Compile a finite-state English transducer to a recurrent threshold network.

Everything here runs at *weight creation time*. No grammar code runs on a
prompt. Paradigms are lexical knowledge, never complete questions or answers.
"""
from collections import defaultdict

# Base forms and explicitly specified English strong / irregular principal parts.
_STRONG = """
be was been
have had had
do did done
arise arose arisen
awake awoke awoken
bear bore borne
beat beat beaten
become became become
begin began begun
bend bent bent
bet bet bet
bite bit bitten
bleed bled bled
blow blew blown
break broke broken
bring brought brought
build built built
buy bought bought
catch caught caught
choose chose chosen
come came come
cost cost cost
cut cut cut
deal dealt dealt
dig dug dug
draw drew drawn
dream dreamed dreamed
drink drank drunk
drive drove driven
eat ate eaten
fall fell fallen
feed fed fed
feel felt felt
fight fought fought
find found found
fly flew flown
forget forgot forgotten
forgive forgave forgiven
freeze froze frozen
get got gotten
give gave given
go went gone
grow grew grown
hang hung hung
hear heard heard
hide hid hidden
hit hit hit
hold held held
hurt hurt hurt
keep kept kept
know knew known
lead led led
leave left left
lend lent lent
let let let
lose lost lost
make made made
mean meant meant
meet met met
pay paid paid
put put put
read read read
ride rode ridden
ring rang rung
rise rose risen
run ran run
say said said
see saw seen
sell sold sold
send sent sent
set set set
shake shook shaken
shine shone shone
shoot shot shot
show showed shown
shut shut shut
sing sang sung
sink sank sunk
sit sat sat
sleep slept slept
speak spoke spoken
spend spent spent
spin spun spun
stand stood stood
steal stole stolen
stick stuck stuck
swim swam swum
swing swung swung
take took taken
teach taught taught
tear tore torn
tell told told
think thought thought
throw threw thrown
understand understood understood
wake woke woken
wear wore worn
win won won
write wrote written
bind bound bound
breed bred bred
burst burst burst
cast cast cast
cling clung clung
creep crept crept
flee fled fled
forbid forbade forbidden
grind ground ground
kneel knelt knelt
lay laid laid
leap leaped leaped
light lit lit
mistake mistook mistaken
overcome overcame overcome
overtake overtook overtaken
quit quit quit
retell retold retold
rewrite rewrote rewritten
seek sought sought
slide slid slid
split split split
strike struck struck
sweep swept swept
swear swore sworn
swell swelled swollen
undergo underwent undergone
weep wept wept
withdraw withdrew withdrawn
"""

_REGULAR = """
abandon accept accompany accomplish accuse achieve acknowledge acquire act adapt
add address adjust administer admire admit adopt advance advise affect afford agree
aim alert allow amuse analyze announce answer apologize appear applaud apply
appoint appreciate approach approve argue arrange arrest arrive ask assemble assess
assign assist assume attach attack attempt attend attract authorize avoid award
bake balance bark bat bathe believe belong blame bless blink boil borrow bother
bounce breathe browse brush burn bury calculate call camp capture care carry carve
cause celebrate challenge change charge chase check cheer cherish chew chop clap
classify clean clear climb close code collect color colour command communicate
compare compete complete compose concentrate conclude conduct confirm congratulate
connect consider construct contact contain continue contribute control convince
cook cooperate copy correct count cover crash create cross cry cultivate cure
damage dance decide decorate dedicate define deliver demand demonstrate depart
depend describe deserve design designate destroy determine develop die discover
discuss dislike distribute divide doubt dress drop dry earn educate elect email
employ enable encourage end engage enjoy enter entertain escape establish evaluate
examine exchange excuse exercise exist expand expect experience experiment explain
explore express extend face fail fear fetch fill finish fit fix fold follow force
form fund gain gather glue grab grade graduate greet guard guess guide handle
happen harm hate heat help hire honor hop hope hug hunt identify ignore imagine
impress improve include influence inform inspect inspire instruct intend interrupt
interview introduce invent investigate invite join judge jump kick kiss knock land
last laugh launch learn lift like limit link listen live load locate lock look love
lower mail maintain manage manufacture mark marry match measure memorize mention
mind miss mix motivate move name need notice obey observe obtain occupy offer open
operate order organize own pack paint participate pass perform permit phone
photograph pick place plan plant play point pour practice praise prefer prepare
present print process produce program promise promote propose protect provide
publish pull purchase push qualify rain raise rate reach realize receive recognize
recommend record recover recruit reduce refuse reject relax release remember remind
remove repair repeat replace reply report represent request require rescue respect
respond rest return reveal review reward roll satisfy save scratch scream search
seem select separate serve share shop shout sign sip skate skip smell smile smoke
snow solve sort sound spell sponsor spread stare start stay stop study suggest
supply support surprise surround survey switch talk taste test thank tidy touch
train transform translate transport travel treat trust try turn type unlock unpack
use value visit volunteer wait walk want wash watch welcome whisper wish wonder
work worry wrap yell
"""

_NOUN = """
account activity actor actress adjective adult adventure agent aircraft airplane
airport alien alphabet ambulance animal answer ant apartment apple arch architect
arm army arrow article artist assignment astronaut athlete aunt author ax baby
backpack bag baker bakery ball balloon banana band bank barn baseball basement
basket bat bathroom beach bean bear bed bedroom bee bell bench berry bicycle bike
bird blackboard blanket block board boat body bone book bookcase bottle bowl box
boy bracelet branch brick bridge brother brush building bulb bureau bus business
butterfly button cabinet cafe cake calf camel camera candle candy canoe cap captain
car card carrot cartoon castle cat chair champion chance channel chapter character
chart check cheese chef cherry chicken child church circle citizen city class
classroom climate clock cloud club coach coat code coffee coin collection color
colour company competition computer concept concert contest conversation cookie
corner country cousin cow crab crew crow crowd crown cup customer dad dancer
daughter day deer desk device dictionary dinner dinosaur dish doctor document dog
dollar dolphin donkey donut door dragon drawer dream dress driver drum duck eagle
ear earth egg elephant emergency employee engine engineer envelope evening exam
example exercise experiment expert explanation eye face factory fairy family fan
farm farmer father feather fence field file finger fire fish flower fly foot forest
form fox friend frog front fruit game garage garden gate gift giraffe girl glass
glove goal goat goose government grammar grandfather grandmother grape group guard
guest guide guitar hair hall hamster hand hat head heart hero hill hobby home horse
hospital hotel hour house human idea image inch insect instrument island jacket job
journalist journey judge key kid king kitchen kite kitten knife lady lake lamp
language leaf leg lemon lesson letter librarian library light line lion list
location machine magazine man manager map market meal meeting member message minute
mirror model monkey month moon mother mountain mouse movement movie museum musician
name neighbor night nose note notebook number nurse object office officer orange
order owl owner package page painter painting pair pancake paper parent park
partner party passenger pattern peach pear pen pencil penguin person pet phone
photo phrase piano picture pillow pilot pizza place plan plane planet plant player
pocket poem poet point policeman policewoman potato prince princess problem project
puppy puzzle queen question rabbit race radio rainbow reader report restaurant ring
river road robot rock room rule runner sandwich school scientist season seat secret
sentence shape sheep ship shirt shoe shop singer sister skateboard snake sock
soldier song sound space speaker spider spoon sport stage star station stone story
street student subject sun table task teacher team telephone test thing ticket
tiger time tomato tool toothbrush tourist town toy train tree trip truck turtle
uncle unicorn unit university vase vehicle verb video village visitor voice wagon
wall watch week wheel wife window wing wish wolf woman word worker world writer
yard year zebra zoo
"""

_MODIFIERS = """
ancient angry awful bad beautiful best big black blue brave bright brown busy calm
careful cheap clean clever cold colorful cool dark dear delicious different difficult
dirty dry early easy elegant empty enormous excellent exciting expensive fair famous
far fast favorite fine first friendly funny gentle giant good great green happy hard
heavy high honest hot huge important intelligent interesting kind large last late
lazy light little long loud lovely low lucky many modern narrow new next nice old
open orange other perfect pink poor pretty purple quick quiet rare red rich right
round sad same second several short simple slow small smart soft special strange
strong sturdy sweet tall third tiny tired unusual warm weak wet white wide wild
wonderful wrong yellow young very extremely quite really
"""


def third(s):
    if s.endswith("y") and s[-2] not in "aeiou":
        return s[:-1]+"ies"
    return s + ("es" if s.endswith(("ch","sh","x","s","z")) else "s")


def paradigms():
    """Return (base, third, simple past, participle, progressive) rows."""
    special = {s:(p,pp) for s,p,pp in (r.split() for r in _STRONG.strip().splitlines())}
    special["spread"] = ("spread","spread")
    double = set("""admit bat beg begin bet chop clap control cut dig drop fit forget get
                    grab hit hop hug let permit plan prefer program put quit run set shop
                    shut sip sit skip spin split stop swim win wrap""".split())
    rows = []
    for s in sorted(set(_REGULAR.split()).union(special)):
        stem = s + s[-1] if s in double else s
        p = stem + ("d" if s.endswith("e") else "ed")
        if s.endswith("y") and s[-2] not in "aeiou":
            p = s[:-1]+"ied"
        p,pp = special.get(s, (p,p))
        gerund = stem + "ing"
        if s.endswith("ie"):
            gerund = s[:-2]+"ying"
        elif s != "be" and s.endswith("e") and not s.endswith(("ee","ye")):
            gerund = s[:-1]+"ing"
        singular = {"be":"is","have":"has","go":"goes","do":"does"}.get(s, third(s))
        rows.append((s,singular,p,pp,gerund))
    return rows


def nouns():
    pairs = {s:third(s) for s in _NOUN.split()}
    pairs.update(dict(zip(
        "child fish sheep goose man mouse person deer woman tooth foot ox calf leaf wife knife wolf policeman policewoman potato tomato hero aircraft".split(),
        "children fish sheep geese men mice people deer women teeth feet oxen calves leaves wives knives wolves policemen policewomen potatoes tomatoes heroes aircraft".split())))
    return pairs


class Registers:
    """A collection of small, independently write-enabled layer fragments."""
    def __init__(self, c, t):
        self.c, self.t = c, t

    def remember(self, active, value):
        c = self.c
        if isinstance(value, int):
            q = c.bit()
            c.set(q, c.mux(active,value,q))
        else:
            q = c.reg(len(value))
            c.set(q, c.pick(active,value,q))
        return q

    def once(self, event):
        q = self.c.bit()
        self.c.set(q, self.c.any(q,event))
        return q

    def select(self, rows, default=None):
        """Parallel one-hot weighted projection of binary code words."""
        c = self.c
        out = [c.any(*(w for w,word in rows if word[i])) for i in range(16)]
        if default is not None:
            return c.pick(c.any(*(w for w,v in rows)),out,default)
        return out

    def map_word(self, pairs):
        return self.select([(self.t.is_(s),self.t.code(d)) for s,d in pairs.items() if s != d],
                           self.t.id)

    def case(self, word, pairs):
        # Inputs to this version need not be literal codes.
        c = self.c
        flags = [(c.same(word,self.t.code(s)),self.t.code(d)) for s,d in pairs.items()]
        return [c.any(c.all(c.inv(c.any(*(f for f,v in flags))),b),
                      *(f for f,v in flags if v[i])) for i,b in enumerate(word)]


def build(c,t):
    """Construct the streaming parser, semantic registers and realization layers."""
    A,O,N,M,P = c.all,c.any,c.inv,c.mux,c.pick
    is_,code = t.is_,t.code
    R = Registers(c,t)
    latch,store = R.once,R.remember
    empty = [0]*16

    with c.phase('read'):
        # Imperatives select semantic coordinates independently. Prefix ended by a
        # colon or by the first non-instruction word. A disjoint entrance gate avoids
        # interpreting a passive/tense word occurring later inside ordinary prose.
        header = c.bit()
        directives = {
            "passive":"passive", "active":"active", "invert":"negate",
            "negative":"negative", "positive":"affirmative positive",
            "ask":"question interrogative ask", "past":"past", "future":"future",
            "present":"present", "repair":"correct fix", "progressive":"progressive continuous",
            "perfect":"perfect", "simple":"simple", "plural":"plural pluralize pluralise",
            "single":"singular singularize singularise", "statement":"declarative statement",
            "subject":"subject","object":"object","lemma":"lemma verb",
            "agent":"agent","patient":"patient",
        }
        cue = {k:is_(*terms.split()) for k,terms in directives.items()}
        wh_word = c.bit()
        c.set(wh_word,A(O(t.first,header),cue["ask"]))
        for word in ("who","what","whom","where","when"):
            cue[word] = A(wh_word,is_(word))
        trigger = O(*cue.values())
        legal = O(t.first,header)
        command = latch(A(legal,trigger))
        fillers = is_(*"make rewrite turn put transform convert change conjugate form please into as to in tense voice sentence following and also mode now grammar identify extract of".split())
        prefix = A(legal,O(trigger,fillers,A(N(command),is_("the","a","an","this","it")),is_(",","-")))
        c.set(header,prefix)
        action = {k:latch(A(legal,v)) for k,v in cue.items()}
        apostrophe = c.bit()
        c.set(apostrophe,is_("'"))
        nt = A(command,apostrophe,is_("t"))
        body = A(command,N(prefix),t.word,N(nt))
        bad_digit = latch(A(command,t.number))

        # Encode a lexical identity from any inflection. The recurrent code holds a
        # lemma, independently of its grammatical features, until realization.
        rows = paradigms()
        pairs = nouns()
        reverse = {p:s for s,p in pairs.items() if p!=s}
        # Tokenization splits apostrophes. Recognize common negative stems,
        # unambiguous clitics, and the lexical exception "won't" recurrently.
        pronoun = store(t.word,is_("he","she","it","there","that","who"))
        clitic_s = A(apostrophe,pronoun,is_("s"))
        be_c = O(is_("am","are","were","isn","aren","wasn","weren"),clitic_s,A(apostrophe,is_("re","m")))
        have_c = O(is_("hasn","haven","hadn"),A(apostrophe,is_("ve")))
        do_c = is_("doesn","don","didn")
        contractions = {"be":be_c,"have":have_c,"do":do_c}
        hit = [O(is_(*dict.fromkeys(row)),contractions.get(row[0],0)) for row in rows]
        lemma_width = len(rows).bit_length()
        lemma_bits = [O(*(w for j,w in enumerate(hit,1) if (j >> i)&1))
                      for i in range(lemma_width)]
        is_verb = O(*hit)
        is_be = O(be_c,is_("is","was","be","been","being"))
        is_have = O(have_c,is_("have","has","had","having"))
        is_do = O(do_c,is_("do","does","did","doing","done"))
        modal_neg = {"cannot":"can","shouldn":"should","couldn":"could",
                     "wouldn":"would","mustn":"must","mightn":"might","shan":"shall"}
        will_c = A(apostrophe,is_("ll"))
        is_modal = O(will_c,is_("will","can","may","should","could","would","must","might","shall",*modal_neg))
        modal_word = P(will_c,code("will"),R.map_word(modal_neg))
        is_past = is_("were","weren","wasn","didn","hadn",*(p for s,_,p,_,_ in rows if s != p))
        is_pp = is_(*(pp for _,_,_,pp,_ in rows))
        is_ing = is_(*(ing for _,_,_,_,ing in rows))

        # Recurrent syntax. A grammatical verb phrase may span several input
        # tokens. BE/HAVE/DO are also lexical verbs if a complement follows.
        has_s = c.bit()
        has_v = c.bit()
        closed = c.bit()
        aux_b,aux_h,aux_d,aux_m = c.reg(4)
        prep = is_(*"of with in at to for from near behind beside under over by on about without inside outside around above".split())
        determiner = is_(*"the a an these those this that my your his her its our their some many every and".split())
        # A verb/noun homograph after a determiner remains nominal across
        # adjective chains ("the bright red light", "my new phone").
        after_spec = c.bit()
        modifier = is_(*_MODIFIERS.split())
        c.set(after_spec,M(body,O(prep,determiner,A(after_spec,modifier,N(is_(*pairs)))),after_spec))
        relative = c.bit()
        rel_start = A(body,has_s,N(has_v),is_("who","that","which"))
        c.set(relative,O(rel_start,A(relative,N(A(body,is_verb)))))
        # In a yes/no question a displaced auxiliary can arrive before its
        # subject. The 'statement' directive admits that alternative order.
        inverted = c.bit()
        front = A(body,action["statement"],N(has_s),N(has_v),N(inverted),O(is_modal,is_be,is_do,is_have,is_("won")))
        c.set(inverted,O(inverted,front))
        pending = A(inverted,N(has_v))
        neg_token = A(body,O(has_v,pending),N(closed),is_("not","never"))
        np_boundary = store(A(body,N(neg_token)),O(is_(*pairs,*reverse,"i","you","he","she","it","we","they"),
                                                 A(N(has_s),N(determiner))))
        copula_complement = A(body,pending,aux_b,has_s,np_boundary,N(neg_token),N(is_ing),N(is_pp))
        first_verb = A(body,has_s,N(has_v),N(after_spec),N(relative),N(copula_complement),O(is_verb,is_modal))
        follows = A(body,has_v,N(closed),is_verb,
                    O(aux_m,aux_d,A(aux_b,O(is_ing,is_pp)),A(aux_h,O(is_pp,action["repair"]))))
        finite_in = O(front,A(first_verb,N(pending)))
        next_verb = O(follows,A(first_verb,pending))
        accept = O(finite_in,next_verb)
        c.set(has_v,O(has_v,first_verb,copula_complement))
        wont = A(nt,store(finite_in,is_("won")))
        for q,v in ((aux_b,is_be),(aux_h,is_have),(aux_d,is_do)):
            c.set(q,M(accept,v,q))
        c.set(aux_m,O(wont,M(accept,is_modal,aux_m)))
        source_neg = latch(O(neg_token,nt,A(accept,is_("cannot"))))
        contracted_perfect = A(next_verb,is_("been"),store(accept,clitic_s))
        source_perf = latch(O(A(next_verb,aux_h),contracted_perfect))
        source_prog = latch(A(next_verb,aux_b,is_ing))
        source_pass = latch(A(next_verb,aux_b,is_pp,N(contracted_perfect)))
        source_past = latch(A(finite_in,is_past))
        source_modal = latch(O(A(finite_in,is_modal),wont))
        modal_token = store(O(finite_in,wont),P(wont,code("will"),modal_word))
        saw_by = A(body,source_pass,N(closed),is_("by"))
        agent = latch(saw_by)
        left = A(body,N(has_v),N(accept),N(copula_complement),N(neg_token))
        right = O(copula_complement,A(body,has_v,N(accept),N(saw_by),N(neg_token)))
        prepositional = latch(A(right,N(closed),prep))
        c.set(has_s,O(has_s,left))
        c.set(closed,O(closed,right,saw_by))
        lemma = store(accept,lemma_bits)

        # Grammatical number is a property of the head. A following PP or relative
        # clause is copied with its own nouns but cannot change the head's number.
        singular_noun = is_(*(s for s,p in pairs.items() if s!=p))
        plural_noun = is_(*reverse)
        pairs.update({"this":"these","that":"those","he":"they","she":"they",
                      "it":"they","i":"we","is":"are"})
        reverse.update({"these":"this","those":"that","we":"i","they":"it"})
        paired = is_(*pairs,*reverse)
        plural_form = is_(*reverse,"you","us","them","men","women","feet","children",
                          "these","those","both","many","several","few","all","some",
                          "two","three","four","five","six","seven","eight",
                          "nine","ten","multiple","and","parents","friends","others")
        make_plural, make_single = action["plural"],action["single"]
        converted = P(make_plural, R.map_word(pairs), R.map_word(reverse))
        vowel = set("old orange interesting honest empty early hour unusual angry elegant intelligent open ancient excellent exciting enormous important international amazing awesome".split())
        vowel.update(w for w in (*pairs,*reverse) if w[0] in "aeiou" and not w.startswith(("uni","unit")))
        vowel.update(w for w in _MODIFIERS.split() if w[0] in "aeiou")
        known_article = O(modifier,is_(*pairs,*reverse,*sorted(vowel)))
        article = P(is_(*sorted(vowel)),code("an"),code("a"))
        def phrase(enable, is_left):
            frozen = latch(A(enable,O(prep,rel_start)))
            head = A(enable,N(frozen),N(prep),N(rel_start))
            num = latch(A(head,plural_form))
            if is_left:
                plural = M(make_plural,1,M(make_single,0,num))
                convert = A(head,O(make_plural,make_single))
                omit = A(head,make_plural,is_("a","an"))
                present = A(enable,N(omit))
                value = P(convert,converted,t.id)
            else:
                plural,present,value = num,enable,t.id
            occupied = c.reg(6)
            slots = [c.reg(16) for _ in range(6)]
            for i,(full,slot) in enumerate(zip(occupied,slots)):
                before = occupied[i-1] if i else 1
                write = A(present,before,N(full))
                c.set(full,O(full,write))
                previous_article = O(c.same(slot,code("a")),c.same(slot,code("an")))
                amend = A(present,action["repair"],full,known_article,previous_article,
                          N(occupied[i+1] if i<5 else 0))
                c.set(slot,P(write,value,P(amend,article,slot)))
            # For a noun with known number, its demonstrative must agree.
            licensed = A(head,O(singular_noun,plural_noun))
            known = latch(licensed)
            detected = store(licensed,plural_noun)
            prox = O(c.same(slots[0],code("this")),c.same(slots[0],code("these")))
            far = O(c.same(slots[0],code("that")),c.same(slots[0],code("those")))
            repair = A(action["repair"],known,O(prox,far),N(O(make_plural,make_single)))
            plural = M(repair,detected,plural)
            fixed = P(prox,P(detected,code("these"),code("this")),P(detected,code("those"),code("that")))
            slots[0] = P(repair,fixed,slots[0])
            return slots,plural,occupied[0],latch(A(present,occupied[-1])),latch(A(head,paired)),occupied[1]
        lhs,lp,has_l,overflow_l,can_inflect,l_long = phrase(left,True)
        rhs,rp,has_r,overflow_r,_,r_long = phrase(right,False)

    with c.phase('last'):
        match_lemma = [c.match(lemma,j) for j in range(1,len(rows)+1)]
        base,singular,past,participle,continuous = [
            R.select([(w,code(row[i])) for w,row in zip(match_lemma,rows)])
            for i in range(5)
        ]

        # Semantic role remapping. Voice swaps entire argument banks and the
        # agreement feature, then case is projected in the destination role.
        passive = O(action["passive"],A(source_pass,N(action["active"])))
        swap = c.xor(source_pass,passive)
        subj = [P(swap,b,a) for a,b in zip(lhs,rhs)]
        obj = [P(swap,a,b) for a,b in zip(lhs,rhs)]
        subject_map = {"me":"i","him":"he","her":"she","us":"we","them":"they"}
        object_map = {v:k for k,v in subject_map.items()}
        subj[0] = P(M(swap,r_long,l_long),subj[0],R.case(subj[0],subject_map))
        obj[0] = P(M(swap,l_long,r_long),obj[0],R.case(obj[0],object_map))
        # A subject gap realizes as WHO with singular agreement, without
        # inversion. A non-subject gap removes the complement and fronts a
        # wh-word before the ordinary yes/no question.
        who = action["who"]
        gap_words = ("what","whom","where","when")
        gap = O(*(action[w] for w in gap_words))
        wh = R.select([(action[w],code(w)) for w in gap_words])
        subj = [P(who,code("who") if i==0 else empty,v) for i,v in enumerate(subj)]
        obj = [P(gap,empty,v) for v in obj]
        plural = A(N(who),M(swap,rp,lp))
        first_person = A(N(plural),c.same(subj[0],code("i")))
        third_sg = N(O(plural,first_person))
        neg = A(N(action["positive"]),O(action["negative"],c.xor(action["invert"],source_neg)))
        ask = A(action["ask"],N(who))
        tense = O(action["past"],action["future"],action["present"])
        use_past = O(action["past"],A(N(tense),source_past))
        modal = O(action["future"],A(N(tense),source_modal))
        perf = O(action["perfect"],A(source_perf,N(action["simple"])))
        prog = O(action["progressive"],A(source_prog,N(action["simple"])))
        need_do = A(O(neg,ask),N(O(aux_b,modal,perf,prog,passive)))
        def finite(s,p,pl):
            return P(use_past,code(p),P(third_sg,code(s),code(pl)))
        be = P(use_past,P(plural,code("were"),code("was")),
               P(plural,code("are"),P(first_person,code("am"),code("is"))))
        regular = P(use_past,past,P(third_sg,singular,base))
        head = P(modal,P(action["future"],code("will"),modal_token),
                 P(perf,finite("has","had","have"),
                   P(O(passive,prog,aux_b),be,P(need_do,finite("does","did","do"),regular))))
        cannot = A(modal,N(ask),neg,c.same(head,code("can")))
        head = P(cannot,code("cannot"),head)

        # A single finite word (fronted for inversion), then NOT, followed by
        # at most two internal auxiliaries and one lexical verb. The only chain
        # that cannot fit is modal+perfect+progressive+passive simultaneously.
        chain = O(modal,perf,prog,passive,need_do)
        h1 = A(modal,perf)
        h2 = A(prog,O(modal,perf))
        h3 = A(passive,O(modal,perf,prog))
        prog_aux = P(perf,code("been"),code("be"))
        pass_aux = P(prog,code("being"),prog_aux)
        middle1 = P(h1,code("have"),P(h2,prog_aux,empty))
        middle2 = P(h3,pass_aux,P(A(h1,h2),prog_aux,empty))
        main = P(chain,P(passive,participle,P(prog,continuous,P(perf,participle,base))),empty)
        head = P(has_v,head,empty)
        cluster = [P(ask,a,b) for a,b in zip([head]+subj,subj+[head])]
        by = P(A(passive,O(swap,has_r)),code("by"),empty)
        answer = cluster + [P(A(neg,N(cannot)),code("not"),empty),middle1,middle2,main,by] + obj
        answer = [P(gap,a,b) for a,b in zip([wh]+answer,answer)]

        # Role readout is independent of surface order: the patient changes
        # position under passivization. Return source spans, preserving case.
        roles = [action[k] for k in ("subject","object","agent","patient","lemma")]
        extract = O(*roles)
        get_right = O(action["object"],A(action["agent"],source_pass),
                      A(action["patient"],N(source_pass)))
        span = [P(get_right,r,l) for l,r in zip(lhs,rhs)]
        answer = [P(extract,P(action["lemma"],base if i==0 else empty,
                             span[i] if i<len(span) else empty),v)
                  for i,v in enumerate(answer)]

        # Abstain on overflow and irreconcilable features. Grant a noun-only
        # command only to recognized heads, not arbitrary prose.
        noun_only = A(N(has_v),O(make_plural,make_single),can_inflect,
                      N(O(ask,neg,passive,perf,prog,modal,tense)))
        bad_voice = O(A(swap,O(N(has_r),prepositional)),A(source_pass,has_r,N(agent)),
                      A(source_pass,agent,N(has_r)),A(passive,N(source_pass),aux_b))
        bad_gap = O(A(gap,O(N(has_r),passive,swap)),A(action["statement"],N(inverted)),
                    A(action["where"],N(prepositional)),A(action["whom"],prepositional))
        bad_role = O(c.ge(2,*roles), A(get_right,N(has_r)),
                     A(O(action["agent"],action["patient"]),O(aux_b,prepositional)),
                     A(action["object"],O(source_pass,prepositional,aux_b)))
        disagree = O(A(action["passive"],action["active"]),A(action["future"],action["past"]),
                     A(action["present"],O(action["past"],action["future"])),
                     A(action["positive"],action["negative"]),A(make_plural,make_single),A(ask,action["statement"]),
                     A(action["simple"],O(action["progressive"],action["perfect"])))
        valid = A(command,has_l,O(A(has_v,N(aux_m)),noun_only),
                  N(O(overflow_l,overflow_r,bad_voice,bad_gap,bad_role,disagree,bad_digit,A(h1,h2,h3))))
        return valid,answer

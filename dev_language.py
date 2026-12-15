"""White-box development checks for the language subnetwork.

Run with 'py -3 dev_language.py' after building the shared native executor.
The morphology sweeps check the compiled matrices against source specifications,
so the counts below must not be used as estimates of language understanding.
"""
from collections import Counter

from circuits import test_model
from language import build, nouns, paradigms

# Small hand-written specification checks. No decoder imports or uses this file.
EXAMPLES = {
    "past: the hidden owl flies": "the hidden owl flew",
    "present: i was here": "i am here",
    "present: you were careful": "you are careful",
    "present: my neighbors went home": "my neighbors go home",
    "past: the girl who loves dogs goes home": "the girl who loves dogs went home",
    "future: we bought blue balloons": "we will buy blue balloons",
    "passive: the teacher rewards the children": "the children are rewarded by the teacher",
    "make this sentence passive: a big cat chased us.": "we were chased by a big cat",
    "past passive: milo sees her": "she was seen by milo",
    "active: the new plan was made by me": "i made the new plan",
    "passive: we will have finished the puzzle": "the puzzle will have been finished by us",
    "active: i was being followed by them": "they were following me",
    "negate: i am very happy": "i am not very happy",
    "negate: he didn't tell me": "he told me",
    "negative: she can sing": "she cannot sing",
    "positive: he won't eat the cake": "he will eat the cake",
    "question: we're looking at them": "are we looking at them",
    "question: she has seen the moon": "has she seen the moon",
    "question: she has a little kitten": "does she have a little kitten",
    "question: he's been sleeping": "has he been sleeping",
    "past question: he sings": "did he sing",
    "perfect: they swim": "they have swum",
    "progressive: he swims": "he is swimming",
    "simple: my friend has been waiting": "my friend waits",
    "future negative perfect: she walks": "she will not have walked",
    "negative passive question: she carried a box": "was a box not carried by her",
    "active statement: was he helped by us?": "we helped him",
    "statement: does a lion sleep?": "a lion sleeps",
    "declarative: is the baby asleep?": "the baby is asleep",
    "ask who: many students enjoy singing": "who enjoys singing",
    "ask when: the train arrived yesterday": "when did the train arrive",
    "ask where: they are standing on a bridge": "where are they standing",
    "ask what: she has built a machine": "what has she built",
    "ask whom: mike likes her": "whom does mike like",
    "correct: the horse near the cars run": "the horse near the cars runs",
    "correct: the dogs near the door sleeps": "the dogs near the door sleep",
    "correct: he have a orange": "he has an orange",
    "correct: he has went home": "he has gone home",
    "correct: this children is happy": "these children are happy",
    "correct: those child eat an banana": "that child eats a banana",
    "pluralize: a new story": "new stories",
    "pluralize: the baby cries": "the babies cry",
    "singularize: these mice are hungry": "this mouse is hungry",
    "subject: a box was moved by the child": "a box",
    "object: a child threw a ball": "a ball",
    "agent: a box was moved by the child": "the child",
    "patient: a box was moved by the child": "a box",
    "extract the agent: a child threw a ball": "a child",
    "identify the verb: xyla has been making music": "make",
}

ABSTAIN = [
    "the red cat chases birds", "active passive: she sees me",
    "future past: i run", "past: zunu frobnicates blips",
    "passive: they swim", "passive: they swim in the river",
    "active: the ship was repaired", "statement: how am i?",
    "patient: the boy is happy", "object: a box was moved by the child",
    "past: the tall red very old quiet boy runs",
    "passive perfect progressive future: i help him",
]


def checks():
    for prompt,answer in EXAMPLES.items():
        yield "constructed",prompt,answer
    for prompt in ABSTAIN:
        yield "reject",prompt,None
    # Novel names are copied on the token ID bus. These expected outputs
    # depend on both argument order and the plurality of the new subject.
    for i in range(16):
        name = "qorno" + chr(ord("a")+i)
        item = "the green " + ("boats" if i%2 else "boat")
        for v,pp in [("draws","drawn"),("fixes","fixed"),("takes","taken")]:
            prompt = f"passive: {name} {v} {item}"
            answer = f"{item} {'are' if i%2 else 'is'} {pp} by {name}"
            yield "role_swap", prompt, answer
            yield "role_swap", "active: "+answer, f"{name} {v} {item}"
    # Exhaustive checks of the internal encoding, not external English tests.
    for row in paradigms():
        for form in dict.fromkeys(row):
            yield "lexical_recovery", f"verb: qern {form}", row[0]
    for s,p in nouns().items():
        yield "number", f"pluralize: the {s}", f"the {p}"
        yield "number", f"singularize: the {p}", f"the {s}"


def main():
    model = test_model(build)
    total,failed = Counter(),Counter()
    for label,prompt,expected in checks():
        ok,words = model(prompt)
        got = " ".join(words) if ok else None
        total[label] += 1
        if got != expected:
            failed[label] += 1
            if failed[label]<=12:
                print(f"{label}: {prompt!r}, expected {expected!r}, got {got!r}")
    for label,count in total.items():
        print(label, f"{count-failed[label]}/{count}")
    return bool(failed)


if __name__ == "__main__":
    raise SystemExit(main())

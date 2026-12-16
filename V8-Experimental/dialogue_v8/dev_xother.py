"""Authored construction checks. No compiler imports this test generator."""
from random import Random


def cases():
    rng=Random(684302)
    terms=("lith bogla unzel frin yatt scrae lome zaf glank foop jurn "
           "wop flerm dari nela hont koda troon ralp vif pird flut greb "
           "nim nall rame bilk torba doman sefan jolt").split()
    # Chains are scrambled to avoid inferring the answer by position.
    for length in (14,19,23,27):
        for actor in ("Uli","Ren"):
            nodes=rng.sample(terms,length+1)
            x,y=nodes[0],nodes[-1]
            rules=[f"Every {a} is a {b}." for a,b in zip(nodes,nodes[1:])]
            rng.shuffle(rules)
            prefix=" ".join(rules)
            yield "long closure",[prefix,f"{actor} is a {x}.",f"Is {actor} a {y}?"],"yes"
            yield "long opposite",[prefix,f"{actor} is not a {y}.",f"Is {actor} a {x}?"],"no"
            yield "long inversion",[prefix,f"{actor} is a {y}.",f"Is {actor} a {x}?"],"unknown"
    for name,other in (("Moya","Benn"),("Zim","Tayla"),("Kari","Ren")):
        x,y,z,t=rng.sample(terms,4)
        either=f"{name} is either {x} or {y}."
        yes=f"Every {x} is {z}. Every {y} is {z}."
        no=f"No {x} is {z}. No {y} is {z}."
        q=f"Is {name} {z}?"
        yield "refute negative",[either,yes,q],"yes"
        yield "refute positive",[either,no,q],"no"
        yield "case missing",[either,f"Every {x} is {z}.",q],"unknown"
        yield "no explosion",[either,f"Every {x} is {z}.",f"{name} is {t}. {name} is not {t}.",q],"unknown"
        yield "suffix condition",[f"{z} if {x}. {x}. Is {z} true?"],"yes"
        yield "necessary condition",[f"Only {x}s are {z}s. {name} is {z}. Is {name} {x}?"],"yes"
        yield "unless",[f"Unless {x}, {z}. Not {x}. Is {z} true?"],"yes"
        yield "negated quantifier",[f"Not all {x}s are {y}s. Are some {x}s not {y}s?"],"yes"
        yield "relative rule",[f"Every {x} who is {y} is {z}. {name} is {x} and {y}.",q],"yes"
        yield "personal reference",[yes,f"{name} is {y}.","Is she "+z+"?"],"yes"
        yield "subject switch",[no,f"{name} is {x}. {other} is not {x}.",q,f"What about {other}?"],"unknown"
        yield "properties",[f"{name} speaks Dutch.",f"{other} speaks Swedish.",f"What does {name} speak?"],"Dutch"
        story=[f"{name} plays cello.",f"{other} plays piano.",f"{name} lives in Riga.",f"{other} lives in Turin."]
        yield "join residence",story+["Where does the person who plays cello live?"],"Riga"
        yield "join activity",story+["What does the person who lives in Turin play?"],"piano"
        yield "two owners",story+[f"{other} plays cello.","Who plays cello?"],name
        yield "two owners",story+[f"{other} plays cello.","Who plays cello?"],other
        yield "property difference",story+[f"Do {name} and {other} play the same instrument?"],"no"
        yield "property match",story+[f"{other} plays cello.",f"Do {name} and {other} play the same instrument?"],"yes"
        yield "matching peer",story+[f"{other} plays cello.",f"Who plays the same instrument as {name}?"],other
    actors="Vera Pio Ida Rana Hila Fred Tavi Nael Hana Jorin Zoya".split()
    for k in (6,9,11):
        names=actors[:k]
        statement="All flinks are quiet. "+" ".join(f"{name} is "+("a flink." if i==0 else "blue.") for i,name in enumerate(names))
        yield "enumerate people",[statement,"Who is quiet?"],names[0]
        yield "existential search",[statement,"Are some flinks quiet?"],"yes"
    jobs="fold stitch wrap label record check sort pack ship archive".split()
    for n in (6,8,10):
        steps=rng.sample(jobs,n)
        agenda=["My tasks are "+", ".join(steps[:-1])+" and "+steps[-1]+"."]
        yield "long checklist",agenda+["How many tasks are left?"],str(n)
        yield "later prerequisite",agenda+[f"{steps[-1]} before {steps[0]}.","What is next?"],steps[1]
        yield "deferred task",agenda+[f"{steps[-1]} before {steps[0]}.",f"Can I {steps[0]} now?"],steps[-1]

"""Author-created logic development checks. Never an input to the compiler."""
from random import Random


def cases():
    rng = Random(99214)
    # The one-word predicates are nonce vocabulary. The same family is
    # generated at different depths and in different presentation orders.
    for d in (1,2,3,5,7,9):
        for repeat in range(3):
            names = rng.sample(['Lev','Cin','Lu','Nira','Ted','Sam','Oli','Cleo','Nesta'],2)
            person,other=names
            labels=rng.sample("nilm nibra durn scaf kivu turo olna minda zerf flend glit hoth zerk pomi vibru dap relin fen sudd keri pram yit".split(),d+4)
            x=labels[0]
            y=labels[d]
            b,r,z=labels[d+1:]
            rules=[]
            for ix,(m,n) in enumerate(zip(labels[:d],labels[1:d+1])):
                templates=(f"Every {m} is a {n}.", f"All {m}s are {n}s.",
                           f"If someone is {m} then they are {n}.",f"Being {m} implies {n}.")
                rules.append(templates[(ix+repeat)%len(templates)])
            facts=[f"{person} is {x}.",f"{other} is {r}."]
            def sh(clauses):
                parts=list(clauses)
                rng.shuffle(parts)
                return ' '.join(parts)+' '
            yield 'chain',[sh(rules+facts)+f"Is {person} {y}?"],'yes'
            yield 'chain multi-turn',[sh(rules),sh(facts),f"Is {person} {y}?"],'yes'
            yield 'universal',[sh(rules)+f"Is every {x} a {y}?"],'yes'
            yield 'counterpositive',[sh(rules+[f"{person} is not {y}."])+f"Is {person} {x}?"],'no'
            yield 'no affirmation',[sh(rules+[f"{person} is {y}."])+f"Is {person} {x}?"],'unknown'
            yield 'distinct actors',[sh(rules+facts)+f"Is {other} {y}?"],'unknown'
            yield 'separate inference',[sh(rules+facts)+f"Is {person} {z}?"],'unknown'
            yield 'negative query',[sh(rules+facts)+f"Is {person} not {y}?"],'no'
            yield 'unique',[sh(rules+facts)+f"Who is {y}?"],person.lower()
            yield 'exclusion',[sh(rules+[f"No {y} is {r}.",f"{person} is {x}."])+f"Is {person} {r}?"], 'no'
            yield 'positive existential',[sh(rules+[f"Some {x}s are {r}s."])+f"Are some {y}s {r}s?"],'yes'
            yield 'nonexistence',[sh(rules+[f"No {y} is {r}."])+f"Are any {x}s {r}s?"],'no'
            yield 'open existential',[sh(rules)+f"Are some {x}s {y}s?"],'unknown'
            yield 'counterexample',[sh(rules+[f"Some {x}s are not {r}s."])+f"Are all {y}s {r}s?"],'no'
            if d>7:continue
            yield 'mixed triple',[sh(rules+facts+[f"If someone is {y} and {b} and {r} then they are {z}.",
                f"{person} is both {b} and {r}."])+f"Is {person} {z}?"],'yes'
            yield 'mixed joined',[sh(rules+facts+[f"If something is {b} and {y} then it is {z}.",
                f"{person} is {b}."])+f"Is {person} {z}?"],'yes'
            yield 'mixed negative',[sh(rules+facts+[f"If someone is {b} and {y} then they are not {z}.",
                f"{person} is {b}."])+f"Is {person} {z}?"],'no'
            yield 'mixed split',[sh(rules+facts+[f"If something is {b} and {y} then it is {z}.",
                f"{other} is {b}."])+f"Is {person} {z}?"],'unknown'
            yield 'modus tollens',[sh(rules+facts+[f"If someone is {y} and {b} then they are {z}.",
                f"{person} is not {z}."])+f"Is {person} {b}?"],'no'
            yield 'negative premise',[sh(rules+facts+[f"If someone is {y} and not {b} then they are {z}.",
                f"{person} is not {b}."])+f"Is {person} {z}?"],'yes'
            yield 'absent premise',[sh(rules+facts+[f"If someone is {y} and not {b} then they are {z}."])+f"Is {person} {z}?"],'unknown'
            yield 'disjunction',[sh(rules+facts+[f"If someone is {b} or {y} then they are {z}."])+f"Is {person} {z}?"],'yes'
            yield 'elimination',[sh(rules+facts+[f"If someone is {y} then they are {b} or {z}.",f"{person} is not {b}."])+f"Is {person} {z}?"],'yes'
            yield 'conjunction',[sh(rules+facts+[f"If someone is {y} then they are {b} and {z}."])+f"Is {person} {b} and {z}?"],'yes'
            yield 'grounded',[sh(rules+facts+[f"If {person} is {y}, then {person} is {z}."])+f"Is {person} {z}?"],'yes'
            yield 'grounded dual',[sh(rules+facts+[f"If {person} is {y} and {person} is {b}, then {person} is {z}.",
                 f"{person} is {b}."])+f"Is {person} {z}?"],'yes'
            yield 'shared subjects',[sh(rules+[f"{person} and {other} are {x}."])+f"Is {other} {y}?"],'yes'
            yield 'inconsistent',[sh(rules+facts+[f"{person} is not {y}."])+"Are these statements consistent?"],'no'
            yield 'consistent',[sh(rules+facts+[f"{other} is not {y}."])+"Are these statements consistent?"],'yes'
            yield 'disputed',[sh(rules+facts+[f"{person} is not {y}."])+f"Is {person} {y}?"],'contradiction'
    extras=[
        ('Some owls are nocturnal. All nocturnal animals are quiet. Are some owls quiet?','unknown'),
        ('Some birds are blue. Some birds are noisy. Are some blue birds noisy?','unknown'),
        ('Some birds are blue and noisy. Are some blue birds noisy?','yes'),
        ('All flowers are plants. No plants are machines. Are any flowers machines?','no'),
        ('No cats are fish. Robin is a fish. Is Robin a cat?','no'),
        ('Every cat is a mammal. No mammals are birds. Some cats are birds. Is there a contradiction?','yes'),
        ('All birds are animals. Some animals are green. Are some birds green?','unknown'),
        ('Some machines are not electric. Are all machines electric?','no'),
        ('No poets are red. Some singers are poets. Are some singers not red?','yes'),
        ('If A and B then C. If C then D. A. B. Is D true?','yes'),
        ('If A and B then C. A. C is false. Is B true?','no'),
        ('If A or B then C. B. Is C true?','yes'),
        ('If A then B. If B then C. C. Is A true?','unknown'),
        ('A implies B. B implies C. A. Is C true?','yes'),
        ('If someone is rough then they are not smooth. If someone is not smooth then they are green. Six is rough. Is Six green?','yes'),
        ('If someone is loud and clever then they are proud. Erin is loud. Eli is clever. Is Eli proud?','unknown'),
        ('If someone is round and small, they are green. Kelo is round and small. Is Kelo green?','yes'),
        ('If the rabbit is warm then the rabbit is happy. The rabbit is warm. Is the rabbit happy?','yes'),
        ('All birds are animals. Some mice are hungry. Are some mice animals?','unknown'),
        ('Some of the mice are hungry. No hungry mice are sleepy. Are any hungry mice sleepy?','no'),
        ('Some cats are fast. All fast cats are noisy. Is it true that some cats are noisy?','yes'),
        ('No birds are mammals. All dogs are mammals. Is a dog a bird?','no'),
        ('All musicians are artists. All artists are creative. Does it follow that all musicians are creative?','yes'),
        ('All dogs are animals. All animals are alive. Nilo is a dog. Can we conclude that Nilo is alive?','yes'),
        ('All dogs are animals. Some dogs are wild. Can all of these statements be true?','yes'),
        ('If Bea is blue, she is fast. Bea is blue. Is Bea fast?','yes'),
        ('If Bea is blue, Bea is fast. Jen is blue. Is Jen fast?','unknown'),
        ('If someone is green then they are bright. Leo is green or blue. Leo is not blue. Is Leo bright?','yes'),
        ('Mina is clever and calm. Is Mina clever?','yes'),
        ('Mina is not clever and not calm. Is Mina calm?','no'),
        ('If something is round it is blue. A coin is round. Is the coin blue?','yes')]
    for prompt,key in extras:
        yield 'language',[prompt],key

    for prompt,key in [
        ('Sef is bright. Sef is not bright. Is this contradictory?', 'yes'),
        ('Some people are kind. All kind people are generous. Are some people generous?', 'yes'),
        ('If a creature is blue and fast then it is nimble. Rico is a creature. Rico is fast and blue. Is Rico nimble?', 'yes'),
        ('All tulips are flowers, and all flowers are plants. Tula is a tulip. Is Tula a plant?', 'yes'),
        ('All rugs are soft. No soft things are red. Can any rugs be red?', 'no'),
        ('Some A are B. All B are C. Some C are D. Are some A D?', 'unknown'),
        ('If an animal is tall and kind then it is happy. Tom is tall and kind. Is Tom happy?', 'unknown'),
        ('Nobody who is sad is calm. Tom is sad. Is Tom not calm?', 'yes'),
        ('All tulips are flowers and all flowers are plants. Tula is a tulip. Is Tula a plant?', 'yes'),
        ('Whales are mammals. All mammals are animals. Are all whales animals?', 'yes')]:
        yield 'coordination and witnesses',[prompt],key


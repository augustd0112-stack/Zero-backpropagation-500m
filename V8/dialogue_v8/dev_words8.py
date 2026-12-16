"""Generated development checks of semantic and morphological projections."""
from collections import Counter
from random import Random


def cases():
    rng=Random(57491)
    verbs=[('go','went','gone','going'),('sleep','slept','slept','sleeping'),
           ('write','wrote','written','writing'),('see','saw','seen','seeing'),
           ('drive','drove','driven','driving'),('fall','fell','fallen','falling'),
           ('eat','ate','eaten','eating'),('sing','sang','sung','singing')]
    for v,p,pp,ing in verbs:
        yield 'tense',[f'What is the past tense of {v}?'],p
        yield 'participle',[f'Give the past participle of {v}.'],pp
        yield 'lexical analogy',[f'Jump is to jumped as {v} is to what?'],p
        yield 'aspect transfer',[f'Swim is to swimming as {v} is to what?'],ing
        yield 'confirmation',[f'Is {pp} the past participle of {v}?'],'yes'
        yield 'inflection memory',[f'What is the past of {v}?','And its past participle?'],pp
    for base,middle,top in [('big','bigger','biggest'),('happy','happier','happiest'),
                            ('tall','taller','tallest'),('good','better','best'),
                            ('bad','worse','worst'),('nice','nicer','nicest'),
                            ('busy','busier','busiest'),('important','more important','most important')]:
        yield 'comparative',[f'What is the comparative of {base}?'],middle
        yield 'superlative',[f'What is the superlative of {base}?'],top
    for singular,plural in [('person','people'),('ox','oxen'),('goose','geese'),('woman','women'),
                            ('knife','knives'),('child','children'),('berry','berries'),('city','cities')]:
        yield 'number',[f'What is the plural of {singular}?'],plural
        yield 'inverse number',[f'What is the singular form of {plural}?'],singular
    for adult,baby,voice in [('duck','duckling','quack'),('pig','piglet','oink'),('horse','foal','neigh'),
                            ('wolf','pup','howl'),('lion','cub','roar'),('sheep','lamb','bleat')]:
        yield 'offspring',[f'What do you call a baby {adult}?'],baby
        yield 'analogy',[f'Cat is to kitten as {adult} is to what?'],baby
        yield 'animal voice',[f'What sound does a {adult} make?'],voice
    nations=[('South Korea','Seoul','Asia'),('Argentina','Buenos Aires','South America'),
             ('Egypt','Cairo','Africa'),('Kenya','Nairobi','Africa'),('Canada','Ottawa','North America'),
             ('Denmark','Copenhagen','Europe'),('New Zealand','Wellington','Oceania'),('India','New Delhi','Asia')]
    for nation,city,continent in nations:
        yield 'country',[f'Which country has {city} as its capital?'],nation.lower()
        yield 'continent',[f'Which continent is the country whose capital is {city}?'],continent.lower()
        yield 'capital',[f'What is the capital of {nation}?'],city.lower()
        yield 'geo analogy',[f'Berlin is to Germany as {city} is to what?'],nation.lower()
        yield 'geo connection',[f'What is the capital of {nation}?','Which continent is it on?'],continent.lower()
        yield 'geo followup',['What is the capital of Argentina?',f'And {nation}?'],city.lower()
        a= rng.choice([x for x in nations if x[0]!=nation])
        yield 'region match',[f'Are {a[0]} and {nation} on the same continent?'],'yes' if continent==a[2] else 'no'
    for domain,rank in [('day','Monday Tuesday Wednesday Thursday Friday Saturday Sunday'),
                        ('month','January February March April May June July August September October November December')]:
        series=rank.split()
        for i,x in enumerate(series):
            v=rng.randrange(2,99)
            yield 'forward cycle',[f'What {domain} comes {v} {domain}s after {x}?'],series[(i+v)%len(series)].lower()
            yield 'reverse cycle',[f'Which {domain} comes {v} {domain}s before {x}?'],series[(i-v)%len(series)].lower()
    planets='Mercury Venus Earth Mars Jupiter Saturn Uranus Neptune'.split()
    for i,p in enumerate(planets[1:-1],1):
        a,b=planets[i-1],planets[i+1]
        yield 'order',[f'Which planet comes between {a} and {b}?'],p.lower()
        yield 'comparison',[f'Which planet is closer to the Sun, {b} or {a}?'],a.lower()
    for a,b,index in [('H','D',4),('C','F',3),('A','Z',25),('P','R',2)]:
        yield 'letter gap',[f'How many letters are between {a} and {b}?'],str(index-1)
    for element,n in [('neon',10),('calcium',20),('hydrogen',1),('sodium',11),('carbon',6),('iron',26)]:
        yield 'element',[f'Which element has atomic number {n}?'],element
        yield 'protons',[f'What is the atomic number of {element}?'],str(n)
    for i in range(6):
        animals=rng.sample('dolphin kangaroo panda rabbit whale dog zebra'.split(),2)
        birds=rng.sample('eagle swan duck sparrow crow'.split(),2)
        bugs=rng.sample('ant beetle bee ladybug moth'.split(),2)
        group=animals+birds+bugs
        rng.shuffle(group)
        choices=', '.join(group)
        for target,subset in [('mammals',animals),('insects',bugs),('birds',birds)]:
            selected=[x for x in group if x in subset]
            yield 'classification',[f'Which of these are {target}: {choices}?'],' and '.join(selected)
        yield 'count',[f'How many of the following are vertebrates: {choices}?'],'4'
        yield 'exclusion',[f'Which are not vertebrates: {choices}?'],' and '.join(x for x in group if x in bugs)
        yield 'common trait',[f'Which of these have feathers: {choices}?'],' and '.join(x for x in group if x in birds)
        yield 'universal',[f'Are {choices} all mammals?'],'no'


if __name__=='__main__':
    import argparse
    from pathlib import Path
    import sys,copy
    from concurrent.futures import ThreadPoolExecutor
    sys.path.insert(1,str(Path(__file__).resolve().parents[1]))
    parser=argparse.ArgumentParser()
    parser.add_argument('--model')
    args=parser.parse_args()
    if args.model:
        from v5_engine import Dialogue
        net=Dialogue(args.model)
    else:
        import dev_isolate,words8
        net=dev_isolate.build(words8)
    def evaluate(row):
        family,requests,goal=row
        m=copy.copy(net)
        m.reset()
        for q in requests:
            result=m.reply(q)
        return family,requests,result,goal
    misses=Counter()
    count=0
    with ThreadPoolExecutor(5) as pool:
        for family,requests,result,goal in pool.map(evaluate,cases()):
            count+=1
            if result.casefold()!=goal:
                misses[family]+=1
                if misses[family]<=2:print(family,requests,goal,'got',result[:80])
    print('Exact',count-sum(misses.values()),count,misses)


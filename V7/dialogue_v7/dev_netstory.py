"""Independent development exercises for applying a dimension to an amount."""
from random import Random

def examples(n=3):
    rng=Random(32689741)
    for _ in range(n):
        x,y,z,w=[rng.randrange(5,13) for _ in range(4)]
        total=x*y+z*w
        noun=rng.choice(['kites','brick sets','pens','badges','stamps','helmets','bolts'])
        yield 'mix', f'In the morning Opal delivered {x} packages with {y} {noun} in each package. In the afternoon Opal delivered {z} more packages with {w} in each. How many {noun} did she deliver in all?',total
        yield 'mix', f'A clerk purchased {x} cartons of {y} {noun} then returned {z} {noun}. How many {noun} did she keep?',x*y-z
        yield 'mix', f'I have {total} {noun}. I put {x} {noun} on each of {y} shelves and gave {w} {noun} to each of {z} children. How many do I have left?',0
        yield 'mix', f'For the trip, {x} girls brought {y} {noun} each, while {z} boys brought {w} {noun} each. How many {noun} did the children bring in all?',total
        yield 'step', f'An editor reads {x} pages per hour for {y} hours. The next day he reads {z} pages per hour for {w} hours. How many pages did the editor read in total?',total
        yield 'step', f'When Tia woke up she had {total} {noun}. Later she got {x} more. Then she dropped {w} of them and gave away {y}. How many {noun} does she still have?',total+x-w-y
        yield 'step', f'Dan counted {total} {noun} in the warehouse. Then he gave {y} away and lost {w} more. He received another shipment of {z} {noun}. How many {noun} does he have now?',total-y-w+z
        yield 'step', f'The crew needs {total} boards for a house. They already have {x*y} boards. They can cut {z} boards each day. How many more days will it take them to reach their goal?',w
        yield 'time', f'A factory can pack {x*y} parcels in {x} minutes. At this rate how many parcels can the factory pack in {z} minutes?',y*z
        yield 'time', f'It takes a gardener {z} minutes to plant {x*z} flowers. At this rate, how many minutes would it take her to plant {x*y} flowers?',y
        yield 'time', f'The team spent {x} hours and {y} minutes designing. They spent another {z} hours and {w} minutes building. How many minutes did they work in total?',(x+z)*60+y+w
        yield 'time', f'Some workers can produce {x} shirts a day and others can produce {z} shirts a day. How many shirts will both groups make together over {w} days?',(x+z)*w
        yield 'contrast', f'There are {x} cows and {y} chickens on a farm. How many legs are there in all?',x*4+y*2
        yield 'contrast', f'At the town square you can see {x} cars, {y} bicycles, and {z} tricycles. How many wheels are there in total?',4*x+2*y+3*z
        yield 'contrast', f'A new pattern has {x} triangles and {y} hexagons. How many sides do the shapes have together?',3*x+6*y
        yield 'context', f'While sorting {total} {noun}, Suri discovered that {y} were broken, {x} were stained, and {z} were dented. The rest looked new. How many looked new?',total-x-y-z
        yield 'context', f'The bus company needs to take {x*y+1} people on a trip. Each bus can carry {x} people. How many buses are needed to take everyone?',y+1
        yield 'context', f'A market ordered {total} balloons. After delivering {x*y} of them, the rest were shared equally by {w} shops. How many balloons did each shop receive?',z
        yield 'context', f'A scientist collected {x} samples each morning from each of {y} sites. How many samples did she collect in a week?',x*y*7
        yield 'context', f'An art teacher ordered {x} boxes of {y*z} pencils. She divided all the pencils equally between {z} tables. How many pencils did each table get?',x*y


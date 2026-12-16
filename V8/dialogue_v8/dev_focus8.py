"""Development probes. Contrasts vary the latent operation and noun labels."""
def examples(n):
    for j in range(n):
        a,b,c,d=18+2*j,5+j,3+j,2+j
        word=['shells','gears','tulips','flints'][j%4]
        item=['buttons','spools','beans','pots'][j%4]
        for prefix in ('','In room 612, ','Case 36. ','On shelf 203, '):
            yield 'annotation',f'{prefix}Nell has {a} {word} and {b} {item}. Nell sells {c} {word}. How many {word} does Nell have left?',a-c
        yield 'distractor',f'I bought {a} {word} and {b} {item}. I bought {c} more {word}. How many {word} do I have now?',a+c
        yield 'distractor',f'A store has {a} {word}, {b} {item}, and {d} more {word}. How many {word} are there in total?',a+d
        yield 'people',f'Otis has {a} {word}. May has {b} {word}. Otis gives {d} {word} to May. How many {word} does May have now?',b+d
        yield 'people',f'Otis has {a} {word}. May has {b} {word}. Otis gives {d} {word} to May. How many {word} does Otis have left?',a-d
        yield 'people',f'Lin has {a} {word}. Ravi has {b} {word}. Lin buys {d} {word}. How many {word} does Lin have now?',a+d
        yield 'state',f'I had some tickets. I gave away {b} tickets and got {d} tickets. Now I have {a} tickets. How many tickets did I have at first?',a+b-d
        yield 'scope',f'There are {b} boxes of {a} {word} and {c} bags of {b} {item}. How many {word} are there?',b*a
        yield 'scope',f'There are {b} boxes of {a} {word} and {c} bags of {b} {item}. How many {item} are there?',c*b
        yield 'scope',f'There are {b} boxes of {a} {word} and {c} bags of {b} {item}. How many boxes are there?',b
        yield 'aggregate',f'I had {a} {word}. Then I found {b} {word}, lost {d} {word}, and bought {c} {word}. How many {word} do I have now?',a+b-d+c
        yield 'groups',f'My club has {a*c} mugs. They gave {b} mugs to each of {c} friends. How many mugs remain?',(a-b)*c
        yield 'groups',f'The shop sells {d} bags containing {a} {word} each. Each one costs ${b}. How much do they earn in total?',d*a*b
        yield 'rounding',f'Each car seats {b} people. How many cars are needed to carry {a} people?',(a+b-1)//b
        yield 'rounding',f'A box holds {b} apples. I have {a} apples. How many apples will be left over after filling as many boxes as possible?',a%b
        yield 'rounding',f'A crate holds {b} apples. I have {a} apples. How many full crates can I fill?',a//b
        yield 'capacity',f'I have {a} {word} and buy {c} more {word}. How many bags are needed to hold them if each bag holds {b} {word}?',(a+c+b-1)//b
        yield 'filters',f'A library had {a} red books, {b} blue books and {c} green books. How many blue books does it have?',b
        yield 'filters',f'A library had {a} red books, {b} blue books and {c} green books. How many books are there in total?',a+b+c
        yield 'comparison',f'Kira had {a} {word} and Nora had {b} {word}. How many more {word} did Kira have than Nora?',a-b
        yield 'comparison',f'Kira had {a} {word} and Nora had {b} {word}. How many {word} did they have in total?',a+b


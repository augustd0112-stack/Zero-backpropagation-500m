"""Construct fresh affine system diagnostics without using external datasets."""
from random import Random

def examples(n=4):
    rng=Random(47149)
    for _ in range(n):
        b,p,q=[rng.randint(3,21) for j in range(3)]
        y=b+p
        z=2*y
        w=z-q if z>q else z-1
        facts=(f'Kai has {p} more beads than Nora.', 'Lex has twice as many beads as Kai.',
               f'Mira has {z-w} fewer beads than Lex.')
        prefix=' '.join(rng.sample(facts,3))+f' Together they own {b+y+z+w} beads. '
        for who,v in zip(('Kai','Nora','Lex','Mira'),(y,b,z,w)):
            yield 'missing',prefix+f'How many beads does {who} have?',str(v)
        yield 'gap',prefix+'How many more beads does Lex have than Nora?',str(z-b)
        yield 'subtotal',prefix+'How many beads do Kai and Mira have together?',str(y+w)
        yield 'fraction',(f'Rosa has half as many cards as Nate. Drew has {p} more cards than Nate. '
                           f'Together they have {5*b+p} cards. How many more cards does Drew have than Rosa?'),str(b+p)
        yield 'age',(f'Mira is {p} years older than John. In {q} years the sum of their ages will be {2*b+p+2*q}. '
                      f'How old is John now?'),str(b)
        yield 'age',(f'Mira is twice as old as John. Their ages total {3*b} years. '
                      f'How old will Mira be in {q} years?'),str(2*b+q)

        ra,rb=q+5,3
        sale=f'Adults pay ${ra} and children pay ${rb}. '
        sale+=f'In total {b+p} people paid ${b*ra+p*rb}. '
        for name,v in [('adults',b),('children',p)]:
            yield 'weighted',sale+f'How many {name} attended?',str(v)


if __name__=='__main__':
    import dev_quantities, arbiter7, affine7
    arbiter7.MODULES=('affine7',)
    build=affine7.extend
    def report(E):
        c=E['c']
        initial=c.params()
        build(E)
        print('Affine coefficients',c.params()-initial,flush=True)
    affine7.extend=report
    model=dev_quantities.make_model()
    fail=[]
    items=list(examples())
    for family,prompt,want in items:
        model.reset()
        got=model.reply(prompt)
        if got!=want:
            fail.append((prompt,want,got))
    for err in fail[:10]:print(err)
    print('passed',len(items)-len(fail),'of',len(items))
    assert not fail




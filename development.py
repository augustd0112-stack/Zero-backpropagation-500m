"""Public integrated development and capacity tests, separate from held-out probes."""
from engine import Network, tokenize, LIMIT
from pathlib import Path
from time import perf_counter
from random import Random
from collections import Counter
import json,sys

def label(i):
    return 'node'+chr(97+i//26)+chr(97+i%26)

def cases():
    for tag,p,a in [
        ('seed','what is 77 - 501?','-424'),('seed','-8 + 9 - 1','0'),
        ('seed','33211 plus 1000100','1033311'),
        ('math','7 * (-5+3) - 4/2','-16'),('math','Is 25 >= 7 * 4?','no'),
        ('math','solve 4x + 5 = 17','3'),('math','3/0','error'),
        ('math','2147483647+1','error'),('math','3 * (15 + 7','error'),
        ('induction','what comes next: 1, 4, 9, 16, 25?','36'),
        ('induction','next: 81, 27, 9, 3','1'),
        ('ledger','Zia has 9 tickets. Kit has 4 tickets. Zia gives Kit 3 tickets. How many tickets does Kit have?','7'),
        ('syntax','passive past: They chase the mouse.','the mouse was chased by them'),
        ('syntax','future negative: he built a cart','he will not build a cart'),
        ('syntax','question: Mira eats the apple','does mira eat the apple'),
        ('syntax','correct: The boys is tired.','the boys are tired'),
        ('syntax','active: the book was written by her','she wrote the book'),
        ('syntax','pluralize: the mouse','the mice'),
        ('syntax','patient: Ada built a raft','a raft'),
        ('order','sort: 2 -4 1 10','-4 1 2 10'),
        ('order','reverse: over the moon','moon the over'),
        ('order','range: 44 10 -1 8','45'),
        ('logic','Em is a bird. All birds are animals. Is Em an animal?','yes'),
        ('logic','Em is a bird. No birds are fish. Is Em a fish?','no'),
        ('logic','Em is a bird. Is Em round?','unknown'),
        ('logic','Em is small. Em is not small. Is Em small?','unknown'),
        ('logic','Joe is small. Joe is happy. If something is happy and small then it is glad. Is Joe glad?','yes'),
        ('logic','Joe is happy. If something is happy and small then it is glad. Is Joe glad?','unknown'),
        ('proof','Avo is blue. Blue implies small. Small implies bright. Why is Avo bright?',
         'avo is blue. blue implies small. small implies bright. therefore avo is bright.'),
        ('comparison','Tao is taller than Ivy. Ivy is taller than Viv. Is Viv shorter than Tao?','yes'),
        ('comparison','Meg is older than Kim. Kim is older than Sam. Who is younger, Meg or Sam?','sam'),
        ('comparison','Eve is older than Jim. Jim is faster than Val. Is Eve faster than Val?','unknown'),
        ('comparison','Eve is older than Jim. Jim is older than Eve. Is Eve older than Jim?','unknown'),
        ('route','Q -> R. R -> S. S -> X. X -> Q. Q -> S. Path from Q to X?','q s x'),
        ('route','S -> R. R -> X. Path from X to R?','unknown'),
        ('route','S -> R. Path from S to S?','s'),
        ('location','The pen is in a box. The box is in the shed. Where is the pen?','shed'),
        ('location','Rem went to Dover. She moved to Vienna. Where is Rem?','vienna'),
        ('location','Paul took the ring. Paul went to Athens. Where is the ring?','athens'),
        ('memory','Ada has a book. Ada gave the book to Mei. Who has the book?','mei'),
        ('memory','The cup is blue. The cup is now green. What color is the cup?','green'),
        ('memory','Bea is red. What color is Bea? Kay is blue. What color is Bea?','red'),
        ('composition','Liv is the parent of Mel. Mel is the parent of Vi. Who is the grandparent of Vi?','liv'),
        ('composition','The disk is blue. Ben has the disk. Who owns the blue object?','ben'),
        ('composition','Ava owns key. Key is purple. What color is the object that Ava owns?','purple'),
        ('composition','Eva lives in Rome. Rome is in Italy. What is the capital of the country where Eva lives?','rome'),
        ('knowledge','What is the symbol for potassium?','k'),
        ('knowledge','Which element has atomic number 11?','sodium'),
        ('knowledge','Is Athens the capital of Japan?','no'),
        ('knowledge','Which country has Tokyo as capital?','japan'),
        ('knowledge','What continent is Paris located in?','europe'),
        ('fallback','Tell me a story about a swan.','unknown')]:
        yield tag,p,a
    from dev_language import checks
    for tag,p,a in checks():
        if tag in ('constructed','role_swap','reject'):
            yield 'syntax',p,a or 'unknown'
    yield 'location','A is in B. B is in C. Where is A?','c'
    yield 'route','A connects to B. B connects to C. Path from A to C?','a b c'
    rng=Random(819008)
    for _ in range(32):
        a=rng.randint(-2**30,2**30-1)
        b=rng.randint(-2**30,2**30-1)
        yield 'seed',f'{a} + {abs(b)}',str(a+abs(b))
    for d in [1,2,3,4,8,13,20,31,40,47]:
        ids=rng.sample(range(500),d+1)
        names=list(map(label,ids))
        def chain(relation):
            facts=[a+' '+relation+' '+b+'.' for a,b in zip(names,names[1:])]
            rng.shuffle(facts)
            return ' '.join(facts)+' '
        yield 'route',chain('connects to')+f'Path from {names[0]} to {names[-1]}?',' '.join(names)
        yield 'logic',chain('implies')+f'Is {names[0]} {names[-1]}?','yes'
        yield 'comparison',chain('is taller than')+f'Is {names[-1]} taller than {names[0]}?','no'
        yield 'location',chain('is in')+f'Where is {names[0]}?',names[-1]

def capacity(f):
    n=f.meta['edges']
    if not n: return []
    out=[]
    def run(kind,p,answer,d):
        a=perf_counter()
        got=f.predict(p)
        out.append(dict(kind=kind,depth=d,tokens=len(tokenize(p)),expected=answer,actual=got,ok=got==answer,ms=round(1000*(perf_counter()-a),3)))
    for d in sorted(set([40,48,49,160,161,384,385,n,n+1])):
        if d>n+1 and d!=160: continue
        p=' '.join(label(i)+' is in '+label(i+1)+'.' for i in range(d))+' Where is '+label(0)+'?'
        run('chain',p,label(d),d)
    for d in sorted(set([min(48,n),min(64,n)])):
        p=' '.join(label(i)+' -> '+label(i+1)+'.' for i in range(d))+f' Path from {label(0)} to {label(d)}?'
        run('plan',p,' '.join(label(i) for i in range(d+1)),d)
    for d in [n,n+1]:
        p=' '.join(label(i)+' is green.' for i in range(d))+' What color is '+label(0)+'?'
        run('distractors',p,'green',d)
    base='Coy is in the vault. Where is Coy?'
    p='Coy is in the vault. '+'. '*(LIMIT-len(tokenize(base)))+'Where is Coy?'
    run('token limit with empty clauses',p,'vault',1)
    try: f.predict(p+' ?')
    except ValueError: pass
    else: raise AssertionError('token limit not enforced')
    return out

def main():
    for name in (sys.argv[1:] or ['core']):
        f=Network('models/'+name+'.npz')
        errors=[]
        counts=Counter()
        for k,p,a in cases():
            r=f.predict(p)
            counts[k]+=1
            if r!=a: errors.append(dict(category=k,prompt=p,expected=a,actual=r))
        print(name,sum(counts.values())-len(errors),'/',sum(counts.values()),flush=True)
        for item in errors[:10]: print(item,flush=True)
        cap=capacity(f)
        print([(r['kind'],r['depth'],r['ok'],r['ms']) for r in cap],flush=True)
        Path('results').mkdir(exist_ok=True)
        Path('results/dev-'+name+'.json').write_text(json.dumps(dict(counts=counts,errors=errors,capacity=cap),indent=2))
if __name__=='__main__': main()

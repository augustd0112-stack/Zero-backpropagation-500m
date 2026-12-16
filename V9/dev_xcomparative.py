"""Isolated packed-circuit checks for simultaneous named quantities."""
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0,str(Path(__file__).parent/'dialogue_v8'))
import arithmetic as ar
import chat_compile as cc
import chat_engine
import chart7
import conversation
from quantities import _Amount
from v5_engine import Dialogue
import xcomparative
from engine import binary


def build():
    c = cc.TurnCircuit()
    t = cc.TurnToken(c)
    t.root = c.alloc(16)
    with c.phase('read'):
        scan = conversation.scan(c,t)
        lex = ar._Lex(c,t)
        count = c.reg(7)
        ar._write(c,count,lex.number,[1]+count[:-1])
    result = []
    with c.phase('last'):
        E = dict(c=c,t=t,s=scan,lex=lex,count=count,ordinary=1,query=1,percentage=0,
                 Q=lambda v:_Amount(c,v),offer=lambda gate,val,**kw:result.append((gate,val)))
        E['chart_roles7'] = chart7.roles(E)
        start = c.params()
        xcomparative.extend(E)
        print('Coefficients',c.params()-start,flush=True)
    d = c.pack(t,{},ticks=2)
    r,b,l = (d[k] for k in ('rows','blocks','links'))
    for idx,gate in c.guarded:
        b[idx,0] |= gate<<5
    lib = chat_engine._native()
    assert lib.validate(r.ctypes.data,len(r),b.ctypes.data,len(b),l.ctypes.data,len(l),c.size)
    stream = Dialogue.__new__(Dialogue)
    stream.base = t.lex
    stream.meta = dict(ticks=2,characters=len(t.letters),morphology=16,turns=1)
    stream.data = dict(persist=np.array(c.keep),boundary=np.empty((0,2),int))
    tmp = np.empty(len(l),np.uint8)
    def run(turn):
        stream.reset()
        tape = stream.encode(turn)
        x = np.zeros(c.size,np.uint8)
        lib.runphase(x.ctypes.data,tape.ctypes.data,len(tape),tape.shape[1],r.ctypes.data,b.ctypes.data,
                     len(b),l.ctypes.data,len(l),2,tmp.ctypes.data,0,len(tape))
        valid,val = result[0]
        return binary(x,val.bits) if x[valid] and not x[val.bad] else None,bool(x[c.guarded[0][1]])
    return run


def tests():
    yield 20,'Lux has 13 pears. Ren has 7 more pears than Lux. How many pears does Ren have?'
    yield 8,'Ira has 5 fewer shells than Van. Van has 13 shells. How many shells does Ira have?'
    yield 27,'Kai has 9 gems. Vix has twice as many gems as Kai. How many gems do they have?'
    yield 18,'Moe has 3 times as many pins as Fin. Together they have 24 pins. How many pins does Moe have?'
    yield 11,'Vera has 22 stamps. Vera has twice as many stamps as Eve. How many stamps does Eve have?'
    yield 32,'Fay has 5 more coins than Pia. Rey has 2 fewer coins than Fay. Together they have 89 coins. How many coins does Fay have?'
    yield 17,'Noe and Wil have 28 cups. Wil and Ori have 30 cups. Noe and Ori have 36 cups. How many cups does Noe have?'
    yield 15,'Tia is 5 years older than Rui. In 5 years their ages will total 35. How old is Tia now?'
    yield 23,'Aru is 7 years older than Sol. Sol is 12 years old. How old will Aru be in 4 years?'
    yield 15,'Ali is 5 years older than Bo. Bo is 10 years old. How old is Ali?'
    yield 12,'Sage is 8 years older than Ray. In 4 years Sage will be twice as old as Ray. How old is Sage?'
    yield 5,'Bex has 23 toys. Kay has 5 fewer toys than Bex. How many more toys does Bex have than Kay?'
    yield 34,'Eli has 10 points. Gio has 4 more points than Eli. Jan has as many points as Eli. How many points do they have altogether?'
    yield 40,'Umi has 4 fewer leaves than twice as many as Zin. Zin has 22 leaves. How many leaves does Umi have?'
    yield None,'Nia has twice as many hats as Miro. Nia has 13 hats. How many hats does Miro have?'
    yield None,'Suki has 4 fewer coins than Ben. Ben has 3 coins. How many coins does Suki have?'
    yield None,'Siri and Rey have 19 caps combined. Rey and Len have 20 caps. How many caps does Len have?'
    yield None,'Ken has 4 bags. Yui has 7 more bags than Ken. Yui has 13 bags. How many bags does Yui have?'
    yield None,'A garden contains 12 daisies and 7 roses. How many flowers does it contain?'
    yield 84,'Bex has 20 shells. Jai has twice as many shells as Bex. Ren has 4 more shells than Jai. How many shells do Jai and Ren have?'
    yield 256,'Ton has 10 pins. Ji has 20 more pins than Ton. Ma has twice as many pins as Ji. Po has as many pins as Ji. Em has three times as many as Ton. Vie has 7 fewer pins than Ma. Val has 3 more pins than Em. Glo has as many pins as Ton. How many pins do they have together?'
    yield 15,'Vee is 31 years old. Len is 9 years younger than Vee. How old was Len 7 years ago?'
    yield 16,'Four years ago Fia was twice as old as Lul. Fia is 6 years older than Lul. How old is Fia now?'
    yield 495800,'Tya has 500000 hats. Shey has 4200 fewer hats than Tya. How many hats does Shey have?'
    yield None,'Tya has 522100 hats. Shey has 4200 more hats than Tya. How many hats does Shey have?'
    yield 54,'Tai has 12 pins. Ren has 15 pins. Oji has twice as many pins as Tai and Ren combined. How many pins does Oji have?'
    import itertools
    for i,(x,y,z) in enumerate(((21,9,2),(33,11,17),(95,84,70))):
        facts = [f'Lee and Vin have {x+y} shells.',f'Vin and Jim have {y+z} shells.',f'Jim and Lee have {z+x} shells.']
        for ordering in itertools.permutations(facts):
            name = ['Lee','Vin','Jim'][i]
            yield (x,y,z)[i],' '.join(ordering)+f' How many shells does {name} have?'


if __name__ == '__main__':
    run = build()
    errors = 0
    for n,(expected,prompt) in enumerate(tests(),1):
        actual,active = run(prompt)
        if actual != expected:
            errors += 1
            print('Failure',n,actual,active,expected,prompt)
    print(n-errors,'/',n)
    assert errors == 0

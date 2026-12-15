import sys
sys.path.insert(0,'dialogue_v5')
import graph
from chat_compile import TurnToken,TurnCircuit
from chat_engine import Dialogue
import numpy as np
import json

def new_model():
    c=TurnCircuit()
    t=TurnToken(c)
    valid,out=graph.build(c,t,48,48)
    d=c.pack(t,{str(i):v for i,v in enumerate(out)},ticks=101)
    m=json.loads(d['meta'].tobytes())
    print(m['sections'],m['parameters'])
    model=Dialogue.__new__(Dialogue)
    model.meta=m
    model.base={w:i+1 for i,w in enumerate(m['lex'])}
    model.data=d
    model.data['persist']=np.array(c.keep,np.int32)
    model.data['boundary']=[]
    m['turns']=1
    model.reset()
    from chat_engine import _native,_render
    lib=_native()
    r,b,l=(d[k] for k in ('rows','blocks','links'))
    def ask(text):
        tape=model.encode(text)
        x=np.zeros(m['size'],np.uint8)
        x[d['persist']]=model.prior
        tmp=np.empty(len(l),np.uint8)
        lib.runphase(x.ctypes.data,tape.ctypes.data,len(tape),70,r.ctypes.data,b.ctypes.data,len(b),l.ctypes.data,len(l),m['ticks'],tmp.ctypes.data,0,len(tape))
        model.prior=x[d['persist']]
        codes=x[out] @ (1<<np.arange(16,dtype=np.int64))
        return _render([model.display[int(i)] for i in codes if i]).lower() if x[valid] else ''
    return model.reset,ask

if __name__=='__main__':
    reset,ask=new_model()
    suites=[
        [('A is a bird. All birds are red.', ''),('Is A red?','yes'),('Why?','a is bird. bird implies red. therefore a is red.'),('What color is A?','red')],
        [('Ness is a wolf. All wolves are mammals. No mammals are reptiles. All snakes are reptiles.', ''),('Is Ness a snake?', 'no'),('Is a snake a mammal?', 'no'),('Is Ness not a reptile?', 'yes')],
        [('A is taller than B and B is taller than C. Who is tallest?', 'a'),('Who is shortest?', 'c'),('Who is taller, A or C?', 'a'),('Is C taller than A?','no'),('D is taller than B. Who is tallest?', 'unknown')],
        [('Break follows lunch. Lunch happens after Art. What comes first?', 'art'),('What happens last?','break'),('Does Art happen before break?', 'yes')],
        [('Jen walked to class. She picked up a key. She went to town.', ''),('Where is the key now?', 'town'),('Jen gave the key to Roy. Roy went to Canada. Where is the key?', 'canada'),('Who owns the key?', 'roy')],
        [('If someone is tall and fast then they are fit. Meg is tall. Is Meg fit?', 'unknown'),('Meg is fast. Is Meg fit?', 'yes'),('If someone is tall and fit then they are not weak. Is Meg weak?', 'no')],
        [('The ball is red. It is now blue. Is the ball red?', 'unknown'),('Is the ball blue?', 'yes')],
        [('Lia put a coin in a box. The box is inside a crate. The crate is in Rome. Where is the coin?', 'rome')],
        [('A connects to B. B connects to C. Path from A to C?', 'a b c')],
    ]
    failures=0
    for suite in suites:
        reset()
        for text,expected in suite:
            result=ask(text)
            if result!=expected:
                print('FAIL',text,repr(result),'expected',repr(expected))
                failures+=1
    print('Checks',sum(map(len,suites)),'Failures',failures)
    assert not failures

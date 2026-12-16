"""Compile auxiliary projections for inspectable reductions. Build time only."""
import arithmetic
from arithmetic import _Lex,_abs,_sticky,_write,_delay,_addc,_expression,N

def line(c,gate,*columns):
    if not gate:return
    if not hasattr(c,'explanations'):c.explanations=[]
    encoded=[]
    for x in columns:
        if isinstance(x,str):
            encoded.append(x)
        elif isinstance(x,dict):encoded.append(x)
        elif x and isinstance(x[0],list):
            assert all(len(v)==16 for v in x)
            encoded.append(dict(words=x))
        elif len(x)==16:encoded.append(dict(words=[x]))
        else:
            assert 1<=len(x)<=32
            encoded.append(dict(integer=x))
    c.explanations.append((gate,encoded))

def op(c,code):
    return c.const(code,3)

def equation(c,gate,left,symbol,right,out):
    line(c,gate,left,dict_symbol(symbol),right,'=',out)

def dict_symbol(bits):
    # Static projection descriptor, with an operator selected by three bits.
    return {'symbols':bits}

def save(c,value,typ,*args):
    if not hasattr(c,'computations') or not any(v>1 for v in value):return
    key=tuple(value)
    if key in c.computations:return
    if any(isinstance(x,list) and x==value for x in args):return
    c.computations[key]=(typ,args)

def _sum(c,x,y,subtract=0):
    result=arithmetic._sum(c,x,y,subtract)
    save(c,result[0],'calc',x,[subtract,0,0],y)
    return result

def _product(c,x,y):
    result=arithmetic._product(c,x,y)
    save(c,result[0],'calc',x,op(c,2),y)
    return result

def _divide(c,x,y):
    result=arithmetic._divide(c,x,y)
    save(c,result[0],'calc',x,op(c,3),y)
    save(c,result[1],'calc',x,op(c,4),y)
    return result

def project(c,fire,output):
    # Backward slice of the constructed dataflow. Propagate the readout
    # condition through every multiplexer, so untaken hypotheses stay hidden.
    def expand(gate,value,parents):
        k=tuple(value)
        if not gate or k not in c.computations or k in parents:return
        typ,args=c.computations[k]
        parents=parents|{k}
        if typ=='mux':
            bit,u,v=args
            expand(c.all(gate,bit),u,parents)
            expand(c.all(gate,c.inv(bit)),v,parents)
        else:
            x,symbol,y=args
            expand(gate,x,parents)
            expand(gate,y,parents)
            equation(c,gate,x,symbol,y,value)
    expand(fire,output,set())


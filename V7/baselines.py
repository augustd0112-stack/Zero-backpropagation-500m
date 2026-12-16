"""Independent, transparent software baselines used only by evaluate.py."""
import ast
import re
import numpy as np
from engine import Network

def random_network(model,seed=619837):
    """Random independent signed synapses and thresholds with the same fan-in and graph."""
    data=dict(model.data)
    a=data['rows']=data['rows'].copy()
    mask=np.ones(len(a),dtype=bool)
    def starts():
        j=0
        while j<len(a):
            yield j
            j+=3+2*int(a[j+2])
    headers=np.fromiter(starts(),dtype=np.int64)
    for j in range(3): mask[headers+j]=False
    # Preserve magnitudes. Randomize weight signs and sample a new bias near zero.
    rng=np.random.default_rng(seed)
    a[headers+1]=rng.integers(-1,3,len(headers),dtype=np.int32)
    edges=a[mask].reshape(-1,2)
    edges[:,1]*=rng.integers(0,2,len(edges),dtype=np.int32)*2-1
    a[mask]=edges.reshape(-1)
    return Network(data)

def expr(tree):
    if isinstance(tree,ast.Constant) and type(tree.value) is int: return tree.value
    if isinstance(tree,ast.UnaryOp):
        n=expr(tree.operand)
        if isinstance(tree.op,ast.USub): return -n
        if isinstance(tree.op,ast.UAdd): return n
    if isinstance(tree,ast.BinOp):
        x,y=expr(tree.left),expr(tree.right)
        if isinstance(tree.op,ast.Add): return x+y
        if isinstance(tree.op,ast.Sub): return x-y
        if isinstance(tree.op,ast.Mult): return x*y
        if isinstance(tree.op,(ast.Div,ast.Mod)):
            q=abs(x)//abs(y)*(-1 if x*y<0 else 1)
            return x-y*q if isinstance(tree.op,ast.Mod) else q
    if isinstance(tree,ast.Compare) and len(tree.ops)==1:
        x,y=expr(tree.left),expr(tree.comparators[0])
        return {ast.Lt:x<y,ast.Gt:x>y,ast.Eq:x==y,ast.NotEq:x!=y,ast.GtE:x>=y,ast.LtE:x<=y}[type(tree.ops[0])]
    raise ValueError()

def rules(text):
    # An exact expression calculator and a one-hop text retriever. No calls to network.
    s=text.lower().strip(' ?.\n')
    s=re.sub(r'^(?:calculate|evaluate|compute|what is|is)\s+', '',s)
    for phrase,op in [('plus','+'),('minus','-'),('times','*'),('multiplied by','*'),('divided by','/'),('mod','%')]:
        s=s.replace(phrase,op)
    if re.fullmatch(r'[0-9() +*/%<!=\->]+',s):
        try:
            tree=ast.parse(re.sub(r'(?<![=<>!])=(?!=)','==',s),mode='eval')
            x=expr(tree.body)
            return ('yes' if x else 'no') if isinstance(x,bool) else str(x)
        except (ValueError,SyntaxError,ZeroDivisionError,KeyError): return 'error'
    if re.search(r'\b(?:next|sequence)\b',s):
        nums=list(map(int,re.findall(r'-?\d+',s)))
        if len(nums)>1: return str(2*nums[-1]-nums[-2])
    parts=re.sub(r'\b(the|an) ','',text.lower().strip(' ?.')).split('. ')
    q=parts.pop()
    for fact in reversed(parts):
        a=re.fullmatch(r'(\w+) (?:is in|is inside|went to|moved to|is at) (\w+)',fact)
        if a and q=='where is '+a[1]: return a[2]
        a=re.fullmatch(r'(\w+) (?:has|owns|carries) (\w+)',fact)
        if a and q=='who has '+a[2]: return a[1]
        a=re.fullmatch(r'(\w+) is (.*)',fact)
        if a:
            if q=='is '+a[1]+' '+a[2]: return 'yes'
            if q=='is '+a[1]+' '+a[2].removeprefix('not '): return 'no'
            if q=='what color is '+a[1]: return a[2]
        a=re.fullmatch(r'(\w+) (?:connects to|->) (\w+)',fact)
        if a and q=='path from '+a[1]+' to '+a[2]: return a[1]+' '+a[2]
    return 'unknown'

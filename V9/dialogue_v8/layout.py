"""Ordered scenes. Store adjective/noun bindings and project ranked subsets."""
import arithmetic as ar
import graph
import witness
from bindings import option
from build import decimal

ZERO=[0]*16
NOBJ=24
ORD='first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth thirteenth fourteenth fifteenth sixteenth'.split()
COLOURS=list(dict.fromkeys(graph.COLORS+'tan mauve burgundy turquoise bronze copper lilac mint peach khaki fuchsia periwinkle chartreuse plum olive salmon mustard charcoal ivory ruby golden silvery aquamarine ochre clear cream'.split()))

def options(c,t):
    """A parenthesized label and the first word of each alternative."""
    if hasattr(c,'answer_options'):return c.answer_options
    A,O,N=c.all,c.any,c.inv
    with c.phase('read'):
        old=lambda x:ar._delay(c,x)
        label=A(old(t.is_('(')),t.is_(*'abcdefghijklmnop'))
        after=A(old(label),t.is_(')'))
        inside=ar._sticky(c,label)
        capture=old(after)
        raw=old(old(t.id))
        labels=[c.reg(16) for _ in range(16)]
        words=[c.reg(16) for _ in range(16)]
        for rows,x in ((labels,raw),(words,t.id)):
            for row,v in zip(rows,[x]+rows):ar._write(c,row,capture,v)
    def resolve(value):
        mask=graph.first(c,[A(O(*w),c.same(w,value)) for w in words])
        return option(c,t,c.select(zip(mask,labels)))
    c.answer_options=inside,resolve
    return c.answer_options

def rank(c,mask,ordinal):
    # Thermometer prefix count. Emit row j iff j is the r-th survivor.
    A,O,N=c.all,c.any,c.inv
    prefix=[0]*len(ordinal)
    winners=[]
    for bit in mask:
        choices=[A(r,p,N(q)) for r,p,q in zip(ordinal,[1]+prefix,prefix)]
        winners.append(A(bit,O(*choices)))
        prefix=[O(old,A(bit,prev)) for old,prev in zip(prefix,[1]+prefix)]
    return winners

def add(c,t,s,g):
    A,O,N=c.all,c.any,c.inv
    has=s.has
    opts,resolve=options(c,t)
    with c.phase('read'):
        L=t.is_
        h=s.history
        seen=lambda x:ar._sticky(c,x)
        old=lambda x:ar._delay(c,x)
        def latest(take,v):
            reg=c.reg(len(v))
            ar._write(c,reg,take,v)
            return reg
        cue=L('what','which','how','find','name','identify','tell','give','whose','where','count')
        question=seen(cue)
        removing=seen(L('remove','removed','removing','discard','discarded','eliminate','exclude','excluding','toss','threw','take','taking'))
        noun=O(L('object','objects','item','items','thing','things','one','ones','piece','pieces','rest','other','color','colour','row','left','right','side','table','shelf','line','list','all','every','any','the','same','next','remaining','except','that','are','is','was','were','be','have','has','there','do','does','it','its','to','of','a','an','from','in','on','at','with','and','but','i','you','my','me','than','then','now','after','before','between','farthest','furthest','closest','nearest','directly','immediately','many','far','still','stand','stands','sits','sit','placed','sitting','please','can','could','would','will','not','or','both','come','comes','position','for','see','these','those','them','most','front','back','only','end','just','very','called','option','options','choices','answer','itself','leftmost','rightmost'),cue)
        hue=L(*COLOURS)
        ords=[L(x) for x in ORD]
        legal=A(t.word,N(noun),N(hue),N(O(*ords)),N(opts))
        # Candidate rows close at a delimiter or the next clause.
        pending=c.bit()
        adj=c.reg(16)
        head=c.reg(16)
        start=A(hue,N(question),N(removing),N(opts))
        end=O(s.wordstop,t.end,L('and','or','then','followed','beside','next','on','with','to','are','is','from','before','after','in','at','sits','lies','stands','arranged','placed','of'),cue,hue)
        accept=A(pending,legal,N(end))
        obj=c.pick(accept,t.id,head)
        emit=A(pending,O(end,t.end),O(*obj))
        c.set(pending,O(start,A(pending,N(end))))
        ar._write(c,adj,start,t.id)
        c.set(head,c.pick(start,ZERO,obj))
        rows=[c.reg(32) for _ in range(NOBJ)]
        for r,v in zip(rows,[adj+obj]+rows):
            ar._write(c,r,emit,v)
        overflow=seen(A(emit,O(*rows[-1])))
        entries=seen(emit)
        quantity=seen(A(t.number,N(opts),N(question)))
        # Keep two possible references, supporting noun compounds and multiple bounds.
        keys=[c.reg(16) for _ in range(4)]
        for r,v in zip(keys,[t.id]+keys):ar._write(c,r,A(question,legal),v)
        qcolor=latest(A(question,hue,N(opts)),t.id)
        banned=latest(A(removing,hue,N(opts)),t.id)
        ordinal=latest(A(question,N(opts),O(*ords)),ords)
        numeric=latest(A(question,t.number,N(opts)),t.value[:6])
        before_opts=A(N(opts),question)
        def keyword(*words):return seen(A(before_opts,L(*words)))
        relative_left=keyword('left','before','precedes','preceding')
        relative_right=keyword('right','after','follows','following')
        count=keyword('many','number','count')
        color=keyword('color','colour','hue','shade')
        negative=keyword('except','excluding','not','non','neither','without')
        asked=O(question,seen(A(L('?'),N(opts))))
    # A fresh scene replaces the prior scene. Each stored item is a pair of IDs.
    store=c.state(32*NOBJ)
    bits=[bit for row in rows for bit in row]
    update=A(entries,N(overflow))
    effective=c.pick(update,bits,store)
    c.write(store,effective)
    ordered=[effective[i:i+32] for i in range(len(effective)-32,-1,-32)]
    attrs=[x[:16] for x in ordered]
    names=[x[16:] for x in ordered]
    live=[O(*n) for n in names]
    explicit=O(*qcolor)
    matches=[A(live[i],O(*(c.same(n,v) for v in keys))) for i,n in enumerate(names)]
    tagged=[A(live[i],c.same(a,qcolor)) for i,a in enumerate(attrs)]
    # Prefer an explicit noun endpoint to a color-only endpoint.
    named=O(*matches)
    rel=O(relative_left,relative_right,has('between'))
    anchored=A(rel,O(named,explicit))
    bounds=c.pick(named,matches,tagged)
    def prior(actions):
        out=[0]
        for x in actions:out.append(O(out[-1],x))
        return out[:-1]
    after=prior(bounds)
    before=prior(bounds[::-1])[::-1]
    between=has('between')
    visible=[]
    for i in range(NOBJ):
        loc=c.mux(between,A(after[i],before[i]),c.mux(relative_left,before[i],after[i]))
        filtered=A(explicit,N(anchored))
        keep=c.mux(filtered,c.xor(tagged[i],negative),1)
        matching=N(A(N(count),N(rel),named,N(matches[i])))
        visible.append(A(live[i],O(N(anchored),loc),keep,matching,
                         N(A(O(*banned),c.same(banned,attrs[i])))))
    reverse=O(has('from the right/end/back','from right/end/back','last/rightmost/final','furthest/farthest to the right'),
              A(anchored,relative_left,N(between)))
    ordset=O(*ordinal)
    index=[O(elt,A(N(ordset),c.match(numeric,i+1))) for i,elt in enumerate(ordinal)]
    index[0]=O(index[0],N(O(*index)))
    direct=rank(c,visible,index)
    inv=rank(c,visible[::-1],index)[::-1]
    winners=c.pick(reverse,inv,direct)
    hueout=c.select(zip(winners,attrs))
    nameout=c.select(zip(winners,names))
    amount=c.select([(A(c.ge(i,*visible),N(c.ge(i+1,*visible))),c.const(i,6)) for i in range(NOBJ+1)],6)
    digits=c.select([(c.match(amount,i),t.code(str(i))) for i in range(NOBJ+1)])
    value=c.pick(count,digits,c.pick(color,hueout,nameout))
    mapped=resolve(value)
    answer=c.pick(O(*mapped),mapped,value)
    enough=O(live[-2],A(live[-1],O(color,explicit),named))
    related=O(count,color,anchored,explicit,ordset,has('leftmost/rightmost/last'))
    in_scope=O(N(count),explicit,named,has('objects/things/items/pieces/ones','between','color/colour'),O(*banned))
    valid=A(enough,asked,related,N(overflow),in_scope,N(A(quantity,count)),O(count,O(*winners)),O(entries,has('row/line/list/object/item/color/colour/ones/objects/items'),named))
    gate=g.act(valid,answer)
    witness.line(c,A(gate,count),'Number of matching positions',amount+[0])
    witness.line(c,A(gate,N(count)),'Selected item',hueout,nameout)

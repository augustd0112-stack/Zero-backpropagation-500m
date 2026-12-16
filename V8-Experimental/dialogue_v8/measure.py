"""Compare and filter scalar measurements and three-column records."""
import graph
from layout import options
from arithmetic import _delay,_sticky,_write,_sum,_signed,_addc
from build import decimal
import witness

ATTR=[
 ('age aged year years yr yrs old','older oldest elder eldest','younger youngest'),
 ('height tall high cm centimeters inches feet meters metres','taller tallest higher highest','shorter shortest'),
 ('weight weighs weigh weighed kg kilograms grams pounds lbs','heavier heaviest','lighter lightest'),
 ('price costs cost dollars coins','expensive pricier priciest','cheaper cheapest'),
 ('score scores scored points mark marks','highest best','lowest worst'),
 ('length long km miles','longer longest','shorter shortest'),
]
WIDTH=16
ROWS=16

def add(c,t,s,g):
    A,O,N=c.all,c.any,c.inv
    has=s.has
    opts,resolve=options(c,t)
    with c.phase('read'):
        L=t.is_
        H=s.history
        prev=lambda i,*words:graph.lex(c,t,H[i],words)
        seen=lambda x:_sticky(c,x)
        def latest(en,x):
            r=c.reg(len(x))
            _write(c,r,en,x)
            return r
        def fifo(en,x,n):
            rows=[c.reg(len(x)) for _ in range(n)]
            for dest,src in zip(rows,[x]+rows):_write(c,dest,en,src)
            return rows
        roles=[L(*a.split()) for a,b,d in ATTR]
        more=[L(*b.split()) for a,b,d in ATTR]
        less=[L(*d.split()) for a,b,d in ATTR]
        header=seen(O(L('columns','table','rows','records'),s.event('name age')))
        ask=L('which','what','who','whom','how','find','count','tell','give','identify','whose','name')
        query=c.bit()
        c.set(query,O(A(ask,N(L('name'))),A(query,N(L('.','?','!',';')))))
        saw_query=seen(A(ask,N(L('name'))))
        digit=A(t.number,N(O(*t.value[WIDTH:])),N(opts))
        lastnum=latest(digit,t.value[:WIDTH])
        valids=c.reg(3)
        c.set(valids,c.pick(t.word,[0]*3,c.pick(digit,[1]+valids[:2],valids)))
        subject=latest(A(t.word,N(opts)),t.id)
        pair=fifo(digit,t.value[:WIDTH],2)
        triple=A(digit,valids[1],N(valids[2]),header,N(query))
        # Infer column order from the actual header. Admit unlabeled rows only
        # in a table context, and do not mistake a question limit for a datum.
        headers=fifo(A(O(*roles),N(seen(digit)),N(saw_query)),roles,3)[::-1]
        prior_num=_delay(c,digit)
        before=O(prev(0,'costs','cost','weighs','weigh','weighed','scored','scores','aged'),
                 A(prev(0,'is','was','has','had'),graph.lex(c,t,t.nextid,'year years cm inches feet meters metres kg kilograms grams pounds lbs dollars points miles'.split())))
        intro=_delay(c,A(digit,before,N(query)))
        endpoint=_delay(c,H[1])
        earlier=[_delay(c,prev(0,*a.split())) for a,b,d in ATTR]
        descr=[O(v,w) for v,w in zip(earlier,roles)]
        single=A(prior_num,intro,O(*descr),N(opts),N(graph.lex(c,t,endpoint,'he she it there who what that this the i you my of than they all'.split())))
        qmask=[O(a,b,d) for a,b,d in zip(roles,more,less)]
        asked=[seen(A(query,N(opts),m)) for m in qmask]
        filter_type=[seen(A(query,N(opts),O(b,d))) for b,d in zip(more,less)]
        data_in=c.pick(triple,subject,endpoint)
        parts=pair[::-1]+[t.value[:WIDTH]]
        triple_data=[]
        for i in range(len(roles)):
            use=[h[i] for h in headers]
            triple_data+=[O(*use)]+c.select(zip(graph.first(c,use),parts))
        scalar_data=[bit for tag in descr for bit in [tag]+[A(tag,b) for b in lastnum]]
        insert=O(triple,single)
        row=data_in+c.pick(triple,triple_data,scalar_data)
        entries=fifo(insert,row,ROWS)
        remove=L('remove','removed','excluding','exclude','delete','deleted','without','removing','except','omit','omitting')
        drop=c.bit()
        c.set(drop,O(remove,A(drop,L('the','a','an','row','for','named','with','name','of','record','entry','called'))))
        erased=latest(A(drop,t.word,N(L('the','a','an','row','for','named','with','name','of','record','entry','called'))),t.id)
        names=fifo(A(query,t.word,N(opts)),t.id,10)
        amount=latest(A(query,digit),t.value[:WIDTH])
        limited=seen(A(query,digit))
        def q(*words):return seen(A(query,N(opts),L(*words)))
        low=q('younger','youngest','shorter','shortest','lighter','lightest','lower','lowest','less','below','under','cheaper','cheapest','smaller','smallest','fewest','least','minimum','worst')
        high=q('older','oldest','elder','eldest','taller','tallest','higher','highest','heavier','heaviest','above','over','longer','longest','greater','more','maximum','largest','most','pricier','expensive','best')
        order=O(low,high)
        collection=seen(insert)
        count=has('how many','number of','count')
        gap=has('how much older/younger/heavier/lighter/taller/shorter','difference','how many more/fewer/years','how much more/less')
    # One unique row per key and attribute. A later write takes precedence.
    attrs=graph.first(c,[A(O(*[r[16+i*17] for r in entries]),O(b,A(a,N(O(*filter_type))))) for i,(a,b) in enumerate(zip(asked,filter_type))])
    pick=O(*attrs)
    key=[r[:16] for r in entries]
    records=[c.select([(flag,row[16+i*17:33+i*17]) for i,flag in enumerate(attrs)],17) for row in entries]
    value=[r[1:] for r in records]
    named=[O(*(c.same(k,w) for w in names)) for k in key]
    live=[A(r[0],N(c.same(k,erased)),N(O(*(A(c.same(k,key[j]),records[j][0]) for j in range(i))))) for i,(k,r) in enumerate(zip(key,records))]
    restricted=O(*(A(v,z) for v,z in zip(live,named)))
    include=[A(b,O(N(restricted),w)) for b,w in zip(live,named)]
    def greater(a,b):return c.threshold([(bit,1<<i) for i,bit in enumerate(a)]+[(bit,-(1<<i)) for i,bit in enumerate(b)],1)
    inclusive=has('at least/most','or more/less/older/younger','no more/less')
    at_least=has('at least','or older/more','no less')
    at_most=has('at most','or younger/less','no more')
    lower=O(A(low,N(at_least)),at_most)
    checks=[A(keep,O(N(limited),A(limited,O(A(c.same(v,amount),O(N(order),inclusive)),A(order,c.mux(lower,greater(amount,v),greater(v,amount))))))) for keep,v in zip(include,value)]
    prefer=[A(checks[i],*(O(N(keep),c.mux(lower,greater(w,v),greater(v,w))) for j,(keep,w) in enumerate(zip(checks,value)) if i!=j)) for i,v in enumerate(value)]
    name=c.select(zip(prefer,key))
    best=c.select(zip(prefer,value),WIDTH)
    # Compare two keyed values directly and project an absolute difference.
    pair=[c.select(zip(graph.first(c,rows),vs),WIDTH) for rows,vs in ((include,value),(include[::-1],value[::-1]))]
    delta=_sum(c,pair[0]+[0],pair[1]+[0],1)[0]
    delta=_signed(c,delta,delta[-1])
    matches=[A(c.ge(i,*checks),N(c.ge(i+1,*checks))) for i in range(ROWS+1)]
    num=c.select([(en,c.const(i,6)) for i,en in enumerate(matches)],6)
    keyq=has('which','who','whose','identify','what is the name','give the name')
    difference=A(gap,c.ge(2,*include),N(c.ge(3,*include)),N(limited))
    counting=A(count,N(difference),O(limited,header),N(has('how many years old')))
    name_answer=O(keyq,A(order,N(restricted),N(has('what is the age/weight/height/length/price/score','how old/tall/heavy','what age/weight/height/price/score'))))
    output=c.pick(counting,num+[0]*11,c.pick(difference,delta,best+[0]))
    take_name=A(name_answer,N(counting),N(difference))
    simple=c.select([(c.match(output,i),t.code(str(i))) for i in range(101)])
    option=resolve(c.pick(take_name,name,simple))
    guard=A(collection,pick,saw_query,O(counting,difference,A(O(*name),O(order,restricted,limited))),N(has('altogether','total','combined','sum','from now','ago','years later','in all','left/remain/remaining','in the future')))
    # A relative age describes an equation, not a table entry.
    guard=A(guard,N(A(has('how many years','how long'),has('until','when'),has('twice','times as old','half as old'))))
    guard=A(guard,N(A(has('times as old','twice as old','half as old','double the age','thrice as old'),has('how old','what age'))))
    shift=has('will be','when','was','were','years from','years time','older than','younger than','years older','years younger','was born','birth year','in the year')
    guard=A(guard,N(A(has('how old','what age','what is the age'),shift,has('years/year/old','age','born'),N(header))))
    # A number in a request can specify the second side of a rate.
    # Counting table rows needs a header, comparison or explicit filter.
    filtering=O(header,order,has('equal to','exactly','equal','at least','at most','matching','rows','entries','records','fewer than'))
    guard=A(guard,O(N(counting),filtering))
    response=g.either(take_name,name,decimal(c,t,output,0))
    fire=g.act(guard,g.either(O(*option),option,response))
    witness.line(c,A(fire,counting),'Rows matching the filter',num)
    witness.line(c,A(fire,difference),'Absolute difference of',pair[0]+[0],'and',pair[1]+[0],'=',delta)
    witness.line(c,A(fire,N(counting),N(difference)),'Selected record',name,'with value',best+[0])

"""Associative memory of (person, relation, name) triples with key revisions."""
import arithmetic as ar
import graph
import witness

def add(c,t,s,g):
    A,O,N=c.all,c.any,c.inv
    Z=[0]*16
    fields=c.state(48*24)
    with c.phase('read'):
        L=t.is_
        h=s.history
        def prev(i,words):return graph.lex(c,t,h[i],words.split())
        ask=L('who','what','whose','which','where','when','why','how','tell','remind','recall')
        question=c.bit()
        c.set(question,O(ask,A(question,N(L('.','!','?',';')))))
        asked=ar._sticky(c,ask)
        # Lexical history skips apostrophes. Require an explicit possessive boundary.
        apostrophe=ar._delay(c,L("'"))
        poss=A(apostrophe,L('s'),N(ask))
        dep=c.reg(4)
        c.set(dep,c.pick(s.lex,[poss]+dep[:-1],dep))
        role=A(t.word,N(L('is','of','to','a','an','the','my','called','named','name','please','now','then')))
        regular=A(dep[0],role)
        query=A(question,regular)
        qkey=c.reg(32)
        # Supports both "X's friend" and "the friend of X".
        of=A(question,prev(0,'of'),role,N(prev(1,'name')))
        c.set(qkey,c.pick(query,h[1]+t.id,c.pick(of,t.id+h[1],qkey)))
        # Store only assertions. Closed cues force a single role between key and value.
        direct=A(dep[2],prev(0,'is was'),role)
        reverse=A(regular,prev(2,'is was'),N(prev(3,'who what where why whose which')))
        titled=A(dep[3],prev(0,'called named'),prev(1,'is was'),role)
        owned=A(prev(0,'called named'),O(prev(2,'has had owns adopted'),A(prev(2,'a an'),prev(3,'has had owns adopted'))),role)
        third=A(prev(0,'of'),prev(2,'the'),prev(3,'is was'),role)
        article=A(dep[3],prev(0,'a an now'),prev(1,'is was'),role)
        cases=[(direct,h[3]+h[1]+t.id),(reverse,h[1]+t.id+h[3]),(O(titled,article),h[4]+h[2]+t.id),
               (owned,c.pick(prev(2,'a an'),h[4],h[3])+h[1]+t.id),(third,t.id+h[1]+h[4])]
        facts=graph.first(c,[A(en,N(question),N(ask)) for en,_ in cases])
        new=c.select(zip(facts,[v for en,v in cases]),48)
        allowed=N(graph.lex(c,t,new[:16],'i you my he she it they our we this that whose what where'.split()))
        put=A(O(*facts),allowed,O(*new[:16]),O(*new[32:]),N(graph.lex(c,t,new[32:],'who which what where how when there your some'.split())))
        rows=[c.reg(48) for j in range(8)]
        for r,v in zip(rows,[new]+rows):ar._write(c,r,put,v)
    stored=[fields[j:j+48] for j in range(0,len(fields),48)]
    merged=rows+stored
    # Write the current batch to a recency ordered queue using the occupied length.
    live=[O(*r) for r in rows]
    widths=[A(a,N(b)) for a,b in zip([1]+live,live+[0])]
    nextrows=[]
    for j in range(len(stored)):
        nextrows+=c.select([(en,rows[j] if j<n else stored[j-n]) for n,en in enumerate(widths)],48)
    c.write(fields,nextrows)
    match=[A(O(*qkey),c.same(r[:32],qkey)) for r in merged]
    selected=c.select(zip(graph.first(c,match),[r[32:] for r in merged]))
    mask=A(asked,O(*selected),N(s.has('where/why/when/how','before/previous/previously','related','name of the person')))
    gate=g.act(mask,selected)
    witness.line(c,gate,'Matched',qkey[:16],qkey[16:],'→',selected)

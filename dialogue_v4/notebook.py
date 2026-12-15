"""Associative personal facts with overwrite, targeted erasure and prior values."""
import graph
def flatten(rows):return [v for row in rows for v in row]
def chunks(bits):return [bits[i:i+16] for i in range(0,len(bits),16)]

def add(c,t,s,g):
    A,O,N=c.all,c.any,c.inv
    has,beg=s.has,s.start
    Z=[0]*16
    with c.phase('read'):
        h=s.history
        L=t.is_
        attr=c.reg(16)
        focus=c.reg(16)
        owner=c.reg(16)
        cap=c.bit()
        # Latch the open-class head of a possessive before a copula, or
        # after the possessive in an inverted question.
        modifier=L('favorite','favourite','new','other','own','old','secret','preferred','best','current','first','personal','previous','former','earlier','original')
        my=L('my','our')
        read=c.bit()
        c.set(read,O(L('where','who','what','which','recall','tell','repeat','remind'),A(read,N(t.is_('.','?','!')))))
        eligible=A(t.word,N(modifier),N(L('is','was','are','were','the','and','a','an','that','again','for','now','please')))
        c.set(cap,O(my,A(cap,modifier)))
        bind=A(cap,eligible)
        c.set(attr,c.pick(bind,t.id,attr))
        kind=A(L('is','was','equals','means'),O(*attr),c.same(attr,h[0]),N(read))
        label=A(L('is','means','stands'),graph.lex(c,t,h[1],['word','term','codeword','label','nickname','keyword','symbol','name']),N(read))
        definition=c.bit()
        c.set(definition,O(label,definition))
        correction=O(s.event('change/update/set my'),s.event('replace my'))
        amend=c.bit()
        c.set(amend,O(correction,A(amend,N(L('to','with','.','!','?')))))
        revised=A(amend,L('to','with'),O(*attr))
        take=O(kind,label,revised)
        c.set(focus,c.pick(take,c.pick(label,h[0],attr),focus))
        query=O(s.event('what is'),s.event('what was'),s.event('what does'),
                s.event('meaning of'),s.event('define'),s.event('repeat'),s.event('remember about'))
        capq=c.bit()
        c.set(capq,O(query,A(capq,L('the','word','term','codeword','label'))))
        c.set(owner,c.pick(A(capq,eligible,N(L('the','word','term','codeword','label'))),t.id,owner))
        n=6
        occupied=c.reg(n)
        data=[c.reg(16) for _ in range(n)]
        copying=c.bit()
        stop=O(s.wordstop,L('and','but','because','please','instead','now','thanks','though'))
        c.set(copying,O(take,A(copying,N(stop))))
        write=A(copying,s.lex,N(stop),N(L('for','called')))
        c.set(occupied,c.pick(take,[0]*n,c.pick(write,[1]+occupied[:-1],occupied)))
        for j,row in enumerate(data):
            put=A(write,N(occupied[j]),occupied[j-1] if j else 1)
            c.set(row,c.pick(take,Z,c.pick(put,t.id,row)))
    previous=c.state(16)
    forget=A(has('forget/erase/delete/remove/clear'),N(has('don t','do not','never')),O(*attr))
    amend=A(has('instead/actually/correction/rather','no it','now it'),O(*previous),N(O(*focus)),N(has('what/why/when/who/where','?')))
    replacement=s.after('actually it is','actually it s','change it to','make that','it is now','correction','i meant',n=n,breaks='instead but and now')
    change=A(amend,O(*replacement[0]))
    key=c.pick(change,previous,focus)
    value=c.pick(change,flatten(replacement),flatten(data))
    target=c.pick(O(*attr),attr,owner)
    update=A(O(*key),O(*value),N(has('if/what/where/who/why/when','?','which/think/feel')),
             N(graph.lex(c,t,key,'name age friend mom dad brother sister cat dog pet goal project invention hobby job birthday'.split())))
    # Fixed rows are recency ranked. Overwrite by shifting the old suffix
    # only up to the matching address. A corrected value keeps one undo copy.
    width=n*16
    slots=[c.state(16+2*width) for _ in range(16)]
    hits=[A(O(*row[:16]),c.same(key,row[:16])) for row in slots]
    before=c.select(zip(hits,[row[16:16+width] for row in slots]),width)
    incoming=key+value+before
    found=0
    for i,row in enumerate(slots):
        clear=A(forget,c.same(row[:16],target))
        pushed=c.pick(A(update,N(found)),incoming,row)
        c.write(row,c.pick(clear,[0]*len(row),pushed))
        found=O(found,hits[i])
        incoming=row
    readout=[A(O(*target),c.same(target,row[:16])) for row in slots]
    known=O(*readout)
    earlier=has('previous/old/former/original/earlier/previously/originally/before','used to','at first','what was')
    active=c.select(zip(readout,[row[16:16+width] for row in slots]),width)
    prior=c.select(zip(readout,[row[16+width:] for row in slots]),width)
    use=A(known,has('what/which/recall/remember/repeat/define/remind/tell','?'),N(has('why/how/where','should/could/can we','i said about','did i say')))
    c.write(previous,c.pick(forget,Z,c.pick(update,key,c.pick(use,target,previous))))
    g.act(A(forget,known),'i removed your',target,'from this chat.')
    use_previous=A(earlier,O(*prior))
    selected=chunks(c.pick(use_previous,prior,active))
    fired=g.act(use,selected)
    import witness
    witness.line(c,A(fired,use_previous),'Previous note for',target,'→',selected)
    witness.line(c,A(fired,N(use_previous)),'Current note for',target,'→',selected)
    g.act(A(update,definition),'i',"'","ll remember that",key,"means",chunks(value),'.')
    g.act(A(update,O(has('remember','note','keep in mind','correction','change my','update my'),change,has('my favorite/favourite','my code/number/codeword')),N(has('my favorite/favourite food/color/colour'))),
          g.either(found,'updated','noted'),'.','your',key,'is',chunks(value),'.')


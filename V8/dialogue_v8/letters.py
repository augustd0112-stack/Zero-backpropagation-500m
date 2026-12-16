"""Stable lexical insertion, word decomposition and character reductions."""
import arithmetic as ar
from build import decimal

def _less(c,a,b):
    """Compare 24 five-bit symbols in six bounded, exact 20-bit segments."""
    eq=1
    bits=[]
    for j in range(0,len(a),20):
        terms=[(x,1<<i) for i,x in enumerate(b[j:j+20])]+[(x,-(1<<i)) for i,x in enumerate(a[j:j+20])]
        less=c.threshold(terms,1)
        bits.append(c.all(eq,less))
        eq=c.all(eq,c.threshold(terms,0),c.inv(less))
    return c.any(*bits)

def _key(chars):
    return [b for j in range(0,len(chars),4) for row in reversed(chars[j:j+4]) for b in row]

def add(c,t,s,g):
    A,O,N=c.all,c.any,c.inv
    has=s.has
    with c.phase('read'):
        seen=lambda x:ar._sticky(c,x)
        L=t.is_
        activated=seen(L('alphabetize','alphabetise','alphabetically','alphabetical','sort','lexicographically','sorted','reorder','lexicographic'))
        colon=L(':')
        reset=A(activated,colon)
        started=c.bit()
        noise=L('in','by','their','these','this','the','following','order','from','to','list','of','alphabetical','alphabetically','lexicographic','words','items','names','ascending','descending','reverse','please','input','arrange')
        take=A(activated,t.word,O(started,N(noise)),N(t.unrepresentable))
        c.set(started,A(N(reset),O(take,started)))
        invalid=c.bit()
        c.set(invalid,A(N(reset),O(invalid,A(activated,O(t.unrepresentable,t.number)))))
        # The carry is the largest item of the incoming prefix. At a tie the
        # resident record stays in front, retaining the order of duplicate IDs.
        carry=_key(t.letters)+t.id
        emit=[]
        live=take
        for _ in range(32):
            r=c.reg(len(carry))
            used=c.bit()
            swap=A(live,O(N(used),_less(c,carry[:-16],r[:-16])))
            c.set(used,A(N(reset),O(used,live)))
            ar._write(c,r,swap,carry)
            live=A(live,used)
            carry=c.pick(swap,r,carry)
            emit.append(c.pick(used,r[-16:],[0]*16))
        extra=c.bit()
        c.set(extra,A(N(reset),O(extra,live)))

        # A one-letter target and the most recent multi-letter operand.
        operand=c.reg(len(t.letters)*5)
        which=c.reg(5)
        one=A(t.word,N(O(*t.letters[1])),N(t.unrepresentable))
        singles=seen(one)
        ar._write(c,which,one,t.letters[0])
        candidate=A(t.word,N(t.unrepresentable),N(one),N(L('please','backwards','backward','reversed','reverse','alphabetically','appear','occur','times','contain','have','include','twice','letters','characters','spelled','spelt','word','is','in','are','it','vowels','consonants')))
        ar._write(c,operand,candidate,[b for x in t.letters for b in x])
    mode=O(has('alphabetical/alphabetically/alphabetize/alphabetise/lexicographically/lexicographic'),s.start('sort words','sort the words','sort names'))
    descending=has('descending','reverse alphabetical','z to a')
    g.act(A(mode,O(*emit[0]),N(invalid),N(extra)),g.either(descending,emit[::-1],emit))

    letters=[operand[j:j+5] for j in range(0,len(operand),5)]
    symbols=[c.select([(c.match(letter,i+1),t.code(chr(97+i))) for i in range(26)]) for letter in letters]
    nonempty=O(*operand)
    reverse=has('backwards/backward/reversed/reverse')
    spelling=O(s.start('spell','reverse the word','reverse word'),has('spell the word','spell it','how do you spell','spell out','spell backwards'))
    g.act(A(nonempty,spelling,N(mode)),g.either(reverse,symbols[::-1],symbols))
    vowels=has('vowels/vowel')
    consonants=has('consonants/consonant')
    specific=A(singles,O(has('occurrences/times','letter/letters'),s.start('count')))
    select=[]
    for x in letters:
        vow=O(*(c.match(x,i) for i in [1,5,9,15,21]))
        select.append(A(O(*x),c.mux(vowels,vow,c.mux(consonants,N(vow),O(N(specific),c.same(x,which))))))
    flags=[c.ge(i,*select) for i in range(1,len(select)+1)]
    count=c.select([(A(f,N(n)),c.const(i,32)) for i,(f,n) in enumerate(zip(flags,flags[1:]+[0]),1)],32)
    query=A(has('how many','how often','count','number of','length of'),O(has('letters/letter/vowels/consonants/characters','length of the word'),A(specific,has('times/occur/occurrences'))))
    # A single-letter article in a numerical story is not a spelling target.
    numeric=A(O(*s.numeral),N(has('letters/letter/vowels/consonants/characters','in the word','letter appears','letter occur','occurrences of')))
    fire=g.act(A(query,nonempty,N(numeric),N(has('sent/sending/send/mail/mailed','write a letter'))),decimal(c,t,count,0))
    import witness
    witness.line(c,fire,'Scanned letters',symbols)
    witness.line(c,A(fire,O(*select)),'Matching positions',[c.pick(f,t.code(str(i+1)),[0]*16) for i,f in enumerate(select)])
    witness.line(c,A(fire,N(O(*select))),'No letters matched.')



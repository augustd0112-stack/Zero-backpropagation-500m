"""Compile a bounded, signed integer expression reader for dialogue turns."""
import arithmetic as ar
import witness
from build import decimal


DEPTH = 32


def _prefix(c, lex):
    """Accept whole instruction phrases, anchored at the first input token."""
    A, O = c.all, c.any

    def paths(start, *phrases):
        ends = []
        for phrase in phrases:
            state = start
            for group in phrase.split():
                state = ar._delay(c, A(state, lex.is_(*group.split('/'))))
            ends.append(state)
        return O(*ends)

    first = ar._delay(c, lex.t.first)
    polite = paths(first, '', 'please', 'can/could/would/will you',
                   'can/could/would/will you please', 'please can/could you')
    command = paths(polite, 'calculate/compute/evaluate/solve/simplify/find',
                    'work out', 'give/tell me', 'answer', 'do')
    question = paths(first, 'what is', 'what does', "what ' s", 'whats',
                     'how much is', 'how much does', 'what do you get for')
    intro = paths(O(command, question), '', 'the answer to', 'the result/value of',
                  'the following', 'this', 'the')
    ready = O(paths(intro, '', 'expression/equation/problem/calculation',
                    'following expression'), paths(first, 'question/problem/math'))
    return O(first, paths(first, 'please'), ready, paths(ready, ':'))


def _reader(c, t):
    A, O, I = c.all, c.any, c.inv
    n = ar.N
    lex = ar._Lex(c, t)
    L = lex.is_
    num, left, right = lex.number, L('('), L(')')
    plus, minus = L('+', 'plus'), L('-', 'minus')
    sign = O(plus, minus, L('negative', 'positive'))
    # 'x' followed by '+' is ambiguous with a variable in an affine term.
    # Leave that spelling to the equation reader. An explicit '*' accepts
    # either unary sign. The raw token supplies one step of lookahead.
    product_x = A(L('x'), I(t.is_('+', 'plus')))
    mul = O(product_x, L('*', 'times', 'multiplied'))
    div, mod = L('/', 'divided'), L('%', 'mod', 'modulo')
    by = A(L('by'), ar._delay(c, L('multiplied', 'divided')))
    high = O(mul, div, mod)
    core = O(lex.numeral, left, right, sign, high)
    started = ar._sticky(c, core)
    prefix = _prefix(c, lex)
    terminator = L('=', 'equals', 'equal', '?', '.', 'please')
    done = ar._sticky(c, A(started, terminator))
    excluded = ar._sticky(c, O(A(core, I(started), I(prefix)), A(done, core),
                               A(started, I(O(core, by, terminator)))))

    # A complete operand permits a binary operator, a closing parenthesis,
    # or an implicit product with a new parenthesized factor.
    complete = c.bit()
    low = A(complete, O(plus, minus))
    unary = A(I(complete), sign)
    finish = O(num, right)
    c.set(complete, c.mux(finish, 1, A(complete, I(O(left, high, sign)))))
    operation = ar._sticky(c, O(low, high, A(complete, left)))
    invalid = ar._sticky(c, O(A(num, complete), A(right, I(complete)),
                              A(high, I(complete)), A(complete, sign, I(low))))

    # Each frame stores S, T, the sign of T, the next multiplicative
    # operator and a unary sign. Only +, -, ')' and end collapse S +/- T.
    width = 2*n + 5
    frame = c.reg(width)
    total, overflow = ar._sum(c, frame[:n], frame[n:2*n], frame[2*n])
    stack = [c.reg(width) for _ in range(DEPTH)]
    used = c.reg(DEPTH)
    pushed = c.pick(complete, frame[:2*n+1] + [1, 0, 0, 0], frame)
    for j, slot in enumerate(stack):
        up = stack[j-1] if j else pushed
        down = stack[j+1] if j+1 < DEPTH else [0]*width
        c.set(slot, c.pick(left, up, c.pick(right, down, slot)))
    c.set(used, c.pick(left, [1]+used[:-1], c.pick(right, used[1:]+[0], used)))
    unbalanced = ar._sticky(c, O(A(left, used[-1]), A(right, I(used[0]))))

    outer = c.pick(right, stack[0], frame)
    term = outer[n:2*n]
    times, divide, modulo, negate = outer[-4:]
    operand = ar._signed(c, c.pick(right, total, lex.value), negate)
    product, product_error = ar._product(c, term, operand)
    quotient, remainder, zero, divide_error = ar._divide(c, term, operand)
    updated = c.select([(times, product), (divide, quotient), (modulo, remainder),
                        (I(O(times, divide, modulo)), operand)], n)
    # Invariant checks are evaluated on actual reduction edges. A bad check
    # inhibits the final value rather than emitting a spurious explanation.
    collapse=A(O(low,right),O(*frame[:n],frame[2*n]))
    reduce=A(finish,O(times,divide,modulo))
    recover=ar._sum(c,total,frame[n:2*n],I(frame[2*n]))[0]
    recover_mul,r,_,_=ar._divide(c,product,operand)
    restored=ar._sum(c,ar._product(c,quotient,operand)[0],remainder)[0]
    agrees=c.mux(times,c.mux(O(*operand),A(c.same(recover_mul,term),I(O(*r))),I(O(*product))),c.same(restored,term))
    failure=ar._sticky(c,O(A(collapse,I(c.same(recover,frame[:n]))),A(reduce,I(agrees))))
    # Two operations can retire in one tick: closing a nested additive
    # frame can immediately trigger an enclosing multiplication.
    addrow=[1]+frame[:n]+[frame[2*n],0,0]+frame[n:2*n]+total
    mulrow=[1]+term+[divide,O(times,divide),modulo]+operand+updated
    history=[c.reg(len(addrow)) for _ in range(12)]
    for i,row in enumerate(history):
        first=c.pick(collapse,addrow if i==0 else history[i-1],row)
        shift=mulrow if i==0 else c.pick(collapse,addrow if i==1 else history[i-2],history[i-1])
        c.set(row,c.pick(reduce,shift,first))
    lost=ar._sticky(c,O(A(O(collapse,reduce),history[-1][0]),A(collapse,reduce,history[-2][0])))
    c.expression_log=history,lost
    result = outer[:n] + updated + [outer[2*n], 0, 0, 0, 0]
    signed = frame[:-1] + [c.xor(frame[-1], O(minus, L('negative')))]
    commit = total + [0]*n + [minus, 0, 0, 0, 0]
    pending = frame[:-4] + [mul, div, mod, 0]
    keep = I(O(left, finish, unary, low, high))
    c.set(frame, c.select([(finish, result), (unary, signed), (low, commit),
                           (high, pending), (keep, frame)], width))
    error = ar._sticky(c, O(
        A(num, ar._range_error(c, lex.value, negate)),
        A(right, negate, c.match(total, 1 << (n-1))),
        A(O(low, right), overflow),
        A(finish, O(A(times, product_error), A(divide, divide_error),
                    A(O(divide, modulo), zero)))))
    return frame, complete, operation, excluded, invalid, unbalanced, used[0], error,failure


def add(c, t, s, g):
    with c.phase('read'):
        frame, complete, operation, excluded, invalid, unbalanced, open_, error,check_failed = _reader(c, t)
    # Declining a turn leaves equations, comparisons, word problems and
    # unsupported syntax available to the other compiled dialogue circuits.
    accept = c.all(complete, operation, c.inv(c.any(excluded, invalid, unbalanced, open_)))
    n = ar.N
    value, overflow = ar._sum(c, frame[:n], frame[n:2*n], frame[2*n])
    digits = decimal(c, t, ar._abs(c, value), value[-1])
    recovered=ar._sum(c,value,frame[n:2*n],c.inv(frame[2*n]))[0]
    failed = c.any(error,check_failed, overflow,c.inv(c.same(recovered,frame[:n])))
    fire=g.act(accept, g.either(failed, 'error', digits))
    history,lost=c.expression_log
    ok=c.all(fire,c.inv(failed))
    witness.line(c,c.all(ok,lost),'Showing the last reductions.')
    for row in reversed(history):
        witness.equation(c,c.all(ok,row[0]),row[1:33],row[33:36],row[36:68],row[68:])
    last=c.any(*frame[:n],frame[2*n],c.inv(history[0][0]))
    witness.equation(c,c.all(ok,last),frame[:n],[frame[2*n],0,0],frame[n:2*n],value)
    witness.line(c,c.all(ok,c.any(history[0][0],last)),'Inverse arithmetic check passed.')
    witness.line(c,c.all(fire,failed),'An arithmetic or range check failed.')
    return c.all(accept, c.inv(failed)), value

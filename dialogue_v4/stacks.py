"""Compile bounded pushdown circuits for Boolean formulas and delimiter strings."""

DEPTH = 96
OPEN, CLOSE = '([{<', ')]}>'


def _stack(c, push, pop, clear, frame):
    """Shift synchronous latches. The first row is always the current top."""
    width = len(frame)
    rows = [c.reg(width) for _ in range(DEPTH)]
    hold = c.inv(c.any(clear, push, pop))
    for here, prev, after in zip(rows, [frame] + rows, rows[1:] + [[0]*width]):
        c.set(here, c.select([(push, prev), (pop, after), (hold, here)], width))
    return rows


def _seen(c, signal, clear=0):
    r = c.bit()
    c.set(r, c.all(c.inv(clear), c.any(signal, r)))
    return r


def _logic(c, t, g):
    A, O, N = c.all, c.any, c.inv
    with c.phase('read'):
        yes = t.is_('true')
        literal = O(yes, t.is_('false'))
        neg = t.is_('not', '¬', '!')
        conj = t.is_('and', '∧', '&')
        parity = t.is_('xor', '⊕', '^')
        disj = t.is_('or', '∨', '|')
        push, pop = t.is_('('), t.is_(')')
        binary = O(conj, parity, disj)
        clear = t.is_(':', 'evaluate', 'compute', 'simplify', 'solve', 'input')
        token = O(literal, neg, binary, push, pop)
        started = _seen(c, O(literal, neg, push), clear)
        operated = _seen(c, O(neg, A(started, binary)), clear)
        explicit = _seen(c, t.is_('evaluate', 'boolean', 'compute', 'simplify',
                                  'solve', 'expression', 'logic', 'input'))
        question = _seen(c, O(A(t.first, t.is_('what', 'whats', 'is')),
                              t.is_('result', 'value', 'calculate')))
        prefix = _seen(c, A(N(started), N(token), N(t.end)), clear)
        complete = c.bit()
        suffix = _seen(c, A(started, N(token), N(t.end)), clear)

        # OR accumulates finished XOR clauses. XOR accumulates finished
        # conjunctions. An empty conjunction is true, stored as blocked=0.
        state = c.reg(4)
        total, odd, blocked, invert = state
        answer = O(total, c.xor(odd, N(blocked)))
        stack = _stack(c, push, pop, clear, [1] + state)
        occupied, outer_sum, outer_odd, outer_block, outer_neg = stack[0]
        closed=[c.reg(3) for _ in range(6)]
        for row,src in zip(closed,[[1,answer,outer_neg]]+closed):
            c.set(row,c.pick(clear,[0]*3,c.pick(pop,src,row)))
        # A popped subexpression acts as one literal in the enclosing frame.
        atom = [total, odd, O(blocked, c.eq(yes, invert)), 0]
        group = [outer_sum, outer_odd, O(outer_block, c.eq(answer, outer_neg)), 0]
        c.set(state, c.select([
            (literal, atom), (pop, group), (neg, [total, odd, blocked, N(invert)]),
            (parity, [total, c.xor(odd, N(blocked)), 0, 0]),
            (disj, [answer, 0, 0, 0]),
            (N(O(clear, push, pop, literal, neg, parity, disj)), state)
        ], 4))
        c.set(complete, O(literal, pop, A(complete, N(O(clear, binary, push, neg)))))
        trailing = t.is_('is', '?', '.', '=', 'please', 'equals', 'answer')
        bad = _seen(c, O(
            A(complete, O(literal, push, neg)),
            A(started, binary, N(complete)), A(pop, N(A(occupied, complete))),
            A(push, stack[-1][0]), A(suffix, token),
            A(started, N(O(token, trailing, t.end)))
        ), clear)
    use = A(complete, N(occupied), N(bad),
            O(explicit, A(operated, O(N(prefix), question))))
    fired=g.act(use, g.either(answer, 'true', 'false'))
    import witness
    for active,val,negated in reversed(closed):
        witness.line(c,A(fired,active),'Closed group',g.either(val,'true','false'),
                     g.either(negated,g.phrase('after not',g.either(val,'false','true'))))
    witness.line(c,fired,'Completed disjunction',g.either(total,'true','false'),
                 '• XOR parity',g.either(odd,'odd','even'),'• Last conjunction',g.either(blocked,'false','true'))


def _delimiters(c, t, g):
    A, O, N = c.all, c.any, c.inv
    with c.phase('read'):
        opens = [t.is_(ch) for ch in OPEN]
        closes = [t.is_(ch) for ch in CLOSE]
        push, pop = O(*opens), O(*closes)
        symbol = O(push, pop)
        clear = t.is_(':', 'input')
        stack = _stack(c, push, pop, clear, opens)
        started = _seen(c, symbol, clear)
        matches = O(*(A(top, close) for top, close in zip(stack[0], closes)))
        wrong = _seen(c, A(pop, N(matches)), clear)
        overflow = _seen(c, A(push, O(*stack[-1])), clear)
        check = _seen(c, t.is_('valid', 'balanced', 'matched', 'correct', 'nested'))
        finish = _seen(c, t.is_('complete', 'finish', 'close', 'closing', 'missing',
                                'completion', 'append', 'balance', 'continue'))
        named = _seen(c, t.is_('brackets', 'parentheses', 'braces', 'delimiters',
                               'bracket', 'parenthesis', 'brace', 'delimiter'))
        raw = _seen(c, A(t.first, symbol))
        labelled = _seen(c, t.is_('input', 'sequence'))
        # A payload containing numbers or words between delimiters is not
        # a delimiter string. Leave those cases to the other decoders.
        other = A(N(symbol), N(t.end), N(t.is_('?', '.', ',', '`', '"', "'")))
        tail = _seen(c, A(started, other), clear)
        mixed = _seen(c, O(t.number, A(tail, symbol),
                            A(started, t.is_('+', '-', '/', '*', '='))), clear)
    pending = O(*stack[0])
    clean = A(started, N(mixed), N(overflow))
    g.act(A(clean, check, N(finish)), g.either(O(wrong, pending), 'no', 'yes'))
    use = A(clean, O(finish, named, A(O(raw, labelled), N(tail))))
    g.act(A(use, wrong), 'invalid')
    g.act(A(use, N(pending)), 'balanced')
    words = [t.code(ch) for ch in CLOSE]
    g.act(use, [c.select(zip(row, words)) for row in stack])


def add(c, t, s, g):
    _logic(c, t, g)
    _delimiters(c, t, g)

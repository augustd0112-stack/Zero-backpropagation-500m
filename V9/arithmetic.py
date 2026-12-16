"""Constructive integer, sequence and quantity circuits for Neural Lego.

All functions in this file run at *compile* time. A list of wire indices
represents a little-endian word. No instruction dispatch, arithmetic or
question parsing in this module is needed by the inference runtime.
"""

N = 32
DEPTH = 8
SLOTS = 4


def _delay(c, x):
    r = c.reg(len(x)) if isinstance(x, list) else c.bit()
    c.set(r, x)
    return r


def _sticky(c, x):
    r = c.bit()
    c.set(r, c.any(x, r))
    return r


def _write(c, r, select, value):
    c.set(r, (c.pick if isinstance(r, list) else c.mux)(select, value, r))


def _merge(c, candidates):
    """OR-reduction of a one-hot selection."""
    return [c.any(*(c.all(s, word[i]) for s, word in candidates))
            for i in range(len(candidates[0][1]))]


def _addc(c, a, b, carry=0):
    """Two threshold neurons per full adder, one bit of carry."""
    out = []
    for x, y in zip(a, b):
        h = c.ge(2, x, y, carry)
        out.append(c.threshold([(x, 1), (y, 1), (carry, 1), (h, -2)], 1))
        carry = h
    return out, carry


def _sum(c, a, b, subtract=0):
    """Signed sum or difference, returning the result and overflow flag."""
    bb = [c.xor(x, subtract) for x in b]
    s, _ = _addc(c, a, bb, subtract)
    return s, c.all(c.eq(a[-1], bb[-1]), c.xor(a[-1], s[-1]))


def _signed(c, a, negate):
    # Conditional two's-complement negation. Low bits up through the first
    # set bit are invariant. All higher bits flip iff negate is high.
    seen = 0
    out = []
    for bit in a:
        out.append(c.xor(bit, c.all(negate, seen)))
        seen = c.any(seen, bit)
    return out


def _abs(c, a):
    return _signed(c, a, a[-1])


def _range_error(c, mag, sign):
    return c.all(mag[-1], c.any(c.inv(sign), *mag[:-1]))


def _pack_unsigned(c, bits):
    return c.linear([(x, 1 << j) for j, x in enumerate(bits)])


def _unpack_unsigned(c, x, width):
    # Before each threshold, 0 <= x < 2**(j + 1). Subtracting the
    # threshold times the decision restores the invariant for j - 1.
    bits = []
    for j in reversed(range(width)):
        power = 1 << j
        high = c.threshold([(x, 1)], power)
        bits.append(high)
        if j:
            x = c.linear([(x, 1), (high, -power)])
    return bits[::-1]


def _gated_digit(c, x, bit, bound):
    # For 0 <= x <= bound this ReLU is exactly bit * x.
    return c.relu([(x, 1), (bit, bound)], bias=-bound)


def _packed_product(c, a, b):
    # Base-256 long multiplication. Each column is at most
    # 4*255**2 + 1023 = 261123, below 2**18. The carry fits in
    # ten bits. The last column contains only the terminal carry.
    aa, bb = _abs(c, a), _abs(c, b)
    sign = c.xor(a[-1], b[-1])
    digits = [_pack_unsigned(c, aa[i:i+8]) for i in range(0, 32, 8)]
    output = []
    carry = 0
    for column in range(8):
        terms = [(carry, 1)]
        for i, digit in enumerate(digits):
            start = 8 * (column - i)
            if 0 <= start < 32:
                terms.extend((_gated_digit(c, digit, bit, 255), 1 << j)
                             for j, bit in enumerate(bb[start:start+8]))
        total = c.linear(terms)
        bits = _unpack_unsigned(c, total, 18 if column < 7 else 8)
        output.extend(bits[:8])
        if column < 7:
            carry = _pack_unsigned(c, bits[8:])
    mag = output[:32]
    return _signed(c, mag, sign), c.any(*output[32:], _range_error(c, mag, sign))


def _packed_divide(c, a, b):
    # Remainder = (hi, lo) and divisor = (e, d) in radix 2**16.
    # Remainder is smaller than the divisor after each nonzero division
    # step. With zero divisor we preserve the reference's all-ones
    # magnitude quotient, unchanged dividend, and separate error flags.
    aa, bb = _abs(c, a), _abs(c, b)
    negative = c.xor(a[-1], b[-1])
    d, e = _pack_unsigned(c, bb[:16]), _pack_unsigned(c, bb[16:])
    hi = lo = 0
    quotient = []
    radix = 1 << 16
    for bit in reversed(aa):
        shift = c.threshold([(lo, 1)], radix >> 1)
        lower = c.linear([(lo, 2), (bit, 1), (shift, -radix)])
        upper = c.linear([(hi, 2), (shift, 1)])
        borrow = c.threshold([(d, 1), (lower, -1)], 1)
        ok = c.threshold([(upper, 1), (e, -1), (borrow, -1)], 0)
        adjust = c.all(ok, borrow)
        lo = c.linear([(lower, 1), (_gated_digit(c, d, ok, radix - 1), -1),
                       (adjust, radix)])
        hi = c.linear([(upper, 1), (_gated_digit(c, e, ok, radix - 1), -1),
                       (adjust, -1)])
        quotient.append(ok)
    quotient.reverse()
    residue = _unpack_unsigned(c, lo, 16) + _unpack_unsigned(c, hi, 16)
    return (_signed(c, quotient, negative), _signed(c, residue, a[-1]),
            c.inv(c.any(*b)), _range_error(c, quotient, negative))


def _product(c, a, b):
    """Shift-add on unsigned magnitudes, preserving all 2N product bits."""
    if getattr(c, 'packed', False) and N == len(a) == len(b) == 32:
        return _packed_product(c, a, b)
    aa, bb = _abs(c, a), _abs(c, b)
    sign = c.xor(a[-1], b[-1])
    carry_word = [0] * N
    mag = []
    for bit in bb:
        row = [c.all(x, bit) for x in aa]
        s, carry = _addc(c, carry_word, row)
        mag.append(s[0])
        carry_word = s[1:] + [carry]
    return _signed(c, mag, sign), c.any(*carry_word, _range_error(c, mag, sign))


def _divide(c, a, b):
    """Unsigned restoring division, then restore signs (truncate to zero)."""
    if getattr(c, 'packed', False) and N == len(a) == len(b) == 32:
        return _packed_divide(c, a, b)
    aa, bb = _abs(c, a), _abs(c, b)
    negative = c.xor(a[-1], b[-1])
    complement = [c.inv(x) for x in bb]
    residue = [0] * N
    quotient = []
    for bit in reversed(aa):
        shifted = [bit] + residue[:-1]
        trial, ge = _addc(c, shifted, complement, 1)
        residue = c.pick(ge, trial, shifted)
        quotient.insert(0, ge)
    return (_signed(c, quotient, negative), _signed(c, residue, a[-1]),
            c.inv(c.any(*b)), _range_error(c, quotient, negative))


class _Lex:
    """One-step lookahead, implemented exclusively with delay registers.

    Non-hyphenated English numerals 0..99 are emitted as one operand.
    The unit after a tens word is suppressed on the following tick.
    """
    def __init__(self, c, t):
        self.c, self.t, self.features = c, t, {}
        self.word = _delay(c, t.word)
        self.id = _delay(c, t.id)
        small = ("zero one two three four five six seven eight nine ten eleven "
                 "twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen")
        tens = "twenty thirty forty fifty sixty seventy eighty ninety"
        units = [t.is_(x) for x in small.split()]
        tens_bits = [t.is_(x) for x in tens.split()]
        values = list(enumerate(units)) + [(10 * i, x) for i, x in enumerate(tens_bits, 2)]
        base = [c.any(*(x for i, x in values if i & (1 << j))) for j in range(7)]
        unit = [c.any(*(x for i, x in values[1:10] if i & (1 << j))) for j in range(7)]
        combine = c.all(_delay(c, c.any(*tens_bits)), c.any(*units[1:10]))
        skip = _delay(c, combine)
        words, _ = _addc(c, _delay(c, base), [c.all(combine, x) for x in unit])
        digits = _delay(c, t.number)
        self.number = c.any(digits, c.all(_delay(c, c.any(*units, *tens_bits)), c.inv(skip)))
        self.value = c.pick(digits, _delay(c, t.value), words + [0] * (N - len(words)))
        self.numeral = c.any(self.number, skip)

    def is_(self, *forms):
        if forms not in self.features:
            self.features[forms] = _delay(self.c, self.t.is_(*forms))
        return self.features[forms]


def _result(c, value, recognized, error, check=0, verified=0):
    return dict(value=_abs(c, value), negative=value[-1],
                valid=c.all(recognized, c.inv(error)), error=c.all(recognized, error),
                check=check, verified=verified)


def build_small(c, t):
    """Minimal prototype, optionally signed first operand then binary + or -."""
    total, minus, need, bad, saw, foreign = c.reg(N), c.bit(), c.bit(), c.bit(), c.bit(), c.bit()
    op = t.is_("+", "-", "plus", "minus")
    new, overflow = _sum(c, total, t.value, minus)
    _write(c, total, t.number, new)
    _write(c, minus, op, t.is_("-", "minus"))
    c.set(need, c.any(op, c.all(need, c.inv(t.number))))
    c.set(saw, c.any(saw, t.number))
    c.set(bad, c.any(bad, c.all(op, need),
                     c.all(t.number, c.any(t.value[-1], overflow, c.all(saw, c.inv(need))))))
    c.set(foreign, c.any(foreign, c.inv(c.any(op, t.number, t.end, t.pad,
                                              t.is_("?", ".", "what", "is", "calculate", "compute")))))
    return _result(c, total, c.all(saw, c.inv(foreign)), c.any(need, bad))


def _expression(c, t):
    """An input-synchronous recurrent network for expressions and checks.

    The top frame carries a sum S, term T, the sign of T, the pending
    operator and unary sign. A completed frame denotes S +/- T. Both
    S and T are affine pairs b + a*x. Parentheses route a frozen outer
    frame through an eight-level neural shift stack.
    """
    A, O, I, L = c.all, c.any, c.inv, t.is_
    num, raw = t.number, t.value
    left, right = L("("), L(")")
    initial, expect_op = c.bit(), c.bit()
    # Disambiguate the letter x in "4 x 2" vs. "4x + 2 = 14".
    times_x = A(expect_op, L("x"), O(t.t.number, t.t.is_("(")))
    var_letter = L("x", "y", "z")
    variable = A(var_letter, I(times_x), I(_delay(c, L("for"))), I(t.t.is_(":")))
    algebra = _sticky(c, variable)
    var_name = c.reg(16)
    _write(c, var_name, variable, t.id)
    many_vars = A(variable, algebra, I(c.same(t.id, var_name)))
    fresh = I(initial)
    add_head = A(fresh, L("sum", "add", "total"))
    mul_head = A(fresh, L("product", "multiply"))
    sub_head = A(fresh, L("subtract"))
    diff_head = A(fresh, L("difference"))
    div_head = A(fresh, L("divide", "quotient"))
    add_mode, mul_mode, sub_mode, diff_mode, div_mode = [
        _sticky(c, x) for x in (add_head, mul_head, sub_head, diff_head, div_head)]
    join = L("and")
    add = O(L("+", "plus"), A(add_mode, L("and", "to")), A(sub_mode, L("from")))
    sub = O(L("-", "minus"), A(diff_mode, join))
    mul = O(L("*", "times", "multiplied"), times_x, A(I(fresh), L("multiply")),
            A(mul_mode, L("by", "and")))
    div = O(L("/", "divided"), A(I(fresh), L("divide")), A(div_mode, L("by", "and")))
    mod = L("%", "mod", "modulo", "remainder")
    eq = L("=", "equals", "equal")
    lt = L("<", "less", "smaller", "below")
    gt = L(">", "greater", "larger", "above")
    neq = O(L("≠", "unequal"), A(L("!"), t.t.is_("=")))
    cmp = O(eq, lt, gt, neq)
    op = O(add, sub, mul, div, mod)
    c.set(initial, O(initial, num, variable, left))

    # Exclusive gate for arithmetic language. Ignore non-semantic fillers.
    filler = L("what", "is", "are", "does", "how", "much", "please", "evaluate", "calculate",
               "compute", "solve", "find", "of", "the", "result", "answer", "between", "for",
               "to", "by", "than", "give", "me", "value", "expression", "true", "that", "it")
    relevant = O(t.numeral, left, right, var_letter, add_head, mul_head, div_head, sub_head,
                 diff_head, op, cmp, filler, L("negative", "positive"))
    foreign = _sticky(c, A(t.word, I(relevant)))
    decimal = A(num, _delay(c, L(".")))
    seen_value = _sticky(c, num)
    c.set(expect_op, c.mux(O(num, right, variable), 1, c.mux(O(op, cmp, left), 0, expect_op)))
    unary = A(I(expect_op), O(add, sub, L("negative", "positive"), sub_head))
    invert_sign = O(sub, L("negative"), sub_head)
    binary = A(expect_op, op)
    finish = O(num, right, variable)
    frame_width = 4 * N + 6
    frame = c.reg(frame_width)
    stack = [c.reg(frame_width) for _ in range(DEPTH)]
    used = c.reg(DEPTH)
    for j in range(DEPTH):
        if j == 0:
            implicit = frame[:4*N+1] + [0, 1, 0, 0, 0]
            pushed = c.pick(expect_op, implicit, frame)
        else:
            pushed = stack[j - 1]
        popped = stack[j + 1] if j + 1 < DEPTH else [0] * frame_width
        c.set(stack[j], c.pick(left, pushed, c.pick(right, popped, stack[j])))
    c.set(used, c.pick(left, [1] + used[:-1], c.pick(right, used[1:] + [0], used)))

    def collapse():
        b, err_b = _sum(c, frame[:N], frame[N:2*N], frame[4*N])
        a, err_a = _sum(c, frame[2*N:3*N], frame[3*N:4*N], frame[4*N])
        return b, a, O(err_a, err_b)

    total, total_a, overflow = collapse()
    outer = c.pick(right, stack[0], frame)
    s, term = outer[:N], outer[N:2*N]
    s_a, term_a = outer[2*N:3*N], outer[3*N:4*N]
    minus, pending_minus, pending_mul, pending_div, pending_mod, negate = outer[4*N:]
    pending_mul = O(pending_mul, A(variable, expect_op))
    operand = _signed(c, c.pick(right, total, c.pick(variable, [0]*N, raw)), negate)
    operand_a = _signed(c, c.pick(right, total_a, [variable] + [0]*(N-1)), negate)
    invalid_literal = A(num, _range_error(c, raw, negate))
    invalid_negate = A(right, negate,
                       O(c.match(total, 1 << (N-1)), c.match(total_a, 1 << (N-1))))
    committed, commit_err = _sum(c, s, term, minus)
    committed_a, commit_a_err = _sum(c, s_a, term_a, minus)
    product, prod_err = _product(c, term, operand)
    quotient, remainder, zero, div_err = _divide(c, term, operand)
    # If both factors have nonzero coefficients, the term is nonlinear.
    # Otherwise the new coefficient needs at most one multiplication.
    av, bv = O(*term_a), O(*operand_a)
    product_a, prod_a_err = _product(c, c.pick(av, term_a, term), c.pick(av, operand, operand_a))
    quotient_a, rem_a, _, div_a_err = _divide(c, term_a, operand)
    nonlinear = O(A(pending_mul, av, bv), A(pending_div, bv),
                  A(pending_mod, O(av, bv)), A(pending_div, av, O(*rem_a, *remainder)))
    high = O(pending_mul, pending_div, pending_mod)
    next_term = _merge(c, [(pending_mul, product), (pending_div, quotient),
                           (pending_mod, remainder), (I(high), operand)])
    next_a = _merge(c, [(pending_mul, product_a), (pending_div, quotient_a),
                        (I(high), operand_a)])
    after_arg = (c.pick(high, s, committed) + next_term + c.pick(high, s_a, committed_a) +
                 next_a + [c.mux(high, minus, pending_minus), 0, 0, 0, 0, 0])
    before_arg = frame[:4*N+1] + [sub, mul, div, mod, 0]
    after_sign = frame[:-1] + [c.xor(frame[-1], invert_sign)]

    # Comparison: save LHS once. A second '=' can set <=, >=, or ==.
    lhs, lhs_a = c.reg(N), c.reg(N)
    less, greater, equal, unequal, has_rhs = c.reg(5)
    comparing = O(less, greater, equal, unequal)
    start_check = A(cmp, I(comparing))
    _write(c, lhs, start_check, total)
    _write(c, lhs_a, start_check, total_a)
    _write(c, less, start_check, lt)
    _write(c, greater, start_check, gt)
    _write(c, unequal, start_check, neq)
    c.set(equal, O(equal, A(eq, I(unequal))))
    c.set(has_rhs, O(has_rhs, A(comparing, O(num, variable))))
    c.set(frame, c.pick(O(left, start_check), [0] * frame_width,
                        c.pick(finish, after_arg,
                               c.pick(binary, before_arg, c.pick(unary, after_sign, frame)))))
    syntax = O(A(num, expect_op), many_vars, A(left, used[-1]),
               A(right, O(I(used[0]), I(expect_op))), A(op, I(O(binary, unary))),
               A(start_check, O(I(expect_op), used[0])),
               A(comparing, cmp, O(has_rhs, I(eq))), decimal, L("^", "[", "]"), A(L("!"), I(neq)))
    arithmetic = O(invalid_literal, invalid_negate, A(O(start_check, right), overflow),
                   A(finish, O(nonlinear, A(I(high), O(commit_err, commit_a_err)),
                               A(pending_mul, O(prod_err, prod_a_err)),
                               A(pending_div, O(div_err, div_a_err)),
                               A(O(pending_div, pending_mod), zero))))
    failed = _sticky(c, O(syntax, arithmetic))
    with c.phase("last"):
        total, total_a, overflow = collapse()
        same = c.same(lhs, total)
        difference, cmp_err = _sum(c, lhs, total, 1)
        lower = c.xor(difference[-1], cmp_err)
        truth = O(A(less, lower), A(equal, same), A(greater, I(lower), I(same)),
                  A(unequal, I(same)))
        lone_equal = A(equal, I(O(less, greater, unequal, has_rhs)))
        # (a*x+b)=(u*x+v) iff (a-u)*x=v-b. Accept only a unique integer.
        den, over_den = _sum(c, lhs_a, total_a, 1)
        numer, over_num = _sum(c, total, lhs, 1)
        solution, rem, degenerate, out_of_range = _divide(c, numer, den)
        unsolved = A(algebra, O(I(has_rhs), I(equal), less, greater, unequal, over_den, over_num,
                                *rem, degenerate, out_of_range))
        final = c.pick(algebra, solution, c.pick(lone_equal, lhs, total))
        error = O(failed, used[0], unsolved, overflow, A(I(expect_op), I(lone_equal)))
        recognized = A(O(seen_value, A(algebra, equal)), I(foreign))
        return final, recognized, error, A(has_rhs, I(algebra)), truth


def _sequence(c, t):
    """Online verification of candidate recurrences without adjusting weights.

    Delay registers remember a bounded history of terms and differences.
    A violated recurrence disables its own readout for this context.
    """
    A, O, I, L = c.all, c.any, c.inv, t.is_
    num = t.number
    cue = _sticky(c, L("next", "sequence", "pattern", "continue", "follows", "missing"))
    comma = _sticky(c, L(","))
    operator = _sticky(c, L("+", "*", "/", "=", "%", "plus", "times", "divided", "equals"))
    sign = _delay(c, L("-", "negative", "minus"))
    x = _signed(c, t.value, sign)
    invalid = _sticky(c, A(num, _range_error(c, t.value, sign)))
    count = c.reg(6)
    _write(c, count, num, [1] + count[:-1])
    first, second, third, fourth, _, sixth = count
    last, prev = c.reg(N), c.reg(N)
    _write(c, last, num, x)
    _write(c, prev, num, last)

    # Finite difference table, tracking evidence for degrees 1, 2, 3.
    diffs, violations = [], []
    d, overflow = x, 0
    for j in range(3):
        prev_diff = c.reg(N)
        d, err = _sum(c, d, last if j == 0 else diffs[-1], 1)
        overflow = O(overflow, A(count[j], err))
        bad = _sticky(c, A(num, O(overflow, A(count[j+1], I(c.same(d, prev_diff))))))
        diffs.append(prev_diff)
        violations.append(bad)
        _write(c, prev_diff, num, d)

    # Integer or inverse-integer ratios. Reuse the same divider regardless
    # of orientation. A zero tail of a ratio-zero run is OK.
    ratio, reciprocal = c.reg(N), c.bit()
    _, grows = _addc(c, _abs(c, x), [I(w) for w in _abs(c, last)], 1)
    inverse = A(I(grows), O(*x))
    q, rem, zero, ov = _divide(c, c.pick(inverse, last, x), c.pick(inverse, x, last))
    pair = A(num, first, I(second))
    _write(c, ratio, pair, q)
    _write(c, reciprocal, pair, inverse)
    zero_tail = A(zero, second, I(O(*x, *ratio)))
    geom_bad = _sticky(c, A(num, first, I(zero_tail),
                            O(zero, ov, *rem, A(second, O(I(c.same(ratio, q)),
                                                         c.xor(inverse, reciprocal))))))

    # Consecutive sums. Also test two interwoven arithmetic progressions,
    # one for each parity, permitting repeated alternating values.
    fib_x, fib_ov = _sum(c, last, prev)
    fib_bad = _sticky(c, A(num, second, O(fib_ov, I(c.same(x, fib_x)))))
    stride, stride_ov = _sum(c, x, prev, 1)
    lag, lag2 = c.reg(N), c.reg(N)
    _write(c, lag, num, stride)
    _write(c, lag2, num, lag)
    woven_bad = _sticky(c, A(num, second, O(stride_ov, A(fourth, I(c.same(stride, lag2))))))
    same_stride_bad = _sticky(c, A(num, third, I(c.same(stride, lag))))

    with c.phase("last"):
        choices = []
        for j in range(3):
            inc = diffs[j]
            overflow = 0
            for base in reversed([last] + diffs[:j]):
                inc, err = _sum(c, base, inc)
                overflow = O(overflow, err)
            choices.append((A(count[j+2], I(violations[j])), inc, overflow))
        geom, over = _product(c, last, ratio)
        inv_geom, rem, zero, ov = _divide(c, last, ratio)
        choices.insert(1, (A(third, I(geom_bad)), c.pick(reciprocal, inv_geom, geom),
                           c.mux(reciprocal, O(zero, ov, *rem), over)))
        fib, over = _sum(c, last, prev)
        choices.insert(2, (A(fourth, I(fib_bad)), fib, over))
        woven, over = _sum(c, prev, lag2)
        choices.insert(4, (A(I(woven_bad), O(sixth, A(fourth, I(same_stride_bad)))), woven, over))
        value, failed = [0] * N, 1
        for select, v, err in reversed(choices):
            value = c.pick(select, v, value)
            failed = c.mux(select, err, failed)
        return value, A(third, O(cue, A(comma, I(operator)))), O(invalid, failed)


def _ledger(c, t):
    """Four associative actor slots. Quantities denote one fungible item.

    A verbal event latches a subject address and an operation. A subsequent
    quantity writes that address. Transfer recipients are addressed either
    before the number or after it following the preposition 'to'.
    """
    A, O, I, L = c.all, c.any, c.inv, t.is_
    num = t.number
    question = _sticky(c, L("how", "what"))
    quantity = _sticky(c, L("many", "much", "total", "number", "amount"))
    together = _sticky(c, L("altogether", "total", "together", "combined"))
    assign = L("has", "have", "had", "owns", "own", "owned", "starts", "start", "started",
               "holds", "held", "contains", "contained", "begins", "began")
    gain = L("get", "gets", "got", "gained", "gain", "gains", "received", "receives", "receive",
             "finds", "found", "find", "earned", "earns", "earn", "buy", "buys", "bought",
             "collected", "collects", "collect", "wins", "won", "adds", "added", "takes", "took")
    give = L("gives", "give", "gave", "sends", "send", "sent", "hands", "handed", "passes",
             "passed", "donated", "donates", "transfers", "transferred")
    lose = O(give, L("loses", "lose", "lost", "sells", "sold", "sell", "eats", "eat", "ate",
                     "uses", "use", "used", "spent", "spends", "spend", "drops", "dropped",
                     "removes", "removed", "pays", "paid", "consumes", "consumed"))
    verb = A(I(question), O(assign, gain, lose))
    actor, dest = c.reg(16), c.reg(16)
    preceding = _delay(c, t.id)
    generic = O(I(t.word), L("he", "she", "they", "it", "we", "i", "then", "and", "also",
                                  "later", "now", "next", "but", "just", "finally", "who", "still"))
    name = c.pick(A(_delay(c, generic), O(*actor)), actor, preceding)
    _write(c, actor, verb, name)
    pending, setting, debit, transfer, addressed = c.reg(5)
    event = A(num, pending, I(question))
    pre = A(_delay(c, A(verb, give)), t.word, I(t.numeral), I(L("away", "out", "to", "back", "up")))
    _write(c, dest, pre, t.id)
    c.set(addressed, O(pre, A(addressed, I(O(num, verb)))))
    c.set(pending, O(verb, A(pending, I(num))))
    _write(c, setting, verb, assign)
    _write(c, debit, verb, lose)
    _write(c, transfer, verb, give)
    waiting, last_amount = c.bit(), c.reg(N)
    request_post = A(event, transfer, I(addressed))
    _write(c, last_amount, request_post, t.value)
    post = A(_delay(c, A(waiting, L("to"))), t.word, I(t.numeral))
    c.set(waiting, O(request_post, A(waiting, I(O(post, num, verb, question, L(".", ";", "?"))))))

    # Allocate the lowest empty slot only for *new* names, by lateral inhibition.
    occupied = c.reg(SLOTS)
    names = [c.reg(16) for _ in occupied]
    balances = [c.reg(N) for _ in occupied]
    introduce = O(verb, pre, post)
    address = c.pick(verb, name, t.id)
    found = [A(used, c.same(key, address)) for key, used in zip(names, occupied)]
    new = A(introduce, I(O(*found)))
    full = A(new, A(*occupied))
    errors = [full, A(event, t.value[-1])]
    query_matches = []
    query = c.reg(16)
    for j, (slot, key, balance) in enumerate(zip(occupied, names, balances)):
        allocate = A(new, I(slot), *occupied[:j])
        c.set(slot, O(slot, allocate))
        _write(c, key, allocate, address)
        apply = A(event, slot, c.same(key, actor))
        credit = O(A(event, transfer, addressed, slot, c.same(key, dest)),
                   A(post, O(found[j], allocate)))
        # A direct transfer to oneself changes neither balance.
        amount = c.pick(post, last_amount, t.value)
        adjusted, overflow = _sum(c, balance, amount, A(apply, debit))
        replace = A(apply, setting)
        change = c.xor(apply, credit)
        errors.append(A(change, I(replace), overflow))
        _write(c, balance, change, c.pick(replace, amount, adjusted))
        query_matches.append(A(question, slot, c.same(key, t.id)))
    _write(c, query, O(*query_matches), t.id)
    events = _sticky(c, event)
    errors.append(A(question, _delay(c, L("does", "do", "did")), t.word, I(generic),
                    I(O(*query_matches))))
    conflict = _sticky(c, O(*errors))
    with c.phase("last"):
        target = c.pick(O(*query), query, actor)
        selected = _merge(c, [(A(used, c.same(k, target)), v)
                              for k, v, used in zip(names, balances, occupied)])
        total = [0] * N
        error = 0
        for balance in balances:
            total, overflow = _sum(c, total, balance)
            error = O(error, overflow)
        return c.pick(together, total, selected), A(question, quantity, events), O(conflict, A(together, error))


def build(c, t):
    with c.phase("read"):
        lex = _Lex(c, t)
        arithmetic, math, fail_math, check, verified = _expression(c, lex)
        forecast, seq, fail_seq = _sequence(c, lex)
        balance, story, fail_story = _ledger(c, lex)
    with c.phase("last"):
        regular = c.inv(c.any(story, seq))
        value = c.pick(story, balance, c.pick(seq, forecast, arithmetic))
        failure = c.mux(story, fail_story, c.mux(seq, fail_seq, fail_math))
        return _result(c, value, c.any(story, seq, math), failure,
                       c.all(regular, check), c.all(regular, check, verified))

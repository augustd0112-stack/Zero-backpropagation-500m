"""Compile a bounded list transducer from threshold neurons.

Each input lane is processed once. All state updates and command selection are
part of the weights. Iteration here only unrolls the fixed graph at build time.
"""
from arithmetic import _abs, _addc, _delay, _range_error, _signed, _sticky, _sum, _write


CAPACITY = 32
WIDTH = 32
EMPTY = [0] * 16


def _less(c, x, y):
    """Signed x < y in one threshold neuron per bit.

    A more significant unequal digit overrides every lower comparison.
    On equal digits the previous comparison is retained. The sign bit
    reverses the inequality of its two possible values.
    """
    result = 0
    for j, (a, b) in enumerate(zip(x, y)):
        if j + 1 == len(x):
            a, b = b, a
        result = c.threshold([(b, 1), (a, -1), (result, 1)], 1)
    return result


def _mod(c, x, modulus):
    """Unsigned x mod a small positive divisor, via a restoring divider."""
    r = [0] * (len(modulus) + 1)
    complement = [c.inv(w) for w in modulus] + [1]
    for digit in reversed(x):
        shifted = [digit] + r[:-1]
        trial, fits = _addc(c, shifted, complement, 1)
        r = c.pick(fits, trial, shifted)
    return r[:-1]


def _number(c, t, decimal, magnitude, negative, half):
    """Emit exact 37-bit sums using a ten-digit decimal head and one suffix.

    Thirty-two signed inputs can sum to an absolute value up to 2^36.
    Peel off one trailing decimal digit when the result has two digits
    or more; then the remaining quotient has at most ten digits.
    """
    r = [0] * 4
    quotient = []
    for bit in reversed(magnitude):
        twice = [bit] + r
        trial, fits = _addc(c, twice, c.const(-10, 5))
        r = c.pick(fits, trial[:4], twice[:4])
        quotient.insert(0, fits)
    trailing = c.any(*quotient)
    head = c.pick(trailing, quotient[:33], magnitude[:33])
    token = c.select([(c.match(r, k), t.code("##" + str(k))) for k in range(10)])
    return (decimal(c, t, head, negative) +
            [c.pick(trailing, token, EMPTY), c.pick(half, t.code("##.5"), EMPTY)])


def build(c, t, decimal):
    """Compile a 32-item insertion network with optional filters and reductions."""
    A, O, I, L = c.all, c.any, c.inv, t.is_
    n, width = CAPACITY, WIDTH
    k = n.bit_length()
    # Each row preserves the original token, numerical key and numerical tag.
    # This also permits lossless permutation of unseen word IDs.
    with c.phase("read"):
        def head(*ws):
            return _sticky(c, A(t.first, L(*ws)))

        sort = head("sort", "ascending", "descending")
        sorted_check = head("sorted")
        low, high = head("min", "minimum", "smallest"), head("max", "maximum", "largest")
        median, span, summation = head("median"), head("range"), head("sum")
        count, reverse = head("count"), head("reverse")
        mode, frequency = head("mode"), head("frequency")
        palindrome = head("palindrome")
        first, last = head("first"), head("last")
        rotate = head("rotate", "shift")
        only_unique = head("unique", "distinct", "dedup", "deduplicate")
        only_filter = head("odd", "odds", "even", "evens", "positive", "positives",
                           "negative", "negatives")
        order = O(sort, sorted_check, low, high, median, span)
        enabled = O(order, summation, count, reverse, first, last, rotate, only_unique, only_filter,
                    mode, frequency, palindrome)
        payload = c.bit()
        start = A(enabled, I(payload))
        direction = A(start, O(sort, sorted_check), L("ascending", "descending", "asc", "desc"))
        toward = A(start, rotate, L("left", "right"))
        by = A(start, rotate, L("by"))
        amount_next = _delay(c, by)
        amount, has_amount = c.reg(width), c.bit()
        _write(c, amount, amount_next, t.value)
        c.set(has_amount, O(has_amount, amount_next))
        right = _sticky(c, A(toward, L("right")))
        descending = _sticky(c, O(A(t.first, L("descending")), A(direction, L("descending", "desc"))))
        filtering = O(t.first, A(start, I(O(reverse, rotate, first, last))))
        unique_now = A(O(t.first, start), L("unique", "distinct", "dedup", "deduplicate"))
        unique = _sticky(c, unique_now)
        odd_now = A(filtering, L("odd", "odds"))
        even_now = A(filtering, L("even", "evens"))
        positive_now = A(filtering, L("positive", "positives"))
        negative_now = A(filtering, L("negative", "negatives"))
        odd, even, positive, negative = [_sticky(c, w)
                                         for w in [odd_now, even_now, positive_now, negative_now]]
        modifiers = O(direction, toward, by, amount_next, unique_now, odd_now, even_now,
                      positive_now, negative_now)
        numeric = O(order, summation, odd, even, positive, negative)
        filler = O(A(numeric, L("and")), A(numeric, start, L("of", "the", "these", "numbers",
                                                             "values", "list", "in", "order")))
        separator = L(",", ":", ";", "[", "]", "(", ")", "?", ".", "!")
        sign = L("-", "+")
        minus, signed = _delay(c, L("-")), _delay(c, sign)
        entry = A(enabled, I(O(modifiers, filler)), O(t.word, t.number))
        c.set(payload, O(payload, entry, L(":", "[")))
        data = A(entry, O(t.number, I(numeric)))
        seen = _sticky(c, data)
        value = _signed(c, t.value, minus)
        retain = A(O(I(odd), value[0]), O(I(even), I(value[0])),
                   O(I(positive), A(I(value[-1]), O(*value))), O(I(negative), value[-1]))
        occupied = c.reg(n)
        rows = [c.reg(width + 17) for _ in range(n)]
        item = value + [t.number] + t.id
        duplicates, before = [], []
        for used, row in zip(occupied, rows):
            x = row[:width]
            equal = c.same(value, x)
            same = c.mux(t.number, A(row[width], equal),
                         A(I(row[width]), c.same(row[width+1:], t.id)))
            duplicates.append(A(used, same))
            less = _less(c, value, x)
            ahead = c.mux(descending, A(I(less), I(equal)), less)
            before.append(O(I(used), reverse, A(order, ahead)))

        # The monotone vector 'before' is 000...0111...1. Its first 1
        # identifies the insertion index and all higher rows shift by one.
        insert = A(data, retain, I(A(unique, O(*duplicates))))
        _write(c, occupied, insert, [1] + occupied[:-1])
        for j, row in enumerate(rows):
            prev = before[j-1] if j else 0
            write = A(insert, before[j])
            shift = A(write, prev)
            fresh = A(write, I(prev))
            incoming = rows[j-1] if j else item
            c.set(row, c.select([(I(write), row), (fresh, item), (shift, incoming)], len(row)))
        inverted = _sticky(c, A(insert, O(*(A(u, b) for u, b in zip(occupied, before)))))
        # Compare multiplicity of the incoming item with a thermometer-coded
        # record. A strict increase preserves the first item to reach a tie.
        best = c.reg(n)
        winner = c.reg(17)
        record = A(insert, c.threshold([(d, 1) for d in duplicates] + [(v, -1) for v in best], 0))
        _write(c, best, record, [1] + [c.ge(j, *duplicates) for j in range(1, n)])
        _write(c, winner, record, [value[-1]] + t.id)
        # A simultaneous LIFO copy permits a full token-list symmetry check.
        mirror = [c.reg(17) for _ in rows]
        for j, dest in enumerate(mirror):
            _write(c, dest, insert, mirror[j-1] if j else [value[-1]] + t.id)
        acc = c.reg(width + k - 1)
        extended = value + [value[-1]] * (len(acc)-width)
        _write(c, acc, insert, _addc(c, acc, extended)[0])
        over = A(insert, occupied[-1])
        expression = _sticky(c, L("(", ")", "+", "*", "/", "%", "="))
        invalid = O(over, A(data, t.number, _range_error(c, t.value, minus)), A(t.number, _delay(c, L("."))),
                    A(signed, I(t.number)), A(amount_next, I(t.number)),
                    A(enabled, I(O(t.word, t.number, t.end, sign, separator))))
        failed = _sticky(c, invalid)
        unexpected = _sticky(c, A(entry, t.word, numeric))
        explicit = _sticky(c, L(":", "["))

    with c.phase("last"):
        # The occupancy thermometer is a unary count. Extract one-hot size
        # and binary size without using an arithmetic counter.
        one_hot = [A(a, I(b)) for a, b in zip([1] + occupied, occupied + [0])]
        size = [O(*(active for j, active in enumerate(one_hot) if j & (1 << bit))) for bit in range(k)]
        most = [A(a, I(b)) for a, b in zip([1] + best, best + [0])]
        occurrences = [O(*(active for j, active in enumerate(most) if j & (1 << bit))) for bit in range(k)]
        end = c.select(zip(one_hot[1:], rows), width + 17)
        begin = rows[0]
        minimum, maximum = begin[:width], end[:width]
        # Center rank(s) in sorted order, with the two positions coinciding
        # for odd counts. Their sum has a spare bit for signed overflow.
        center_lo = c.select([(O(one_hot[2*j+1], one_hot[2*j+2]), rows[j][:width])
                              for j in range(n//2)], width)
        center_hi = c.select([(O(one_hot[2*j] if j else 0,
                                 one_hot[2*j+1] if 2*j+1 <= n else 0), rows[j][:width])
                              for j in range(n//2+1)], width)
        def wide(word):
            return word + [word[-1]]
        twice, _ = _sum(c, wide(center_lo), wide(center_hi))
        middle = _abs(c, twice)
        distance, _ = _sum(c, wide(maximum), wide(minimum), 1)
        def unsigned(word):
            return word + [0] * (len(acc)-len(word))
        magnitude = c.select([(summation, _abs(c, acc)), (median, unsigned(middle[1:])),
                              (span, unsigned(distance)), (count, unsigned(size)),
                              (frequency, unsigned(occurrences))], len(acc))
        sign_out = O(A(summation, acc[-1]), A(median, twice[-1]))
        number = _number(c, t, decimal, magnitude, sign_out, A(median, middle[0]))
        scalar = O(summation, median, span, count, frequency)

        # Rotation by an arbitrary unsigned shift, reduced modulo actual
        # length. A shared relative-position decoder handles every row.
        shift_amount = c.pick(has_amount, amount, c.const(1, width))
        reduced = _mod(c, shift_amount, size)
        complement, _ = _sum(c, size, reduced, 1)
        offset = c.pick(rotate, c.pick(A(right, O(*reduced)), complement, reduced), [0]*k)
        wrap, _ = _sum(c, size, offset, 1)
        ahead = [c.match(offset, j) for j in range(n)]
        behind = [c.match(wrap, j) for j in range(n)]
        ids = [[w[width-1]] + w[width+1:] for w in rows]
        symmetric = A(*(c.same(x, y) for x, y in zip(ids, mirror)))
        pick_one = O(first, last, low, high, mode)
        chosen = c.pick(mode, winner, c.pick(O(last, high), [end[width-1]] + end[width+1:], ids[0]))
        output = []
        for j in range(n):
            selected = c.select([(ahead[i-j] if i >= j else behind[j-i], x)
                                 for i, x in enumerate(ids)], 17)
            selected = c.pick(occupied[j], selected, [0]*17)
            selected = c.pick(pick_one, chosen if not j else [0]*17, selected)
            output.extend([c.pick(selected[0], t.code("-"), EMPTY), selected[1:]])
        malformed = O(failed, unexpected, A(even, odd), A(positive, negative))
        empty = A(I(occupied[0]), I(O(summation, count, frequency, sorted_check, palindrome)))
        verdict = c.mux(palindrome, symmetric, I(inverted))
        status = c.pick(malformed, t.code("error"),
                        c.pick(empty, t.code("empty"),
                               c.pick(verdict, t.code("yes"), t.code("no"))))
        special = O(malformed, empty, sorted_check, palindrome)
        output = [c.pick(special, status if i == 0 else EMPTY,
                         c.pick(scalar, number[i] if i < len(number) else EMPTY, token))
                  for i, token in enumerate(output)]
        # Let other experts handle e.g. "sum of (3 + 7)" or a person named
        # Max in an ordinary sentence. A colon explicitly requests this head.
        defer = O(A(summation, expression), A(only_filter, O(expression, I(occupied[1]))))
        valid = A(enabled, O(explicit, A(seen, I(unexpected), I(defer))))
        return valid, output

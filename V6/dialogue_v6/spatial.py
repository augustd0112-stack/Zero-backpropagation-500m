"""Compile planar relationships and walks into threshold gates."""
import arithmetic as ar
import graph
from build import decimal

EDGES = 8
WIDTH = 24
UNITS = ('step steps pace paces', 'block blocks', 'm meter meters metre metres',
         'km kilometer kilometers kilometre kilometres', 'mile miles mi',
         'foot feet ft', 'yard yards yd', 'unit units', 'square squares',
         'cm centimeter centimeters centimetre centimetres')


def _distance(c, x, y):
    """Integer long square root, two input bits per layer. Keep exact radicals."""
    A, O, N = c.all, c.any, c.inv
    a, b = ar._abs(c, x), ar._abs(c, y)
    axis = N(A(O(*a), O(*b)))
    def square(v):
        u = v[:15] + [0] * 17
        return ar._product(c, u, u)[0]
    norm, _ = ar._addc(c, square(a), square(b))
    rem, root = [0]*18, [0]*16
    for i in range(30, -1, -2):
        pair = norm[i:i+2] + rem[:-2]
        diff, ge = ar._addc(c, pair, [c.inv(v) for v in [1, 0] + root], 1)
        rem = c.pick(ge, diff, pair)
        root = [ge] + root[:-1]
    radical = A(N(axis), O(*rem))
    valid = O(axis, N(O(*a[15:], *b[15:])))
    mag = [O(i, j) for i, j in zip(a, b)] + [0]*(32-WIDTH)
    return c.pick(axis, mag, c.pick(radical, norm, root+[0]*16)), radical, valid


def _resolve(c, facts, subject, origin):
    """Propagate coordinates from origin in either direction along each edge."""
    A, O, N = c.all, c.any, c.inv
    names = [name for left, right, *_ in facts for name in (left, right)]
    delta = [v for _, _, dx, dy in facts
             for v in ((dx, dy), (ar._signed(c, dx, 1), ar._signed(c, dy, 1)))]
    same = [[c.same(name, dest) for dest in names] for name in names]
    reached = [A(O(*origin), c.same(name, origin)) for name in names]
    xy = [[0]*(2*WIDTH) for _ in names]
    # Every occurrence of an entity shares the first available coordinate.
    # Relax all edges in parallel. At most EDGES rounds connect a simple path.
    for _ in facts:
        messages = []
        for i, (dx, dy) in enumerate(delta):
            other = xy[i ^ 1]
            messages.append(ar._addc(c, other[:WIDTH], dx)[0] +
                            ar._addc(c, other[WIDTH:], dy)[0])
        next_xy, next_reached = [], []
        for i, edges in enumerate(same):
            receive = [A(equal, reached[j ^ 1]) for j, equal in enumerate(edges)]
            first = graph.first(c, receive)
            update = c.select(zip(first, messages), 2*WIDTH)
            next_xy.append(c.pick(reached[i], xy[i], update))
            next_reached.append(O(reached[i], *receive))
        xy, reached = next_xy, next_reached
    targets = [A(ok, c.same(name, subject)) for name, ok in zip(names, reached)]
    return O(*targets), c.select(zip(targets, xy), 2*WIDTH)


def add(c, t, s, g):
    A, O, N = c.all, c.any, c.inv
    with c.phase('read'):
        lex = ar._Lex(c, t)
        L = lex.is_
        def delay(v): return ar._delay(c, v)
        def sticky(v): return ar._sticky(c, v)
        def latest(take, value):
            reg = c.reg(len(value))
            ar._write(c, reg, take, value)
            return reg

        # Delayed lexical stream supports both "four steps east" and "east four".
        unit_flags = [L(*forms.split()) for forms in UNITS]
        unit = O(*unit_flags)
        compass = [L('east', 'eastward', 'eastwards'), L('west', 'westward', 'westwards'),
                   L('north', 'northward', 'northwards'), L('south', 'southward', 'southwards')]
        direction = O(*compass)
        prior = delay(compass)
        previous_direction = O(*prior)
        amount = latest(lex.number, lex.value[:WIDTH])
        pending = c.bit()
        c.set(pending, O(lex.number, A(pending, O(unit, lex.numeral, L('due', 'to', 'the')))))
        invalid_amount = sticky(A(lex.number, O(*lex.value[19:])))
        fractional = sticky(A(lex.number, delay(L('.', ',')), delay(delay(lex.number))))
        copula = L('is', 'are', 'was', 'lies', 'sits', 'stands', 'located', 'positioned')
        punctuation = L('.', ';', '?', '!')
        question_word = L('what', 'which', 'where', 'how', 'whats')
        boundary = delay(O(punctuation, L(',')))
        query = sticky(O(question_word, A(boundary, L('is', 'are', 'does', 'do'))))
        content = A(lex.word, N(L('the', 'an')))
        # Each assertion keeps the noun immediately before its linking verb.
        before = delay(lex.id)
        subject = latest(L('is', 'are', 'was', 'lies', 'sits', 'stands'), before)
        linked = c.bit()
        c.set(linked, O(copula, A(linked, N(punctuation))))
        join = A(previous_direction, L('of', 'from'))
        wait_object = c.bit()
        c.set(wait_object, O(join, A(wait_object, N(content), N(punctuation))))
        store = A(wait_object, content, linked, O(*subject), N(query))
        one = c.const(1, WIDTH)
        step = c.pick(pending, amount, one)
        def vector(flags, mag):
            east, west, north, south = flags
            return [c.pick(O(pos, neg), ar._signed(c, mag, neg), [0]*WIDTH)
                    for pos, neg in ((east, west), (north, south))]
        dx, dy = vector(compass, step)
        offset = latest(direction, dx+dy)
        facts = []
        row = subject + lex.id + offset
        for _ in range(EDGES):
            row = latest(store, row)
            facts.append((row[:16], row[16:32], row[32:32+WIDTH], row[32+WIDTH:]))
        too_many = sticky(A(store, O(*facts[-1][0])))
        related = O(*facts[0][0])
        # Bind the two queried entities by their actual token identities.
        hit = O(*(c.same(lex.id, v) for fact in facts for v in fact[:2]))
        mention = A(query, content, hit)
        first, second = c.reg(16), c.reg(16)
        have_first = O(*first)
        ar._write(c, first, A(mention, N(have_first)), lex.id)
        ar._write(c, second, A(mention, have_first, N(c.same(lex.id, first))), lex.id)
        reverse = sticky(A(query, N(have_first), L('from')))
        asked = latest(A(query, direction), compass)
        alternatives = sticky(A(query, L('or'), O(*asked)))

        # Integrate the preceding move on the next token, after any suffix number.
        # A connecting "for" delays a direction-first move by one more tick.
        defer = A(previous_direction, L('for'), N(delay(pending)))
        deferred = delay(defer)
        axis = c.pick(deferred, delay(prior), prior)
        suffix = A(lex.number, O(deferred, N(delay(pending))))
        length = c.pick(suffix, lex.value[:WIDTH], delay(step))
        move = A(O(previous_direction, deferred), N(query), N(join), N(defer))
        walk = sticky(move)
        explicit = sticky(A(O(previous_direction, deferred), N(query), O(delay(pending), suffix)))
        sums, errors = [], []
        for v in vector(axis, length) + [length]:
            total = c.reg(WIDTH)
            update, err = ar._sum(c, total, v)
            ar._write(c, total, move, update)
            sums.append(total)
            errors.append(err)
        overflow = sticky(A(move, O(*errors)))
        mixed = c.ge(2, *(sticky(A(unit_type, pending)) for unit_type in unit_flags))

    has = s.has
    valid = N(O(too_many, invalid_amount, fractional, mixed, overflow,
                has('negative/hundred/thousand/million/half/quarter',
                    'not/never/except', 'turn/turns/turned', 'left/right',
                    'northeast/northwest/southeast/southwest', '/', '+', '='),
                A(has('-'),N(has('straight line','north south','east west')))))
    target = c.pick(reverse, second, first)
    origin = c.pick(reverse, first, second)
    connected, xy = _resolve(c, facts, target, origin)
    motion = A(N(related), walk, has('walk/walked/walks/walking/go/goes/went/move/moves/moved',
                                     'travel/travels/traveled/travelled/run/runs/ran',
                                     'drive/drives/drove/head/heads/headed/fly/flies/flew'))
    active = A(valid, query, O(connected, motion))
    x = c.pick(related, xy[:WIDTH], sums[0])
    y = c.pick(related, xy[WIDTH:], sums[1])
    def signs(v): return [A(O(*v), N(v[-1])), v[-1]]
    east, west, north, south = signs(x) + signs(y)
    horiz, vert = O(east, west), O(north, south)
    matches = O(*(A(u, v) for u, v in zip(asked, (east, west, north, south))))
    heading = g.choose([(A(north, east), 'northeast'), (A(north, west), 'northwest'),
                        (A(south, east), 'southeast'), (A(south, west), 'southwest'),
                        (A(north, N(horiz)), 'north'), (A(south, N(horiz)), 'south'),
                        (A(east, N(vert)), 'east'), (A(west, N(vert)), 'west'),
                        (N(O(horiz, vert)), 'same location')])
    direction_question = O(has('which/what direction/way', 'what cardinal direction',
                               'what is the/my direction', 'in which direction'),
                           A(related, O(has('where'), alternatives)),
                           has('where am/are', 'where did/do/does', 'where will/would',
                               'where is he/she/it', 'where is my/the final'))
    distance_question = has('how far', 'how many steps/blocks/miles/meters/metres/units/km',
                            'distance', 'displacement')
    component = A(O(*asked), has('how far north/south/east/west',
                                 'how many steps/blocks/miles/meters/metres/units/km north/south/east/west'))
    total_path = A(motion, N(component), O(has('total/altogether', 'in all'),
                          N(has('from/away/back/start/origin/starting/displacement', 'straight line'))))
    distance, radical, distance_ok = _distance(c, x, y)
    numeric = A(active, distance_question, explicit, O(total_path, component, distance_ok))
    offset = c.pick(O(*asked[:2]), x, y)
    scalar = c.pick(component, ar._abs(c, offset), sums[2])
    value = c.pick(O(total_path, component), scalar + [0]*(32-WIDTH), distance)
    negative = A(component, N(matches), O(*offset))
    prior=g.previous
    g.act(numeric, g.either(A(radical, N(total_path), N(component)), 'square root of'),
          decimal(c, t, value, negative))
    g.act(A(active, direction_question, N(distance_question)), heading)
    g.act(A(active, related, O(*asked), N(distance_question), N(has('what/which/how/where'))),
          g.either(matches, 'yes', 'no'))
    import witness
    fired=A(g.previous,N(prior))
    witness.line(c,fired,'Horizontal offset east',x,'and vertical offset north',y)
    witness.line(c,A(fired,numeric,N(total_path),N(component)),'Distance uses the square root of the sum of squared offsets.')

"""Compile relative steps and quarter turns into a recurrent planar walk."""
import arithmetic as ar
from build import decimal
from spatial import WIDTH, UNITS, _distance


def add(c, t, s, g):
    A, O, N = c.all, c.any, c.inv
    with c.phase('read'):
        lex = ar._Lex(c, t)
        L = lex.is_
        def seen(event): return ar._sticky(c, event)
        def delay(value): return ar._delay(c, value)

        # Clockwise quarter turns modulo four. Heading zero starts at north.
        heading = c.reg(2)
        compass = [L(w, w+'ward', w+'wards') for w in ('north','east','south','west')]
        relative = [L('forward','forwards','ahead','straight'),
                    L('right','rightward','rightwards','clockwise'),
                    L('back','backwards','backward','around'),
                    L('left','leftward','leftwards','counterclockwise','anticlockwise')]
        absolute = O(*compass)
        directed = O(absolute, *relative)
        turn = L('turn','turns','turned','turning','rotate','rotated','rotates','pivot','pivots')
        face = L('face','faces','facing','faced','pointing')
        walk = L('walk','walks','walked','walking','take','takes','took','taking',
                 'move','moves','moved','moving','go','goes','went','travel','travels',
                 'run','runs','ran','march','advance','advances','proceed','drive','drives')
        boundary = L('.',',','?',':',';','!','and','then','if','but','now','next')
        reset = O(boundary, walk, turn, face)
        turning, orienting, walking = c.bit(), c.bit(), c.bit()
        checking = c.bit()
        asks_bearing = delay(O(s.event('am i facing'), s.event('are you/we/they facing'),
                                s.event('is he/she/it facing'), s.event('will i/you/we/they face'),
                                s.event('do i/you/we/they face')))
        c.set(checking, O(asks_bearing, A(checking, N(reset), N(directed))))
        degree = O(t.is_('degree','degrees','°'), turning)
        angle = A(lex.number, degree)
        half = A(angle, c.match(lex.value, 180))
        full = A(angle, c.match(lex.value, 360))
        reverse = c.bit()
        c.set(reverse, O(A(angle, c.match(lex.value, 270)), A(reverse, N(reset), N(directed))))
        invalid_angle = seen(A(angle, N(O(half, c.match(lex.value, 90),
                                          c.match(lex.value, 270), c.match(lex.value, 360)))))
        rotate = A(turning, O(directed, half, full))
        orient = A(orienting, directed, N(checking))
        c.set(turning, O(turn, A(turning, N(reset), N(rotate))))
        c.set(orienting, O(face, A(orienting, N(reset), N(directed))))
        step_dir = A(directed, N(turning), N(orienting))
        offset = [O(relative[1], relative[3]), O(half, relative[2], relative[3])]
        offset[1] = c.xor(offset[1], A(reverse, offset[0]))
        world = [O(compass[1], compass[3]), O(compass[2], compass[3])]
        bearing = c.pick(absolute, world, ar._addc(c, heading, offset)[0])
        asked = c.reg(4)
        ar._write(c, asked, A(checking, absolute), compass)
        # A suffix degree count revises the immediately preceding turn
        # relative to the pre-turn heading, without adding a second turn.
        suffix = A(delay(A(rotate, offset[0])), O(angle, L('twice')))
        revised = c.pick(O(half, L('twice')), [0, 1],
                         c.pick(full, [0, 0], [1, c.xor(delay(offset[1]), c.match(lex.value, 270))]))
        turned = ar._addc(c, delay(heading), revised)[0]
        ar._write(c, heading, O(rotate, orient, suffix), c.pick(suffix, turned, bearing))
        spun = seen(rotate)

        # Bind an amount to its prefix or suffix direction. Keep it through
        # connectors in e.g. "three steps to the left". The raw stream is
        # one tick ahead of lex, including at the final end-of-input tick.
        units = [forms.split() for forms in UNITS]
        unit_words = [word for group in units for word in group]
        prefix, pending, relative_prefix = c.bit(), c.bit(), c.bit()
        axis, amount = c.reg(2), c.reg(WIDTH)
        singular = A(L('step','pace','block','meter','metre','mile','unit','square'),
                     N(pending), O(delay(L('a','one')), walking))
        start = O(singular, A(lex.number, N(angle), O(walking, prefix, t.is_(*unit_words),
                  t.is_('forward','forwards','backward','backwards','left','right','ahead'))))
        length = c.pick(start, c.pick(singular, c.const(1, WIDTH), lex.value[:WIDTH]), amount)
        along = c.pick(step_dir, bearing, c.pick(O(prefix, pending), axis, heading))
        extend = t.is_(*unit_words, 'to','the','your','my','his','her','our','their','of',
                       'straight','forward','forwards','ahead','back','backwards','backward',
                       'right','left','rightward','leftward','rightwards','leftwards',
                       'north','east','south','west','one','two','three','four','five',
                       'six','seven','eight','nine')
        advance = O(pending, start)
        commit = A(advance, N(extend))
        c.set(pending, A(advance, extend))
        c.set(prefix, A(O(step_dir, prefix), N(reset), N(commit)))
        c.set(relative_prefix, A(O(A(step_dir, N(absolute)), relative_prefix), N(reset), N(commit)))
        c.set(walking, O(walk, A(walking, N(reset), N(commit))))
        ar._write(c, axis, O(step_dir, start), along)
        ar._write(c, amount, start, length)
        moved = seen(commit)
        relative_move = seen(A(advance, O(A(step_dir, N(absolute)), relative_prefix)))
        explicit_walk = seen(A(advance, walking))
        mixed = c.ge(2, *(seen(A(pending, L(*forms))) for forms in units))
        large = seen(A(start, lex.number, O(*lex.value[WIDTH-1:])))
        fraction = seen(A(lex.number, delay(L('.',',')), delay(delay(lex.number))))
        # A bullet or hyphenated modifier carries no arithmetic sign.
        negative_amount = seen(A(delay(L('-')),lex.number))

        # Bit zero selects the horizontal axis. Bit one selects subtraction.
        x, y, path = [c.reg(WIDTH) for _ in range(3)]
        errors = []
        for total, enable, negative in ((x, along[0], along[1]), (y, N(along[0]), along[1]),
                                        (path, 1, 0)):
            value, overflow = ar._sum(c, total, length, negative)
            ar._write(c, total, A(commit, enable), value)
            errors.append(A(commit, enable, overflow))
        overflow = seen(O(*errors))

    has = s.has
    valid = N(O(large, overflow, fraction, mixed, invalid_angle,
                has('minus/negative/hundred/thousand/million/half/quarter',
                    'northeast/northwest/southeast/southwest','not/never/except','/','+','='),
                negative_amount))
    valid = A(valid, N(has("average speed","average velocity","miles per hour","mph/kph/kmh","how fast")))
    motion = A(valid, moved, O(spun, explicit_walk, has('step/steps/pace/paces')))
    origin = has('origin/start/started/starting/startpoint','original/initial/same point/place/position/location/spot',
                 'point of departure','began','beginning','where i/you/we/he/she/they started/began',
                 'where i/you/we/they set out','back home','closed loop','round trip','full circle')
    distance = has('how far','distance','displacement','how many steps/paces/blocks/meters/metres/miles/units')
    direction = has('what/which direction/way','what cardinal direction','what is the/my direction',
                    'where am/are/is/will/would/do/does/did','heading','which compass direction')
    facing = O(has('am/are/is/be/now/still facing','i/you/he/she/it/we/they facing',
                    'will i/you/we face','end up facing',
                    'final direction/heading','which/what way do/does','heading'),
               A(spun, N(moved)), A(spun, N(origin), N(has('where'))))
    at_start = N(O(*x, *y))
    returning = O(has('back at/to','return/returns/returned','end/ends up back',
                       'do/does/did/will/would i/you/we/he/she/they/it end/finish',
                       'same point/place/position/location/spot','am i at','are we/you at'),
                  A(origin, has('?'), N(direction)))
    return_query=O(returning,has('round trip','closed loop','full circle','back home'),
                   A(has('get/go/come/be/arrive/wind','end up','reach','finish'),has('back','again','eventually')))
    prior=g.previous
    g.act(A(motion, origin, return_query, N(distance), N(asked[0]),N(asked[1]),N(asked[2]),N(asked[3]),
            N(has('which/what direction/way','how many','how far','where will/do/would'))),
          g.either(at_start, 'yes', 'no'))
    matches = O(*(A(flag, c.match(heading, i)) for i, flag in enumerate(asked)))
    g.act(A(valid, O(spun, motion), O(*asked), N(direction), N(distance)),
          g.either(matches, 'yes', 'no'))
    cardinal = g.choose([(c.match(heading, i), name)
                         for i, name in enumerate(('north','east','south','west'))])
    g.act(A(valid, O(spun, motion), direction, facing, N(distance)), cardinal)
    east, west = A(O(*x), N(x[-1])), x[-1]
    north, south = A(O(*y), N(y[-1])), y[-1]
    displacement = g.choose([(at_start, 'same location'),
        (A(north, east), 'northeast'), (A(north, west), 'northwest'),
        (A(south, east), 'southeast'), (A(south, west), 'southwest'),
        (A(north, N(O(*x))), 'north'), (A(south, N(O(*x))), 'south'),
        (A(east, N(O(*y))), 'east'), (A(west, N(O(*y))), 'west')])
    g.act(A(motion, direction, N(distance), O(spun, relative_move)), displacement)
    norm, radical, in_range = _distance(c, x, y)
    total = O(has('total/altogether','in all'), N(O(origin, has('away/displacement','straight line'))))
    g.act(A(motion, distance, O(spun, relative_move), O(total, in_range)),
          g.either(A(N(total), radical), 'square root of'),
          decimal(c, t, c.pick(total, path + [0]*(32-WIDTH), norm), 0))
    import witness
    fired=A(g.previous,N(prior))
    witness.line(c,fired,'Net displacement east',x,'and north',y)
    witness.line(c,fired,'Final heading',cardinal)

"""Construct periodic weekday and clock arithmetic with threshold gates."""
import arithmetic as ar
from build import decimal


DAYS = ('monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday')
WIDTH = 32


def _divmod(c, bits, period):
    """Unsigned restoring division. Only the partial remainder needs a wide carry."""
    width = period.bit_length() + 1
    residue = [0] * (width - 1)
    quotient = []
    for bit in reversed(bits):
        shifted = [bit] + residue
        diff, ge = ar._addc(c, shifted, c.const(-period, width))
        residue = c.pick(ge, diff[:-1], shifted[:-1])
        quotient.insert(0, ge)
    return quotient, residue + [0] * (len(bits) - len(residue))


def _minutes(c, hours, minutes):
    # 60h = 64h - 4h
    large = [0]*6 + hours[:-6]
    small = [0]*2 + hours[:-2]
    return ar._addc(c, ar._sum(c, large, small, 1)[0], minutes)[0]


def _wrap(c, value, period):
    """Reduce a difference in [-period, 2*period) to the canonical interval."""
    offset = ar._addc(c, value, c.const(period, WIDTH))[0]
    positive = c.pick(value[-1], offset, value)
    diff, ge = ar._addc(c, positive, c.const(-period, WIDTH))
    return c.pick(ge, diff, positive)


def add(c, t, s, g):
    A, O, N = c.all, c.any, c.inv
    K = lambda n: c.const(n, WIDTH)
    has = s.has
    with c.phase('read'):
        lex = ar._Lex(c, t)
        L = lex.is_
        def delay(x): return ar._delay(c, x)
        def sticky(x): return ar._sticky(c, x)
        def latest(take, value):
            reg = c.reg(len(value))
            ar._write(c, reg, take, value)
            return reg
        def pair(take, value):
            seen = sticky(take)
            twice = sticky(A(seen, take))
            extra = sticky(A(twice, take))
            return seen, twice, extra, latest(A(take, N(seen)), value), latest(take, value)

        weekdays = [L(d) for d in DAYS]
        d1, d2, d3, first_day, last_day = pair(O(*weekdays),
            c.select([(x, K(i)) for i, x in enumerate(weekdays)], WIDTH))
        target_first = sticky(A(N(d1), L('until', 'till')))

        # Bind durations to the numeral immediately preceding a time unit.
        # The final word of a compound numeral still carries lex.numeral.
        amount = latest(lex.number, lex.value)
        article = delay(L('an', 'a'))
        previous = delay(lex.numeral)
        amount = c.pick(article, K(1), amount)
        day, week = L('day', 'days'), L('week', 'weeks')
        hour = L('hour', 'hours', 'hr', 'hrs', 'h')
        minute = L('minute', 'minutes', 'min', 'mins')
        counters, present, errors = [], [], []
        for unit in (day, week, hour, minute):
            take = A(unit, O(previous, article))
            total = c.reg(WIDTH)
            updated, carry = ar._addc(c, total, amount)
            ar._write(c, total, take, updated)
            errors.append(A(take, carry))
            present.append(sticky(take))
            counters.append(total)
        days, weeks, hours, minutes = counters
        date_delta, clock_delta = O(*present[:2]), O(*present[2:])
        bad_amount = sticky(O(*errors, A(lex.number, delay(L('.', '/', ',', '-')), delay(delay(lex.number)))))

        # H:MM, H:MM am/pm, H am/pm and lexical noon/midnight anchors.
        # Look ahead one token so a trailing meridiem belongs to this clock.
        colon = A(delay(L(':')), delay(delay(lex.number)))
        am, pm = t.is_('am'), t.is_('pm')
        suffix = O(am, pm)
        noon, midnight = L('noon', 'midday'), L('midnight')
        named = O(noon, midnight)
        clock = O(named, A(lex.number, O(colon, suffix)))
        h = c.pick(named, K(12), c.pick(colon, amount, lex.value))
        m = c.pick(A(colon, N(named)), lex.value, K(0))
        tagged = O(named, suffix)
        def ge(value, n):
            return ar._addc(c, value, K(-n))[1]
        bad_clock = sticky(A(clock, O(ge(m, 60), ge(h, 24),
                                     A(tagged, O(ge(h, 13), N(O(*h)))))))
        h12 = c.match(h, 12)
        padded = delay(delay(L(*(f'{i:02d}' for i in range(10)))))
        use24 = sticky(A(clock, N(tagged), O(ge(h, 13), N(O(*h)), A(colon, padded))))
        converted = c.pick(h12, K(0), h)
        converted = ar._addc(c, converted, c.pick(O(noon, pm), K(12), K(0)))[0]
        at = _minutes(c, c.pick(tagged, converted, h), m)
        c1, c2, c3, first, last = pair(clock, at + [tagged])
        # Avoid absorbing unrelated quantities into conversions and date shifts.
        unbound = sticky(A(previous, N(O(day, week, hour, minute, lex.numeral,
                                       L(':'), delay(clock)))))

    invalid = O(bad_amount, has('hundred/thousand/million/half/quarter/negative',
                                'not/never/except', 'business days', 'working days',
                                'per/each/every', 'seconds/secs', '/', '%', '$'))
    backwards = has('before/earlier/ago/back/minus/subtract/previous', '-')
    # A question relative to yesterday/tomorrow may instead state the
    # weekday of yesterday/tomorrow and ask for today's calendar day.
    anchor_past = has('yesterday was/is')
    anchor_future = has('tomorrow is/will')
    yesterday = has('yesterday')
    tomorrow = has('tomorrow')
    relative = O(yesterday, tomorrow)
    day_query = has('what/which day/weekday', 'what/which is the day/weekday',
                    'what/which day/weekday of the week')
    adjacency = has('day/weekday after/before', 'comes/is after/before', 'follows/precedes')
    delta = _divmod(c, days, 7)[1]
    step = c.pick(date_delta, delta, c.pick(adjacency, K(1), K(0)))
    base = ar._sum(c, first_day, step, O(backwards, has('precedes')))[0]
    # Apply each relative independently. A shift of two is possible, so
    # normalize the weekday once before applying the relative adjustments.
    base = _wrap(c, base, 7)
    relative_to_now = O(has('today'), date_delta, A(yesterday, tomorrow))
    for active, negative in ((tomorrow, A(anchor_future, relative_to_now)),
                             (yesterday, N(A(anchor_past, relative_to_now)))):
        base = ar._sum(c, base, c.pick(active, K(1), K(0)), negative)[0]
    weekday = _wrap(c, base, 7)
    calendar = A(d1, N(O(d3, invalid, c1, clock_delta, unbound)))
    shorthand = A(date_delta, has('what is', 'what comes'), has('after/before/from/later'))
    g.act(A(calendar, N(d2), O(day_query, shorthand),
            O(date_delta, adjacency, relative)),
          c.select([(c.match(weekday, i), t.code(day)) for i, day in enumerate(DAYS)]))
    gap = _wrap(c, ar._signed(c, ar._sum(c, last_day, first_day, 1)[0], target_first), 7)
    gap = c.pick(A(c.match(gap, 0), has('next')), K(7), gap)
    g.act(A(calendar, d2, N(date_delta), has('how many days', 'days between')),
          decimal(c, t, gap[:3], 0), g.either(c.match(gap, 1), 'day', 'days'))

    # Resolve a duration to minutes before changing the clock. Whole days
    # and weeks cancel under modular addition, but count in elapsed totals.
    def shifted_left(v, k): return [0]*k + v[:-k]
    full_weeks = ar._sum(c, shifted_left(weeks, 3), weeks, 1)[0]
    full_days = ar._addc(c, days, full_weeks)[0]
    day_hours = ar._addc(c, shifted_left(full_days, 4), shifted_left(full_days, 3))[0]
    duration = _minutes(c, ar._addc(c, day_hours, hours)[0], minutes)
    bounded = N(O(invalid, bad_clock, c3, *hours[23:], *minutes[29:], *weeks[15:], *days[18:]))
    shift = _divmod(c, duration, 1440)[1]
    ask_start = A(has('end/ends/ended/finish/finishes/finished/arrive/arrives/arrived'),
                  has('it start/begin', 'it leave/depart', 'the start time', 'start time',
                      'movie/train/class/meeting start/begin/leave/depart'))
    shifted = _wrap(c, ar._sum(c, first[:-1], shift, O(backwards, ask_start))[0], 1440)
    hh, mm = _divmod(c, shifted, 60)
    afternoon = ar._addc(c, hh, K(-12))[1]
    hour12 = _divmod(c, hh, 12)[1]
    displayed = c.pick(use24, hh, c.pick(O(*hour12), hour12, K(12)))
    digits = c.select([(c.match(mm, i), t.code('##%02d' % i)) for i in range(60)])
    show_hour = c.select([(c.match(displayed, i),
                          c.pick(use24, t.code('%02d' % i), t.code(str(i)))) for i in range(24)])
    when = O(has('what time', 'when', 'what clock time', 'at what time',
                 'plus/minus', '+', '-'),
             A(has('what is', 'calculate/find'), has('after/before/from/later/earlier')))
    clock_fire=g.act(A(bounded, c1, N(c2), clock_delta, when), show_hour, t.code('##:'), digits,
          g.either(first[-1], g.either(afternoon, 'pm', 'am')))
    import witness
    witness.line(c,clock_fire,'Start in minutes from midnight',first[:-1])
    witness.line(c,clock_fire,'Shift in minutes',ar._signed(c,shift,O(backwards,ask_start)))
    witness.line(c,clock_fire,'Clock position modulo 1440',shifted)

    elapsed = _wrap(c, ar._sum(c, last[:-1], first[:-1], 1)[0], 1440)
    # Without a 24-hour marker, an unqualified clock can refer to either
    # half of the day. Choose the nearest forward occurrence.
    elapsed = c.pick(O(use24, A(first[-1], last[-1])), elapsed, _divmod(c, elapsed, 720)[1])
    asks_minutes = has('how many minutes/mins', 'in minutes/mins', 'total minutes',
                       'number of minutes')
    asks_hours = has('how many hours/hrs', 'in hours/hrs', 'total hours')
    asks_span = has('how long', 'elapsed', 'how much time', 'time between',
                    'time difference', 'duration', 'how far apart')
    conversion = has('in minutes/mins/hours/hrs', 'convert', 'total', 'altogether',
                     'how many minutes/mins/hours/hrs in/are/is/do/does',
                     'is how many minutes/mins/hours/hrs')
    as_duration = A(N(c1), N(unbound), O(clock_delta, date_delta), conversion,
                    O(asks_minutes, asks_hours),
                    N(has('before/after/ago/earlier/later', 'minus/subtract', '-',
                          'left/remain/remaining/saved/save/difference', 'more/less/than',
                          'months/month/years/year')))
    interval = A(c2, N(clock_delta), N(date_delta), N(d1))
    value = c.pick(interval, elapsed, duration)
    hrs, mins = _divmod(c, value, 60)
    show_total = A(asks_minutes, N(asks_hours))
    value_min = c.pick(show_total, value, mins)
    any_hour = A(N(show_total), O(*hrs))
    any_min = O(N(any_hour), O(*value_min))
    repeating=has('every','per','each','average speed','daily','weekly','hourly','mph','miles','kilometers','km','each time','for every')
    answer = A(N(A(repeating,N(interval))),bounded, O(as_duration, interval), O(asks_minutes, asks_hours, asks_span))
    g.act(A(answer,as_duration,show_total,has('in total','altogether','in all')),decimal(c,t,value_min,0))
    g.act(answer,
          g.either(any_hour, g.phrase(decimal(c, t, hrs, 0), g.either(c.match(hrs, 1), 'hour', 'hours'))),
          g.either(any_min, g.phrase(decimal(c, t, value_min, 0),
                                    g.either(c.match(value_min, 1), 'minute', 'minutes'))))



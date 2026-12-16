"""Build-time quantity grammar. All inputs and choices below are wires."""
import witness as ar
from build import decimal


class _Amount:
    """Nonnegative 31-bit value and validity bit, both computed in the net.

    Every branch tracks its own range and exactness. An invalid intermediate
    disqualifies a derivation, even if a later operation would mask the error.
    """
    def __init__(self, c, bits, bad=0):
        self.c = c
        self.bits = c.const(bits, ar.N) if isinstance(bits, int) else bits
        self.bad = c.any(bad, self.bits[-1])

    def pick(self, test, other):
        c = self.c
        return _Amount(c, c.pick(test, self.bits, other.bits), c.mux(test, self.bad, other.bad))

    def plus(self, other, subtract=0):
        c = self.c
        result, error = ar._sum(c, self.bits, other.bits, subtract)
        return _Amount(c, result, c.any(self.bad, other.bad, error))

    def __add__(self, other):
        return self.plus(other)

    def __sub__(self, other):
        return self.plus(other, 1)

    def __mul__(self, other):
        c = self.c
        result, error = ar._product(c, self.bits, other.bits)
        return _Amount(c, result, c.any(self.bad, other.bad, error))

    def __truediv__(self, other):
        c = self.c
        result, remainder, zero, error = ar._divide(c, self.bits, other.bits)
        return _Amount(c, result, c.any(self.bad, other.bad, zero, error, *remainder))


def add(c, t, s, g, expression=None):
    A, O, N = c.all, c.any, c.inv
    has, start = s.has, s.start
    const = lambda n: c.const(n, ar.N)
    prev = c.state(ar.N + 1)
    with c.phase('read'):
        lex = ar._Lex(c, t)
        # Keep a clean numeric expression as a possible antecedent. This
        # duplicate parser avoids decoding or inspecting a generated string.
        scalar, expr, bad, comparison, _ = ar._expression(c, lex)
        import story6
        story6.numerals(c,t,lex)
        count = c.reg(7)
        ar._write(c, count, lex.number, [1] + count[:-1])
        vals = []
        for i in range(6):
            value = c.reg(ar.N)
            ar._write(c, value, A(lex.number, N(count[i]), count[i-1] if i else 1), lex.value)
            vals.append(value)
        overflow = ar._sticky(c, A(lex.number, lex.value[-1]))
        # A clue at gap i follows i quantities. Don't infer transaction
        # direction from a verb in a different clause.
        def gaps(words):
            signal = lex.is_(*words.split())
            return [ar._sticky(c, A(signal, N(bit), count[i-1] if i else 1))
                    for i, bit in enumerate(count)]

        pct = gaps('% percent percentage')
        of = gaps('of')
        reduction = gaps('off discount discounted reduced decrease decreased')
        surcharge = gaps('tax markup tip increase increased')
        money = gaps('$ £ €')
        cost = gaps('cost costs costing price priced worth charges charge charged')
        group = gaps('each per every apiece')
        hundred = gaps('hundred')
        thousand = gaps('thousand')
        dozen = gaps('dozen dozens')
        times_gap = gaps('times')
        slash = gaps('/')
        halve = gaps('half halves')
        thirds = gaps('third thirds')
        quarters = gaps('quarter quarters fourth fourths')
        twice = gaps('twice double doubled')
        triple = gaps('triple tripled thrice')
        extra = gaps('more extra additional')
        fewer = gaps('fewer less shorter younger cheaper smaller')
        hours = gaps('hours hour hr hrs')
        minutes = gaps('minutes minute mins min')
        days = gaps('days day daily')
        weeks = gaps('weeks week weekly')
        months = gaps('months month monthly')
        years = gaps('years year yearly')
        length = gaps('miles kilometers metres meters km feet pages laps')
        speed = gaps('mph kph')
        per = gaps('per every')
        grouping = gaps('groups boxes bags packs rows sets bunches piles cartons trays cases bundles')
        in_or_for = gaps('in for over')
        contain = gaps('contain contains containing hold holds holding with')
        linked = gaps('and plus also another then but more')
        gain = gaps('add adds added gets get got gain gains gained receive receives received '
                    'find finds found buys buy bought collects collected earns earned saves saved '
                    'bring brings brought wins won plus another additional extra')
        loss = gaps('lose loses lost gives give gave hands handed spends spent spend sell '
                    'sells sold eats ate eat uses used use sends sent remove removes removed '
                    'takes took donates donated drops dropped breaks broke pay pays paid minus '
                    'discards discarded feeds fed consumes consumed keeps kept lends lent')
        stock = gaps('has have had owns owned starts started contains holds held '
                     'collected made makes baked picked brought found gathered')
        buy = gaps('buy buys bought purchases purchased orders ordered gets got')
        sell = gaps('sell sells sold selling')
        available = gaps('left remaining rest remainder others next')
        post_loss = gaps('broken damaged missing gone stolen spoiled rotten dead empty')
        charged = gaps('cost costs spends spent pays paid charges charged')
        dollar_word = gaps('dollar dollars euro euros pound pounds')
        point_gap = gaps('.')
        ratios = ar._sticky(c, lex.is_('ratio'))
        ratio_term = c.reg(16)
        ar._write(c, ratio_term, A(ratios, lex.word, N(lex.numeral), N(O(*ratio_term)),
                                   ar._delay(c, lex.is_('to','and'))), lex.id)
        cents_word = gaps('cents cent')
        # A cents suffix ".05" means five cents, while ".5" means fifty.
        # The numeral value channel alone cannot distinguish those forms.
        tenths = lex.is_(*(str(i) for i in range(10)))
        tenth_digits = ar._sticky(c, A(tenths, ar._delay(c, lex.is_('.'))))
        number_of_places = lex.is_(*(str(i).zfill(2) for i in range(100)))
        hundredth_digits = ar._sticky(c, A(number_of_places, ar._delay(c, lex.is_('.'))))
        departed = gaps('leave leaves depart departs departed vanish vanished disappear disappeared')
        arrived = gaps('arrive arrives arrived join joins joined return returns returned')
        split = gaps('share shares shared sharing equally evenly divide divides divided split '
                     'splits distribute distributes distributed among between into')
        question = gaps('how what')
        seen_question = ar._sticky(c, lex.is_('how','what'))
        each_before = ar._sticky(c, A(N(seen_question), lex.is_('each','per','apiece')))
        # Capture the noun after each quantity for unit and ratio binding.
        units = [c.reg(16) for _ in vals]
        prior_num = ar._delay(c, lex.number)
        for i, unit in enumerate(units):
            ar._write(c, unit, A(prior_num, count[i], N(count[i+1]), lex.word,
                                 N(lex.numeral)), lex.id)
        adjacent = A(lex.number, ar._delay(c, ar._delay(c, lex.number)))
        point = ar._sticky(c, A(adjacent, ar._delay(c, lex.is_('.'))))
        numeric_separator = ar._sticky(c, A(adjacent, ar._delay(c, lex.is_('.',','))))

    Q = lambda x: _Amount(c, x)
    c.computations={}
    # A simple postposed unit multiplies its own amount. Compound scale
    # phrases need a separate numeral grammar and are intentionally excluded.
    magnitudes = []
    for i, value in enumerate(vals, 1):
        multiplier = c.select([(dozen[i], const(12)), (hundred[i], const(100)),
                               (thousand[i], const(1000))], ar.N)
        raw = Q(value)
        magnitudes.append((raw * Q(multiplier)).pick(O(*multiplier), raw))
    a, b, d, e = [v.bits for v in magnitudes[:4]]
    one, two, three, four, five, six = [A(count[i], N(count[i+1])) for i in range(6)]
    safe = A(N(overflow), N(O(*(v.bad for v in magnitudes))),
             N(has('negative/million/billion','not/never/except', '=', '*', '<', '>', '+', '(', ')')))
    ordinary = A(safe, N(numeric_separator))
    query = A(O(has('how many/much/far/long/fast/tall/heavy/wide','what is/are/will/does/would/s/was/were',
                    'what percentage/percent','what total','what remains','what speed','what number/amount',
                    'what should','how expensive','how large','how big','how old','find the total/number/amount'),
                start('calculate/compute/find')),
              N(has('ideas/suggestions/examples/recommendations/tips/reasons',
                    'write a','tell a','make a list','give me a list')))
    total = has('altogether/together/total/combined/overall','in all','in total')
    price = O(O(*money), has('cost/costs/price/priced/dollars/cents/pounds/euros',
                             'pay/paid/pays/spend/spent/spends'))
    remain = has('left/remain/remains/remaining/leftover/leftovers/change')
    groups = O(each_before, has('groups/boxes/bags/packs/rows/sets/bunches/piles/cartons of',
                               'each contains/has/holds','per','apiece','every day/week/month/year'),
               A(grouping[1], contain[1]),
               A(O(*group), N(O(*split)), N(has('how many each','how much each'))))
    more = has('how many/much more/less/fewer','difference between','how much bigger/larger/smaller',
               'how many/much extra')
    division = O(O(*split), has('how many each','how much each'))
    percentage = O(*pct)
    fraction_word = O(*halve, *thirds, *quarters, *slash)
    repeated = O(*twice, *triple, *times_gap)
    general = A(query, ordinary, N(percentage), N(has('ratio','median')),
                N(has('-')), N(fraction_word), N(repeated))
    story = A(general, N(has('average/mean')))
    selections = []
    decimal_selections = []

    def emit(test, value, *errors):
        selections.append((A(test, N(O(*errors))), value))

    def answer(test, amount):
        emit(test, amount.bits, amount.bad)

    def monetary(test, amount):
        decimal_selections.append((A(test, N(amount.bad)), amount.bits))

    x, y, z, w, u, v = magnitudes
    together = O(total, has('between them','between the two','all together'))
    # Resolve the compared term by its position relative to the comparative.
    # "five fewer than X" binds the five to the offset, even if X follows.
    comparative = O(has('than'), A(O(extra[2], fewer[2]), N(has('how many more/fewer'))))
    lower = O(*fewer)
    offset = x.pick(O(extra[1], fewer[1]), y)
    primary = y.pick(O(extra[1], fewer[1]), x)
    changed = primary.plus(offset, lower)
    compare_story = A(story, two, comparative, N(more), N(groups), N(division),
                      O(*extra, *fewer, has('older/taller/larger/longer')))
    # If an explicit total and a difference are given, solve for either
    # part. A captured object name chooses which part was requested.
    first_subject = s.after('more/fewer/less', n=1)[0]
    second_subject = s.after('than', n=1)[0]
    target = s.after('how many','how much', n=1)[0]
    matches = lambda token: A(O(*token), c.same(token, target))
    pair_known = A(compare_story, together, O(matches(first_subject), matches(second_subject)))
    large = c.xor(matches(first_subject), lower)
    answer(pair_known, primary.plus(offset, N(large)) / Q(2))
    answer(A(compare_story, N(pair_known), has('than')),
           (primary + changed).pick(together, changed))

    # Bind parts of an explicit ratio to their named subjects. A known
    # single part scales the opposite one. A known sum scales both.
    ratio_first = s.after('ratio of', n=1)[0]
    ratio_second = ratio_term
    ask_first_part = O(matches(ratio_first), has('first part','first group','first share'))
    ask_second_part = O(matches(ratio_second), has('second part','second group','second share'))
    ratio_ok = A(ordinary, query, three, has('ratio'), N(percentage), N(fraction_word),
                 c.xor(ask_first_part, ask_second_part))
    total_first = O(has('split/divide/divided/shared/allocated'), A(of[1], has('in the ratio')))
    part1 = y.pick(total_first, x)
    part2 = z.pick(total_first, y)
    known = x.pick(total_first, z)
    known_first = A(O(*ratio_first), c.same(units[2], ratio_first))
    known_second = A(O(*ratio_second), c.same(units[2], ratio_second))
    given_sum = O(total_first, together, N(O(known_first, known_second)))
    denominator = (part1 + part2).pick(given_sum, part1.pick(known_first, part2))
    answer(ratio_ok, known * part1.pick(ask_first_part, part2) / denominator)

    # Fractional groups can describe a part removed, a part added to a
    # second inventory, or the selected part itself.
    frac = A(ordinary, query, fraction_word, N(percentage), N(repeated), N(has('ratio')))
    divisor = Q(2).pick(O(*halve), Q(3).pick(O(*thirds), Q(4)))
    prefix = O(halve[0], thirds[0], quarters[0])
    word_first = O(halve[1], thirds[1], quarters[1])
    written = O(*slash)
    literal_first = O(slash[1], A(N(written), word_first, of[1]))
    literal = O(A(written, three, O(slash[1], slash[2])),
                A(N(written), two, O(A(word_first, of[1]), halve[2], thirds[2], quarters[2])))
    whole_amount = z.pick(written, y).pick(literal_first, x)
    factor_num = x.pick(literal_first, y).pick(literal, Q(1))
    factor_den = y.pick(literal_first, z).pick(written, divisor)
    exact_part = whole_amount * factor_num / factor_den
    selected = (whole_amount - exact_part).pick(remain, (whole_amount + exact_part).pick(
        A(together, has('as many/much','of that')), exact_part))
    answer(A(frac, O(A(one, N(written)), literal)), selected)
    # A quantity changing after (or before) a simple fraction.
    post_fraction = A(frac, two, N(written), N(literal))
    first_part = x / divisor
    debit = O(loss[1], departed[2], A(remain, N(gain[1])))
    base = (x - first_part).pick(remain, first_part)
    answer(A(post_fraction, O(prefix, word_first), O(debit, gain[1], together)),
           base.plus(y, debit))
    answer(A(post_fraction, N(prefix), N(word_first), O(loss[1], gain[1], together)),
           x.plus(y, loss[1]) / divisor)

    # Repeated quantities. Use a single multiplier for numeric and verbal
    # multiples, keeping "three times as many" distinct from an additive
    # comparison. If both inventories are requested, include the baseline.
    repeat = A(ordinary, query, repeated, N(fraction_word), N(percentage),
               N(has('ratio','-')), N(A(expr, N(bad))))
    verbal = O(*twice, *triple)
    repeat_factor = Q(3).pick(O(*triple), Q(2)).pick(verbal, x.pick(times_gap[1], y))
    original = x.pick(O(verbal, times_gap[2]), y)
    multiple = original * repeat_factor
    repeated_sum = (original + multiple).pick(together, (multiple - original).pick(more, multiple))
    answer(A(repeat, O(A(one, verbal), A(two, N(verbal))), N(has('how many times'))), repeated_sum)
    answer(A(repeat, O(A(two, verbal), A(three, N(verbal))), N(has('how many times')),
             O(*gain[1:], *loss[1:], *extra, *fewer, together, remain)),
           repeated_sum.plus(y.pick(verbal, z), O(*loss[1:], *fewer, remain)))
    first_larger = (y - x).bad
    answer(A(repeat, two, has('how many times')),
           x.pick(first_larger, y) / y.pick(first_larger, x))

    # Explicit duration and rate units. Amount per time times elapsed time,
    # distance over elapsed time, and a second segment at a different rate.
    temporal = [O(*r) for r in zip(hours, minutes, days, weeks, months, years)]
    asks_time = has('how long','how many hours/minutes/days/weeks/months/years')
    asks_rate = O(has('how fast','average speed','what speed','what is the speed','what is the rate',
                      'how many miles/kilometers/pages per'),
                  A(question[2], group[2], N(group[1]), N(speed[1])))
    motion = O(*length, *speed, has('distance/speed/travel/travels/traveled/travelled'))
    rate_known = O(speed[1], per[1], group[1], A(motion, has('an hour','a minute','an hr')),
                   has('a day','a week','a year','a month'))
    # Unit ratios are applied to the numerator before exact division.
    expand = O(A(hours[1], days[2]), A(days[1], weeks[2]), A(months[1], years[2]),
               A(minutes[1], hours[2]))
    shrink = O(A(hours[1], minutes[2]), A(days[1], hours[2]), A(weeks[1], days[2]),
               A(years[1], months[2]), A(speed[1], minutes[2]))
    unit_factor = Q(60).pick(O(minutes[1], minutes[2]), Q(24).pick(O(hours[1], hours[2]),
                            Q(7).pick(O(days[1], days[2]), Q(12))))
    timed = A(general, two, rate_known, temporal[2], N(asks_time), N(asks_rate), N(more))
    scaled_duration = (y * unit_factor).pick(expand, y)
    distance = x * scaled_duration
    answer(timed, (distance / unit_factor).pick(shrink, distance))
    answer(A(general, two, asks_time, O(rate_known, per[2], speed[2], group[2])),
           y.pick(rate_known, x) / x.pick(rate_known, y))
    answer(A(general, two, O(motion, price), temporal[2], asks_rate, N(rate_known)),
           ((x * Q(60)).pick(A(minutes[2], has('per hour','mph')), x)) / y)
    answer(A(story, three, motion, temporal[2], temporal[3], in_or_for[1],
             N(rate_known), N(more), N(asks_time)), x * z / y)

    # Named dimensions eliminate ambiguity between area and perimeter.
    area = has('area')
    perimeter = has('perimeter')
    shape = A(story, c.xor(area, perimeter), N(has('difference','left','remaining','not')))
    rectangle = has('rectangle/rectangular','length','long')
    answer(A(shape, two, rectangle, N(has('triangle'))),
           (x * y).pick(area, (x + y) * Q(2)))
    answer(A(shape, one, has('square'), has('side/sides/length/long')),
           (x * x).pick(area, x * Q(4)))
    answer(A(shape, two, has('triangle/triangular'), area), x * y / Q(2))
    answer(A(story, three, has('volume'), has('box/rectangular/prism/cuboid')), x * y * z)
    # A counted collection of dozens has already been scaled. A standalone
    # dozen or pair has no numeral in the regular lexical stream.
    implicit_dozen = A(story, one, has('a dozen'), N(groups))
    answer(A(implicit_dozen, O(remain, loss[0], gain[0], total)),
           Q(12).plus(x, O(remain, loss[0])))
    answer(A(story, one, has('pairs of'), total), x * Q(2))

    # Build a running balance for sequences of credits and debits. A
    # coordinated list inherits its verb unless the next clause replaces it.
    losses = [0]
    ledger = [x]
    for j, operand in enumerate(magnitudes[1:], 1):
        charge = O(loss[j], post_loss[j+1], departed[j+1],
                   A(losses[-1], linked[j], N(O(stock[j], gain[j], arrived[j+1]))))
        losses.append(charge)
        ledger.append(ledger[-1].plus(operand, charge))
    all_totals = [x]
    for operand in magnitudes[1:]:
        all_totals.append(all_totals[-1] + operand)
    # A final sharing event can follow either an inventory or a group
    # product. The final quantity is the divisor in both constructions.
    for i, cardinality in enumerate((three, four, five, six), 2):
        last_share = A(story, cardinality, split[i], N(more),
                       O(has('equally/evenly/among','how many each','how much each'), group[i+1]))
        grouped = O(group[1], group[2], A(grouping[1], O(of[1], contain[1])))
        inventory = x * y
        for k in range(2, i):
            inventory = inventory.plus(magnitudes[k], losses[k])
        quantity = inventory.pick(grouped, ledger[i-1])
        answer(last_share, quantity / magnitudes[i])

    # A mean is a sum divided by the number of observations. Numeric
    # lists separated by commas are accepted only in an explicit query.
    sample_mean = A(safe, N(point), N(percentage), N(fraction_word), N(repeated), query,
                    has('average/mean'), N(has('speed/mph','per','each','ages of')))
    for n, cardinality in enumerate((two, three, four, five, six), 2):
        answer(A(sample_mean, cardinality), all_totals[n-1] / Q(n))

    # Unit cost and budget questions reverse the ordinary price product.
    # Currency position identifies the cash operand independently of its
    # order in the sentence.
    cash = [O(money[i], dollar_word[i+1]) for i in range(6)]
    import equations,semantic_math
    allocation = len(selections)
    relations = semantic_math.extend(locals())
    semantic_math.scale(locals(),relations)
    equations.extend(locals())
    selections[:] = selections[allocation:] + selections[:allocation]
    # Decimal prices use a local integer scale. Require exactly one
    # decimal point between adjacent numerals and a currency context.
    cash_decimal = A(safe, point, O(tenth_digits, hundredth_digits), query, price,
                     N(repeated), N(percentage), N(fraction_word), N(more), N(division))
    starts_decimal = A(point_gap[1], O(cash[0], dollar_word[2]))
    whole = x.pick(starts_decimal, y)
    cents = y.pick(starts_decimal, z)
    charge = whole * Q(100) + (cents * Q(10)).pick(tenth_digits, cents)
    count_items = z.pick(starts_decimal, x)
    monetary(A(cash_decimal, three, O(groups, has('at','buy/buys/bought')),
               N(remain)), charge * count_items)
    monetary(A(cash_decimal, four, cash[0], money[2], remain, buy[1]),
             x * Q(100) - y * (z * Q(100) + (w * Q(10)).pick(tenth_digits, w)))
    # Explicit cent-denominated products select dollars or cents according
    # to the requested unit.
    monetary(A(story, two, O(*cents_word), groups,
               has('how many dollars','how much money','how much in dollars')), x * y)
    budget = has('afford','can i/we/they/he/she buy/get/purchase','how many can')
    unit_query = O(has('how much each','how much per','how much for one',
                       'how much does each','what is the unit','price per','cost per'),
                   A(question[2], group[2], N(group[1]), N(total)))
    cash_first = O(cash[0], A(charged[0], N(cash[1])))
    budget_first = O(money[0], charged[0])
    unit = A(story, two, price, N(more), N(remain), O(unit_query, budget))
    amount = x.pick(cash_first, y)
    quantity = y.pick(cash_first, x)
    answer(A(unit, N(budget)), amount / quantity)
    affordable = x.pick(A(budget_first, N(cost[0])), y)
    unit_price = y.pick(A(budget_first, N(cost[0])), x)
    items, _, empty, bad_items = ar._divide(c, affordable.bits, unit_price.bits)
    emit(A(unit, budget), items, empty, bad_items)

    # Revenue = saleable quantity times unit price. Inventory may have
    # multiple prior deductions or gains. Selling the remainder is a
    # separate stage from an earlier transfer of a counted amount.
    revenue = O(has('earn/earns/earned/make/makes/made/revenue/receive/receives/received',
                     'how much money','how many dollars'), total)
    for i, cardinality in enumerate((three, four, five, six), 2):
        sale = A(story, cardinality, revenue, sell[i], N(more),
                 O(cash[i], group[i+1], dollar_word[i+1]), N(O(*cash[:i])))
        answer(sale, ledger[i-1] * magnitudes[i])
    # Two rates on disjoint subsets of a known inventory.
    split_sale = A(story, four, sell[1], cash[2], cash[3], available[3],
                   O(revenue, price), N(more))
    answer(split_sale, y * z + (x - y) * w)
    # Constant unit margin and one-time purchase costs have different
    # formulae. An explicit per-unit marker binds each expense.
    profit = has('profit/profits/profited/gain')
    margin = A(story, three, profit, O(*buy), O(*sell), cash[1], cash[2])
    answer(margin, x * z - (x * y).pick(group[2], y))
    answer(A(story, two, profit, cash[0], cash[1], sell[1]), y - x)

    # A multi-line receipt can be ordered as count-price pairs or
    # price-count pairs. Bind only if each pair has a currency marker.
    receipt = A(story, price, N(more), N(profit), N(division), N(remain),
                O(total, has('how much','how many dollars')))
    direct = A(cash[1], cash[3], N(cash[0]), N(cash[2]))
    reverse_pair = A(cash[0], cash[2], N(cash[1]), N(cash[3]))
    answer(A(receipt, four, O(direct, reverse_pair)), x * y + z * w)
    answer(A(receipt, four, cash[0], cash[1], N(cash[2]), N(cash[3])),
           x * z + y * w)
    # A total bill minus a known line item determines the other unit
    # price. A question about cost per item binds to the final quantity.
    answer(A(story, four, unit_query, cash[0], cash[2], N(cash[1]), N(cash[3])),
           (x - y * z) / w)
    answer(A(receipt, six, O(A(direct, cash[5]), A(reverse_pair, cash[4]))),
           x * y + z * w + u * v)
    answer(A(story, five, remain, cash[0], cash[2], cash[4], O(*buy)), x - y * z - w * u)
    answer(A(story, five, remain, cash[1], cash[3], cash[4], charged[4]), u - x * y - z * w)
    answer(A(story, four, remain, cash[0], cash[2], cash[3], buy[1]), x - y * z - w)
    answer(A(story, three, remain, cash[0], cash[2], buy[1]), x - y * z)
    # Repeated changes in a balance. A purchase decreases a currency
    # balance but increases the count of purchased objects.
    plain = A(story, N(division), N(more), N(groups), N(motion),
              N(has('than','per','difference','how long')))
    money_ledger = [x]
    for i, value in enumerate(magnitudes[1:], 1):
        expense = O(buy[i], charged[i], A(loss[i], N(sell[i])))
        money_ledger.append(money_ledger[-1].plus(value, expense))
    for i, cardinality in enumerate((two, three, four, five, six), 1):
        all_cash = A(*cash[:i+1])
        answer(A(plain, cardinality, all_cash, O(remain, has('now','have','balance')),
                 O(*gain[1:i+1], *loss[1:i+1], *buy[1:i+1])), money_ledger[i])
        answer(A(plain, cardinality, all_cash, total, N(remain)), all_totals[i])
        answer(A(plain, cardinality, N(price), O(remain, total),
                 O(*gain[1:i+1], *loss[1:i+1], *linked[1:i+1], *departed[2:i+2]),
                 N(has('to him/her/them','between them'))), ledger[i])

    # Nested groups and two-rate trips. Both dimensions must have
    # independent cues, or one extra quantity must be explicitly grouped.
    nested = A(story, three, N(more), N(division), N(remain),
               O(A(grouping[1], grouping[2]), A(group[1], group[2]),
                 A(group[2], group[3], N(cash[0]), N(cash[1])),
                 A(temporal[2], temporal[3], rate_known, N(in_or_for[2]))))
    answer(nested, x * y * z)
    two_segments = A(story, four, O(motion, temporal[2]), temporal[2], temporal[4],
                     N(more), N(asks_time), O(speed[1], length[1], group[1]),
                     O(speed[3], length[3], group[3]))
    answer(two_segments, x * y + z * w)
    # Rate-times-duration followed by an allocation or an extra charge.
    # Preserve the original units if the story is about a budget.
    work = A(story, three, rate_known, temporal[2], N(temporal[3]), N(asks_time),
             N(division), O(gain[2], loss[2], has('bonus/extra/fee/tip')))
    answer(work, distance.plus(z, O(loss[2], has('fee'))))

    # Quantities compared directly, including inventories at two locations.
    diff, diff_bad = ar._sum(c, a, b, 1)
    emit(A(story, two, more, N(groups)), ar._abs(c, diff), diff_bad)

    # Equal distribution, with optional whole-group or remainder readout.
    whole = has('full/complete/whole','fit','at most')
    residue = has('remainder/leftover/leftovers','left over','remain/remainder')
    ceil = has('at least','needed/need/needs/required','minimum')
    distribute = A(story, two, N(more), O(division, A(groups, O(whole, ceil, residue))),
                   N(has('difference between')), N(O(*money)))
    quotient, rest, zero, invalid = ar._divide(c, a, b)
    rounded, err = ar._sum(c, quotient, [O(*rest)] + [0] * (ar.N - 1))
    emit(distribute, c.pick(residue, rest, c.pick(ceil, rounded, quotient)),
         zero, invalid, err, A(O(*rest), N(O(whole, residue, ceil))))

    # A rate times a count. Addition and removal can occur either before
    # the group description or after it. Keep signed arithmetic checked.
    ab, ab_bad = ar._product(c, a, b)
    bd, bd_bad = ar._product(c, b, d)
    de, de_bad = ar._product(c, d, e)
    unit_cost = A(price, O(has('at','apiece'), cash[0], cost[0]),
                  O(has('buy/buys/bought/order/orders/ordered'), A(cost[0], question[1])),
                  N(has('change/left')), N(unit), N(asks_time))
    order = O(groups, A(two, unit_cost))
    multiply = A(story, order, N(more), N(distribute), N(division))
    emit(A(multiply, two), ab, ab_bad)

    # E.g. a cash balance followed by a purchase vs. a purchase followed
    # by a payment or a coupon. An explicit operator binds to its own gap.
    coupon = has('discount/coupon/rebate','off')
    balance = O(money[0], A(price, remain, has('have/has/had/starts/started')))
    before = A(O(gain[1], loss[1], balance), N(O(gain[2], loss[2], coupon)),
               O(group[3], balance, has('groups/boxes/bags/packs/rows/sets of')))
    remove = O(loss[2], departed[3], coupon, has('away/broken/missing/gone','are/were lost/sold/removed/eaten'),
               A(remain, N(gain[2]), N(arrived[3]), N(has('more/extra'))))
    change = A(price, has('change'), O(loss[2], money[2]))
    adjust = O(before, remove, gain[2], arrived[3], has('more/extra/plus/another/additional/loose'))
    lhs = c.pick(before, a, c.pick(change, d, ab))
    rhs = c.pick(before, bd, c.pick(change, ab, d))
    subtotal, subtotal_bad = ar._sum(c, lhs, rhs, c.mux(before, O(loss[1],balance), remove))
    emit(A(multiply, three, adjust), subtotal, subtotal_bad, c.mux(before, bd_bad, ab_bad),
         subtotal[-1])
    paired = A(O(group[1], group[2]), O(group[3], group[4]))
    tail = c.pick(paired, de, e)
    running = c.pick(paired, ab, subtotal)
    final, final_bad = ar._sum(c, running, tail, c.mux(paired, loss[2], O(loss[3], departed[4])))
    emit(A(multiply, four, O(paired, A(adjust, O(gain[3], loss[3], arrived[4], departed[4])))), final,
         ab_bad, final_bad, final[-1], c.mux(paired, de_bad, O(subtotal_bad, before)))

    # Unit-price scaling. The money symbol determines which known amount
    # is the price. Require a second quantity in the question.
    ask_first = A(question[0], money[2], has('if/when/given'))
    rate = A(story, three, price, O(question[2], ask_first), N(order), N(more),
             N(remain), has('cost/costs/price','for'))
    price_first = O(money[0], ask_first)
    scaled, scale_bad = ar._product(c, c.pick(price_first, a, b), d)
    scaled_price, fractional, empty, scale_error = ar._divide(c, scaled, c.pick(price_first, b, a))
    emit(rate, scaled_price, scale_bad, empty, scale_error, *fractional)

    # Sum/difference for unambiguous loose items. Leave named transfers
    # and multi-person account queries to the actor ledger.
    loose = A(story, N(groups), N(division), N(more), N(price))
    summed, sum_bad = ar._sum(c, a, b)
    emit(A(loose, two, total, N(loss[1])), summed, sum_bad)
    emit(A(loose, two, remain, loss[1]), diff, diff_bad, diff[-1])

    # Apply a signed percentage factor before dividing by 100. Use the
    # exact integer remainder as decimal digits, without rounding.
    down = O(has('off/discount/discounted/decrease/decreased/reduced/reduce/lower/less',
                 'sale price','mark down','markdown'),
             A(remain, O(*loss, *departed, *post_loss)))
    up = has('increase/increased/tax/tip/markup/more/higher','raise/raised','add/added')
    just_amount = has('how much will i/you save','how much is the discount',
                      'how much is the tax/tip','what is the tax/tip/discount','how much tax/tip',
                      'how much would i/you save','how much do i/you save')
    rate_value = c.pick(pct[1], a, b)
    basis = c.pick(pct[1], b, a)
    adjusted, factor_bad = ar._sum(c, const(100), rate_value, down)
    adjust_pct = A(O(down, up), N(just_amount))
    factor = c.pick(adjust_pct, adjusted, rate_value)
    amount, amount_bad = ar._product(c, basis, factor)
    price_result, pennies, _, _ = ar._divide(c, amount, const(100))
    known_percent = A(ordinary, two, O(pct[1], pct[2]), N(pct[0]),
                      N(has('is what percent/percentage')),
                      O(query, start('increase/decrease/reduce/add'), has('of/off')),
                      O(down, up, has('of'), O(*loss), O(*gain)), N(A(up, down)),
                      N(fraction_word), N(has('-')))
    original_price = has('original price/cost/amount/value/number','before the discount/tax',
                         'before tax','originally')
    reverse_price = A(known_percent, original_price, adjust_pct)
    monetary(reverse_price, Q(basis) * Q(10000) / Q(factor))
    percent_pair = A(known_percent, total, has('than'), O(up, down))
    monetary(percent_pair, Q(basis) * (Q(100) + Q(factor)))
    percent_ok = A(known_percent, N(reverse_price), N(percent_pair), N(amount_bad),
                   N(A(adjust_pct, O(factor_bad, adjusted[-1]))))
    emit(percent_ok, price_result)
    # For the inverse question divide part by whole. Restrict to an exact
    # integral percentage, since an arbitrary repeating fraction is possible.
    relative = A(pct[0], has('from'), has('to'), O(down, up))
    reverse = A(ordinary, two, O(query, has('what is/was the percent/percentage')),
                O(pct[0], A(pct[1], has('is what percent/percentage'))),
                O(has('of'), relative))
    basis_first = A(pct[0], O(relative, of[0]))
    part = c.pick(relative, ar._abs(c, diff), c.pick(basis_first, b, a))
    numerator, num_bad = ar._product(c, part, const(100))
    ratio, remainder, no_basis, ratio_bad = ar._divide(c, numerator, c.pick(basis_first, a, b))
    emit(reverse, ratio, no_basis, ratio_bad, num_bad, *remainder)

    # A list price followed by a discount and tax. Compose rational
    # factors first to avoid rounding the intermediate discounted price.
    consecutive = A(ordinary, three, query, pct[2], pct[3], N(pct[1]),
                    O(A(reduction[2], surcharge[3]), A(surcharge[2], reduction[3])),
                    N(just_amount), N(has('before')))
    first, first_bad = ar._sum(c, const(100), b, reduction[2])
    second, second_bad = ar._sum(c, const(100), d, reduction[3])
    first_price, bad_first = ar._product(c, a, first)
    adjusted_price, bad_second = ar._product(c, first_price, second)
    in_cents, subcent, _, _ = ar._divide(c, adjusted_price, const(100))
    combined = A(consecutive, N(O(first_bad, second_bad, first[-1], second[-1],
                                   bad_first, bad_second, *subcent)))
    combined_price, cents, _, _ = ar._divide(c, in_cents, const(100))
    emit(combined, combined_price)
    pennies = c.pick(combined, cents, pennies)
    # Several shares can be taken from the same original quantity, or
    # the second share can be taken from the remaining balance.
    sequential = has('of the rest','of the remainder','of what','of the remaining')
    used = A(ordinary, query, three, pct[2], pct[3], N(pct[1]), remain,
             O(loss[1], loss[2]), N(consecutive))
    surviving = (Q(100) - y) * (Q(100) - z)
    monetary(used, (x * surviving / Q(100)).pick(sequential, x * (Q(100) - y - z)))
    # Subset sold at a quoted rate, or a discount on a grouped purchase.
    monetized = A(ordinary, query, three, pct[2], N(pct[1]), N(pct[3]),
                  O(cash[2], group[3]), O(*sell), revenue)
    monetary(monetized, x * y * z)
    receipt_pct = A(ordinary, query, three, pct[3], N(pct[1]), N(pct[2]),
                    O(cash[0], cash[1]), O(group[1], group[2]), c.xor(down, up))
    monetary(receipt_pct, x * y * Q(100).plus(z, down))
    simple_pct = A(ordinary, query, three, O(pct[1], pct[2]), N(pct[3]),
                   N(monetized), N(cash[2]), O(loss[2], gain[2]))
    monetary(simple_pct, (Q(basis) * Q(factor)).plus(z * Q(100), loss[2]))

    # Keep witnessed strong hypotheses separate from low-confidence
    # fallbacks. Older decimal hypotheses must not leak fractional digits
    # into a new integer solution.
    at6,dec6=len(selections),len(decimal_selections)
    alternatives=[]
    def rescue(test,amount):
        alternatives.append((A(test,N(amount.bad)),amount.bits))
    proposals=[]
    def propose(test,amount):
        proposals.append((A(test,N(amount.bad)),amount.bits))
    import shares6,rates6,compose6,factors,partitions,accounts,netstory,binding,implicit,conservation
    for module in (conservation,partitions,factors,accounts,netstory,shares6,compose6,rates6,binding,implicit,story6):
        module.extend(locals())
    winners=O(*(x for x,_ in selections[at6:]))
    strong6=O(winners,*(x for x,_ in decimal_selections[dec6:]))
    selections[:]=selections[at6:]+proposals+selections[:at6]
    decimal_selections[:]=decimal_selections[dec6:]+[(A(ok,N(winners)),v) for ok,v in decimal_selections[:dec6]]
    percent_ok=A(percent_ok,N(winners))
    combined=A(combined,N(winners))
    semantic_math.backup(locals(),relations)
    equations.fallback(locals())
    # The previous turn alone provides an antecedent. Non-numeric replies
    # clear it, so a remote quantity cannot become an implicit operand.
    ref = has('it/that/result/answer/this')
    follow_pct = A(prev[-1], ordinary, ref, one, pct[1], O(has('of'), c.xor(up, down)))
    monetary(follow_pct, Q(prev[:-1]) * Q(factor))
    follow = A(prev[-1], N(overflow), N(percentage), N(numeric_separator),
               N(has('negative','/','*','+','-','=')), N(s.count[10]))
    subtract = has('subtract/minus')
    augment = has('add/plus')
    times = has('times/multiply/multiplied')
    divide = has('divide/divided')
    short = O(ref, start('add/subtract/plus/minus/times/multiply/divide',
                         'now/then/and add/subtract/plus/minus/times/multiply/divide'))
    clean = A(follow, one, short, O(ref, N(s.count[3])),
              N(c.ge(2, subtract, augment, times, divide)),
              N(has('list','reminder','calendar','story','sentence','words','subtract it/that from')))
    nxt, nexterr = ar._sum(c, prev[:-1], a, subtract)
    emit(A(clean, O(subtract, augment)), nxt, nexterr)
    double = has('double/doubled/triple/tripled')
    factor = c.pick(one, a, c.pick(has('triple/tripled'), const(3), const(2)))
    nxt, nexterr = ar._product(c, prev[:-1], factor)
    emit(O(A(clean, times), A(follow, ref, N(count[0]), double)), nxt, nexterr)
    nxt, rem, zero, nexterr = ar._divide(c, prev[:-1], c.pick(one, a, const(2)))
    emit(O(A(clean, divide), A(follow, ref, N(count[0]), has('half/halve'))),
         nxt, zero, nexterr, *rem)
    any6=O(*(x for x,_ in decimal_selections+selections))
    selections.extend(alternatives)
    import arbiter7
    choices7,proofs7,journal7,save_history8=arbiter7.extend(locals())
    active7=O(*(fire for fire,_,_ in choices7))
    fixed7=O(*(fire for fire,_,scaled in choices7 if scaled))
    # The old candidate gates remain observable even when a stronger
    # parse is available. Suppress their cents on an integer override.
    decimal_selections[:0]=[(ok,v) for ok,v,scaled in choices7 if scaled]
    selections[:0]=[(ok,v) for ok,v,scaled in choices7 if not scaled]
    percent_ok=A(percent_ok,N(active7))
    combined=A(combined,N(active7))

    # Select a decimal derivation before the single fixed-point readout.
    # This keeps all currency calculations exact to hundredths.
    fixed = const(0)
    derivations=c.computations
    del c.computations
    for test, value in reversed(decimal_selections):
        fixed = c.pick(test, value, fixed)
    fixed_valid = O(*(test for test, _ in decimal_selections))
    fixed_valid=A(fixed_valid,O(N(active7),fixed7))
    fixed_integer, fixed_cents, _, _ = ar._divide(c, fixed, const(100))
    result = const(0)
    for test, value in reversed(selections):
        result = c.pick(test, value, result)
    result = c.pick(fixed_valid, fixed_integer, result)
    pennies = c.pick(fixed_valid, fixed_cents, pennies)
    valid = O(fixed_valid, *(test for test, _ in selections))
    digits = decimal(c, t, ar._abs(c, result), result[-1])
    fraction = A(O(percent_ok, combined, fixed_valid), O(*pennies))
    high, low, _, _ = ar._divide(c, pennies, const(10))
    def digit(v):
        return c.select([(c.match(v, i), t.code('##' + str(i))) for i in range(10)])
    fire = g.act(valid, digits, g.either(fraction, [t.code('##.'), digit(high)]),
                 g.either(A(fraction, O(*low)), digit(low)))
    c.computations=derivations
    decimals={(ok,id(v)) for ok,v in decimal_selections}
    pending=fire
    for test,v in decimal_selections+selections:
        is_decimal=(test,id(v)) in decimals
        handler=proofs7.get((test,id(v)))
        if is_decimal:test=A(test,fixed_valid)
        winner=A(pending,test)
        if handler is None:ar.project(c,winner,v)
        else:handler(winner)
        pending=A(pending,N(test))
    ar.line(c,A(fire,fixed_valid),'Fixed-point amount in hundredths',fixed)
    del c.computations
    scalar_ok = A(expr, N(bad), N(comparison), N(valid), O(*count), N(g.previous))
    if expression is not None:
        entered, extra = expression
        scalar = c.pick(entered, extra, scalar)
        scalar_ok = O(scalar_ok, entered)
    answer8=c.pick(fire,result,scalar)
    valid8=O(A(fire,N(fraction)),scalar_ok)
    save_history8(valid8,answer8)
    c.write(prev,answer8+[valid8])

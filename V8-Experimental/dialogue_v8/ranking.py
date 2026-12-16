"""Compile ordinal language, precedence constraints and exact subset propagation."""
import graph
import arithmetic as ar
from bindings import option


ORDINAL = 'first second third fourth fifth sixth seventh eighth'.split()
COUNT = len(ORDINAL)


def propagate(c, live, allowed, before, adjacent):
    """For each possible prefix, intersect forward and backward reachability.

    All paths share the same subset lattice. A directed immediate constraint
    crossing a cut forces its unplaced endpoint to be the next transition.
    The compiler only sees slot numbers. The wires encode actual constraints.
    """
    A, O, N = c.all, c.any, c.inv
    n = len(live)
    masks = range(1 << n)
    slots = range(n)
    transitions = [[] for _ in masks]
    incoming = [[] for _ in masks]
    forward = [1]
    for mask in masks:
        if mask:
            forward.append(O(*incoming[mask]))
        past = [i for i in slots if mask & (1 << i)]
        rest = [i for i in slots if not mask & (1 << i)]
        forced = {j: O(*(adjacent[i][j] for i in past)) for j in rest}
        for i in rest:
            dest = mask | (1 << i)
            ok = A(live[i], allowed[i][len(past)],
                   *(N(before[j][i]) for j in rest),
                   *(N(forced[j]) for j in rest if j != i))
            transitions[mask].append((i, dest, ok))
            incoming[dest].append(A(forward[mask], ok))
    backward = [0] * len(masks)
    evidence = [[[] for _ in slots] for _ in slots]
    for mask in reversed(masks):
        terminal = A(*(v if mask & (1 << i) else N(v) for i, v in enumerate(live)))
        nexts = []
        for i, dest, ok in transitions[mask]:
            tail = A(ok, backward[dest])
            nexts.append(tail)
            evidence[i][mask.bit_count()].append(A(forward[mask], tail))
        backward[mask] = O(terminal, *nexts)
    return backward[0], [[O(*cell) for cell in row] for row in evidence]


def add(c, t, s, g):
    A, O, N = c.all, c.any, c.inv
    n = COUNT
    slots = range(n)
    with c.phase('read'):
        def was(x):
            return ar._delay(c, x)
        def sticky(x):
            return ar._sticky(c, x)
        def write(r, on, x):
            ar._write(c, r, on, x)
        def lex(text):
            return t.is_(*text.split())
        def ahead(text):
            return graph.lex(c, t, t.nextid, text.split())

        # In each clause a lexical focus is shared across coordinated verbs.
        # A parenthesized label switches from constraint writes to readout.
        labels = 'abcdefgh'
        marker = A(was(t.is_('(')), t.is_(*labels), ahead(')'))
        option_mode = sticky(marker)
        label = c.reg(n)
        write(label, marker, [t.is_(ch) for ch in labels])
        stop = O(t.end, t.is_('.', '?', '!', ';', ':', '('))
        sep = O(stop, t.is_(',', 'and', 'but', 'while', 'whereas'))
        wh = lex('who what which where whose how')
        aux = lex('is was does did will can could')
        start = O(t.first, was(stop))
        question = c.bit()
        ask = O(wh, A(start, aux))
        c.set(question, A(N(stop), O(ask, question)))
        query = O(question, t.is_('?'))
        fact = A(N(option_mode), N(query), N(marker))
        neg = c.bit()
        c.set(neg, A(N(sep), O(neg, lex('not never neither cannot isn wasn didn'))))

        # Rank zero denotes earliest, leftmost, tallest, oldest, fastest or
        # most expensive. Inverse adjectives count from the opposite end.
        cost = lex('expensive costly valuable popular')
        earlier = O(lex('before precedes preceded ahead above over beats beat outranks older taller higher faster quicker earlier heavier larger bigger stronger greater pricier costlier longer closer'),
                    A(t.is_('left'), ahead('of than')), A(cost, was(t.is_('more')), ahead('than')),
                    s.event('costs/cost more'), s.event('higher price'))
        later = O(lex('after follows followed behind below beneath under younger shorter lower slower later lighter smaller weaker cheaper farther further'),
                  A(t.is_('right'), ahead('of than')), A(cost, was(t.is_('less')), ahead('than')),
                  s.event('costs/cost less'), s.event('lower price'))
        relation = O(earlier, later)
        only_one = lex('immediately directly just exactly')
        tight = c.bit()
        c.set(tight, A(N(sep), N(relation), O(tight, only_one, s.event('right before/after'))))
        direct = O(tight, s.event('right before/after'))
        end_side = A(N(ahead('of than')), O(s.event('on the left/right'), s.event('on left/right')))
        first = O(A(end_side, t.is_('left')), lex('leftmost earliest oldest tallest highest fastest quickest heaviest largest biggest strongest priciest costliest longest topmost top winner won wins'),
                  A(cost, was(t.is_('most'))), s.event('far left'), s.event('furthest/farthest left'))
        last = O(A(end_side, t.is_('right')), lex('last rightmost latest youngest shortest lowest slowest lightest smallest weakest cheapest bottommost bottom'),
                 A(cost, was(t.is_('least'))), s.event('far right'), s.event('furthest/farthest right'))
        dirs = O(s.event('from the right/end/back/bottom'), s.event('from right/end/back/bottom'))
        ords = [O(t.is_(w), A(t.number, c.match(t.value, i + 1),
                                 O(ahead('st nd rd th'), graph.lex(c, t, s.history[0], 'position slot place number rank'.split()))))
                for i, w in enumerate(ORDINAL)]
        ords.append(lex('middle center centre'))
        ordered = O(*ords)
        order = c.reg(n+1)
        reverse = c.bit()
        has_rank = O(*order)
        extreme = O(first, last)
        for i, reg in enumerate(order):
            c.set(reg, A(N(sep), O(ords[i], A(N(ordered), O(reg, A(extreme, N(has_rank)) if not i else 0)))))
        c.set(reverse, A(N(sep), O(reverse, last, dirs)))

        # Bind names as opaque pointers, including labels A through H. An
        # article before a noun does not occupy its own participant slot.
        article = A(t.is_('a'), t.nextword,
                    N(ahead('is was has sits stands comes came finished finishes arrived goes costs cost precedes follows before after to and or than ranks placed took won')))
        omit = lex('the an of on at in to by for from than with and or but while whereas that also as next somewhere from directly immediately right left just exactly far farthest furthest more less most least very much slightly aint not no neither nor never cannot isn wasn didn t s is are was were be been being does did do can could will would should must has had have went go goes comes came come finish finishes finished ends ended arrive arrives arrived occupies takes took stands stood sits sat placed places positioned located ranked ranks rank runs ran costs cost sold priced price position place slot number st nd rd th who what which how whose where these following statements statement true false options choices')
        suffix = A(graph.lex(c, t, s.history[0], graph.COLORS),
                   lex('book box car ball bag cup pen marker pencil block cube flag hat shirt chair house object item bottle'))
        content = A(t.word, N(O(article, omit, ordered, extreme, relation, cost, marker, suffix)))
        focus = c.reg(16)
        anchored = O(*focus)
        pending, backward, immediate = c.reg(3)
        source = c.reg(16)
        open_edge = A(fact, anchored, relation)
        close_edge = A(fact, pending, content)
        c.set(pending, O(open_edge, A(pending, N(sep), N(content))))
        write(source, open_edge, focus)
        write(backward, open_edge, c.xor(later, neg))
        write(immediate, open_edge, A(direct, N(neg)))
        # Preserve focus when the next clause omits a repeated subject.
        clear = O(stop, marker, wh)
        c.set(focus, c.pick(clear, [0]*16, c.pick(content, t.id, focus)))

        # Lists can name an item absent from all later clues. Collect
        # comma-separated names but exclude endings of predicate clauses.
        pred = c.bit()
        c.set(pred, A(N(sep), O(pred, relation, ordered, extreme, aux, close_edge, lex('in on at from of are were'))))
        series = c.bit()
        comma = A(fact, t.is_(','), anchored, N(pred), N(has_rank), N(pending))
        c.set(series, A(N(stop), O(series, comma)))
        conjunction = was(t.is_('and'))
        end_list = A(fact, content, series, O(conjunction, was(A(O(article, lex('the an')), conjunction))))
        absolute = A(fact, sep, has_rank, anchored)
        bind = O(open_edge, close_edge, absolute, comma, end_list)
        key = c.pick(O(close_edge, end_list), t.id, focus)
        keys = [c.reg(16) for _ in slots]
        live = [O(*row) for row in keys]
        def address(x):
            return [A(used, c.same(row, x)) for used, row in zip(live, keys)]
        known = address(key)
        dest = c.pick(O(*known), known, graph.first(c, [N(v) for v in live]))
        overflow = sticky(A(bind, N(O(*dest))))
        for i, row in enumerate(keys):
            write(row, A(bind, dest[i]), key)

        src = address(source)
        before = [c.reg(n) for _ in slots]
        adjacent = [c.reg(n) for _ in slots]
        for i in slots:
            for j in slots:
                link = A(close_edge, c.mux(backward, A(src[j], dest[i]), A(src[i], dest[j])))
                c.set(before[i][j], O(before[i][j], link))
                c.set(adjacent[i][j], O(adjacent[i][j], A(link, immediate)))

        # Store forbidden distances from either endpoint independently.
        exclusions = [[c.reg(n) for _ in slots] for side in range(2)]
        middle = [c.reg(2) for _ in slots]
        for i, (yes, no) in enumerate(middle):
            take = A(absolute, dest[i], order[n])
            c.set(yes, O(yes, A(take, N(neg))))
            c.set(no, O(no, A(take, neg)))
        for side, rows in enumerate(exclusions):
            for i, row in enumerate(rows):
                take = A(absolute, dest[i], N(order[n]), reverse if side else N(reverse))
                for j, v in enumerate(row):
                    c.set(v, O(v, A(take, c.eq(neg, order[j]))))
        evidence = sticky(O(close_edge, absolute))
        # Keep the queried name and rank separately. Plain noun choices
        # inherit the question rank. Ordinal options carry their own rank.
        qname, qorder = c.reg(n), c.reg(n+1)
        qrev, qneg = c.reg(2)
        match = address(t.id)
        take_name = A(question, N(option_mode), O(*match))
        write(qname, take_name, match)
        take_rank = A(query, N(option_mode), sep, has_rank)
        write(qorder, take_rank, order)
        write(qrev, take_rank, reverse)
        write(qneg, take_rank, neg)
        choices = []
        for flag in label:
            name, rank = c.reg(n), c.reg(n+1)
            rev, negative = c.reg(2)
            write(name, A(flag, N(marker), O(*match)), match)
            take = A(flag, sep, has_rank)
            write(rank, take, order)
            write(rev, take, reverse)
            write(negative, take, neg)
            choices.append((name, rank, rev, negative))

    sizes = [A(live[i], N(live[i+1]) if i+1<n else 1) for i in slots]
    def reflect(row):
        return [O(*(A(sizes[k], row[k-j]) for k in range(j, n))) for j in slots]
    center = [sizes[2*i] if 2*i < n else 0 for i in slots]
    allowed = [[N(O(a, b, A(yes, N(mid)), A(no, mid))) for a, b, mid in zip(left, reflect(right), center)]
               for left, right, (yes, no) in zip(*exclusions, middle)]
    valid, possible = propagate(c, live, allowed, before, adjacent)
    active = A(evidence, valid, live[1], N(overflow))
    forced = [[A(cell, N(c.ge(2, *row))) for cell in row] for row in possible]
    def position(rank, rev):
        return c.pick(rank[n], center, c.pick(rev, reflect(rank), rank[:n]))
    def lookup(row, addr):
        return O(*(A(x, y) for x, y in zip(row, addr)))
    question_rank = position(qorder, qrev)
    def check(name, rank, negative):
        certain = O(*(A(who, lookup(row, rank)) for who, row in zip(name, forced)))
        maybe = O(*(A(who, lookup(row, rank)) for who, row in zip(name, possible)))
        return A(O(*name), O(*rank), c.mux(negative, N(maybe), certain))
    hits = []
    for name, rank, rev, neg in choices:
        own = O(*rank)
        target = c.pick(own, position(rank, rev), question_rank)
        subject = c.pick(O(*name), name, qname)
        hits.append(check(subject, target, c.mux(own, neg, qneg)))
    picked = c.select([(hit, t.code(ch)) for hit, ch in zip(hits, labels)])
    prior=g.previous
    g.act(A(active, option_mode, O(*hits), N(c.ge(2, *hits))), option(c, t, picked))
    scope = A(active, N(option_mode), N(s.has('how many/much', 'how far', 'how long')))
    direct = [lookup(row, question_rank) for row in forced]
    g.act(A(scope, O(*direct), N(O(*qname))), c.select(zip(direct, keys)))
    yes = check(qname, question_rank, qneg)
    no = check(qname, question_rank, N(qneg))
    g.act(A(scope, O(yes, no)), c.pick(yes, t.code('yes'), t.code('no')))
    g.act(A(scope, O(*qorder)), t.code('unknown'))
    ranks = [lookup(row, qname) for row in zip(*forced)]
    g.act(A(scope, O(*ranks), N(O(*qorder)), s.has('place/position/rank', 'where did')),
          c.select([(hit, t.code(word)) for hit, word in zip(ranks, ORDINAL)]))
    import witness
    solved=A(N(prior),g.previous)
    for j,row in enumerate(zip(*forced)):
        witness.line(c,A(solved,O(*row)),'Forced position',str(j+1),'→',c.select(zip(row,keys)))

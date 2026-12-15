"""Standalone development checks for the constructed clock gates."""
from pathlib import Path
import sys

sys.path.insert(1, str(Path(__file__).resolve().parents[1]))
import conversation
import clockmath
from circuits import Circuit, Token
from engine import Network
from chat_engine import _render


def build():
    c = Circuit()
    t = Token(c)
    with c.phase('read'):
        s = conversation.scan(c, t)
    before = c.params()
    with c.phase('last'):
        g = conversation.Grammar(c, t)
        clockmath.add(c, t, s, g)
        outputs = {str(i): word for i, word in enumerate(g.compile())}
    print('Clock parameters including readout', c.params() - before)
    return Network(c.pack(t, outputs, ticks=2))


def main():
    net = build()
    checks = 0
    def check(text, expected):
        nonlocal checks
        checks += 1
        vals, words = net.raw(text)
        got = _render([words[v] for v in vals.values() if v])
        assert expected == got, (text, expected, got)

    for day, name in enumerate(clockmath.DAYS):
        for n in (0, 1, 2, 6, 7, 24, 56, 99991):
            for direction, label in ((1, 'after'), (-1, 'before')):
                check(f'What weekday is {n} days {label} {name}?',
                      clockmath.DAYS[(day + n * direction) % 7].title())
    check('How many days from Friday until Tuesday?', '4 days')
    check('How many days until Tuesday if today is Friday?', '4 days')
    check('If today is Wednesday what day will it be tomorrow?', 'Thursday')
    check('Yesterday was Monday. What day is today?', 'Tuesday')
    check('If yesterday was Saturday, what day will it be tomorrow?', 'Monday')
    check('If today is Tuesday, what day was the day before yesterday?', 'Sunday')
    check('What day is two weeks and six days after Saturday?', 'Friday')
    check('What day is 4294967295 days after Thursday?', clockmath.DAYS[(3+4294967295)%7].title())
    check('What time is 129 minutes after 11:42 pm?', '1:51 am')
    check('A class begins at 9:34 am and lasts 2 hours and 43 minutes. When will it end?', '12:17 pm')
    check('What time is ten minutes before midnight?', '11:50 pm')
    check('What time is 15 minutes before 00:05?', '23:50')
    check('What time is 5 hours after 08:45?', '13:45')
    check('The film ended at 6 pm and lasted 91 minutes. When did it start?', '4:29 pm')
    check('How long is it from 9:20 pm until 1:05 am?', '3 hours 45 minutes')
    check('How many minutes between 08:52 and 12:07?', '195 minutes')
    check('How many minutes are in two hours and twenty three minutes?', '143 minutes')
    check('How many hours in 152 minutes?', '2 hours 32 minutes')
    check('How many minutes in one week, 2 days and 3 hours?', '13140 minutes')
    check('How many hours are in 3 days?', '72 hours')
    for h in range(24):
        left = h*60+21
        for n in (1, 39, 80, 1550):
            hour, minute = divmod((left + n) % 1440, 60)
            check(f'What time is {n} minutes after {h%12 or 12}:21 {"am" if h < 12 else "pm"}?',
                  f'{hour%12 or 12}:{minute:02d} {"am" if hour < 12 else "pm"}')
    for text in ('How much do tickets cost at 10:10?', 'What did she say on Monday?',
                 'How many minutes in 2.5 hours?', 'How long is the bridge?',
                 'What time is it?', 'How many pies did I sell in 3 hours?',
                 'How many hours are left if we work 2 hours?', 'How many minutes in 2 years?',
                 'How many hours do 3 artists work in 2 days?',
                 'Which shifts last 2 days and begin on Monday?',
                 'How many hours per day should I work?', 'What time is five minutes after 50:99?'):
        check(text, '')
    print('Passed', checks)


if __name__ == '__main__':
    main()


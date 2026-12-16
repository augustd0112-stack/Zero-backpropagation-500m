"""Repeat the compact development check. Run from the extracted folder."""
import copy
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal, InvalidOperation
from fractions import Fraction
import importlib
import json

from v5_engine import Dialogue
from v7_freeze import OUT, verify

GROUPS = ('scope7 affine7 chart7 math conservation story6 rates6 shares6 '
          'accounts partitions timeline7 finance7 rational7').split()


def main():
    verify()
    net = Dialogue('models/v7-small.npz')

    def success(row):
        d = copy.copy(net)
        d.reset()
        prompt, key = row[-2:]
        reply = d.reply(prompt)
        try:
            return Fraction(Decimal(reply)) == Fraction(str(key))
        except (ValueError, InvalidOperation, ZeroDivisionError):
            return key == '' and not reply.isdigit()

    with (OUT/'PROTOTYPES.json').open(encoding='utf8') as fp:
        expected = json.load(fp)[-1]
    assert net.meta['parameters'] == expected['parameters']
    counts = {}
    with ThreadPoolExecutor(4) as pool:
        for group in GROUPS:
            module = importlib.import_module('dialogue_v7.dev_' + group)
            generator = getattr(module,'examples',getattr(module,'cases',None))
            rows = list(generator(1)) if callable(generator) else generator
            counts[group] = [sum(pool.map(success,rows)), len(rows)]
            print(group,*counts[group],flush=True)
    if counts != expected['groups']:
        raise ValueError('Compact development counts differ from the archive.')


if __name__ == '__main__':
    main()


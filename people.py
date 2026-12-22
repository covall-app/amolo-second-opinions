#!/usr/bin/env python3
# One fair test for every answer in this folder (made-up people only, never anyone real).
#   python3 people.py                      the rule as it is today (rule/notice_week.py)
#   python3 people.py path/to/changed.py   your changed copy of rule/notice_week.py
# Prints what today's rule does and what yours does, side by side, with the pass marks. About half a minute.
import sys, os, random, importlib.util, datetime as dt
from multiprocessing import get_context
HERE = os.path.dirname(os.path.abspath(__file__))
NOW = os.path.join(HERE, 'rule', 'notice_week.py')
START, N = dt.date(2025, 1, 6), 250
BIG = dict(steps=.72, sleep=.80, resting=1.08, hrv=.80)          # four things change a lot
SMALL = dict(steps=.75, sleep=.80)                               # only steps and sleep
GENTLE = dict(steps=.80, sleep=.87, resting=1.05, hrv=.86)       # four things, more gently
CRASH = dict(steps=.75, sleep=.80, resting=1.07, hrv=.82)        # a separate three-week crash, on top
PATCH = dict(steps=.78, sleep=.85, resting=1.06, hrv=.84)        # a three-week rough patch in an ordinary life
ILL = dict(steps=.60, sleep=.85, resting=1.10, hrv=.75)         # a long illness, then well again
SLIDE = dict(steps=.75, sleep=.80, resting=1.08, hrv=.80)        # where a slow slide ends up

def load(path):
    spec = importlib.util.spec_from_file_location('rule_' + str(abs(hash(path))), path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

def person(nw, seed, weeks, spells=(), slide=None):
    """Every day drawn on its own: five body numbers, the phone's late nights, and two things done in Amolo.
    spells: (first week, week after the last, {thing: times}); slide: (first week, weeks it takes, {thing: times at the end})."""
    r = random.Random(seed); days = [START + dt.timedelta(days=i) for i in range(weeks * 7)]
    body = [('steps', -1, r.uniform(6000, 11000), .25), ('sleep', -1, r.uniform(370, 470), .12), ('resting', 1, r.uniform(54, 70), .045),
            ('hrv', -1, r.uniform(32, 65), .16), ('daylight', -1, r.uniform(25, 70), .45)]
    def times(name, w):
        k = 1.0
        for a, b, m in spells:
            if a <= w < b: k *= m.get(name, 1)
        if slide:
            a, n, m = slide; k *= 1 + (m.get(name, 1) - 1) * min(1, max(0, (w - a + 1) / n))
        return k
    out = []
    for name, side, mean, noise in body:
        out.append(nw.Signal(name, 'body', side, {d: max(.1, r.gauss(mean * times(name, i // 7 + 1), mean * noise)) for i, d in enumerate(days)}))
    p = r.uniform(.05, .25); out.append(nw.Signal('nights', 'nights', 1, {d: float(r.random() < p) for d in days}))
    opened = {d for d in days if r.random() < .85}
    for name in ('rough', 'reach'):
        q = r.uniform(.05, .20); out.append(nw.Signal(name, 'count', 1, {d: float(r.random() < q) for d in days if d in opened}, opened))
    return out

def told(job):
    path, seed, weeks, spells, slide = job; nw = _R.setdefault(path, None) or _R.__setitem__(path, load(path)) or _R[path]
    return [i + 1 for i, (w, _, u, n) in enumerate(nw.decide(person(nw, seed, weeks, spells, slide), START, START + dt.timedelta(days=weeks * 7 - 1))) if n]
_R = {}

def main():
    mine = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else None; rules = [os.path.abspath(NOW)] + ([mine] if mine else [])
    with get_context('spawn').Pool(min(6, os.cpu_count() or 1)) as pool:
        def share(path, weeks, a, b, spells=(), slide=None):
            return 100 * sum(any(a <= w < b for w in q) for q in pool.map(told, [(path, s, weeks, spells, slide) for s in range(N)], chunksize=21)) / N
        def each(path): return sum(map(len, pool.map(told, [(path, s, 26, (), None) for s in range(N)], chunksize=21))) / N
        rows = []
        def row(name, f, mark=None):
            v = [f(p) for p in rules]; good = None if mark is None else mark(v[-1], v[0]); rows.append((name, v, good))
            print(f"  {name:66}" + ''.join(f"{x:9.1f}" for x in v) + ('' if good is None else '   pass' if good else '   FAIL'))
        print(f"  {'':66}{'today':>9}" + (f"{'yours':>9}" if mine else ''))
        print('Told twice: told again in the 13 weeks after the baseline follows (% of people)')
        for c in (6, 17):
            chance = {p: share(p, c + 20, c + 8, c + 21) for p in rules}
            row(f'nothing changed at all, weeks {c + 8} to {c + 20} (chance alone)', lambda p: chance[p])
            for what, m in (('four things a lot', BIG), ('only steps and sleep', SMALL), ('four things gently', GENTLE)):
                row(f'changed for good in week {c}: {what}', lambda p: share(p, c + 20, c + 8, c + 21, ((c, 999, m),)), lambda y, t: y <= chance[rules[-1]] + 10)
        print('Gone quiet: a separate three-week crash after a lasting change, told (% of people)')
        for c, w in ((6, 18), (6, 22), (17, 29), (17, 33)):
            row(f'changed for good in week {c}, a new crash in week {w}', lambda p: share(p, w + 2, w, w + 3, ((c, 999, BIG), (w, w + 3, CRASH))), lambda y, t: y >= 70)
        print('Nothing else worse')
        row('the lasting change itself told, week 6 (%)', lambda p: share(p, 8, 6, 9, ((6, 999, BIG),)), lambda y, t: y >= t - 3)
        for w in (6, 14, 22): row(f'an ordinary three-week rough patch told, week {w} (%)', lambda p: share(p, w + 2, w, w + 3, ((w, w + 3, PATCH),)), lambda y, t: y >= t - 3)
        for gap in (2, 4):
            b = 17 + gap; row(f'a rough patch, {gap} ordinary weeks, then another: second told (%)', lambda p: share(p, b + 2, b, b + 3, ((14, 17, PATCH), (b, b + 3, PATCH))), lambda y, t: y >= t - 3)
        row('ill for 8 weeks, 2 weeks well, then a rough patch: told (%)', lambda p: share(p, 22, 20, 23, ((10, 18, ILL), (20, 23, PATCH))), lambda y, t: y >= 70)
        for a, n in ((5, 12), (13, 12), (9, 16)): row(f'a slow slide told, from week {a} over {n} weeks (%)', lambda p: share(p, a + n + 3, a, 99, (), (a, n, SLIDE)), lambda y, t: y >= t - 3)
        row('steady people: told for nothing in 26 weeks (each)', each, lambda y, t: y <= t + .05)
        marks = [g for *_, g in rows if g is not None]; print(f"{sum(marks)} of {len(marks)} pass")
if __name__ == '__main__': main()

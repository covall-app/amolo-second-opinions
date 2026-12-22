# Grok Bot's answer with one thing added by Claude, 22 Dec 2026. The leading candidate. NOT in the app.
# Added: after settling, if three quarters of what had dropped is back near the old life in one of the next four weeks, the old life comes back. A thing it can't read that week doesn't settle.
#   python3 people.py 1_lasting_change/comes_back.py
import datetime as dt, statistics

ANCHOR = dt.date(2024, 7, 22)          # a Monday: every week, for every thing, runs Monday to Sunday
BLOCK, WEEK_LEAST, AGREE = 4, 4, 2     # refresh every 4 weeks; a week needs 4 held days; 2 things together
SLIDE_WEEKS = 12                       # the slow slide: against where the line was 12 weeks ago
MAX_WAIT = 8                           # under for 8 weeks running: they've settled there (told once already); the line follows
SHARE, WOBBLE = 0.05, 2.5              # the band: the bigger of 5% and 2.5 of its own wobble (the lab: 1.5 and 2 told steady people too often)
COUNT_LEAST = 2                        # the counts' band: at least 2 more taps (or 1.5 of their wobble, if bigger)
NIGHTS_LEAST = 1 / 7                   # phone after midnight: at least one more night in the week
CLOCK_IN = False                       # the lab, on his days: the sleep clock was behind most notices (bedtimes move by hours week to week); a reading on Here's you, not part of the decision
CLOCK_GAP = 0.75                       # the sleep clock: 45 minutes either way (rule 150)

def week_of(d):
    """The Monday that starts d's week."""
    return ANCHOR + dt.timedelta(days=7 * ((d - ANCHOR).days // 7))

class Signal:
    """One thing read. kind: 'body' (an average, a share band), 'nights' (an average of 0/1, one night's band), 'count' (a weekly
    sum over the days Amolo was used, whole taps), 'clock' (hours, either way). side: +1 when higher is harder, -1 when lower is."""
    def __init__(self, name, kind, side, days, opened=None):
        self.name, self.kind, self.side, self.days, self.opened = name, kind, side, days, opened

    def week(self, start):
        ds = [start + dt.timedelta(days=i) for i in range(7)]
        if self.kind == 'count':
            used = [d for d in ds if d in self.opened]
            if not used: return None        # ⛔ a week with no use is couldn't tell, never "less"
            return float(sum(self.days.get(d, 0) for d in used))
        v = [self.days[d] for d in ds if d in self.days]
        if len(v) < WEEK_LEAST: return None
        return statistics.median(v) if self.kind == 'clock' else sum(v) / len(v)        # the clock: the week's middle night (one odd night can't move it)

def steps(sig, weeks):
    """The signal over the grid, one week at a time: yields (value, baseline before it, under?, waited, told) and takes (hit, settle)."""
    held, base, since, devs, waited, bases, first4, told, was = [], None, 0, [], 0, [], [], False, None
    for w in weeks:
        v = sig.week(w); under = None; band = 0
        if base is not None and v is not None:
            dev = abs(v - base)
            known = devs if len(devs) >= BLOCK else first4 + devs        # rule 219: the first four weeks' own wobble, until four ordinary weeks are known
            if sig.kind == 'body':
                band = max(SHARE, WOBBLE * (statistics.median(known) if known else 0)) * abs(base)
            elif sig.kind == 'nights':
                band = max(NIGHTS_LEAST, WOBBLE * (statistics.median(known) if known else 0))
            elif sig.kind == 'count':
                band = max(COUNT_LEAST, WOBBLE * (statistics.median(known) if known else 0))
            else:
                band = max(CLOCK_GAP, WOBBLE * (statistics.median(known) if known else 0))
            under = (dev > band) if sig.kind == 'clock' else (sig.side * (v - base) > band)
            if not under: devs.append(dev / abs(base) if sig.kind == 'body' and base else dev)        # only ordinary weeks set the wobble
            then = bases[-SLIDE_WEEKS] if len(bases) >= SLIDE_WEEKS else None
            if sig.kind != 'clock' and then is not None and sig.side * (v - then) > band and sig.side * (base - then) > band / 2:
                under = True        # the slow slide: the line itself has crept the hard way, and this week sits past where it was 12 weeks ago
        bases.append(base)
        # after settling: is a thing that had dropped back near the old life this week? (None: it hadn't dropped, or can't tell)
        near = None if was is None or v is None or not was[3] else sig.side * (v - was[0]) <= band / 2
        hit, settle, back = yield (v, base, under, waited, told, near)
        if back and was:        # most of what dropped came back together within four weeks: that wasn't life now, so the old one comes back
            base, bases, devs, since, waited, told, was = was[0], was[1] + [was[0]] * (len(bases) - len(was[1])), devs[:was[2]], 0, 0, False, None
        if hit and under: told = True
        before = (base, bases[:], len(devs), told or bool(under), 0)
        if v is not None:
            held.append(v); since += 1
            if base is None:
                if len(held) >= BLOCK:
                    four = held[-BLOCK:]; base, since = sum(four) / BLOCK, 0
                    # rule 219: each week against the average of the other three, never one it is in
                    first4 = [abs(x - (sum(four) - x) / (BLOCK - 1)) / (abs(base) if sig.kind == 'body' and base else 1) for x in four]
            else:
                waited = waited + 1 if under else 0
                if (since >= BLOCK and not under) or waited >= MAX_WAIT:
                    old = base
                    base, since, waited = sum(held[-BLOCK:]) / BLOCK, 0, 0
                    if told and (under or (sig.kind != 'clock' and sig.side * (v - old) > band / 2)):
                        bases = [None] * len(bases)
                    if not under: told = False
        if settle and v is not None and base is not None and len(held) >= BLOCK:        # one told thing hit MAX_WAIT: everyone settles at once
            base, since, waited, told = sum(held[-BLOCK:]) / BLOCK, 0, 0, False
            bases = [None] * len(bases); was = list(before)
        elif was:
            was[4] += 1
            if was[4] >= BLOCK: was = None

def decide(signals, first, last):
    """Every grid week from first to last: (week start, things readable, things under, notice?). A run of notice weeks is told once."""
    weeks = []
    w = week_of(first)
    while w + dt.timedelta(days=6) <= last:
        weeks.append(w); w += dt.timedelta(days=7)
    g = [(s.name, steps(s, weeks)) for s in signals]
    out, prev, msg = [], False, None
    for w in weeks:
        r = [(n, next(x) if msg is None else x.send(msg)) for n, x in g]
        readable = [n for n, p in r if p[2] is not None]
        under = [n for n, p in r if p[2]]
        hit = len(readable) >= AGREE and len(under) >= AGREE
        out.append((w, readable, under, hit and not prev))
        prev = hit
        settle = any(p[3] >= MAX_WAIT - 1 and p[2] and (p[4] or hit) for _, p in r)
        near = [p[5] for _, p in r if p[5] is not None]
        msg = (hit, settle, len(near) >= AGREE and sum(near) * 4 >= len(near) * 3)
    return out

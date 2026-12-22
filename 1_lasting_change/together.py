# A candidate for question 1, made from rule/notice_week.py by Claude, 22 Dec 2026. Not the app's rule and not in the app.
# What differs: steps() and decide(): after 6 notice weeks in a row, everything settles at once and the old life is no longer looked back to.
#   python3 people.py 1_lasting_change/together.py
import datetime as dt, statistics

ANCHOR = dt.date(2024, 7, 22)          # a Monday: every week, for every thing, runs Monday to Sunday
BLOCK, WEEK_LEAST, AGREE = 4, 4, 2     # refresh every 4 weeks; a week needs 4 held days; 2 things together
SLIDE_WEEKS = 12                       # the slow slide: against where the line was 12 weeks ago
TOGETHER = 6; SOFT = False          # Claude's candidate, 22 Dec 2026: see TRIED.md. NOT in the app.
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
    out, held, base, since, devs, waited, bases, first4 = [], [], None, 0, [], 0, [], []
    for w in weeks:
        v = sig.week(w); under = None
        if base is not None and v is not None:
            dev = abs(v - base); known = devs if len(devs) >= BLOCK else first4 + devs; wob = WOBBLE * (statistics.median(known) if known else 0)
            band = max(SHARE, wob) * abs(base) if sig.kind == 'body' else max(NIGHTS_LEAST if sig.kind == 'nights' else COUNT_LEAST, wob)
            under = sig.side * (v - base) > band
            if not under: devs.append(dev / abs(base) if sig.kind == 'body' and base else dev)
            then = bases[-SLIDE_WEEKS] if len(bases) >= SLIDE_WEEKS else None
            if then is not None and sig.side * (v - then) > band and sig.side * (base - then) > band / 2: under = True
        bases.append(base)
        settle = yield (v, base, under)
        if v is not None:
            held.append(v); since += 1
            if base is None:
                if len(held) >= BLOCK:
                    four = held[-BLOCK:]; base, since = sum(four) / BLOCK, 0
                    first4 = [abs(x - (sum(four) - x) / (BLOCK - 1)) / (abs(base) if sig.kind == 'body' and base else 1) for x in four]
            else:
                waited = waited + 1 if under else 0
                if (since >= BLOCK and not under) or waited >= MAX_WAIT: base, since, waited = sum(held[-BLOCK:]) / BLOCK, 0, 0
        if settle and base is not None and len(held) >= BLOCK:        # everyone at once, and the old life is no longer looked back to
            base, since, waited = sum(held[-BLOCK:]) / BLOCK, 0, 0; bases = [None] * len(bases)
def decide(signals, first, last):
    weeks = []; w = week_of(first)
    while w + dt.timedelta(days=6) <= last: weeks.append(w); w += dt.timedelta(days=7)
    g = [(s.name, steps(s, weeks)) for s in signals]; out, prev, long, settle = [], False, 0, None
    for w in weeks:
        r = [(n, next(x) if settle is None else x.send(settle)) for n, x in g]
        readable = [n for n, p in r if p[2] is not None]; under = [n for n, p in r if p[2]]
        hit = len(readable) >= AGREE and len(under) >= AGREE
        out.append((w, readable, under, hit and not prev)); prev = hit
        long = long + 1 if hit else (max(0, long - 1) if SOFT else 0); settle = long >= TOGETHER
        if settle: long = 0
    return out

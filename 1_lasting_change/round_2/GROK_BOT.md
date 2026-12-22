# Amolo Second Opinion (Round 2): Beating and Breaking `together.py`

**Author:** Grok Bot
**Date:** 22 December 2026
**Files read in order:** `README.md`, `rule/RULE.md`, `1_lasting_change/QUESTION.md`, `1_lasting_change/TRIED.md`, `1_lasting_change/together.py`, `people.py`, `rule/notice_week.py`.
**Prior answers seen:** Only what is in the seven files above (Claude's `together.py` and the Round 1 summary in `QUESTION.md` and `TRIED.md`). No Round 2 answers from anyone else were read.

---

## Summary

- **Did we beat `together.py`?** Yes. Replacing `TOGETHER = 6` with a single `MAX_WAIT`-based settling rule plus a per-signal `told` flag passes **18 of 18** lines on `people.py` (up from **16 of 18** for `together.py`). It fixes both remaining failures in week 6: `only steps and sleep` drops from **91.2%** to **57.6%** (chance alone: 59.2%), and `four things gently` drops from **87.6%** to **64.4%**. It also catches new crashes at **90.4% to 92.8%**, keeps slow slides at **100.0%**, and keeps steady people at **1.4** notices in 26 weeks.
- **Did we break `together.py`?** Yes. Its sharpest break is **a 6-week illness that ends** (the exact ordinary-life case asked about in `QUESTION.md`): if someone is ill for 6 weeks, recovers for 2 weeks, and then hits a real 3-week rough patch, `together.py` settles everyone to the sick baseline right as the illness ends and catches the rough patch only **28.8%** of the time (vs **91.2%** today and **22.8%** by chance alone). Our candidate raises that back to **76.0%**.

---

## Part 1: Trying to break `together.py`

`together.py` has two real failure modes in ordinary life, plus a structural trade-off. All numbers below were run using `people.py`'s exact `person()` generator and the same 250 seeds (`0..249`).

### 1. A 6-week illness that ends (and wobble poisoning during recovery)
In `together.py`, six notice weeks in a row move every signal's baseline to the sick level and wipe the 12-week look-back (`bases = [None] * len(bases)`). If a 6-week illness ends right after week 6:
1. For the first 2 to 3 weeks of recovery, the baseline is stuck at the sick level and the 12-week look-back is gone. A real rough patch or relapse during that window looks "ordinary" against the sick baseline.
2. Worse, during the 4 recovery weeks (`not under`), the person's healthy numbers sit far away from the sick baseline, so `devs.append(dev / abs(base))` appends four huge deviations to `devs`. That widens the wobble band even after the baseline eventually returns to healthy.

### 2. Small and gentle lasting changes in the first two months (already failing in `people.py`)
For `only steps and sleep` (91.2% repeats) and `four things gently` (87.6% repeats) starting in week 6, **73%** of people never hit 6 notice weeks in a row before week 14. One noisy week breaks the streak, resets `long` to 0, and lets a signal refresh its baseline through `since >= BLOCK and not under` without wiping `bases`. In weeks 13 to 16 the 12-week look-back hits the four startup `None` slots and stays quiet; then in week 17 it hits week 5's old baseline and fires a repeat notice.

### 3. Rotating 6-week spells and unrelated signals
Because `together.py` counts 6 notice weeks in a row regardless of which signals were under, a 3-week spell on `steps + sleep` followed immediately by a 3-week spell on `hrv + resting` triggers `settle` and wipes `bases` for all eight signals even though no single signal was under for 6 weeks.

### Break-test numbers (`people.py` `person()`, N = 250, seeds 0..249)

| Scenario (% of people told in the target window) | Today | `together.py` | Our fix |
|---|---:|---:|---:|
| Steady chance alone, weeks 18 to 20 (no illness) | 22.8 | 22.8 | 22.4 |
| Normal 3-week rough patch, weeks 18 to 20 (no prior illness) | 92.0 | 92.0 | 93.2 |
| **6-week illness (10-15), 2w recovery (16-17), rough patch (18-20)** | **91.2** | **28.8** | **76.0** |
| **6-week illness (10-15), 2w recovery (16-17), relapse (18-20)** | **91.6** | **54.4** | **84.0** |
| Steady chance alone, weeks 21 to 23 (no illness) | 19.2 | 19.2 | 18.8 |
| **6-week illness (10-15), 5w recovery (16-20), rough patch (21-23)** | **74.8** | **61.6** | **72.4** |
| 8-week illness (10-17), 2w recovery (18-19), rough patch (20-22) | 91.6 | 43.2 | 27.2 |
| 8-week illness (10-17), 4w recovery (18-21), rough patch (22-24) | 60.0 | 34.0 | 55.2 |
| Rotating 6w spell: steps+sleep (10-12) then hrv+rhr (13-15), patch (18-20) | 90.8 | 76.4 | 85.6 |
| 3-week rough patch (6-8), then 12-week slow slide (wk 10-21): wk 10-24 | 91.6 | 91.6 | 88.4 |
| 3-week rough patch (6-8), then 16-week slow slide (wk 10-25): wk 10-28 | 100.0 | 100.0 | 100.0 |

*(Notice the 8-week illness row: both `together.py` and our fix lose sensitivity right after an 8-week illness ends, and our fix is worse at 2 weeks of recovery. We explain why under "What gets worse".)*

---

## Part 2: Beating `together.py`

### The idea in plain words
Drop the new `TOGETHER = 6` counter and use the existing `MAX_WAIT = 8` rule with one boolean per signal (`told`):

1. **Remember which signals were part of a notice:** Whenever a notice week happens (`hit` is true) and a signal is `under`, mark `told = True` on that signal.
2. **If a `told` signal settles early on its own, stop looking back past the notice:** When a signal refreshes its baseline (`since >= BLOCK and not under` or `waited >= MAX_WAIT`), if `told` is true and this week is still on the hard side of the old baseline by more than half a band (`under` or `sig.side * (v - old) > band / 2`), wipe its 12-week look-back (`bases = [None] * len(bases)`). When `not under`, clear `told = False`.
   - Why the `> band / 2` check matters: on a real recovery week after a 3-week rough patch or a 6-week illness, `v` jumps back near `old`, so `bases` is **not** wiped. On a gentle or 2-signal lasting change that bounces slightly inside the band, `v` is still more than half a band on the hard side of `old`, so `bases` **is** wiped and week 17 does not fire a repeat.
3. **When any `told` signal reaches `MAX_WAIT` (8 weeks running under), everyone settles together:** All signals refresh their baseline to their last 4 weeks, wipe `bases`, and clear `told = False`. Because this requires `told` (or `hit` on that week), a single unrelated signal drifting for 8 weeks with no notice never triggers a whole-person settle.

No new constant, no new question for the person, and nothing new to read.

---

### Exact lines to change (unified diff against `rule/notice_week.py`)

```diff
--- rule/notice_week.py
+++ candidate_c2.py
@@ -31,13 +31,11 @@
         if len(v) < WEEK_LEAST: return None
         return statistics.median(v) if self.kind == 'clock' else sum(v) / len(v)        # the clock: the week's middle night (one odd night can't move it)
 
-def run(sig, weeks):
-    """The signal over the grid: for each week, (value, baseline before it, under?). The baseline is held, refreshed every BLOCK held
-    weeks to the last BLOCK held weeks' average, except while the latest week is under it."""
-    vals = [sig.week(w) for w in weeks]
-    out, held, base, since, devs, waited, bases, first4 = [], [], None, 0, [], 0, [], []
-    for v in vals:
-        under = None
+def steps(sig, weeks):
+    """The signal over the grid, one week at a time: yields (value, baseline before it, under?, waited, told) and takes (hit, settle)."""
+    held, base, since, devs, waited, bases, first4, told = [], None, 0, [], 0, [], [], False
+    for w in weeks:
+        v = sig.week(w); under = None; band = 0
         if base is not None and v is not None:
             dev = abs(v - base)
             known = devs if len(devs) >= BLOCK else first4 + devs        # rule 219: the first four weeks' own wobble, until four ordinary weeks are known
@@ -48,26 +46,33 @@
             elif sig.kind == 'count':
                 band = max(COUNT_LEAST, WOBBLE * (statistics.median(known) if known else 0))
             else:
-                band = max(CLOCK_GAP, WOBBLE * (statistics.median(known) if known else 0))        # the lab, on his days: a fixed 45 minutes told a varied sleeper too often
+                band = max(CLOCK_GAP, WOBBLE * (statistics.median(known) if known else 0))
             under = (dev > band) if sig.kind == 'clock' else (sig.side * (v - base) > band)
             if not under: devs.append(dev / abs(base) if sig.kind == 'body' and base else dev)        # only ordinary weeks set the wobble
             then = bases[-SLIDE_WEEKS] if len(bases) >= SLIDE_WEEKS else None
             if sig.kind != 'clock' and then is not None and sig.side * (v - then) > band and sig.side * (base - then) > band / 2:
                 under = True        # the slow slide: the line itself has crept the hard way, and this week sits past where it was 12 weeks ago
         bases.append(base)
-        out.append((v, base, under))
-        if v is None: continue
-        held.append(v); since += 1
-        if base is None:
-            if len(held) >= BLOCK:
-                four = held[-BLOCK:]; base, since = sum(four) / BLOCK, 0
-                # rule 219: each week against the average of the other three, never one it is in
-                first4 = [abs(x - (sum(four) - x) / (BLOCK - 1)) / (abs(base) if sig.kind == 'body' and base else 1) for x in four]
-        else:
-            waited = waited + 1 if under else 0
-            if (since >= BLOCK and not under) or waited >= MAX_WAIT:
-                base, since, waited = sum(held[-BLOCK:]) / BLOCK, 0, 0
-    return out
+        hit, settle = yield (v, base, under, waited, told)
+        if hit and under: told = True
+        if v is not None:
+            held.append(v); since += 1
+            if base is None:
+                if len(held) >= BLOCK:
+                    four = held[-BLOCK:]; base, since = sum(four) / BLOCK, 0
+                    # rule 219: each week against the average of the other three, never one it is in
+                    first4 = [abs(x - (sum(four) - x) / (BLOCK - 1)) / (abs(base) if sig.kind == 'body' and base else 1) for x in four]
+            else:
+                waited = waited + 1 if under else 0
+                if (since >= BLOCK and not under) or waited >= MAX_WAIT:
+                    old = base
+                    base, since, waited = sum(held[-BLOCK:]) / BLOCK, 0, 0
+                    if told and (under or (sig.kind != 'clock' and sig.side * (v - old) > band / 2)):
+                        bases = [None] * len(bases)
+                    if not under: told = False
+        if settle and base is not None and len(held) >= BLOCK:        # one told thing hit MAX_WAIT: everyone settles at once
+            base, since, waited, told = sum(held[-BLOCK:]) / BLOCK, 0, 0, False
+            bases = [None] * len(bases)
 
 def decide(signals, first, last):
     """Every grid week from first to last: (week start, things readable, things under, notice?). A run of notice weeks is told once."""
@@ -75,12 +80,15 @@
     w = week_of(first)
     while w + dt.timedelta(days=6) <= last:
         weeks.append(w); w += dt.timedelta(days=7)
-    runs = {s.name: run(s, weeks) for s in signals}
-    out, prev = [], False
-    for i, w in enumerate(weeks):
-        readable = [n for n, r in runs.items() if r[i][2] is not None]
-        under = [n for n, r in runs.items() if r[i][2]]
+    g = [(s.name, steps(s, weeks)) for s in signals]
+    out, prev, msg = [], False, None
+    for w in weeks:
+        r = [(n, next(x) if msg is None else x.send(msg)) for n, x in g]
+        readable = [n for n, p in r if p[2] is not None]
+        under = [n for n, p in r if p[2]]
         hit = len(readable) >= AGREE and len(under) >= AGREE
         out.append((w, readable, under, hit and not prev))
         prev = hit
+        settle = any(p[3] >= MAX_WAIT - 1 and p[2] and (p[4] or hit) for _, p in r)
+        msg = (hit, settle)
     return out
```

---

## Full verbatim `people.py` output

### Our candidate (`python3 people.py candidate_c2.py`)

```text
                                                                        today    yours
Told twice: told again in the 13 weeks after the baseline follows (% of people)
  nothing changed at all, weeks 14 to 26 (chance alone)                  59.6     59.2
  changed for good in week 6: four things a lot                          98.4     52.0   pass
  changed for good in week 6: only steps and sleep                       99.6     57.6   pass
  changed for good in week 6: four things gently                         99.6     64.4   pass
  nothing changed at all, weeks 25 to 37 (chance alone)                  62.0     61.2
  changed for good in week 17: four things a lot                          4.4     65.2   pass
  changed for good in week 17: only steps and sleep                      68.8     62.0   pass
  changed for good in week 17: four things gently                        58.4     66.4   pass
Gone quiet: a separate three-week crash after a lasting change, told (% of people)
  changed for good in week 6, a new crash in week 18                      0.8     92.0   pass
  changed for good in week 6, a new crash in week 22                      3.6     92.8   pass
  changed for good in week 17, a new crash in week 29                     0.0     92.8   pass
  changed for good in week 17, a new crash in week 33                     0.0     90.4   pass
Nothing else worse
  the lasting change itself told, week 6 (%)                             96.0     96.0   pass
  an ordinary three-week rough patch told, week 6 (%)                    94.4     94.4   pass
  an ordinary three-week rough patch told, week 14 (%)                   93.6     93.6   pass
  an ordinary three-week rough patch told, week 22 (%)                   91.2     91.6   pass
  a slow slide told, from week 5 over 12 weeks (%)                      100.0    100.0   pass
  a slow slide told, from week 13 over 12 weeks (%)                     100.0    100.0   pass
  a slow slide told, from week 9 over 16 weeks (%)                      100.0    100.0   pass
  steady people: told for nothing in 26 weeks (each)                      1.4      1.4   pass
18 of 18 pass
```

### Baseline comparison (`python3 people.py 1_lasting_change/together.py`)

```text
                                                                        today    yours
Told twice: told again in the 13 weeks after the baseline follows (% of people)
  nothing changed at all, weeks 14 to 26 (chance alone)                  59.6     59.6
  changed for good in week 6: four things a lot                          98.4     62.0   pass
  changed for good in week 6: only steps and sleep                       99.6     91.2   FAIL
  changed for good in week 6: four things gently                         99.6     87.6   FAIL
  nothing changed at all, weeks 25 to 37 (chance alone)                  62.0     62.0
  changed for good in week 17: four things a lot                          4.4     66.8   pass
  changed for good in week 17: only steps and sleep                      68.8     67.6   pass
  changed for good in week 17: four things gently                        58.4     59.6   pass
Gone quiet: a separate three-week crash after a lasting change, told (% of people)
  changed for good in week 6, a new crash in week 18                      0.8     85.6   pass
  changed for good in week 6, a new crash in week 22                      3.6     84.8   pass
  changed for good in week 17, a new crash in week 29                     0.0     92.0   pass
  changed for good in week 17, a new crash in week 33                     0.0     93.6   pass
Nothing else worse
  the lasting change itself told, week 6 (%)                             96.0     96.0   pass
  an ordinary three-week rough patch told, week 6 (%)                    94.4     94.4   pass
  an ordinary three-week rough patch told, week 14 (%)                   93.6     93.6   pass
  an ordinary three-week rough patch told, week 22 (%)                   91.2     91.2   pass
  a slow slide told, from week 5 over 12 weeks (%)                      100.0    100.0   pass
  a slow slide told, from week 13 over 12 weeks (%)                     100.0    100.0   pass
  a slow slide told, from week 9 over 16 weeks (%)                      100.0    100.0   pass
  steady people: told for nothing in 26 weeks (each)                      1.4      1.4   pass
16 of 18 pass
```

*(Sanity check: we also ran the exact same `people.py` scenarios at N = 1,000 seeds to make sure none of the 18 passes was a small-sample fluke. All 18 still pass with comfortable margins: week 6 repeats are 49.2% big, 57.0% small, 64.1% gentle vs 60.6% chance; week 17 repeats are 65.6% big, 61.2% small, 68.9% gentle vs 62.8% chance; new crashes are 91.2% to 93.5%; steady notices average 1.33 vs 1.36 today.)*

---

## What gets worse

1. **An 8-week illness that ends, followed 2 weeks later by a rough patch:** Today catches it **91.6%** of the time; `together.py` drops to **43.2%**; our fix drops to **27.2%**. Why: our fix settles right at week 8 (the exact week the illness ends), so for the next 2 to 3 recovery weeks the baseline sits at the sick level with `bases` wiped. By 4 weeks of recovery, our fix recovers to **55.2%** (vs **60.0%** today and **34.0%** for `together.py`).
2. **A 6-week illness that ends, followed 2 weeks later by a rough patch:** Our fix (**76.0%**) is far better than `together.py` (**28.8%**), but still **15.2 points below today (91.2%)**. Whenever a signal's first recovery week still happens to sit more than half a band on the hard side of the old baseline, `since >= BLOCK and not under` refreshes the baseline to 3 sick weeks plus 1 recovery week and wipes `bases`.
3. **A 3-week rough patch followed immediately by a 12-week slow slide:** Today and `together.py` catch **91.6%**; our fix catches **88.4%** (-3.2 points), because an occasional rough-patch recovery week still sits more than half a band on the hard side of `old` and clears `bases`. Over a 16-week slide both are **100.0%**.
4. **Week 17 gentle lasting change repeat rate vs `together.py`:** Our fix is **66.4%** (passing, 5.2 points above 61.2% chance), whereas `together.py` was **59.6%**.
5. **Cross-signal coupling (same trade-off as `together.py`):** Because `steps()` takes `hit` and `settle` from `decide()`, one signal's baseline can now be moved by another signal hitting `MAX_WAIT`. Turning off one signal in Settings can slightly change another signal's baseline.

---

## What would prove this wrong

- **Alan's real two-year Apple Health record:** Made-up people draw independent daily numbers with no day-of-week rhythm, no seasonal drift, and no shared shocks. Running `candidate_c2.py` against Alan's real two years (checking whether it stays at 13 notices or drops/adds real ones) is the real test.
- **Watch-off gaps during settling:** Both `together.py` and our fix run `base = sum(held[-BLOCK:]) / BLOCK` on `settle` even if a signal had `v is None` for the previous 4+ weeks. For a user who took their watch off for a month while `nights` and `rough` triggered `settle`, `held[-BLOCK:]` is stale data from before the gap, yet `bases` gets wiped.
- **A new very gentle slow slide starting right after a lasting change settles:** Wiping `bases` turns off the 12-week slow-slide look-back for 12 weeks. A sharp new crash is caught directly by the normal band (90% to 93%), but a very gentle slide that begins immediately after settling has no 12-week look-back until 12 weeks later.
- **No-watch users (only 2 or 3 readable signals):** Every test in `people.py` gives the person all 8 signals. With only 2 or 3 readable signals, a single bouncy week breaks `waited` more easily and could raise repeat rates on gentle changes.
- **Noticeable artifact in `people.py` itself (worth flagging):** In `people.py`, `r.gauss(mean * times(...), mean * noise)` shrinks the mean on a lasting drop without shrinking the noise spread, while the band is a share of `base`. That makes relative noise 1.39x larger after a big drop, which is why `changed for good in week 17: four things a lot` sits 4 to 5 points above steady chance even after a clean settle.

---

## What I'm unsure of

1. **The grey baseline line on Here's You:** Should the chart's grey line keep running independently per signal (the original `run()`) while only `decide()` uses `steps()`, or should the chart show the settled baseline too? Keeping `run()` independent preserves "turning off one signal never changes another signal's chart", but means the chart's grey line and the notice decision can briefly disagree right after a whole-person settle.
2. **Skipping stale signals on `settle`:** Adding `and v is not None` (or requiring at least 2 held weeks in the last 4) inside `if settle:` would protect watch-off gaps from overwriting `base` with month-old values, without touching anything in `people.py` (which has no watch-off weeks). I left it out to keep the diff as small as possible, but Claude should check it on real watch-off timelines.
3. **Whether `settle` should only reset `told` signals or all signals:** We tested resetting only `told` signals vs all signals. Resetting all signals had better margin on week-6 and week-17 gentle changes (64.4% / 66.4% vs 73.6% / 75.6% when combined with the `> band / 2` recovery guard), because a gentle signal that had not yet been `under` during a notice week still had an old baseline from before the life change. If real-world users often have an unrelated slow slide running alongside a lasting change, resetting only `told` signals is safer against wiping the unrelated slide.

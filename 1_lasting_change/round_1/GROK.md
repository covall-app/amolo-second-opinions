# Early-Change Repeat Notice Fix (`NoticeWeek.swift`)

One problem only: when someone's life changes for good within about 8 weeks of starting, Amolo notifies them, then usually notifies them again about 9 weeks later.

---

## 1. Exact lines to change

**File:** `cara_ios/Cara/NoticeWeek.swift` (insert 1 line before line 97)

```diff
--- a/cara_ios/Cara/NoticeWeek.swift
+++ b/cara_ios/Cara/NoticeWeek.swift
@@ -94,6 +94,7 @@
             } else {
                 waited = under == true ? waited + 1 : 0
                 if (since >= block && under != true) || waited >= maxWait {
+                    if waited >= maxWait, let first = bases.compactMap({ $0 }).first { bases = bases.map { $0 ?? first } }
                     base = held.suffix(block).reduce(0, +) / Double(block); since = 0; waited = 0
                 }
             }
```

**Optional Python lab mirror (`me/notice_week.py`, insert before line 79):**

```python
if waited >= MAX_WAIT:
    first_b = next((x for x in bases if x is not None), None)
    if first_b is not None:
        bases = [first_b if x is None else x for x in bases]
```

**Why this works:**
During a person's first 4 weeks, `bases` stores four `nil` slots because no baseline exists yet. When someone's life changes for good in weeks 5 to 8 and their baseline moves after 8 straight weeks under (`waited >= maxWait`), weeks 13 to 16 look 12 weeks back into those `nil` slots, briefly drop `under` to `false`, and then week 17 steps onto the original week-5 baseline (`bases[4]`) and fires a second notice. Filling those four startup `nil` slots with the original baseline, only when a signal actually hits 8 straight weeks under, bridges weeks 13 to 16 into one continuous run while leaving week 17+, rough patches, slow slides, and steady people untouched.

---

## 2. Before and after numbers (N = 2,000 synthetic people per scenario)

| Test | Before (current) | After (1-line fix) | Restart 12-wk lookback (for comparison) |
|---|---:|---:|---:|
| **Early permanent change, wk 5** (first / wk 16-20 repeat / any repeat) | 99.8% / **99.2%** / 99.8% | 99.8% / **18.4%** / 64.5% | 99.8% / 79.1% / 93.4% |
| **Early permanent change, wk 6** (first / wk 16-20 repeat / any repeat) | 96.4% / **95.3%** / 96.2% | 96.4% / **13.0%** / 59.2% | 96.4% / 74.0% / 89.8% |
| **Early permanent change, wk 7** (first / wk 16-20 repeat / any repeat) | 94.2% / **93.3%** / 94.0% | 94.2% / **13.0%** / 51.5% | 94.2% / 71.1% / 87.5% |
| **Early permanent change, wk 8** (first / wk 16-20 repeat / any repeat) | 93.7% / **87.9%** / 91.2% | 93.7% / **9.1%** / 48.6% | 93.7% / 67.3% / 86.8% |
| **Early permanent change, wks 5-8 combined** (8,000 people) | 96.0% / **93.9%** / 95.3% | 96.0% / **13.3%** / 56.0% | 96.0% / 72.9% / 89.4% |
| **Early permanent change, wks 5-8 cleaner step** (8,000 people, `cv_scale = 0.6`) | 97.7% / **96.5%** / 97.1% | 97.7% / **0.0%** / 42.1% | 97.7% / 21.9% / 65.6% |
| **Late permanent change, wk 17** (first / wk 25-36 repeat / any repeat) | 92.8% / **1.9%** / **39.5%** | 92.8% / **1.9%** / **39.5%** | 92.8% / **67.7%** / **77.5%** |
| **Three-week rough patches** (combined; wk 6 / wk 14 / wk 22) | **92.8%** (94.3% / 93.5% / 90.7%) | **92.8%** (94.3% / 93.5% / 90.7%) | 92.9% (94.3% / 93.5% / 90.8%) |
| **Slow slides** (combined; wk 5 over 12w / wk 13 over 12w / wk 9 over 16w) | **100.0%** (100.0% +5.3w / 99.9% +4.3w / 100.0% +5.3w) | **100.0%** (100.0% +5.3w / 99.9% +4.3w / 100.0% +5.3w) | 100.0% (100.0% +5.3w / 99.9% +4.3w / 100.0% +5.3w) |
| **Steady normal** (avg false notices & % with 1+: 6 mo / 1 yr) | **1.417** (74.3%) / **3.212** (93.3%) | **1.417** (74.3%) / **3.212** (93.3%) | 1.415 (74.3%) / 3.205 (93.3%) |
| **Steady noisy** (avg false notices & % with 1+: 6 mo / 1 yr) | **1.736** (80.2%) / **3.833** (96.0%) | **1.739** (80.2%) / **3.836** (96.0%) | 1.734 (80.2%) / 3.826 (96.0%) |

All 6 existing Rule 219 unit checks from `me/test_notice_week.py` pass unchanged.

---

## 3. Exactly how the made-up people were built

Exact line-for-line Python port of `NoticeWeek.swift` (with Rule 219) run on **N = 2,000 synthetic people per scenario** using Python `random.Random` with fixed seeds. Every person has all 8 Amolo signals generated day by day across Monday to Sunday weeks:

- **5 body signals** (daily Gaussian draw truncated at `>= 0.1`, averaged over each 7-day week):
  - `steps` (side `-1`): personal mean ~ Uniform(6,000, 11,000) steps/day, daily CV = `0.25 * cv_scale`
  - `sleep` (side `-1`): personal mean ~ Uniform(370, 470) min/night, daily CV = `0.12 * cv_scale`
  - `resting` (side `+1`): personal mean ~ Uniform(54, 70) bpm, daily CV = `0.045 * cv_scale`
  - `hrv` (side `-1`): personal mean ~ Uniform(32, 65) ms, daily CV = `0.16 * cv_scale`
  - `daylight` (side `-1`): personal mean ~ Uniform(25, 70) min/day, daily CV = `0.45 * cv_scale`
- **1 phone signal (`nights`, side `+1`):** daily Bernoulli with personal probability ~ Uniform(0.05, 0.25), averaged over the 7-day week.
- **2 Amolo count signals (`rough`, `reach`, both side `+1`):** app opened each day with probability `0.85`; weekly sum of daily Bernoulli taps on opened days, each with personal probability ~ Uniform(0.05, 0.20) (weeks with 0 opened days return `nil`).

**Scenario parameters and RNG seeds:**
- **Early permanent change (wks 5, 6, 7, 8):** 36 weeks, `cv_scale = 1.0`, permanent multiplier from start week onward: `steps * 0.72`, `sleep * 0.80`, `resting * 1.08`, `hrv * 0.80`. Seeds: `10005`, `10006`, `10007`, `10008`.
- **Early permanent change, cleaner step (wks 5-8):** 36 weeks, `cv_scale = 0.6`, permanent multiplier: `steps * 0.70`, `sleep * 0.75`, `resting * 1.10`, `hrv * 0.75`. Seeds: `11005` to `11008`.
- **Late permanent change (wk 17):** 44 weeks, `cv_scale = 1.0`, same permanent multiplier (`0.72 / 0.80 / 1.08 / 0.80`) from week 17 onward. Seed: `20017`.
- **Three-week rough patches (wks 6-8, 14-16, 22-24):** 30 weeks, `cv_scale = 1.0`, temporary 3-week multiplier: `steps * 0.78`, `sleep * 0.85`, `resting * 1.06`, `hrv * 0.84`. Seeds: `30006`, `30014`, `30022`.
- **Slow slides:** 36 weeks, `cv_scale = 1.0`, linear ramp to `steps -25%`, `sleep -20%`, `resting +8%`, `hrv -20%` over 12 weeks starting wk 5 (seed `40512`), over 12 weeks starting wk 13 (seed `41312`), and over 16 weeks starting wk 9 (seed `40916`).
- **Steady normal & noisy:** 52 weeks (measured at both 26 weeks and 52 weeks), no shift; normal `cv_scale = 1.0` (seed `50001`), noisy `cv_scale = 1.8` (seed `50002`).

---

## 4. What would prove this wrong

- **One noisy "ordinary" week during weeks 5 to 15:** If a shifted signal bounces back inside its band for even one week before reaching 8 straight weeks under, `waited` resets to 0 and the normal 4-week update moves `base` without backfilling `bases[0..3]`. When that happens on enough signals at once, week 17 can still fire a second notice. That is why realistic-noise early repeats drop from 93.9% to 13.3% rather than 0%, and would stay higher if only 2 noisy signals shifted.
- **No-watch users:** Someone with only 2 or 3 readable signals (phone steps, late nights, app counts) has no spare signals to bridge the gap if one signal bounces for a week.
- **Correlated real-world noise and watch-off gaps:** The made-up people draw independent daily values with no weekday/weekend rhythm, no seasonal drift, and no shared shocks. Real users whose signals move together or who leave their watch off during weeks 5 to 15 could hit 8 straight weeks under less often.
- **A genuinely separate second downturn in weeks 13 to 24:** Bridging weeks 13 to 16 holds the user in one continuous run through roughly weeks 24 to 27 (matching how week-17+ changes already hold through weeks 25 to 36). If someone had a life change in week 6 and then a separate, much worse crash in week 15, Amolo would stay inside the same run and not send a second notice in that window.
- **Real personal Apple Health history:** Running the 1-line mirror in `me/notice_week.py` against Alan's real two-year Apple Health record (not stored in the repo) is the real-world check that could surface an edge case synthetic people missed.

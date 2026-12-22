### Why the second notice happens (and why only within ~8 weeks)

In **NoticeWeek.swift**, `bases` records `base` before each week (`bases.append(base)` on line 83), so the first four weeks before `base` is set are stored as `[nil, nil, nil, nil]`. The slow-slide check on lines 79–80 looks back `slideWeeks` (12) entries to `bases[bases.count - slideWeeks]`, which stays `nil` until **week 17** (`index = block + slideWeeks = 4 + 12 = 16`, where `bases[4]` is the first non-nil baseline `B_old`).

When a lasting life change starts at week `s` in **weeks 5–8** (`s ∈ {4, 5, 6, 7}` in 0-based index):
1. The shifted signals sit `under` for `maxWait` (8) consecutive weeks and trigger the first notice immediately.
2. At the end of week `s + 7`, `waited >= maxWait` forces `base` to follow to `B_new`.
3. Because `s + 8 < 16`, the very next week(s) (`s + 8` through week 16) compare `v ≈ B_new` against `b = B_new` (not under), while the 12-week lookback hits `bases[0..3] == nil` (slow-slide off). That creates a guaranteed 1–4 week `under = false` hole (`prev` resets to `false` in `decide`).
4. At **week 17**, `bases[16 - 12] = bases[4] = B_old` turns non-nil all at once. Every shifted signal suddenly fires the slow-slide check (`v ≈ B_new` and `b = B_new` vs `then = B_old`), producing a second notice **9 weeks later** for a week-8 change (10 for week 7, 11 for week 6, 12 for week 5).

Changes starting in **week 9 or later** (`s >= 8`) finish their 8-week wait at week 16 or later, so the first week after `base` follows looks back to `bases[>= 4]` (already non-nil): `under` hands off seamlessly from baseline to slow-slide with no `nil` hole.

- **Why restarting `bases` on `waited >= maxWait` fails week 17:** Different signals don't all hit `maxWait` together. Any signal that had one ordinary week during weeks 17–24 refreshed normally (not via `maxWait`) and kept `B_old` in `bases`, staying `under` via slow-slide while the signals that hit `maxWait` cleared `bases` and dropped to `false`. That collapses `under.count` from ≥ 2 to 1 (resetting `prev = false`), so a single noisy week on any other signal pairs with the straggler and triggers a repeat notice.
- **Why backfilling `bases[0..3]` unconditionally when `base` is first set fails steady people:** It switches the slow-slide check on 4 weeks early (weeks 13–16 instead of week 17), which increased false notices in weeks 13–16 by +47% in our steady test (111 → 163 across 500 people) and caused a 3.2 percentage-point drop on week 17–19 rough patches (96.0% → 92.8%) when early false runs carried `prev = true` into week 17.

---

### Exact lines to change

**Smallest change:** 1 line added in **cara_ios/Cara/NoticeWeek.swift** (and the matching 1 line in **me/notice_week.py** so the lab and app stay week-for-week identical per Rule 176 and Rule 219).

When a signal is forced to follow after `maxWait` weeks under, fill any leading `nil` entries in `bases` with the old `base` right before overwriting `base`. For changes starting in week 9+, those leading `nil`s are already more than 12 weeks in the past and are never read again; for changes in weeks 5–8 (or later if missing weeks delayed the first baseline), it closes only the `nil` hole across weeks 13–16.

**NoticeWeek.swift** — lines 95–98:

Before:
```swift
                waited = under == true ? waited + 1 : 0
                if (since >= block && under != true) || waited >= maxWait {
                    base = held.suffix(block).reduce(0, +) / Double(block); since = 0; waited = 0
                }
```

After:
```swift
                waited = under == true ? waited + 1 : 0
                if (since >= block && under != true) || waited >= maxWait {
                    if waited >= maxWait { bases = bases.map { $0 ?? base } }
                    base = held.suffix(block).reduce(0, +) / Double(block); since = 0; waited = 0
                }
```

Matching lab line in **me/notice_week.py** — lines 69–72:

Before:
```python
            waited = waited + 1 if under else 0
            if (since >= BLOCK and not under) or waited >= MAX_WAIT:
                base, since, waited = sum(held[-BLOCK:]) / BLOCK, 0, 0
```

After:
```python
            waited = waited + 1 if under else 0
            if (since >= BLOCK and not under) or waited >= MAX_WAIT:
                if waited >= MAX_WAIT:
                    bases = [base if b is None else b for b in bases]
                base, since, waited = sum(held[-BLOCK:]) / BLOCK, 0, 0
```

*(Side check on existing lab fixtures in **me/notice_week_fixture.py**: all 5 fixture people — `steady`, `hard month`, `slow slide`, `watch off`, `app only` — produce bit-for-bit identical `decide` outputs and identical per-signal `run` baselines and `under` values before and after.)*

---

### Before and after numbers (`N = 1,000` made-up people per test)

#### 1. Permanent life change — early (weeks 5–8) vs. later (week 17)

Two shift sizes tested: a **5-signal** life change (steps, sleep, resting heart, HRV, daylight all shift) and a **3-signal** moderate life change (only steps, sleep, resting heart shift). `repeat <= 16w` counts people who receive a second notice within 16 weeks of their first post-change notice; `@wk17` is the subset whose second notice falls specifically on week 17; `repeat all` counts a second notice anywhere in the remaining horizon (which includes background false notices).

| Scenario (horizon) | Metric | Before (`orig`) | After (`1-line fix`) | Restart `bases` (for reference) |
|---|---|---:|---:|---:|
| **5-sig change @ wk 5** (36w) | Repeat `<= 16w` (`@wk17`) | 999 / 1,000 (**99.9%**, `@wk17`: 852, med 12.0w) | 149 / 1,000 (**14.9%**, `@wk17`: 41, med 9.0w) | 913 / 1,000 (91.3%) |
| | Repeat anywhere in 36w | 999 / 1,000 (99.9%) | 532 / 1,000 (53.2%) | 962 / 1,000 (96.2%) |
| **5-sig change @ wk 6** (36w) | Repeat `<= 16w` (`@wk17`) | 977 / 1,000 (**97.7%**, `@wk17`: 845, med 11.0w) | 101 / 1,000 (**10.1%**, `@wk17`: 33, med 9.0w) | 889 / 1,000 (88.9%) |
| | Repeat anywhere in 36w | 983 / 1,000 (98.3%) | 473 / 1,000 (47.3%) | 942 / 1,000 (94.2%) |
| **5-sig change @ wk 7** (36w) | Repeat `<= 16w` (`@wk17`) | 957 / 1,000 (**95.7%**, `@wk17`: 863, med 10.0w) | 91 / 1,000 (**9.1%**, `@wk17`: 43, med 9.0w) | 901 / 1,000 (90.1%) |
| | Repeat anywhere in 36w | 969 / 1,000 (96.9%) | 449 / 1,000 (44.9%) | 955 / 1,000 (95.5%) |
| **5-sig change @ wk 8** (36w) | Repeat `<= 16w` (`@wk17`) | 901 / 1,000 (**90.1%**, `@wk17`: 861, med 9.0w) | 72 / 1,000 (**7.2%**, `@wk17`: 38, med 9.0w) | 912 / 1,000 (91.2%) |
| | Repeat anywhere in 36w | 938 / 1,000 (93.8%) | 450 / 1,000 (45.0%) | 944 / 1,000 (94.4%) |
| **5-sig change @ wk 17** (48w) | Repeat `<= 16w` | 15 / 1,000 (**1.5%**, med 3.0w) | 15 / 1,000 (**1.5%**, med 3.0w) | 724 / 1,000 (**72.4%**, med 11.0w) |
| | Repeat anywhere in 48w | 487 / 1,000 (48.7%) | 487 / 1,000 (48.7%) | 858 / 1,000 (**85.8%**) |
| **3-sig change @ wk 5** (36w) | Repeat `<= 16w` (`@wk17`) | 994 / 1,000 (**99.4%**, `@wk17`: 613, med 12.0w) | 577 / 1,000 (**57.7%**, `@wk17`: 118, med 8.0w) | 818 / 1,000 (81.8%) |
| **3-sig change @ wk 6** (36w) | Repeat `<= 16w` (`@wk17`) | 987 / 1,000 (**98.7%**, `@wk17`: 638, med 11.0w) | 506 / 1,000 (**50.6%**, `@wk17`: 123, med 8.0w) | 830 / 1,000 (83.0%) |
| **3-sig change @ wk 7** (36w) | Repeat `<= 16w` (`@wk17`) | 973 / 1,000 (**97.3%**, `@wk17`: 668, med 10.0w) | 488 / 1,000 (**48.8%**, `@wk17`: 124, med 8.0w) | 839 / 1,000 (83.9%) |
| **3-sig change @ wk 8** (36w) | Repeat `<= 16w` (`@wk17`) | 923 / 1,000 (**92.3%**, `@wk17`: 674, med 9.0w) | 438 / 1,000 (**43.8%**, `@wk17`: 136, med 7.0w) | 824 / 1,000 (82.4%) |
| **3-sig change @ wk 17** (48w) | Repeat `<= 16w` | 189 / 1,000 (**18.9%**, med 6.0w) | 189 / 1,000 (**18.9%**, med 6.0w) | 721 / 1,000 (**72.1%**, med 10.0w) |
| | Repeat anywhere in 48w | 614 / 1,000 (61.4%) | 614 / 1,000 (61.4%) | 875 / 1,000 (**87.5%**) |

*Additional onboarding-gap check (`N = 200`, 5-signal change):* when week 3 is missing (so the first baseline is set at week 5 and the `nil` hole shifts one week later to week 17, causing a repeat at week 18 for a week-9 change), `repeat <= 16w` drops from **176 / 200 (88.0%, `@wk18`: 169)** before to **14 / 200 (7.0%, `@wk18`: 6)** after.

*Note on first-notice detection at week 8:* `hit == true` in week 8 is identical before and after (**998 / 1,000** both ways); 62 of those 1,000 people were already in a random notice run from week 7, so no fresh notice fired at week 8 (under `orig` they then got the spurious week-17 notice, whereas under `fix` they did not).

#### 2. Three-week rough patches, slow slides, and steady people (`N = 1,000` each)

| Test | Metric | Before (`orig`) | After (`1-line fix`) | Change |
|---|---|---:|---:|---:|
| **3-week rough patch, wks 5–7** (26w) | Caught in wks 5–8 | 1,000 / 1,000 (100.0%) | 1,000 / 1,000 (100.0%) | 0 |
| **3-week rough patch, wks 13–15** (26w) | Caught in wks 13–16 | 944 / 1,000 (94.4%) | 944 / 1,000 (94.4%) | 0 |
| **3-week rough patch, wks 17–19** (26w) | Caught in wks 17–20 | 952 / 1,000 (95.2%) | 952 / 1,000 (95.2%) | 0 |
| **Slow slide from wk 5** (4-sig, 20w ramp, 36w) | Caught from wk 7+ | 1,000 / 1,000 (100.0%) | 1,000 / 1,000 (100.0%) | 0 |
| **Slow slide from wk 13** (4-sig, 20w ramp, 36w) | Caught from wk 15+ | 997 / 1,000 (99.7%) | 997 / 1,000 (99.7%) | 0 |
| **Lab slow slide from wk 13** (2-sig, 40w ramp, 52w) | Caught from wk 15+ | 1,000 / 1,000 (100.0%) | 1,000 / 1,000 (100.0%) | 0 |
| **Steady people, 26 weeks** | Total notices (per person) | 1,362 (1.362) | 1,362 (1.362) | 0 |
| | People told at least once | 714 / 1,000 (71.4%) | 714 / 1,000 (71.4%) | 0 |
| | Notices in wk 5 / wks 13–16 | 46 / 207 | 46 / 207 | 0 / 0 |
| **Steady people, 52 weeks** | Total notices (per person) | 3,037 (3.037) | 3,038 (3.038) | +1 (+0.001/p) |
| | People told at least once | 923 / 1,000 (92.3%) | 923 / 1,000 (92.3%) | 0 |
| | Notices in wk 5 / wks 13–16 | 50 / 202 | 50 / 203 | 0 / +1 |

*(On an expanded `N = 2,000` 26-week steady check, total notices were 2,762 vs. 2,763 — 1 extra notice across 52,000 steady person-weeks, on `seed = 1786`, where `hrv` drew an unusually high initial 4-week baseline and sat under it for 8 straight ordinary weeks before week 13.)*

---

### Exactly how the made-up people were built

All 8 active Rule 176 signals were generated on a daily grid starting Monday `2025-01-06` (same `START` as **me/test_notice_week.py**), using Python's `random.Random(seed)` with `seed = 0, 1, ..., 999` (`N = 1,000` per test). Daily draws are independent (`max(0.0, r.gauss(mean, mean * cv))` for body signals, Bernoulli draws for nights and counts):

- **Five `.body` signals** (means and daily CVs taken directly from `eight()` in **me/test_notice_week.py**):
  - `steps`: mean `9000`, `side = -1`, daily CV `0.30`
  - `sleep`: mean `420` min, `side = -1`, daily CV `0.13`
  - `resting`: mean `60` bpm, `side = +1`, daily CV `0.05`
  - `hrv`: mean `45` ms, `side = -1`, daily CV `0.18`
  - `daylight`: mean `50` min, `side = -1`, daily CV `0.60`
- **One `.nights` signal:** `phone after midnight` (`side = +1`), daily `1.0` with probability `0.15`, else `0.0`.
- **Two `.count` signals:** Amolo `opened` on each day independently with probability `0.70`; on opened days, `rough taps` (`side = +1`) and `in-the-moment tools` (`side = +1`) each draw `1.0` with probability `0.10`, else `0.0`.
- **Scenarios planted (day index `i = 0` is `2025-01-06`, 0-based start week `swk` means day `7 * swk`):**
  - **Steady:** no shift, all 8 signals at baseline for 26 weeks (`182` days) and 52 weeks (`364` days).
  - **5-signal permanent change:** for `i >= 7 * swk`, multiply daily means by `steps × 0.70`, `sleep × 0.82`, `resting × 1.12`, `hrv × 0.78`, `daylight × 0.65`. Horizon: 36 weeks for `swk ∈ {4, 5, 6, 7}` (weeks 5–8), 48 weeks for `swk = 16` (week 17).
  - **3-signal permanent change:** for `i >= 7 * swk`, multiply `steps × 0.72`, `sleep × 0.85`, `resting × 1.10`; all other 5 signals unchanged. Same horizons.
  - **Three-week rough patch:** for `7 * swk <= i < 7 * (swk + 3)`, multiply `steps × 0.65`, `sleep × 0.80`, `resting × 1.12`, `hrv × 0.78`. Tested at `swk = 4` (wks 5–7), `swk = 12` (wks 13–15), `swk = 16` (wks 17–19) over 26 weeks.
  - **Slow slide (4-signal, 20-week linear ramp):** for `i >= 7 * swk`, `frac = min(1.0, (i - 7 * swk) / 140)`, daily means shift linearly to `steps -40%`, `sleep -22%`, `resting +12%`, `hrv -25%`. Tested at `swk = 4` and `swk = 12` over 36 weeks.
  - **Lab slow slide (2-signal, 40-week linear ramp, matching **me/test_notice_week.py**):** for `i >= 84` (week 13), `frac = min(1.0, (i - 84) / 280)`, `steps -45%`, `sleep -25%` over 52 weeks.
  - **Onboarding gap check (`N = 200`):** 5-signal permanent change at `swk = 8` (week 9) with days `14..20` (week 3) deleted from all 5 body signals.

---

### What would prove this wrong

1. **Moderate early changes where signals dip before week 8 and never hit `maxWait`.** Look closely at the 3-signal table above: for a moderate shift (`steps -28%`, `sleep -15%`, `resting +10%`), the 1-line fix cut week-17 repeats by roughly 80% (`613–674` down to `118–136`), but **`~12–14%` still got a second notice at week 17**. Those are people whose noisy signal had one ordinary week during weeks 5–12, refreshed *normally* (`since >= block && under != true`) instead of via `waited >= maxWait`, left its `bases[0..3]` as `nil`, and then snapped back on at week 17. If real early life changes are mostly borderline/noisy across only 2–3 signals, `waited >= maxWait` won't catch the ones that take a normal refresh first.
2. **Real autocorrelation or an unlucky starting month in steady users.** Our made-up steady people draw i.i.d. daily noise, so hitting 8 consecutive `under` weeks in weeks 5–12 happened once in 2,000 people (`seed = 1786`). Real people starting Amolo during an unusually active/well-rested first month (e.g., a holiday or New Year's resolution) followed by their true ordinary routine *can* sit below their initial 4-week baseline for 8 straight weeks; under this fix, that single signal stays `under` through weeks 13–16 via slow-slide instead of clearing at week 13, slightly raising the chance of an extra notice in weeks 13–16 if a second signal blips.
3. **Your own two-year record (`python3 me/notice_week.py`).** I could not run the fix against your private `data/me/raw/` record. If your first 16 weeks contain an early 8-week run under baseline that changes your own notice count or shifts a drawn baseline step on **Here's you** (`HeldLine.swift` reads `Point.base` from `NoticeWeekBook.run`), that would show up immediately when you run `me/notice_week.py` and inspect the early held line.
4. **Changes that begin inside weeks 2–4 (before the first baseline is set) or gradual early changes.** If a life change starts mid-way through weeks 1–4, `B_1` averages old and new together, reducing the step size below `band` or delaying the first notice past week 8; this fix only addresses the `bases[0..3] == nil` cliff after a forced `maxWait` follow, not baseline contamination during weeks 1–4.
5. **Non-Gaussian / heavy-tailed signals (`daylight`, `rough taps`, `in-the-moment tools`) and real missing-day patterns.** Our generator used clipped Gaussians and fixed 70% app-open rates; real skewed distributions and clustered watch-off weeks could change how often a signal breaks its 8-week streak before `maxWait` fires.

## Sources
- raw.githubusercontent.com — https://raw.githubusercontent.com/covall-app/Amolo/main/cara_ios/Cara/NoticeWeek.swift
- api.github.com — https://api.github.com/repos/covall-app/Amolo/commits/536a3aa9b3a5c658ca93fe0035eef0c2a7b31722
- raw.githubusercontent.com — https://raw.githubusercontent.com/covall-app/Amolo/main/me/notice_week.py
- raw.githubusercontent.com — https://raw.githubusercontent.com/covall-app/Amolo/main/me/notice_week_fixture.py
- raw.githubusercontent.com — https://raw.githubusercontent.com/covall-app/Amolo/main/me/test_notice_week.py
- raw.githubusercontent.com — https://raw.githubusercontent.com/covall-app/Amolo/main/cara_ios/Cara/HeldLine.swift
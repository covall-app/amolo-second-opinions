### One change that fixes both faults

**Root cause of both faults:** After a lasting change, a person is already told at the start of the change, and after `maxWait` (8) weeks under, `base` follows to the new level (`B_new`). The problem is that `bases` still holds `B_old` for `slideWeeks` (12) more weeks. During those 12 weeks, the slow-slide check (`s.side * (v - then) > band && s.side * (b - then) > band / 2`) keeps firing even though `v` is sitting calmly at `B_new` (`direct` baseline check `s.side * (v - b) > band` is `false`):
1. **Early changers (weeks 5–8) are told twice:** `bases[0..3]` is `nil`, so the slow-slide check drops to `false` during weeks `s+8..16` (resetting `prev = false`) and snaps back to `true` at week 17.
2. **A separate new crash 10–16 weeks later is silenced (0–3% told):** Because the slow-slide check pins `hit = true` (`prev = true`) for 12 weeks after `base` follows, when a real new crash hits below `B_new`, `hit && !prev` stays `false`.

**The fix:** Keep `run` returning both `under` (baseline or slow-slide) and `direct` (baseline-only, `s.side * (v - b) > band`). In `decide`, after any `hit` week, **mute the slow-slide look-back for `slideWeeks + block` (16) weeks while keeping `direct` (against the current held baseline) live every single week.**

Why this works where both prior fixes failed:
- **Unlike backfilling `bases`:** `hit` drops to `false` the moment `base` follows to `B_new` (because `direct` is `false` and slow-slide is muted), so `prev` resets to `false` immediately and a separate new crash 10–16 weeks later is caught via `direct` at ~93–96%.
- **Unlike restarting `bases` on `waited >= maxWait`:** It does not depend on every shifted signal hitting `maxWait` on the same week. Signals that dipped once and refreshed normally, gentle signals that never hit `maxWait`, and `maxWait` signals are all muted together for the 16 weeks it takes `B_old` to age out of `bases` (up to `block` = 4 weeks to refresh + `slideWeeks` = 12 weeks in `bases`).
- **Why slow slides and rough patches stay intact:** Before a notice fires, `quiet == 0`, so the slow-slide look-back is 100% untouched. Rough patches are caught by `direct`, which is never muted. `HeldLine.swift` and `run`'s `.base` output are completely unchanged.

---

### Exact lines to change

#### **cara_ios/Cara/NoticeWeek.swift**

Line 24 — add `direct` to `Point`:
```swift
// Before:
    struct Point: Equatable { let value: Double?; let base: Double?; let under: Bool? }
// After:
    struct Point: Equatable { let value: Double?; let base: Double?; let under: Bool?; let direct: Bool? }
```

Lines 66, 77, 84 — record `direct` (`u` before the slow-slide check) in `run`:
```swift
// Before (line 66):
            var under: Bool? = nil
// After:
            var under: Bool? = nil, direct: Bool? = nil
```
```swift
// Before (line 77):
                var u = s.side * (v - b) > band
// After:
                var u = s.side * (v - b) > band; direct = u
```
```swift
// Before (line 84):
            out.append(Point(value: v, base: base, under: under))
// After:
            out.append(Point(value: v, base: base, under: under, direct: direct))
```

Lines 110–116 — mute slow-slide (keep `direct` live) for `slideWeeks + block` weeks after a `hit` in `decide`:
```swift
// Before:
        var out: [Week] = [], prev = false
        for (i, w) in weeks.enumerated() {
            let readable = runs.filter { $0.1[i].under != nil }.map(\.0), under = runs.filter { $0.1[i].under == true }.map(\.0)
            let hit = readable.count >= agree && under.count >= agree
            out.append(Week(start: w, readable: readable, under: under, notice: hit && !prev))
            prev = hit
        }
// After:
        var out: [Week] = [], prev = false, quiet = 0
        for (i, w) in weeks.enumerated() {
            let readable = runs.filter { $0.1[i].under != nil }.map(\.0)
            let under = runs.filter { (quiet > 0 ? $0.1[i].direct : $0.1[i].under) == true }.map(\.0)
            let hit = readable.count >= agree && under.count >= agree
            out.append(Week(start: w, readable: readable, under: under, notice: hit && !prev))
            prev = hit
            quiet = hit ? slideWeeks + block : max(0, quiet - 1)
        }
```

#### Matching lab change in **me/notice_week.py** (keeps 3-tuple unpacking in **me/test_notice_week.py** intact)

```python
# run signature & loop (lines 45, 50, 61, 67):
def run(sig, weeks, with_direct=False):
    ...
    for v in vals:
        under = direct = None
        if base is not None and v is not None:
            ...
            direct = (dev > band) if sig.kind == 'clock' else (sig.side * (v - base) > band)
            under = direct
            ...
        out.append((v, base, under, direct) if with_direct else (v, base, under))

# decide (lines 80–87):
    runs = {s.name: run(s, weeks, with_direct=True) for s in signals}
    out, prev, quiet = [], False, 0
    for i, w in enumerate(weeks):
        readable = [n for n, r in runs.items() if r[i][2] is not None]
        under = [n for n, r in runs.items() if (r[i][3] if quiet > 0 else r[i][2])]
        hit = len(readable) >= AGREE and len(under) >= AGREE
        out.append((w, readable, under, hit and not prev))
        prev = hit
        quiet = (SLIDE_WEEKS + BLOCK) if hit else max(0, quiet - 1)
```

*(Existing lab suite & fixtures: all **me/test_notice_week.py** 30-person checks pass — `steady > 1`: 2/30, `hard month`: 30/30 with max 1, `slow slide`: 30/30, `watch off`: 30/30 zero. On **me/notice_week_fixture.py**, `steady` `[10]`, `hard month` `[21]`, `watch off` `[]`, and `app only` `[21]` are identical; `slow slide` improves from 5 notices `[29, 34, 37, 39, 43]` to 2 notices `[29, 46]` — regenerate `notice_week.json` once.)*

---

### Before and after numbers (`N = 1,000` made-up people per test)

#### 1. Steady people (nothing changed — the chance reference for every table below)

| Window | Before | After |
|---|---:|---:|
| **26 weeks** — notices per person (any notice) | 1.388 (73.9%) | **1.206** (73.9%) |
| **52 weeks** — notices per person (any notice) | 3.034 (92.7%) | **2.485** (92.7%) |
| **13-week chance rate** — weeks 14–26 (matches wk-6 repeat window) | 60.4% | **55.8%** |
| **13-week chance rate** — weeks 25–37 (matches wk-17 repeat window) | 59.4% | **51.9%** |
| **4-week chance rate** — wk 16–19 / wk 18–21 / wk 22–25 | 26.3% / 29.6% / 28.6% | **21.8% / 23.3% / 21.8%** |
| **4-week chance rate** — wk 27–30 / wk 29–32 / wk 33–36 | 27.1% / 25.0% / 25.1% | **20.3% / 19.3% / 20.3%** |

#### 2. Lasting changes — repeat notices in the 13 weeks after the 8-week follow (`swk+8..swk+20`)

*Every single cell after the fix sits **below** the matching 13-week steady chance rate (`55.8%` for wk 6, `51.9%` for wk 17).*

| Change type & start | First notice in first 8w (Before → After) | Repeat in next 13w: **Before** | Repeat in next 13w: **After** | Nothing changed (same 13w: Before → After) |
|---|---:|---:|---:|---:|
| **Big (4 signals) @ wk 6** | 96.5% → 96.5% | **99.8%** (`@wk17`: 93.9%) | **43.0%** (`@wk17`: 4.4%) | 60.4% → 55.8% |
| **Big (4 signals) @ wk 17** | 96.0% → 96.0% | **0.9%** *(silenced)* | **39.9%** | 59.4% → 51.9% |
| **Small (steps + sleep) @ wk 6** | 89.5% → 89.5% | **98.7%** (`@wk17`: 75.9%) | **51.6%** (`@wk17`: 9.8%) | 60.4% → 55.8% |
| **Small (steps + sleep) @ wk 17** | 97.0% → 96.6% | **52.4%** | **42.2%** | 59.4% → 51.9% |
| **Gentle (4 signals) @ wk 6** | 95.4% → 95.4% | **99.8%** (`@wk17`: 77.3%) | **45.3%** (`@wk17`: 6.1%) | 60.4% → 55.8% |
| **Gentle (4 signals) @ wk 17** | 97.1% → 97.0% | **68.7%** | **43.5%** | 59.4% → 51.9% |

*(Note: on **Big @ wk 17** before the fix, the 0.9% repeat rate was not a good thing — it was the 12-week silence locking `prev = true`, as Table 3 proves immediately below.)*

#### 3. Separate new 3-week crash starting 10, 12, 14, or 16 weeks after the lasting change

*Caught = any notice in the 4-week window `[crash_start .. crash_start + 3]`. In the same 4-week windows, people where nothing changed get a notice **25.0–29.6% Before / 19.3–23.3% After** by chance.*

| Change type & start | Crash `+10w` (Before → After) | Crash `+12w` (Before → After) | Crash `+14w` (Before → After) | Crash `+16w` (Before → After) | Nothing changed (4w: Before → After) |
|---|---:|---:|---:|---:|---:|
| **Big (4 sig) @ wk 6** | 94.4%* → **94.0%** | **0.3%** → **94.6%** | **0.1%** → **93.8%** | **1.5%** → **92.8%** | 26.3–29.6% → 21.8–23.3% |
| **Big (4 sig) @ wk 17** | **0.0%** → **94.5%** | **0.0%** → **95.3%** | **0.0%** → **94.2%** | **0.0%** → **94.6%** | 25.0–27.1% → 19.3–20.3% |
| **Small (steps+sleep) @ wk 6** | 94.6%* → **94.6%** | **18.8%** → **89.4%** | **16.2%** → **92.8%** | **35.4%** → **93.2%** | 26.3–29.6% → 21.8–23.3% |
| **Small (steps+sleep) @ wk 17** | **9.9%** → **94.5%** | **9.1%** → **95.7%** | **7.0%** → **94.3%** | **7.3%** → **95.3%** | 25.0–27.1% → 19.3–20.3% |
| **Gentle (4 sig) @ wk 6** | 93.9%* → **93.8%** | **18.2%** → **92.9%** | **17.2%** → **94.0%** | **39.0%** → **93.9%** | 26.3–29.6% → 21.8–23.3% |
| **Gentle (4 sig) @ wk 17** | **10.0%** → **92.7%** | **10.3%** → **95.2%** | **10.9%** → **94.3%** | **12.0%** → **94.8%** | 25.0–27.1% → 19.3–20.3% |

*\*Why `Before` caught `+10w` on week-6 changes: week 6 + 10 = week 16, which happens to fall inside the `bases[0..3] == nil` gap right before week 17's spurious second notice — once week 17 arrives (`+12w`, `+14w`, `+16w`), `Before` collapses to 0.1–1.5% on big changes.*

#### 4. Three-week rough patches and slow slides

| Test | Before | After | Nothing changed (same window: Before → After) |
|---|---:|---:|---:|
| **3-week rough patch, wks 5–7** (26w) | 100.0% | **100.0%** | 17.7% → 17.7% |
| **3-week rough patch, wks 13–15** (26w) | 94.2% | **94.2%** | 19.8% → 19.8% |
| **3-week rough patch, wks 17–19** (26w) | 95.7% | **95.7%** | 29.3% → 22.7% |
| **3-sig lab slow slide** (40w, steps -45% / sleep -25% @ wk 13) | 100.0% | **100.0%** | 17.5% → 17.5% |
| **3-sig gentle slow slide** (24w, steps -28% / sleep -15% @ wk 13) | 99.8% | **99.8%** | 12.5% → 12.4% |
| **8-sig lab slow slide** (40w, steps -45% / sleep -25% @ wk 13) | 100.0% | **100.0%** | 89.2% → 87.8% |
| **8-sig short slow slide** (16w, steps -30% / sleep -18% @ wk 17) | 100.0% | **100.0%** | 71.0% → 66.4% |

*Adversarial compound test (`N = 250`, clean 3-signal people):* a **3-week rough patch in weeks 10–12 followed immediately by a slow slide starting week 14**:
- **Rough patch → 40-week slow slide (-45%/-25%):** 100.0% → **100.0%**
- **Rough patch → 16-week slow slide (-30%/-18%):** 99.6% → **98.4%** *(see falsification point #1 below)*

---

### How the made-up people were built

Every cohort uses `N = 1,000` independent synthetic people (`random.Random(seed)` for `seed = 0..999`), starting Monday `2025-01-06` (`START` from **me/test_notice_week.py**). Day index `i = 0` is `2025-01-06`; 0-based start week `swk` begins on day `7 * swk` (`swk = 5` is week 6; `swk = 16` is week 17).

- **8-signal people** (used for steady, all lasting changes, all crashes, all 3-week rough patches, and 8-signal slow slides):
  - Five `.body` signals, i.i.d. daily `max(0.0, gauss(mean, mean * cv))` using the exact means and daily CVs from `eight()` in **me/test_notice_week.py**: `steps` (9000, `side = -1`, CV `0.30`), `sleep` (420 min, `-1`, `0.13`), `resting` (60 bpm, `+1`, `0.05`), `hrv` (45 ms, `-1`, `0.18`), `daylight` (50 min, `-1`, `0.60`).
  - One `.nights` signal: `phone after midnight` (`side = +1`), daily Bernoulli `1.0` with `p = 0.15`.
  - Two `.count` signals: `opened` daily Bernoulli `p = 0.70`; on opened days, `rough taps` (`+1`) and `in-the-moment tools` (`+1`) each draw `1.0` with `p = 0.10`.
- **3-signal people** (used for uncontaminated slow-slide checks, matching `person()` in **me/test_notice_week.py** so random `daylight`/`hrv` notices don't inflate slow-slide detection): `steps` (10000, `-1`, CV `0.25`), `sleep` (420, `-1`, `0.08`), `resting` (60, `+1`, `0.04`).
- **Planted scenarios (applied multiplicatively to daily means):**
  - **Big lasting change (4 signals):** for `i >= 7 * swk`, `steps × 0.70`, `sleep × 0.82`, `resting × 1.12`, `hrv × 0.78`.
  - **Small lasting change (2 signals):** for `i >= 7 * swk`, `steps × 0.70`, `sleep × 0.82`.
  - **Gentle lasting change (4 signals):** for `i >= 7 * swk`, `steps × 0.82`, `sleep × 0.90`, `resting × 1.07`, `hrv × 0.86`.
  - **Separate new crash** (and **3-week rough patch**): for 21 days `7 * c <= i < 7 * (c + 3)`, multiply the current mean by `steps × 0.65`, `sleep × 0.80`, `resting × 1.12`, `hrv × 0.78`. Placed at `c = swk + 10, +12, +14, +16` after the lasting change (horizon `swk + 24` weeks).
  - **Slow slides:** linear ramp `frac = min(1.0, (i - 7 * swk) / (7 * dur))` on `steps` and `sleep` from `swk = 12` or `16`.

---

### What would prove this wrong

1. **A short, shallow slow slide starting immediately after a brief notice.** Because `quiet` mutes the slow-slide look-back for 16 weeks after *any* `hit` (including a 1-week steady false notice or a 3-week rough patch), a slow slide that starts right after a rough patch and finishes in ≤ 16 weeks before flattening can lose part of its slow-slide window (in our 3-signal adversarial test of a 3-week rough patch at weeks 10–12 followed immediately by a 16-week slide at weeks 14–29, detection dipped from 99.6% to 98.4%; on a 40-week slide it stayed 100.0%). If real people frequently follow a brief rough patch with a short, shallow 12–16 week slide that never crosses `direct`, a global 16-week mute would miss some of them.
2. **A slow slide on an 8-signal user interrupted by an unrelated false notice.** In our 8-signal 16-week slide test, `any_notice` stayed 100.0%, but notices where specifically `steps` and `sleep` were both `under` dropped from 95.2% to 67.2% because an earlier random notice on two unrelated signals (e.g., `daylight` + `phone after midnight`) triggered the global 16-week slow-slide mute. If you want Amolo to still tell someone specifically about `steps + sleep` sliding even after an unrelated notice on `daylight + hrv`, a per-signal reset would be needed instead of a global `quiet` counter.
3. **Baseline refresh timing inside `run()` during the 12 weeks after a follow.** Because `run()` itself still sets `under = true` via slow-slide during weeks `s+8..s+19`, `base` stays held at `B_new` for 8 weeks after following instead of refreshing every 4 weeks. That doesn't hurt a sudden crash (which crosses `direct` against `B_new`), and keeps **HeldLine.swift** untouched, but if someone *recovers* partway back toward `B_old` during weeks `s+8..s+15` (still below `B_old`, above `B_new`), `base` won't follow them upward until 8 weeks pass.
4. **A gentle lasting change that sits silent for > 4 weeks between its last `hit` week and a late signal's refresh.** `quiet = slideWeeks + block` (16 weeks) assumes every shifted signal refreshes within `block` (4) weeks after `hit` ends so `B_old` ages out of `bases` within 16 weeks. If one signal is delayed by missing/watch-off weeks so it refreshes 6–8 weeks after `hit` ended, `B_old` can still be in `bases` at week 17 after `hit` and fire once `quiet` hits 0.
5. **Your own two-year record (`python3 me/notice_week.py`).** Because I cannot run against your private `data/me/raw/` record, check whether muting slow-slide for 16 weeks after a notice suppresses any real second episode in your 125 weeks that you actually wanted Amolo to flag.
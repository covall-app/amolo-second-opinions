# Single Fix for Early Repeat Notices and Post-Change Crash Silence (`NoticeWeek.swift`)

Problem: after a lasting change, Amolo's baseline follows after 8 weeks, but the 12-week look-back keeps the person "under" for months. That causes two faults: early changers are told twice, and a separate new crash 10 to 16 weeks after the change is told only 0 to 3% of the time.

---

## 1. Exact lines to change

**File:** `cara_ios/Cara/NoticeWeek.swift` (lines 62-118: split `run` into `eval` + `step` over a small `State` struct, add `told = false`, and step all signals week-by-week in `decide`)

```diff
--- a/cara_ios/Cara/NoticeWeek.swift
+++ b/cara_ios/Cara/NoticeWeek.swift
@@ -59,62 +59,74 @@
         return s.count % 2 == 1 ? s[m] : (s[m - 1] + s[m]) / 2
     }
 
-    static func run(_ s: Signal, weeks: [String]) -> [Point] {
-        var out: [Point] = [], held: [Double] = [], base: Double? = nil, since = 0, devs: [Double] = [], first4: [Double] = [], waited = 0, bases: [Double?] = []
-        for w in weeks {
-            let v = value(s, start: w)
-            var under: Bool? = nil
-            if let b = base, let v {
-                // rule 219 (his "yes go ahead with the week 5 fix"): the first four weeks' own wobble, until four ordinary weeks are known
-                let known = devs.count >= block ? devs : first4 + devs
-                let dev = abs(v - b), wob = wobble * median(known)
-                let band: Double
-                switch s.kind {
-                case .body: band = max(share, wob) * abs(b)
-                case .nights: band = max(nightsLeast, wob)
-                case .count: band = max(countLeast, wob)
-                }
-                var u = s.side * (v - b) > band
-                if !u { devs.append(s.kind == .body && b != 0 ? dev / abs(b) : dev) }        // only ordinary weeks set the wobble
-                if bases.count >= slideWeeks, let then = bases[bases.count - slideWeeks],
-                   s.side * (v - then) > band, s.side * (b - then) > band / 2 { u = true }        // the slow slide
-                under = u
+    private struct State {
+        var held: [Double] = [], base: Double? = nil, since = 0, devs: [Double] = [], first4: [Double] = [], waited = 0, bases: [Double?] = [], told = false
+    }
+
+    private static func eval(_ st: inout State, _ v: Double?, _ s: Signal) -> Point {
+        var under: Bool? = nil
+        if let b = st.base, let v {
+            // rule 219 (his "yes go ahead with the week 5 fix"): the first four weeks' own wobble, until four ordinary weeks are known
+            let known = st.devs.count >= block ? st.devs : st.first4 + st.devs
+            let dev = abs(v - b), wob = wobble * median(known)
+            let band: Double
+            switch s.kind {
+            case .body: band = max(share, wob) * abs(b)
+            case .nights: band = max(nightsLeast, wob)
+            case .count: band = max(countLeast, wob)
             }
-            bases.append(base)
-            out.append(Point(value: v, base: base, under: under))
-            guard let v else { continue }
-            held.append(v); since += 1
-            if base == nil {
-                if held.count >= block {
-                    let four = Array(held.suffix(block)), sum = four.reduce(0, +), b = sum / Double(block)
-                    base = b; since = 0
-                    // rule 219: each week against the average of the other three, never one it is in
-                    first4 = four.map { abs($0 - (sum - $0) / Double(block - 1)) / (s.kind == .body && b != 0 ? abs(b) : 1) }
-                }
-            } else {
-                waited = under == true ? waited + 1 : 0
-                if (since >= block && under != true) || waited >= maxWait {
-                    base = held.suffix(block).reduce(0, +) / Double(block); since = 0; waited = 0
-                }
+            var u = s.side * (v - b) > band
+            if !u { st.devs.append(s.kind == .body && b != 0 ? dev / abs(b) : dev) }        // only ordinary weeks set the wobble
+            if st.bases.count >= slideWeeks, let then = st.bases[st.bases.count - slideWeeks],
+               s.side * (v - then) > band, s.side * (b - then) > band / 2 { u = true }        // the slow slide
+            under = u
+        }
+        st.bases.append(st.base)
+        return Point(value: v, base: st.base, under: under)
+    }
+
+    private static func step(_ st: inout State, _ v: Double?, _ under: Bool?, _ hit: Bool, _ s: Signal) {
+        guard let v else { return }
+        st.held.append(v); st.since += 1
+        if st.base == nil {
+            if st.held.count >= block {
+                let four = Array(st.held.suffix(block)), sum = four.reduce(0, +), b = sum / Double(block)
+                st.base = b; st.since = 0
+                // rule 219: each week against the average of the other three, never one it is in
+                st.first4 = four.map { abs($0 - (sum - $0) / Double(block - 1)) / (s.kind == .body && b != 0 ? abs(b) : 1) }
+            }
+        } else {
+            if hit && under == true { st.told = true }
+            st.waited = under == true ? st.waited + 1 : 0
+            if (st.since >= block && under != true) || st.waited >= maxWait {
+                if st.told { st.bases = []; st.told = false }
+                st.base = st.held.suffix(block).reduce(0, +) / Double(block); st.since = 0; st.waited = 0
             }
         }
+    }
+
+    static func run(_ s: Signal, weeks: [String]) -> [Point] {
+        var st = State(), out: [Point] = []
+        for w in weeks {
+            let v = value(s, start: w), p = eval(&st, v, s)
+            out.append(p); step(&st, v, p.under, false, s)
+        }
         return out
     }
 
     /// Every week from the one holding `first` to the last that ends on or before `last`.
     static func decide(_ signals: [Signal], first: String, last: String) -> [Week] {
         guard let f = weekStart(first), let fn = number(f), let ln = number(last) else { return [] }
         var weeks: [String] = [], w = fn
         while w + 6 <= ln { weeks.append(day(w)); w += 7 }
-        let runs = signals.map { ($0.name, run($0, weeks: weeks)) }
-        var out: [Week] = [], prev = false
-        for (i, w) in weeks.enumerated() {
-            let readable = runs.filter { $0.1[i].under != nil }.map(\.0), under = runs.filter { $0.1[i].under == true }.map(\.0)
+        var states = signals.map { _ in State() }, out: [Week] = [], prev = false
+        for w in weeks {
+            let vs = signals.map { value($0, start: w) }
+            let pts = signals.indices.map { eval(&states[$0], vs[$0], signals[$0]) }
+            let readable = signals.indices.filter { pts[$0].under != nil }.map { signals[$0].name }
+            let under = signals.indices.filter { pts[$0].under == true }.map { signals[$0].name }
             let hit = readable.count >= agree && under.count >= agree
             out.append(Week(start: w, readable: readable, under: under, notice: hit && !prev))
             prev = hit
+            for j in signals.indices { step(&states[j], vs[j], pts[j].under, hit, signals[j]) }
         }
         return out
     }
```

*(Mirror in `me/notice_week.py`: step signals week-by-week in `decide` with the same `told` flag, clearing `bases = []` on baseline refresh when `told` is true, while leaving `run` untouched for Rule 179 and Rule 219 checks.)*

**Why this fixes both faults without repeating:**
Previously, restarting the 12-week look-back only cleared `bases` when a signal hit 8 unbroken weeks under (`waited >= maxWait`). Any signal that bounced for one noisy week refreshed via the normal 4-week update (`since >= 4`), kept its old 12-week baseline, and stayed stuck "under" for 12 more weeks, causing repeat notices and silencing new crashes. By marking each signal `told = true` whenever it is under during a notice (`hit == true`) and clearing its 12-week look-back (`bases = []`) on its very next baseline refresh (whether 4-week or 8-week), every signal that drove the notice lets go of the old baseline cleanly. Because `told` stays `false` until a notice actually fires, slow slides and rough patches are untouched until they are caught.

---

## 2. Before and after numbers (N = 2,000 synthetic people per scenario)

### A. Lasting changes (repeat rate over the 13 weeks `sw+8..sw+20`, and separate new crash 10 to 16 weeks later)

| Scenario | Metric | Before (current) | Nothing-changed (current) | After (fix) | Nothing-changed (fix) |
|---|---|---:|---:|---:|---:|
| **BIG (4 sigs), wk 6** | First notice (wk 6-9) | 94.8% | - | 94.8% | - |
| | Repeat, no 2nd crash (wk 14-26) | **99.9%** | 61.8% | **58.1%** | 59.6% |
| | 2nd crash +10..16w (pooled; +10/+12/+14/+16w) | **23.9%** (92.8 / 0.2 / 0.2 / 2.2%) | 28.7% | **90.6%** (92.6 / 88.6 / 88.8 / 92.4%) | 24.2% |
| **SMALL (steps+sleep), wk 6** | First notice (wk 6-9) | 89.1% | - | 89.1% | - |
| | Repeat, no 2nd crash (wk 14-26) | **99.7%** | 61.8% | **57.2%** | 59.6% |
| | 2nd crash +10..16w (pooled; +10/+12/+14/+16w) | **35.9%** (93.6 / 11.4 / 10.0 / 28.4%) | 28.7% | **91.7%** (93.6 / 89.2 / 89.8 / 94.0%) | 24.2% |
| **GENTLE (4 sigs), wk 6** | First notice (wk 6-9) | 87.2% | - | 87.2% | - |
| | Repeat, no 2nd crash (wk 14-26) | **98.2%** | 61.8% | **65.6%** | 59.6% |
| | 2nd crash +10..16w (pooled; +10/+12/+14/+16w) | **48.8%** (94.0 / 25.6 / 25.2 / 50.2%) | 28.7% | **85.9%** (93.8 / 80.2 / 76.6 / 93.0%) | 24.2% |
| **BIG (4 sigs), wk 17** | First notice (wk 17-20) | 94.3% | - | 94.3% | - |
| | Repeat, no 2nd crash (wk 25-37) | **2.0%** | 60.4% | **52.9%** | 55.9% |
| | 2nd crash +10..16w (pooled; +10/+12/+14/+16w) | **0.0%** (0.0 / 0.0 / 0.0 / 0.0%) | 27.3% | **94.1%** (91.0 / 95.8 / 94.2 / 95.4%) | 23.6% |
| **SMALL (steps+sleep), wk 17** | First notice (wk 17-20) | 93.1% | - | 93.1% | - |
| | Repeat, no 2nd crash (wk 25-37) | **33.5%** | 60.4% | **52.3%** | 55.9% |
| | 2nd crash +10..16w (pooled; +10/+12/+14/+16w) | **4.7%** (6.0 / 5.2 / 3.0 / 4.4%) | 27.3% | **93.6%** (92.0 / 92.8 / 95.2 / 94.4%) | 23.6% |
| **GENTLE (4 sigs), wk 17** | First notice (wk 17-20) | 95.2% | - | 95.2% | - |
| | Repeat, no 2nd crash (wk 25-37) | **83.2%** | 60.4% | **56.5%** | 55.9% |
| | 2nd crash +10..16w (pooled; +10/+12/+14/+16w) | **18.2%** (19.0 / 19.2 / 16.6 / 18.2%) | 27.3% | **91.4%** (88.4 / 93.0 / 91.2 / 93.0%) | 23.6% |

*(Note: on week 6 under current code, the `+10w` crash number looks high at 92.8-94.0% only because the week-17 false repeat lands inside weeks 16-19; at `+12w`, `+14w`, and `+16w`, current drops to 0.2-2.2% on BIG changes.)*

### B. Rough patches, slow slides, steady people, and Rule 219 checks

| Test | Before (current) | After (fix) |
|---|---|---|
| **3-week rough patch, wk 6-8** (nothing-changed chance) | 94.3% (20.8%) | **94.3%** (20.8%) |
| **3-week rough patch, wk 14-16** (nothing-changed chance) | 93.5% (21.6%) | **93.5%** (20.8%) |
| **3-week rough patch, wk 22-24** (nothing-changed chance) | 90.7% (26.1%) | **92.5%** (22.7%) |
| **Slow slide: 4-sig 12w from wk 5** (avg lag; nothing-changed) | 100.0% (+5.3w; 61.6%) | **100.0%** (+5.3w; 61.6%) |
| **Slow slide: 4-sig 16w from wk 9** (avg lag; nothing-changed) | 100.0% (+5.5w; 72.6%) | **100.0%** (+5.5w; 72.0%) |
| **Slow slide: 2-sig 16w from wk 9** (avg lag; nothing-changed) | 100.0% (+7.0w; 73.2%) | **100.0%** (+7.0w; 72.8%) |
| **Slow slide: 4-sig gentle 16w from wk 9** (avg lag; nothing-changed) | 100.0% (+6.6w; 71.8%) | **100.0%** (+6.6w; 71.4%) |
| **Steady normal** (6 mo avg & % 1+ / 1 yr avg & % 1+) | 1.417 (74.3%) / 3.212 (93.3%) | **1.296** (74.3%) / **2.830** (93.3%) |
| **Steady noisy** (6 mo avg & % 1+ / 1 yr avg & % 1+) | 1.736 (80.2%) / 3.833 (96.0%) | **1.565** (80.2%) / **3.317** (96.0%) |
| **All 6 Rule 219 unit checks** (`me/test_notice_week.py`) | 6/6 PASS | **6/6 PASS** |

---

## 3. Exactly how the made-up people were built

Exact Python port of `NoticeWeek.swift` (with Rule 219), run on **N = 2,000 synthetic people per scenario** with fixed `random.Random` seeds. Every person has all 8 Amolo signals built day by day across Monday-Sunday weeks:

- **5 body signals** (daily Gaussian draw truncated at `>= 0.1`, averaged per 7-day week):
  - `steps` (side `-1`): personal mean ~ Uniform(6,000, 11,000) steps/day, daily CV = `0.25 * cv_scale`
  - `sleep` (side `-1`): personal mean ~ Uniform(370, 470) min/night, daily CV = `0.12 * cv_scale`
  - `resting` (side `+1`): personal mean ~ Uniform(54, 70) bpm, daily CV = `0.045 * cv_scale`
  - `hrv` (side `-1`): personal mean ~ Uniform(32, 65) ms, daily CV = `0.16 * cv_scale`
  - `daylight` (side `-1`): personal mean ~ Uniform(25, 70) min/day, daily CV = `0.45 * cv_scale`
- **1 phone signal (`nights`, side `+1`):** daily Bernoulli with personal probability ~ Uniform(0.05, 0.25), averaged over the 7-day week.
- **2 app-count signals (`rough`, `reach`, both side `+1`):** app opened each day with probability `0.85`; weekly sum of daily Bernoulli taps on opened days, each with personal probability ~ Uniform(0.05, 0.20) (weeks with 0 opens return `nil`).

**Shift sizes, week windows, and RNG seeds:**
- **BIG lasting change (4 signals):** `steps * 0.72`, `sleep * 0.80`, `resting * 1.08`, `hrv * 0.80` from `sw` onward (wk 6: 30 weeks, seed `10600`; wk 17: 41 weeks, seed `11700`).
- **SMALL lasting change (2 signals):** `steps * 0.72`, `sleep * 0.80` from `sw` onward (wk 6: seed `10601`; wk 17: seed `11701`).
- **GENTLE lasting change (4 signals):** `steps * 0.84`, `sleep * 0.89`, `resting * 1.045`, `hrv * 0.88` from `sw` onward (wk 6: seed `10602`; wk 17: seed `11702`).
- **Separate new crash (10 to 16 weeks after `sw`):** 3-week multiplicative drop (`steps * 0.75`, `sleep * 0.82`, `resting * 1.07`, `hrv * 0.82`) on top of the lasting change at offsets `+10w`, `+12w`, `+14w`, and `+16w` (500 people per offset = 2,000 total per combo); detection window is `[crash_wk .. crash_wk + 3]`.
- **Nothing-changed chance baselines:** 2,000 steady people (`cv_scale = 1.0`) per start week (seeds `90006` and `90017`), measured in the exact same repeat window (`sw+8..sw+20`) and crash windows (`sw+offset..sw+offset+3`).
- **Three-week rough patches:** 30 weeks, `steps * 0.78`, `sleep * 0.85`, `resting * 1.06`, `hrv * 0.84` for 3 weeks starting at wk 6 (seed `30006`), wk 14 (seed `30014`), and wk 22 (seed `30022`); steady baselines use `seed + 500`.
- **Slow slides:** linear ramp over 12 or 16 weeks: 4-sig 12w wk 5 (`-25%/-20%/+8%/-20%`, seed `40001`), 4-sig 16w wk 9 (same deltas, seed `40002`), 2-sig 16w wk 9 (`steps -22%, sleep -18%`, seed `40003`), 4-sig gentle 16w wk 9 (`-16%/-12%/+5%/-14%`, seed `40004`); steady baselines use `seed + 500`.
- **Steady people:** 52 weeks (measured at 26w and 52w); normal `cv_scale = 1.0` (seed `50001`), noisy `cv_scale = 1.8` (seed `50002`).

---

## 4. What would prove this wrong

- **A new very gentle slow slide starting right after a notice:** Clearing `bases = []` turns off the 12-week slow-slide look-back on those specific signals for the next 12 weeks. A sharp new crash during weeks +10 to +16 is caught directly by the normal band check (86-94%), but if someone settled for 8 weeks and then began a very gentle slow slide on those exact same signals within the next 12 weeks, the 12-week look-back would not be active yet to catch it until 12 weeks after the refresh.
- **Drawn grey line vs decision split (Rule 179):** Because `run` is left untouched (so each chart's grey line never depends on other signals), a chart's per-signal `under` flag could still be `true` via its 12-week look-back for a few weeks after `decide` has already cleared that signal's look-back. If the UI ever displays per-signal "under" badges straight from `run`, they could briefly disagree with `decide`.
- **Staggered gentle changes in week 6 (`65.6%` vs `59.6%` steady):** On a gentle early change in week 6, repeat notices drop from 98.2% to 65.6%, still about 6 percentage points above the 59.6% nothing-changed rate. That happens when one signal did not cross the threshold during the week-6 notice (`told = false`) and then crossed later around weeks 14 to 17.
- **Real-world correlation, watch-off gaps, and Alan's 2-year record:** Synthetic people use independent daily noise with no day-of-week pattern, no seasonal drift, and no shared shocks across signals. Running the matching `me/notice_week.py` change on Alan's real two-year Apple Health history is the real-world check that could surface an edge case made-up people missed.

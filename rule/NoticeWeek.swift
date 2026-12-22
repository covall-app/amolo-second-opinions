import Foundation

// ── Rule 176 (lpm/CARA_READERS.md §176; 18 Dec 2026, his "the baseline stays the same and refreashes to a new one for a few weeks
//    and then when someone goes under it for a week or so then the lab looks at everything going on and then makes a desision with
//    to send the notifaction", and "no watch and still uses the app counts remember the tools"). The lab first: me/notice_week.py,
//    line for line; checks/notice_week_main.swift holds this to the lab's own answers. Plain numbers in and out: names no other type.
//
//    Each thing read has its own baseline, held still: the average of its first four held weeks, refreshed every four weeks to the
//    last four, except while the latest week is under it (after eight weeks under, it follows). A week is under it when it sits past
//    the baseline on the hard side by more than its band, or past where the line was twelve weeks ago (the slow slide). The notice
//    only when 2 or more things are under it in the same week; a run is told once. Weeks run Monday to Sunday, the same for all. ──
enum NoticeWeekBook {
    static let anchor = "2024-07-22"        // a Monday
    static let block = 4, weekLeast = 4, agree = 2, maxWait = 8, slideWeeks = 12
    static let share = 0.05, wobble = 2.5, countLeast = 2.0, nightsLeast = 1.0 / 7

    enum Kind: String { case body, nights, count }
    struct Signal {
        let name: String, kind: Kind, side: Double
        let days: [String: Double]
        let opened: Set<String>        // the days Amolo was used (counts only); empty for the rest
    }
    struct Week: Equatable { let start: String; let readable: [String]; let under: [String]; let notice: Bool }
    struct Point: Equatable { let value: Double?; let base: Double?; let under: Bool? }

    // ── days as whole numbers, so the weeks are exact ──
    private static let utc: Calendar = { var c = Calendar(identifier: .gregorian); c.timeZone = TimeZone(identifier: "UTC")!; return c }()
    static func number(_ day: String) -> Int? {
        let p = day.split(separator: "-").compactMap { Int($0) }
        guard p.count == 3, let d = utc.date(from: DateComponents(year: p[0], month: p[1], day: p[2])) else { return nil }
        return Int((d.timeIntervalSince1970 / 86_400).rounded())
    }
    static func day(_ n: Int) -> String {
        let c = utc.dateComponents([.year, .month, .day], from: Date(timeIntervalSince1970: Double(n) * 86_400))
        return String(format: "%04d-%02d-%02d", c.year ?? 0, c.month ?? 0, c.day ?? 0)
    }
    /// The Monday that starts this day's week.
    static func weekStart(_ d: String) -> String? {
        guard let n = number(d), let a = number(anchor) else { return nil }
        let k = (n - a) >= 0 ? (n - a) / 7 : -((a - n + 6) / 7)
        return day(a + 7 * k)
    }

    static func value(_ s: Signal, start: String) -> Double? {
        guard let n = number(start) else { return nil }
        let ds = (0..<7).map { day(n + $0) }
        if s.kind == .count {
            let used = ds.filter { s.opened.contains($0) }
            guard !used.isEmpty else { return nil }        // ⛔ a week with no use is couldn't tell, never "less"
            return used.reduce(0) { $0 + (s.days[$1] ?? 0) }
        }
        let v = ds.compactMap { s.days[$0] }
        return v.count >= weekLeast ? v.reduce(0, +) / Double(v.count) : nil
    }

    private static func median(_ x: [Double]) -> Double {
        guard !x.isEmpty else { return 0 }
        let s = x.sorted(), m = s.count / 2
        return s.count % 2 == 1 ? s[m] : (s[m - 1] + s[m]) / 2
    }

    static func run(_ s: Signal, weeks: [String]) -> [Point] {
        var out: [Point] = [], held: [Double] = [], base: Double? = nil, since = 0, devs: [Double] = [], first4: [Double] = [], waited = 0, bases: [Double?] = []
        for w in weeks {
            let v = value(s, start: w)
            var under: Bool? = nil
            if let b = base, let v {
                // rule 219 (his "yes go ahead with the week 5 fix"): the first four weeks' own wobble, until four ordinary weeks are known
                let known = devs.count >= block ? devs : first4 + devs
                let dev = abs(v - b), wob = wobble * median(known)
                let band: Double
                switch s.kind {
                case .body: band = max(share, wob) * abs(b)
                case .nights: band = max(nightsLeast, wob)
                case .count: band = max(countLeast, wob)
                }
                var u = s.side * (v - b) > band
                if !u { devs.append(s.kind == .body && b != 0 ? dev / abs(b) : dev) }        // only ordinary weeks set the wobble
                if bases.count >= slideWeeks, let then = bases[bases.count - slideWeeks],
                   s.side * (v - then) > band, s.side * (b - then) > band / 2 { u = true }        // the slow slide
                under = u
            }
            bases.append(base)
            out.append(Point(value: v, base: base, under: under))
            guard let v else { continue }
            held.append(v); since += 1
            if base == nil {
                if held.count >= block {
                    let four = Array(held.suffix(block)), sum = four.reduce(0, +), b = sum / Double(block)
                    base = b; since = 0
                    // rule 219: each week against the average of the other three, never one it is in
                    first4 = four.map { abs($0 - (sum - $0) / Double(block - 1)) / (s.kind == .body && b != 0 ? abs(b) : 1) }
                }
            } else {
                waited = under == true ? waited + 1 : 0
                if (since >= block && under != true) || waited >= maxWait {
                    base = held.suffix(block).reduce(0, +) / Double(block); since = 0; waited = 0
                }
            }
        }
        return out
    }

    /// Every week from the one holding `first` to the last that ends on or before `last`.
    static func decide(_ signals: [Signal], first: String, last: String) -> [Week] {
        guard let f = weekStart(first), let fn = number(f), let ln = number(last) else { return [] }
        var weeks: [String] = [], w = fn
        while w + 6 <= ln { weeks.append(day(w)); w += 7 }
        let runs = signals.map { ($0.name, run($0, weeks: weeks)) }
        var out: [Week] = [], prev = false
        for (i, w) in weeks.enumerated() {
            let readable = runs.filter { $0.1[i].under != nil }.map(\.0), under = runs.filter { $0.1[i].under == true }.map(\.0)
            let hit = readable.count >= agree && under.count >= agree
            out.append(Week(start: w, readable: readable, under: under, notice: hit && !prev))
            prev = hit
        }
        return out
    }

    /// Once a watch has been seen (a day with a heart reading: an iPhone alone records none), only watch days count.
    static func watchOnly(_ days: [String: Double], heart: Set<String>) -> [String: Double] {
        guard let first = heart.min() else { return days }
        return days.filter { $0.key < first || heart.contains($0.key) }
    }

    /// Rule 177 (his "Yes, do it", 18 Dec): once a watch has been seen, the days without it, a phone's own count, for their own baseline.
    static func phoneOnly(_ days: [String: Double], heart: Set<String>) -> [String: Double] {
        guard let first = heart.min() else { return [:] }
        return days.filter { $0.key >= first && !heart.contains($0.key) }
    }

    /// Right now's and When it's pulling's tools, wherever opened; or anything opened from SOS, Getting it hard or the Lock Screen.
    static let inTheMoment: Set<String> = ["breathe", "sigh", "ground", "cold", "hold", "heartbeat", "crosstap", "lownote", "steady", "halt", "panic", "breathread",
                                           "catch", "sevens", "urgesurf", "urgewave", "stack", "fastforward", "reset", "flip", "thechase"]
    static let reachFrom: Set<String> = ["sos", "hard", "control", "pocket"]
}

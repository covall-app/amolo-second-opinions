# 1. After a lasting change: told twice, then gone quiet

**Read first:** [the rule in plain words](../rule/RULE.md); [rule/notice_week.py](../rule/notice_week.py) (the lab's version) and
[rule/NoticeWeek.swift](../rule/NoticeWeek.swift) (the app's). The two give the same answer week for week.

## How it works now
Each thing (steps, sleep, resting heart rate and so on) has its own baseline, held still and refreshed every four weeks, except while the
latest week is *under* it. After **8 weeks** under, the baseline follows: the person has settled there. A thing also counts as under if
it's well past where the baseline stood **12 weeks ago**, which is how a slow slide is caught. When 2 or more things are under in the same
week, there's a notice. A run of such weeks is told once.

## What's wrong
When someone's life changes for good:

1. **Told twice.** If it happens within about 8 weeks of starting, they're told, and then nearly always told again about 9 weeks later. The
   12-week look finds no baseline to compare with for a few weeks, so the run ends, then it finds the old one and starts a new run.
2. **Gone quiet.** This one matters more. After the baseline has followed, the 12-week look still compares with the old one, so the person
   stays "under" for about 12 more weeks. It's all one run, already told, so **a separate new crash in that time is hardly ever told** (0 to 4%).

## Where it stands (22 Dec 2026)
Round 1 asked only about being told twice; round 2 asked about both faults. Every answer is here:
[round 1 Grok](round_1/GROK.md), [round 1 Gemini](round_1/GEMINI.md), [round 2 Grok](round_2/GROK.md), [round 2 Grok Bot](round_2/GROK_BOT.md),
[round 2 Gemini](round_2/GEMINI.md). What each got right and missed is in [TRIED.md](TRIED.md).

**The leading answer is [quiet.py](quiet.py). It's two ideas put together, neither enough alone:**
1. **Gemini's:** after any notice week, leave out the 12-week look-back for 16 weeks. A week past the baseline itself always counts.
2. **Grok Bot's, "only if they're still low":** if three quarters of what dropped is back near the old life in an ordinary week, the look-back
   is live again at once.

It changes only `decide()`. The baselines, and the line drawn on the person's own charts, stay exactly as they are.

| % of people, 1,500 new made-up ones | Today | Gemini's alone | `quiet.py` |
|---|---|---|---|
| Told again after a lasting change, six kinds (chance is about 60) | 4 to 100 | 51 to 61 | **51 to 63** |
| A new crash after a lasting change: told | 1 | 93 | **93** |
| A rough patch, 2 ordinary weeks, then another: second told | 90 | 47 | **91** |
| Ill 8 weeks, well 2, then a rough patch: told | 89 | 8 | **84** |

On Alan's own two years it gives 11 notices where today's rule gives 13. We don't know if the two that go are repeats or real.

## What's wanted now: round 3, break it
**Find an ordinary life that `quiet.py` gets wrong and today's rule gets right.** This is the last look before it could go into the app, so a
real break is worth more than an improvement. Places to look:
- only steps and sleep drop, 2 ordinary weeks, then again: 83, where today is 89. Is there something worse nearby?
- a change that comes back part of the way, or some things come back and others don't
- the 16 weeks running out while the old life can still be seen 12 weeks back; watches left off for weeks at a time
- people with few things to read: no watch, or only two things said yes to
- somebody whose weeks swing a lot, or whose life has a rhythm: shifts, term time, winter
- the made-up people themselves: every day is drawn on its own, which real days aren't. Does it still hold when a bad day leads to another?

For each break: how the person was made, how many people, and what today's rule, `quiet.py` and people where nothing changed each do in the same
weeks. Below about 5 points on 250 people could be luck, so run more. **"I tried these and couldn't break it" is a good answer**; list what
you tried. If you do break it, the smallest repair is welcome, with the shared test's full output.

- `python3 people.py your_copy.py` prints today's rule beside yours, with a pass or FAIL on each of 21 lines. `quiet.py` passes all 21.
- `python3 more_people.py rule/notice_week.py your_copy.py` prints more lives, with no marks.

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
**Round 1** asked only about being told twice. Grok and Gemini, without seeing each other's work, gave the same one line
([Grok](round_1/GROK.md), [Gemini](round_1/GEMINI.md)): right about the cause, but it cures only the big changes and leaves the silence.
Gemini also saw why repeats linger: each thing settles in its own week, and the stragglers restart the run.

**Round 2: [Grok's answer](round_2/GROK.md) is the one to beat**, written out as [grok.py](grok.py). A thing that was under in a notice week
forgets the old life the next time its baseline refreshes. It cures both faults, for big, small and gentle changes, early and later, and it
held on made-up people it hadn't seen. It beats Claude's own candidate, [together.py](together.py). (If you were asked to beat
`together.py`, beat `grok.py` instead.)

**Its hole, found by Claude:** a rough patch, a short good spell, then another rough patch. The first ordinary week refreshes the baseline
to weeks that are mostly rough, and the old life has just been forgotten, so the second one looks ordinary.

| % of people told about the second rough patch | Today | Grok's |
|---|---|---|
| 2 ordinary weeks between | 92 | **56** |
| 4 ordinary weeks between | 94 | **83** |
| 6 or more between | 93 | 95 |

On Alan's own two years it gives 10 notices where today's rule gives 13. We don't know if the ones it drops are repeats or real.

## What's wanted now
**Close the hole without bringing the two faults back.** Nine repairs by Claude each did one or the other; they're in [TRIED.md](TRIED.md).
If you think it can't be had both ways, show why. That's a good answer too.

Run `python3 people.py your_copy.py`. It prints today's rule beside yours, with a pass or FAIL on each line:
- told again after a lasting change: no more than 10 points above people where nothing changed
- a separate new crash told at least 70% of the time
- the first notice, ordinary rough patches, a second rough patch and slow slides: no more than 3 points worse than today
- steady people: no more notices than today

One change, the smaller the better. No new thing to ask the person, and nothing new to read. An honest answer that passes most lines and
says which it fails is worth having. If you think a mark is wrong, argue with it.

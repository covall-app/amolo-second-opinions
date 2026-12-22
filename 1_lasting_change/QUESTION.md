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

**Round 2, [Grok's answer](round_2/GROK.md)**, written out as [grok.py](grok.py). A thing that was under in a notice week
forgets the old life the next time its baseline refreshes. It cures both faults, for big, small and gentle changes, early and later, and it
held on made-up people it hadn't seen. It beats Claude's own candidate, [together.py](together.py).

**Its hole, found by Claude:** a rough patch, 2 ordinary weeks, then another rough patch: the second told about 55% of the time (today about 90%).

**[Grok Bot](round_2/GROK_BOT.md) closed it**, without having seen it: [grok_bot.py](grok_bot.py). A thing lets go of the old life only if it's
**still low** when its baseline refreshes, so someone who has really picked up is still read against their old life. It named its own weak
spot: someone ill for 8 weeks, well for 2, then in a rough patch is told 20% of the time (today 88%).

**The leading candidate is Grok Bot's with one thing added by Claude**, [comes_back.py](comes_back.py): if three quarters of what had dropped
comes back together within four weeks of settling, the old life comes back.

| % of people, 1,500 new made-up ones | Grok Bot's | With the addition |
|---|---|---|
| Ill 8 weeks, well 2, then a rough patch: told | 20 | **79** |
| A new crash after a lasting change: told | 93 | 92 |
| Told again, gentle change in week 17 (the mark is 71) | 68 | **72**, a point over |
| Every other repeat line | pass | pass |

On Alan's own two years both give 11 notices where today's rule gives 13. We don't know if the ones that go are repeats or real.

## What's wanted now
**Beat `comes_back.py`, or break it.** (If you were asked to beat `together.py` or `grok.py`, beat this instead. If you've already written
your answer, send it as it is.) Its weak spots: that line a point over its mark, how many parts it now has, and people with few things to
read: with no watch, a rough patch is told only 20% of the time (as today). Something simpler that does as well would win.

Run `python3 people.py your_copy.py`. It prints today's rule beside yours, with a pass or FAIL on each line:
- told again after a lasting change: no more than 10 points above people where nothing changed
- a separate new crash told at least 70% of the time
- the first notice, ordinary rough patches, a second rough patch and slow slides: no more than 3 points worse than today
- a rough patch soon after a long illness: told at least 70% of the time
- steady people: no more notices than today

One change, the smaller the better. No new thing to ask the person, and nothing new to read. An honest answer that passes most lines and
says which it fails is worth having. If you think a mark is wrong, argue with it.

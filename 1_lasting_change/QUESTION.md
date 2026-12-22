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
Round 1 asked only about being told twice. Grok and Gemini, without seeing each other's work, gave the **same one line**: fill the empty
starting baselines when the baseline follows ([Grok](round_1/GROK.md), [Gemini](round_1/GEMINI.md)). Right about the cause. It cures the
big changes, not the ordinary ones, and leaves the silence. **It isn't being used.**

Gemini saw why repeats linger: each thing settles in its own week, and the stragglers restart the run. From that, Claude's candidate,
[together.py](together.py): **after 6 notice weeks in a row, every thing settles at once.**

| % of people (chance is about 55 to 60) | Today | Candidate |
|---|---|---|
| A new crash told, 12 to 16 weeks after a lasting change | 0 to 4 | **85 to 93** |
| Told again, change in week 17 | 4 to 69 | 58 to 68 |
| Told again, change in week 6: four things a lot | 98 | about 60 |
| Told again, change in week 6: **only steps and sleep** | 99 | **about 80** |
| Told again, change in week 6: **four things gently** | 99 | **88** |

Everything else is as today, and so is Alan's own two years (13 notices both ways).

## What's wanted now
**Beat the candidate.** The two bold lines at the bottom are what's left: someone in their first two months whose life changes in a small or
gentle way is still told twice too often. Improve `together.py`, or replace it with something simpler that does as well.

Also: **try to break it.** What ordinary life would six bad weeks in a row, then settling, get wrong? A long illness that ends?

Run `python3 people.py your_copy.py`. It prints today's rule beside yours, with a pass or FAIL on each line:
- told again after a lasting change: no more than 10 points above people where nothing changed
- a separate new crash told at least 70% of the time
- the first notice, ordinary rough patches and slow slides: no more than 3 points worse than today
- steady people: no more notices than today

One change, the smaller the better. No new thing to ask the person, and nothing new to read. An honest answer that passes most lines and
says which it fails is worth having. If you think a mark is wrong, argue with it.

What's already been tried is in [TRIED.md](TRIED.md).

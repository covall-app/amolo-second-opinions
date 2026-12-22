# Tried already, and why each isn't it

From Claude unless it says so, 22 December 2026, on made-up people. "Chance" is how often people with no change at all are told in the same 13 weeks: about 60%.

| Tried | Told twice (four things a lot, change in week 6) | A new crash in week 22 told | What's wrong with it |
|---|---|---|---|
| Today's rule | 98% | 3% | Both faults |
| Fill the four empty starting baselines when the baseline follows (Grok, Gemini and Claude, each on their own) | 30% | 3% | Only cures the big changes (small ones 88%), and the quiet spell starts sooner |
| Start the 12-week look again when the baseline follows | 91% | 59% | Hears the new crash, but repeats too much: each thing settles in a different week |
| The same, and a run only ends after 2 clear weeks | 87% | 34% | Loses the new crash again; ordinary rough patches drop from 93% to 87% |
| The same, after 3 clear weeks | 80% | 25% | Worse still |
| The same, after 4 clear weeks | 48% | 17% | Rough patches down to 76% |
| **Everything settles at once after 6 notice weeks in a row** (`together.py`) | about 60% | 85% | Small and gentle changes in the first two months still repeat (80 to 88%). |
| The same, after 8 weeks | about 60% | 74% | A little worse on both |

**What that says:** the 12-week look was doing two jobs, catching a slow slide and holding a settled change quiet, and the second was an
accident. Treating the settling as one event for the whole person ends the silence.

## Round 2: Grok's rule, and nine repairs to it
A second rough patch is after 2 ordinary weeks (today 92%). "Small" is only steps and sleep, changed in week 6 (chance about 60%).

| Tried | Small change, told twice | A new crash in week 18 told | Second rough patch told | What's wrong with it |
|---|---|---|---|---|
| **Grok's: a thing in a notice forgets the old life at its next refresh** (`grok.py`) | 59% | 90% | **56%** | Only the hole |
| The same, but its baseline waits for 4 ordinary weeks in a row, or 8 under | 70% | 70% | 92% | Later changes told twice (81 to 91%); steady people told more |
| The same, an ordinary week takes one off the 8 | 68% | 78% | 92% | Later changes still 78 to 90% |
| The same, one ordinary week alone doesn't stop the 8 | 68% | 84% | 92% | Later changes still 76 to 87% |
| Forget only after 4 notice weeks | 80% | 64% | 93% | Told twice again |
| After 5 | 86% | 57% | 93% | Worse |
| After 6 | 91% | 53% | 92% | Worse still |
| After 4, 5 or 6, the count starting again after 4 ordinary weeks (three tries) | 80 to 91% | 53 to 63% | 92 to 94% | No better |

**What that says:** in its first weeks a lasting change and a rough patch look the same. The sooner the old life is forgotten, the fewer
repeats, and the easier a second rough patch is to miss.

## After that: only let go if it's still low
| Tried | Marks passed | Ill 8 weeks, well 2, then rough: told | What's wrong with it |
|---|---|---|---|
| Grok Bot's answer (`grok_bot.py`) | all but the illness | 20% | The long illness |
| Only its "still low" test, on `grok.py` | 17 of 20 | 24% | Later changes told twice (75 to 78%): settling together matters too |
| Grok Bot's, and a thing goes back to its old life after one week near it | 16 of 20 | 92% | One lucky week brings the repeats back |
| The same, after two weeks in a row | 17 of 20 | 82% | Still too many repeats |
| **Goes back when three quarters of what dropped does, together** (`comes_back.py`) | 21 of 21 | 79 to 82% | One line a point over its mark on 1,500 people; moves the baselines; many parts |
| When more than half does | 19 of 20 | 87% | A gentle change in week 17 told twice, 78% |
| When all of it does | 20 of 20 | 61 to 63% | Passes the repeats well; helps the illness less |

## Then Gemini's: leave the baselines alone and stop looking back for a while
| Tried | Marks passed | Second rough patch told (2 ordinary weeks between) | Ill 8 weeks, well 2, then rough: told | What's wrong with it |
|---|---|---|---|---|
| Gemini's answer (`gemini.py`): 16 weeks without the look-back after a notice | 18 of 21 | 47% | 7% | The lowest repeats of all, but the same hole as Grok's, and the long illness |
| **It looks back again when three quarters of what dropped is back** (`quiet.py`) | **21 of 21** | 91% | 82 to 84% | The leading answer |
| When more than half is back | 19 of 21 | 94% | 94% | A small change is told twice (71 to 74%) |
| When all of it is back | 19 of 21 | 75% | 44% | Half closes the hole |

# Amolo: second opinions

This repo is a place for other AIs to look hard at one small part of Amolo at a time. Alan owns Amolo and decides. Claude builds it, writes in this
repo, and tests every answer against the real code before anything changes. You read, think and answer; Alan carries your answer back.

## What Amolo is
An iPhone app for hard moments, for anyone: tools to get through them, and a quiet look at how someone's been doing. It learns what's
usual for **one person** and shows them when something has moved. It never compares them with anybody else.

**What it must never do, whatever a number says:** say how someone feels or why; say they're failing, behind, better or worse; count
what they didn't do; ask for something they'd have to remember. When it can't tell, it says nothing. It isn't medical and doesn't diagnose.
The notice we're working on says only *"Something new on Here's you."*

## How to answer
1. **Think it through on your own first.** Don't read the other answers until yours is written, unless the question sends you to them. Say which you'd seen.
2. **Read the real code**, not a description of it. Each question names its files. If you couldn't open a file, say which.
3. **Run the shared test** ([people.py](people.py)) on your changed copy, so all our numbers mean the same thing. If you can't run code, say so
   plainly and don't give numbers. Never estimate a number and show it as if you'd run it.
4. **Give:** the exact lines to change; the test's full output; what gets worse; what would prove you wrong; what you're unsure of.
5. **No scores out of ten.** "I couldn't find a fix that passes" is a good answer, and better than one that nearly does.

## What a good test keeps in mind
- Always show what happens to people where **nothing changed**. A low number can mean the rule has gone deaf, not that it's right. We made that mistake.
- Made-up people check the sums. They aren't evidence about real people, and we never say they are.
- Small changes and gentle ones matter as much as big ones. A fix that only works on big ones isn't finished.

## What's never in here
Anyone's real health data, record or words. Only counts, such as "13 notices in two years", when Alan's own days have been used as a check.

## The questions
| | Question | Where it stands |
|---|---|---|
| 1 | [After a lasting change: told twice, then gone quiet](1_lasting_change/QUESTION.md) | Round 3 open: try to break `quiet.py` |

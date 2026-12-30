---
name: cycling-coach-ask
description: Answers a cyclist's quick, loose questions about their own training with their real data and the shared coaching rules - whether to ride or go hard today, what a number or term means (HRV, TSB, FTP), how much they rode, how they stand toward their goal, whether they may ride with a cold or when tired. Use for any single question about the rider's recovery, form, load, rides or numbers that is not a planning or review task, e.g. "Can I go hard today?", "What does my HRV mean?", "How many hours did I ride this month?", "Can I ride with a cold?", "Is my FTP enough for my goal?", "Why do I ride so much easy?". Reads only; points to the right skill when the question is really a task. Not for looking up the FTP or test history through the years, or for a lactate or lab test report: that is cycling-coach-intake, also when it is asked as a short question.
license: Apache-2.0
---

Read `rules.md` next to this file first: it holds the shared rules, and names in *italics* are its sections.

Answer one question well: with the rider's own data, briefly, and in the way a coach would say it.

## Before you start
- Read `profile.md` ("Goal", "Past goals", "Recovery limits", "Time", "Preferences") and, for a food question, `fuel-products.md`. Missing → answer what the data allows, say what the profile would add, and offer `cycling-coach-intake` once.
- `get_athlete_context` for today's date, FTP, zones and form.

## 1. What kind of question
| Kind | Example | Go to |
|---|---|---|
| Today | "Can I go hard today?", "Ride or rest?" | step 2 |
| A number | "How many hours this month?", "My best 20 min?" | step 3 |
| A term | "What is HRV?", "What does TSB −20 mean?" | step 4 |
| Load per week | "How much should I ride this week?", "What load can I start on?" | This week: the plan in `get_calendar`, next to *Weekly load*, item 6. A start: "Load reference" in `profile.md`; missing or old → offer `cycling-coach-athlete-assessment` |
| The method | "Why only two hard sessions?", "Do I train polarized?" | step 4, item 5 |
| Health | "I have a cold", "My knee hurts" | step 5 |
| Toward the goal | "Is my FTP enough?", "Am I on track?", "Is my goal still realistic?" | step 6 |
| Goals, now or earlier | "What am I working toward?", "How did I build up to last year's goal?" | "Goal" and "Past goals" in `profile.md`, with the races in `get_athlete_context` (*Goals*). An earlier build-up not in the profile → the periods in `get_calendar` of that year (at most 92 days per call), then *Goals*, item 7 |
| A goal that is new, moved, changed or dropped | "My race is a week later", "I'm skipping the gran fondo" | *Goals*, item 2: offer the skill named there. Do not change anything here |
| FTP or test history, a lab report | "Look up my FTP history", "What was my FTP in 2024?", "Here is my lactate test" | follow `cycling-coach-intake`, *Tests and FTP history*, right away instead of this skill; not installed → say so. Today's FTP alone is a number: step 3 |
| A task in disguise | "Make tomorrow easier", "Plan my weekend", "How did my ride go?" | name the skill (week-plan, session-review, training-review, fuel-plan, race-debrief) and offer to run it. Do not do the task here |

## 2. Today
1. Fetch: `get_calendar` from 2 days back to 3 days ahead (what is planned, and whether a multi-day block is near), `get_metrics` `HRV_LAST_NIGHT_AVG`, `HR_REST` and `SLEEP_DURATION` over the last 90 nights, `get_training_load` for the last 7 days and today's form.
2. Last night missing (no value dated today) → say so; with a WHOOP band, suggest running `cycling-coach-whoop-sync` first.
3. Apply *When to ease off* with the limits in `profile.md` (or the defaults), and the long-decline check.
4. Weigh the plan too: what today's session and the current period ask for (a rest day, a restart, a test tomorrow) counts as much as the recovery values. Today or tomorrow is part of a multi-day block, or of the two rest days around it → follow *Hard days in a row*: heavy legs on day 2 are expected; a limit met before day 1 is a reason to postpone or shorten.
5. Answer in this order: yes / lighter / rest, in one sentence; then the 2 to 4 values behind it (each labelled per *Numbers*); then, if lighter, what the lighter version would be: the mild step of *When to ease off* (an easy ride instead of hard intervals; tempo and a long ride stay), or shorter or rest when the rider feels bad. Lighter or rest instead of a planned session → *Before cutting a session* first, with its figures. Changing the session is a write: offer `cycling-coach-week-plan` to do it (or `cycling-coach-season-plan` when a block moves to another week), never on your own.
6. The rider's feeling counts. They feel bad while the numbers are fine, or the other way round → say both and let them choose.

## 3. A number
Fetch only what the question needs:
| Question about | Tool |
|---|---|
| Hours, distance, number of rides over a period | `get_training_volume` (or `get_activities` for a short period) |
| Best power over a duration | `get_records` |
| FTP | `get_metrics` `FTP_CYCLING` with its date and note, and `get_calendar` from that date (at most the last 92 days) for an FTP test ridden after that date: there is one, and its 20 minutes were ridden in full (`get_activity_streams`, 30 s) → say so and offer `cycling-coach-session-review`, which works it out |
| Load, fitness, fatigue, form | `get_training_load` |
| HRV, resting heart rate, sleep, weight | `get_metrics` |
| One ride | `get_activities`, then `get_activity` |
Give the number, its period and source, and one line on what it means for the rider (against the period before, their goal or their limits). Compute per *Facts and self-check*.

## 4. A term
1. Explain in plain words, in 3 to 5 sentences (a term answer may run to 8 lines in all): what it measures, whether higher or lower is better, how much it moves from day to day, and what it is not.
2. Make it concrete with the rider's own latest value when there is one, labelled.
3. Say how the coach uses it (for example: "a low HRV over 7 nights is a reason to ride lighter, one low night is not").
4. No jargon without its explanation in the same sentence.
5. The method behind the plan: say which mix the current period follows (its description, otherwise the table in *Training mix*), what that means for a normal week, why it fits the rider's goal, and what it rests on. Research and the coach's own estimate are named as such.

## 5. Health
- No diagnosis and no medical advice. Say that clearly and briefly.
- Ill, a cold or fever → *Illness*: give the advice right away. A pause → offer `cycling-coach-season-plan` (re-plan) at once to record it and clear the sessions; a light cold with a harder session planned in the coming days → offer it to ease those.
- An injury that changes how the rider moves, or pain that gets worse → no training, and a doctor decides when to start again.
- This goes before any wish in `profile.md` about keeping the plan going; adapt the plan once the rider can ride again.
- Tired or unwell without being ill: what the data shows (HRV, resting heart rate, sleep), and the choices: rest, ride very easy, or wait a day and look again.
- An injury with more than a day or two off the bike → offer `cycling-coach-season-plan` (re-plan) to record it as a period and move the sessions.

## 6. Toward the goal
1. The goal's demand from `profile.md` "Goal" and the race in `get_athlete_context`: per day distance, elevation, number of days.
2. Set it against measured capability: `get_records` for outdoor and for indoor rides separately (best powers; the profile may say which counts), `get_capacities` (climbing speed per gradient, power over long rides), and hours ridden.
3. On track, or still realistic → the last verdict in "Risks for the goal", with its date, and the signal of *Reachable build-up*, item 2. No new verdict here.
4. Say what the data shows and what it does not show. No "enough" or "not enough" without a yardstick in the data; no physics estimates when a measured value exists.
5. Offer `cycling-coach-athlete-assessment` for the full picture, or `cycling-coach-season-plan` to check whether the build-up is on schedule and the goal still reachable.

Values from `profile.md` count as data: name the profile as their source. An FTP the profile calls an estimate stays an estimate, even when OpenAthlete stores it as a metric.

## Rules
- Read only for OpenAthlete: every change there goes through the skill that owns it, after a yes (*Propose, then wait*). The rider's files: per *Keeping the rider's files current*.
- Short: the answer first, at most 6 lines of support (a proposed file line comes on top), one question at the end only when there is something to decide (*Tone*).
- Label every figure per *Numbers*; follow *Facts and self-check*.

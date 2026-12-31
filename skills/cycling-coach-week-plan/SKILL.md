---
name: cycling-coach-week-plan
description: Builds or adjusts one training week in OpenAthlete inside the current period, based on what is already planned, how the last two weeks went, and load and recovery. Use at the weekly planning moment or when a week needs reworking, e.g. "Set up my training for next week", "I only have two evenings free this week, rework it", "Fill in the week of the 12th", "The coming days look too heavy, adjust them". Reads first; writes sessions only after the rider says yes.
license: Apache-2.0
---

Read `rules.md` next to this file first: it holds the shared rules, and names in *italics* are its sections.

Plan or adjust one Monday–Sunday week inside the current period, propose it, and write it after a yes.

## Before you start
- OpenAthlete: `get_athlete_context` (today, FTP, zones with their ids, form, the period covering the week and its description, races).
- `get_calendar` for the target week, the 35 days before today and every day from today up to the target week; `get_session` for every planned session in the target week, and for the earlier ones step 6 asks about. A limit met while the current week is the target → fetch next week too.
- `get_training_load` from 4 weeks back up to today (ridden load, CTL, TSB). `get_activities` and `get_training_volume` for the last 8 weeks, for the expected load and the last normal week.
- `get_metrics`: `HRV_LAST_NIGHT_AVG` for the last 90 nights (for both HRV checks in *When to ease off*); `SLEEP_DURATION`, `HR_REST` for the last 7 nights and the 30 days before.
- `list_workout_templates`.
- `profile.md`: "Time" (fixed week, rest days, short days, when a long ride fits), "Equipment" (indoor/outdoor, trainer, power), "Recovery limits", "Goal", "Load reference", "Risks for the goal".
- Recovery data from any tracker arrives via OpenAthlete metrics. If the last 2 nights are missing, suggest running the recovery sync first (with WHOOP: `cycling-coach-whoop-sync`); see *Where things live*.

## Steps
0. **Ill?** The rider says so, in the chat or in the note of a ride of the last 7 days, or the calendar shows an illness period per *Illness* → follow that section first. A pause → no week plan; propose the pause itself, unless it is already in the calendar. A light cold → first the coming days, then the week. A break through injury or operation whose start-up week (*Weekly load*, item 2) is not ridden yet, without a go-ahead → ask that first; no week plan until the answer (*Weekly load*, item 2).
1. **Pick the week.** One named session or day ("make tomorrow lighter") → change only that one: read the week around it for load and recovery, propose the single change with the week total before and after, and skip the full week table. No reason given → propose the lighter version and ask in one short question whether they are tired or ill. Lighter version: intervals or tempo → one repetition fewer at the same power (4 × 8 becomes 3 × 8 min); an easy or long ride → shorter. Tired → an easy ride of about an hour in place of intervals or tempo. A limit in *When to ease off* met → hard intervals become an easy ride, as there; tempo gets one repetition fewer. Show the cost and effect per *Before cutting a session*. Ill → *Illness* decides; never offer a ride as the choice for being ill. Default: the Monday–Sunday week after the current one (on a Monday too: "next week" is the week starting next Monday). If the rider names another week, use that one; say which week you took.
2. **Fill gaps in the profile.** A "Time" or "Equipment" item missing: use the sessions already planned and the period description, and state the assumption. Rest days and long-ride days always come from "Time", never from a fixed day; with no source at all, ask the rider for them in one question.
3. **Read what exists.** Read every planned session with `get_session`, every step including steps inside repeats; skip none. If the week already has sessions, adjust rather than replan. Keep sessions the rider planned or moved themselves. A step with more than one target, or with heart rate as target while that bike or trainer has a power meter: propose the power target and move heart rate to the description, per *Workout targets*.
4. **Review the last 14 days.** Compare ridden vs planned. An FTP test among them, or in the 2 weeks before → *After an FTP test* first: the targets and the expected load of the week rest on it, and after a correction the week is compared on hours (its step 11). Read the last "Weekly review" note first; its decisions hold (see *Memory between chats*). Check the signal of *Reachable build-up*, item 2, over the last 2 normal weeks, also when they lie further back: met → one line under the plan, with the offer named there; it does not change this week.
5. **Set the load.** Load and form come from `get_training_load`; never recompute what is ridden. Give every session, new or already planned, its expected load (*Expected load*). What the week should hold comes from *Weekly load*, in this order: a temporary phase and what follows it (item 2, *After the phase*); a plan that starts, or its first 3 weeks → the starting point (items 3 to 5); otherwise growth from the last normal week, lighter weeks included (item 6). The period description gives hours or load for this week → follow it as long as it stays within that. Say which of these decided. Outside it only with a stated reason (a multi-day block can be one, see *Hard days in a row*). A normal week → once step 6 is done, check *Room for more* (`get_calendar` for the 2 normal weeks after it as well); its step fits → show it next to the plan, as a choice of its own.
6. **Check recovery.** The week starts more than 7 days from now → today's recovery says little about it: report it as provisional, plan normally and say the check must be repeated just before. Otherwise use *When to ease off*; `profile.md` "Recovery limits" override everything here. Any limit met → first the check for overload in *When to ease off*: overload → that phase sets the week (step 5), not the mild step. Otherwise the mild step of *When to ease off* for the days of this week that fall in the coming 7 days: no high session there, an easy ride in its place, the tempo session, the long ride and easy rides stay. Any other cut goes per *Before cutting a session*. Days after that: plan normally, provisional. Say so. Long HRV decline → report it and ask, per *When to ease off*; do not lower the week for it alone. A multi-day block in this week or starting within 2 days after it: do the check of *Hard days in a row*, item 5, and say the outcome, also when it is fine. Limit met → propose one of: a day less, shorter or lighter days, or moving the block within the week. Another week → `cycling-coach-season-plan`, mode C.
   **Sessions before the target week.** Any limit in *When to ease off* met today, whichever week is being planned → also look at what is planned outside the target week in the coming 7 days. Name every high session there, with its day, and propose the mild step: these are already on the rider's device. No high session there → nothing to name. Request for a single session or day → only name the other high sessions. Inside a multi-day block *Hard days in a row*, item 5, goes first.
7. **Protect test and race days.** Form at the start of a test or race day must reach the figure for that day in *Before cutting a session* (*Form on a test or race day*). Estimate it day by day per *Expected load*, item 6, never from OpenAthlete's week-end TSB. Too low for a test or another race → lighten the 2 days before, per *Before cutting a session* (reason: form too low), and say whether the cut is likely enough; if not, propose moving the test or lightening the days before. Too low for the main goal → shorten what is left of the taper, as described there.
8. **Distribute.** The mix in the period description decides which key sessions the week gets: middle or high, with the maximum of high work (*Training mix*). At most 2 sessions above zone 2 per week; a day of a multi-day block with efforts above zone 2 counts as one of them. Never two hard days in a row; the day after a long or hard ride is easy or rest. Only a multi-day block that the period description names is an exception: keep its days together and keep the two rest days before and after it, also across the week border (*Hard days in a row*). A block the rider asks for that is not in the period → say which goal it would serve and what it costs, and propose the period text with it.
9. **Build the workouts.** Check `list_workout_templates` first and use a template when it fits. Choose blocks by period and mix; a session the rider asks for takes priority. Follow *Workout targets*: power on every step, heart rate per part in the description; cadence in the step `notes`. A template with heart rate targets: convert it.
   - Never absolute watts from old tests. Watts in a text are calculated from the current FTP and say so ("about 200 W at FTP 250").
   - Easy indoor rides on a trainer that measures power: ERG mode, not on a route; state it in the description.
   - Outdoor: power too, with a wide range, because wind and gradients make it swing; ride on the average, not on every second. Efforts of 3 minutes or more on a steady climb or a quiet straight road.
   - All-out tests: not in ERG mode, so the rider sets the power.
10. **Write the descriptions.** Short: why this session, how it should feel, the "Heart rate:" line (*Workout targets*), the "Expected load:" line (*Expected load*, item 5), drink and food. Drink: 500 ml per hour indoor, fan on. Food: nothing under 75 min; above that 30–60 g carbs per hour (until `cycling-coach-fuel-plan` makes a specific plan). Same language as the existing sessions in the calendar.
11. **Propose, then write.** Follow *Propose, then wait*; a saved session reaches the rider's device at once. Change existing: `update_session`. Move: `move_sessions`. New: `plan_sessions` (`workoutSteps`, `rpe`, `description`). Delete nothing that was not in the proposal. Afterwards run `get_calendar` for the week to verify and report in one line what was written.

## Building blocks
| Type | Workout |
|---|---|
| Easy | 45–90 min, 60–70 % FTP |
| Endurance (long) | 2–4 h, 55–75 % FTP |
| Tempo (middle) | 3 × 8–12 min, 80 % FTP, 4 min rest |
| Climbing tempo (middle) | 3–6 × 3–4 min, 87–90 % FTP, 3 min rest; later 2–3 × 10–20 min, 84–88 % |
| Hard intervals (high) | 4 × 8 min, 103–108 % FTP, 3 min at 50–60 % between; not done in the last 8 weeks → start with 3 × 8. Even effort: the last one as strong as the first. Last one not held → lower next time, per *Workout targets*, item 5. The % range is an estimate, so the first session shows whether it fits |
| Cadence | 5 × 1 min high cadence inside an easy ride; cadence in the step note |
| Threshold test | 20 min all-out on RPE 9, 95 % of the average = FTP. Same trainer or bike and same warm-up as the last test, so that the two can be compared |

## What the rider gets
In order, short:
1. One line: what this week must do within the period.
2. Table: day | session | duration | power target (% FTP) | heart rate (bpm) | expected load (range) | new / changed / unchanged.
3. Week total: hours and load (ridden + expected) next to what the week should hold per *Weekly load*, and why; estimated form on Sunday evening and on the morning of any test or race.
4. Changes to existing sessions, with the reason; sessions before the target week that should be lighter come first in this list.
5. Assumptions made (e.g. rest day not filled in, which day was assumed).

Label every figure per *Numbers*; missing recovery nights stay missing.

## Rules
- Never plan through Strava or Garmin tools (*Changing the plan*).
- Restart after a break: load per *Weekly load*, item 2; sessions per *Training mix*.

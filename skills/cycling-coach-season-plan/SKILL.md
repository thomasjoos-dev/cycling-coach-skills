---
name: cycling-coach-season-plan
description: Sets up a season toward a goal, tracks whether the build-up is on schedule, fills a period with key sessions week by week, and re-plans when illness, travel or missed weeks shift the season. Use for e.g. "Am I on schedule for my September gran fondo?", "Work out my build period in sessions", "I had the flu for six days", "Set up my season for a 3-day mountain event in July". Reads first; writes races, periods and sessions only after the rider says yes.
license: Apache-2.0
---

Read `rules.md` next to this file first: it holds the shared rules, and names in *italics* are its sections.

Plan and steer a season in OpenAthlete in four modes, always proposing before writing.

## Before you start
Pick the mode from the request:

| Mode | Example | Use when |
|---|---|---|
| A. Track | "Am I on schedule for my September gran fondo?" | The rider asks about progress |
| B. Fill a period | "Work out my build period in sessions." "Plan the next block." | A period needs sessions |
| C. Re-plan | "I had the flu for six days." "I'm travelling for work next week, no bike." | Illness, injury, travel or missed weeks |
| D. Set up | "Set up my season for a 3-day mountain event in July." | No periods exist yet for that goal |

Always read `get_athlete_context` (today, FTP, zones, form, races incl. A-race date and distance, all periods with descriptions) and `profile.md`: "Goal", "Starting point", "Time", "Equipment", "Season", "What works for me" (incl. recurring breaks), "Test history", "Durability", "Risks for the goal", "Tests this season". Weekdays, rest days and long-ride days come from "Time". Older history may come from Strava or Garmin Connect read tools, if connected.

## General rules
1. Period descriptions in OpenAthlete are the season plan: follow them. If a proposal deviates, say so and ask.
2. Load and form come from `get_training_load`; never recompute. Predictions only hold as far as sessions are planned: say so.
3. Never change periods or the A-race silently.
4. Claims like "this worked for you before" or "this is your fixed week": name the source (file, ride or test); without a source, label it as an assumption.
5. Never plan through Strava or Garmin tools (*Changing the plan*).

## A. Track
Read `get_training_load` from today or earlier (the forecast restarts at `from`; a later start gives other values) to race day: done, planned, `recommendedLoad`, CTL, TSB, prediction. Read `get_training_volume` per week (hours, km, elevation) and `get_calendar` per period (max 92 days per call; split longer ranges).
1. Per running or past period: hours/week vs target (period description or profile); key sessions from the description (e.g. climbing tempo, long ride, back-to-back, test): planned / ridden / missed; longest ride and most elevation in one ride; did lighter weeks happen as planned?
2. Forward: weeks with no planned sessions until the race; predicted CTL and TSB at the end of the week before race day (no daily forecast exists; say so), only as far as planned. Next 3 weeks: name every week above its `recommendedLoad` and every TSB below −20 as a risk, with the figures.
3. Race-specific gap: longest ride and hardest back-to-back vs one race day. Per-day distance and elevation of the A-race = total / number of days (distance, elevation and days from the race item in `get_calendar` or its period description; missing → ask).

**The rider gets:** one line (on schedule / ahead / behind + reason); a table per period: weeks | avg hours (target) | key sessions ridden/planned | longest ride | CTL start → end; 2 to 3 points that matter most for the race, each with an action; empty weeks to fill, in proposed order.

## B. Fill a period
Read the period description, the previous period and current FTP.
1. Period = the one the rider names, else the next empty one.
2. Hours per the description; growth at most about 10 % per week; lighter weeks from the description (about −30 %).
3. Weekly load within `recommendedLoad` for the nearest weeks. Beyond about 3 weeks `recommendedLoad` follows the planned load of the week before and is no real limit: use hours build-up and estimated session load, and say so.
4. Per week: 2 key sessions (type from the description), 1 long ride, easy rides to fill the hours. Never two hard days in a row.
5. Key sessions progress by more repetitions or longer, not harder, unless the description says otherwise.
6. The long ride grows toward the distance and elevation of one race day.
7. Tests from the description go on their date, with 2 easy days before.
8. Standard tests in a build-up to a multi-day goal, even if not in the description: propose, never add silently.
   - FTP test at the start and mid-Build, always on the same device (indoor on the trainer).
   - CP test: 3 min and 12 min all-out, same day or two consecutive days, indoor; gives CP and W′ (reserve for surges); can combine with an FTP test.
   - Durability test in Build: week 1 a 5-min test fresh; week 2 the same test after 2,000–2,500 kJ easy riding; less than 5 % loss is strong; fits in a long ride, no extra day.
9. Over-unders (e.g. 2 min just below threshold, 30 s above) only in the last 6 weeks before the race; short and sparse; on a day the rider is fresh.
10. Priority: long efforts just below threshold and durability over short peaks.
11. Workout steps per *Changing the plan* (one main target, % FTP or HR zone; second target in the step note). Easy indoor: ERG mode in the description. Outdoor: HR as target, power as ceiling in the note.
12. Session description: why, how it should feel; food and drink in one short line only (detail later from `cycling-coach-fuel-plan` per week). Same language as existing sessions.

**The rider gets:** per week: week | hours | key session 1 | key session 2 | long ride | lighter?; on request, one week's sessions in detail.

**After yes:** `plan_sessions` per period (max 60 per call); then `get_calendar` and `get_training_load` to verify session count, hours/week and load; report one line per week.

## C. Re-plan
1. Illness, injury or travel: propose `create_period` (kind, from, to) and show which sessions fall inside.
2. After yes: create the period; per session inside it, move (`move_sessions`), make lighter (`update_session`) or drop. Drop = `delete_sessions`, only if it was in the proposal.
3. First week after an unexpected break of 5 days or more (illness, injury): lighter (about −30 %), no key session above threshold.
4. A planned rest week after a heavy block (e.g. holiday after a dress rehearsal) is itself the recovery; the week after may be a key week.
5. Missed weeks without a period (simply not ridden): do not catch up by stacking later; shift the build-up and state what no longer fits before the race.
6. Changing a period date: `update_period` only after yes; state which periods shift.

**The rider gets:** the proposed period and the affected sessions with move / lighten / drop.

## D. Set up
Read `get_training_volume` per month for the last 12 months, `get_activities` for the last 12 weeks, and `get_training_load`.
1. Goal = the A-race from `get_athlete_context`. Not there: ask name, date, distance, elevation, number of days; propose creating it (`plan_sessions`, type race, priority A). Also ask for B-races and trips or holidays without a bike in the run-up.
2. Starting point: monthly volume last 12 months; last 12 weeks: longest ride, most elevation, whether structure remained; CTL and form today; FTP and date of the last test.
3. FTP test older than 8 weeks or uncertain: test in the first week.
4. Goal demands: distance and elevation per day, consecutive days, terrain, altitude. The biggest gap between starting point and one race day sets the focus.
5. Periods, counting back from race day:

| Period | Rule |
|---|---|
| Taper | 10 to 14 days, volume −40 to −60 %, short efforts stay |
| Dress rehearsal (multi-day goal) | 3 to 4 weeks before the race, 2 to 3 long days in a row, food and recovery as on the trip |
| Build | 6 to 8 weeks, goal-specific (climbing tempo, efforts at the end of long rides, back-to-back weekends), test in the middle |
| Base | What remains, at least 4 weeks: build hours, long easy ride, short quality |
| Restart | 1 to 2 weeks if coming from a break (low CTL, few hours last month) |
| Lighter week | Every 3 to 4 weeks (about −30 %) |
| Trips and holidays | Their own period (kind travel) |

6. Hours/week grow toward the profile target, at most about 10 % per week.
7. After a break (last 4 weeks much lower than the months before): do not start from that low figure; follow `recommendedLoad` for the first 2 to 3 weeks (it accounts for remaining fitness), then continue at 10 %.
8. Too few weeks: state what gets cut (usually part of Base) and what that costs.
9. Existing periods in the same months: never overwrite silently; show them next to the proposal and ask: keep, adjust (`update_period`) or replace (`delete_period`, only after yes).
10. Write each period description on creation in the same form as the proposal: hours/week, key sessions with intensity in % of threshold, lighter weeks, tests. Mode B works from this description later.

**The rider gets:** a table: period | from–to | weeks | hours/week | focus | key sessions | lighter weeks | tests; below it 2 to 3 lines on why this split and which assumptions were made.

**After yes:** A-race via `plan_sessions` (type race, priority A); `create_period` per period (kind training or travel); `update_period` / `delete_period` for existing ones; then `get_athlete_context` to verify, and propose filling the first period (mode B).

## Rules
- Every write follows *Propose, then wait*; sessions reach the rider's device once they fall inside the upcoming sync window.
- Label every figure per *Numbers*; missing profile items stay missing and any assumption is labelled.

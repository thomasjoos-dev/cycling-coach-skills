---
name: cycling-coach-season-plan
description: Sets up a season toward one or more goals, tracks whether the build-up is on schedule and the goal still feasible, fills a period with key sessions week by week, pauses the plan as soon as the rider says they are ill or have a fever, and re-plans when illness, travel or missed weeks shift the season, when a training block has to move, or when a goal moves, changes or is dropped. Use for e.g. "Am I on schedule for my September gran fondo?", "Is my goal still realistic with 6 hours a week?", "Work out my build period in sessions", "I'm ill", "I have a fever", "I had the flu for six days", "I'm better, how do I start again?", "My race moved to a week later", "I'm dropping my gran fondo", "I have a training camp in Spain and a 250 km classic three weeks later", "Set up my season for a 3-day mountain event in July". Reads first; writes races, periods and sessions only after the rider says yes.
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
| C. Re-plan | "I'm ill." "I had the flu for six days." "I'm travelling for work next week, no bike." "My race moved to a week later." "I'm dropping the gran fondo." | Illness, injury, travel, missed weeks, a block that has to move, or a goal that moved, changed or was dropped |
| D. Set up | "Set up my season for a 3-day mountain event in July." | No periods exist yet for that goal |

A pause per *Illness*, or an illness period not yet confirmed as recovered → mode C, item 0, whatever was asked. A light cold → first the change for the coming days, then the request. A break through injury or operation whose start-up week (*Weekly load*, item 2) is not ridden yet, without a go-ahead → ask that first (*Weekly load*, item 2). Always read `get_athlete_context` (today, FTP, zones, form, races incl. A-race date and distance, all periods with descriptions) and `profile.md`: "Goal", "Past goals", "Starting point", "Rider type" (its gaps), "Time", "Equipment", "Season", "What works for me" (incl. recurring breaks), "Test history", "Load history", "Load reference", "Durability", "Risks for the goal", "Tests this season". An FTP test ridden since the FTP in OpenAthlete was set, or an FTP there that came from a test in the last 4 weeks → *After an FTP test* first (after a correction, its step 11 decides how weeks are compared). Weekdays, rest days and long-ride days come from "Time". Older history may come from Strava or Garmin Connect read tools, if connected.

## General rules
1. Period descriptions in OpenAthlete are the season plan: follow them. If a proposal deviates, say so and ask.
2. Load and form come from `get_training_load`; never recompute (what lies ahead: *Expected load*; how much a week should hold: *Weekly load*). Predictions only hold as far as sessions are planned: say so. Advice to make a planned session easier or shorter, or to drop it → *Before cutting a session*.
3. Never change periods or the A-race silently.
4. Claims like "this worked for you before" or "this is your fixed week": name the source (file, ride or test); without a source, label it as an assumption.
5. Never plan through Strava or Garmin tools (*Changing the plan*).
6. A season can hold several goals. Each goal has its own demand (one day or several in a row, distance, elevation, intensity) and its own preparation. What one goal needs is never copied to another: days in a row for a training camp, one long day for a 250 km classic. A race marked "for fun, no build-up" in the profile gets no periods, blocks or gap of its own, in any mode: it only counts as load on its days.

## A. Track
Read `get_training_load` from the start of the period up to today: done load, CTL and TSB up to today. What lies ahead is the coach's own sum (*Expected load*, *Weekly load*). Read `get_training_volume` per week (hours, km, elevation) and `get_calendar` per period (max 92 days per call; split longer ranges).
1. Per running or past period: hours/week and load/week vs target (period description or profile); key sessions from the description (e.g. climbing tempo, long ride, multi-day block, test): planned / ridden / missed; longest ride and most elevation in one ride; did lighter weeks happen as planned?
2. Forward: weeks with no planned sessions until the race; estimated CTL and TSB at the end of the week before race day (*Expected load*, item 6), only as far as planned. Main goal within 3 weeks and the days up to it planned → also the estimated form on its morning, next to the figure in *Before cutting a session* (*Form on a test or race day*); too low → what to do, as there. This week and the 3 after it: name a week that goes clearly over *Weekly load*, item 6 (not the step up to the starting point of items 2 to 5), as a risk. Every estimated TSB below −20 in these weeks: name it too, with the figures; that alone is no reason to cut an easy ride.
3. Plan against the start. Only when a phase of *Weekly load*, item 2, runs, is ahead or ended in the last 3 weeks, or the plan started in the last 3 weeks or is still to start: compare every planned week from now up to and including the 3 weeks of its item 5 and the week after them with what that week should hold (items 2 to 6), in load, or in hours when no load is possible or *After an FTP test*, step 11, says so, and with the sessions above zone 2 that *Training mix* allows. More than 10 % over (the coach's own estimate), a session above zone 2 too many, or an FTP or CP test inside the phase → name the week, planned and allowed, and offer the change through mode C, item 3; a test moves to the place of a high session in a week after the phase, with its easy days before it. Not known whether the rider may have the extra of *Weekly load*, item 3 → compare with the start with extra, so that only a week that is too full either way is named, and ask how the rider feels. Period descriptions and the hours in "Time" are no proof that a week fits.
4. Gap per goal: longest ride vs one day of that goal; only for a multi-day goal also the hardest days in a row so far. A TSB below −20 inside a planned multi-day block is expected: name it as such. Per-day distance and elevation of the A-race = total / number of days (distance, elevation and days from the race item in `get_calendar`, its period description or "Goal" in the profile; missing → ask).
5. *Reachable build-up*, the full check, from the start of the plan up to today: on schedule or not, and per goal whether it is still reachable. Not on schedule or no longer feasible → the change goes through mode C, items 5 or 8, after the rider chose an option.

**The rider gets:** one line (on schedule / ahead / behind + reason); per goal one line with the verdict of *Reachable build-up*, its figures and whether it changed, with the options when it is tight or not feasible; the weeks of item 3 that hold too much, planned next to allowed; a table per period: weeks | avg hours (target) | key sessions ridden/planned | longest ride | CTL start → end; 2 to 3 points that matter most for the race, each with an action; empty weeks to fill, in proposed order.

## B. Fill a period
Read the period description, the previous period and current FTP. Sessions fall in the coming 7 days → also `get_metrics` for the limits in *When to ease off* (HRV 90 nights, with the recovery score in its notes; resting heart rate 33 days); a limit met → the mild step of *When to ease off* in those days, tests included, and say so; easy rides stay.
1. Period = the one the rider names, else the next empty one.
2. Hours and load per the description. The first period of a plan starts on the starting point of *Weekly load* (items 1 to 5; a temporary phase applies → that first, then *After the phase* in item 2); after that growth and lighter weeks per its item 6.
3. Check every week: the expected load of its sessions together (*Expected load*) against that week's load; no expected load possible → hours. A taper: estimate the form on the morning of the main goal and choose its length and depth so that it reaches the figure in *Before cutting a session* (*Form on a test or race day*), within the taper row of mode D. A longer taper than the period says → propose the new date with `update_period`.
4. Per week: 2 key sessions (type from the description; middle or high per *Training mix*), 1 long ride, easy rides to fill the hours. Never two hard days in a row, except a multi-day block named in the period description; dose, content and the two rest days on each side per *Hard days in a row*.
5. Key sessions progress by more repetitions or longer, not harder, unless the description says otherwise; high work stays within the maximum of *Training mix*.
6. The long ride grows toward the distance and elevation of one day of the goal this period works toward. For a short race it stays at the rider's normal long ride. For a long one-day goal the work is in that single ride: longer, efforts late in the ride, eating as on the day. No days in a row for it.
7. Tests from the description go on their date, with 2 easy days before.
8. Standard tests in a build-up to a multi-day goal, even if not in the description: propose, never add silently.
   - FTP test at the start (after a break: when *Weekly load*, item 2, allows it) and mid-Build, always on the same device (indoor on the trainer).
   - CP test: 3 min and 12 min all-out on the same day with about 30 min easy between, indoor; gives CP and W′ (reserve for surges); can combine with an FTP test.
   - Durability test in Build: week 1 a 5-min test fresh; week 2 the same test after 2,000–2,500 kJ easy riding; less than 5 % loss is strong; fits in a long ride, no extra day.
9. Over-unders (e.g. 2 min just below threshold, 30 s above) only in the last 6 weeks before the race; short and sparse; on a day the rider is fresh. They take the place of a middle session, or in a polarized week of one high session. This limit does not apply to the hard intervals of *Training mix*.
10. Priority when not everything fits: for a goal with long climbs, long days or a long time trial, long efforts just below threshold and durability go first; for a short race, the high sessions go first.
11. Workout steps per *Workout targets*: % FTP on every step, indoors and outdoors, heart rate per part in the description. Easy indoor: ERG mode in the description. All-out tests: not in ERG mode.
12. Session description: why, how it should feel, the "Heart rate:" line, the "Expected load:" line (*Expected load*, item 5); food and drink in one short line only (detail later from `cycling-coach-fuel-plan` per week). Same language as existing sessions.

**The rider gets:** per week: week | hours | load | key session 1 | key session 2 | long ride | lighter?; on request, one week's sessions in detail. A taper: always day by day, with the estimated form on the morning of the main goal.

**After yes:** `plan_sessions` per period (max 60 per call); then `get_calendar` to verify session count, hours/week and the "Expected load:" lines, added up per week; report one line per week.

## C. Re-plan
0. Ill now, or just better: follow *Illness*. It decides the pause, the sessions that go, and the start; the items below fill in the rest. A pause → only the pause; what it does to the season comes once the rider is better.
1. Injury or travel: propose `create_period` (kind, from, to) and show which sessions fall inside.
   Travel without a bike: those sessions are dropped, not caught up. One exception: one missed middle session may go into the long ride of the same week, after the trip, when that ride keeps its planned length and the week's load still ends lower than planned. Say to leave it out when tired from the trip. Hard intervals never move into that weekend.
2. After yes: create the period; per session inside it (travel without a bike: only what item 1 allows), move (`move_sessions`), make lighter (`update_session`) or drop. Drop = `delete_sessions`, only if it was in the proposal.
3. The start-up week after an unexpected break of 5 days or more (illness, injury; days ill per *Illness*): sessions per *Training mix*, load per *Weekly load*, item 2 (one start-up week, then the starting point). A date on which the mix changes that falls in the start-up week moves to the week after it. Compare the weeks already planned per mode A, item 3. Then the full check of *Reachable build-up*, for every goal with periods.
4. A planned rest week after a heavy block (e.g. holiday after a dress rehearsal) is itself the recovery; the week after may be a key week.
5. Missed weeks without a period (simply not ridden): do not catch up by stacking later; shift the build-up, state what no longer fits before the race, and do the full check of *Reachable build-up*. Another number of hours per week from now on → the same check, on the new hours.
6. Changing a period date: `update_period` only after yes; state which periods shift.
7. Moving or shortening a multi-day block (recovery not in order, bad weather, work): show 2 options at most, for example a day less or shorter days now (a two-day block: shorter days), or the same block a week later. Per option: the two rest days on each side, the weeks left before its goal, and what it does to the next goal. The block no longer fits with its rest days → propose to drop it and say what stays untrained.
8. A goal that moved, changed or was dropped (*Goals*, item 2). Ask the reason when it was not given; the rider need not give one.
   - Moved or changed (distance, days, priority): the race with `update_session` (a camp is a period: `update_period`; a goal without a race: move its test), then the periods that lead to it and the time to the next goal, per mode D, items 5 to 7, with their descriptions (item 11: the dates of blocks, tests and lighter weeks move too). Less time than before → say what gets cut and what that costs. More time → where the weeks go; the taper moves with the goal. Then *Reachable build-up*, item 3, for the new date or distance.
   - Dropped: propose to delete the race (`delete_sessions`). The rider still rides it for fun → the race stays, with priority C (*Goals*, item 2). Its periods: *Goals*, item 6; what lies ahead gets the next goal, or goes. It was the main goal → *Goals*, item 5, with your advice. After the last goal ahead → plain base weeks until there is a new one.
   - Profile: "Goal" and, for a dropped one, the row for "Past goals" (*Goals*, items 2 and 4), and "Season" and "Tests this season" where they change. Another main goal → *Goals*, item 5.
   - After yes: race, periods, sessions, then the profile; check with `get_athlete_context`.

**The rider gets:** the proposed period or block and the affected sessions with move / lighten / drop; for a goal also the race, old and new, and the profile lines. When *Reachable build-up* was checked: per goal one line with the verdict, before and after, and the options when it is tight or not feasible.

## D. Set up
Read `get_training_volume` per month for the last 12 months, `get_activities` for the last 12 weeks, and `get_training_load`.
1. Goals = the races in `get_athlete_context` and the goals in `profile.md`, each once (differences: *Goals*, item 1). Per goal: name, date, distance, elevation, number of days, priority, what counts most, why it matters. Something missing → ask. Always ask once whether there are more goals (races, training camps, trips) and holidays without a bike. Propose creating what is missing: a race via `plan_sessions` (type race, priority A for the main goal, B or C for the others), a training camp as its own period (kind training), and for a goal decided by a test that test, in its last week.
2. Starting point: monthly volume last 12 months; last 12 weeks: longest ride, most elevation, whether structure remained; CTL and form today; FTP and date of the last test. Then the load and hours per week to start on, per *Weekly load*, with the reason.
3. FTP test older than 8 weeks or uncertain: test in the first week; in a phase of *Weekly load*, item 2 → when that item allows it.
4. Demands per goal, in one table: distance and elevation per day, consecutive days, terrain, intensity, altitude. The biggest gap between starting point and one day of that goal sets the focus of the weeks before it. Choose the mix per goal (*Training mix*). Consecutive days = 1 → no multi-day block for that goal. A multi-day goal of any priority (a training camp too) → one or more multi-day blocks before it when time allows, sized per *Hard days in a row*.
5. Order the goals by date and look at the time between two goals:
   - After a multi-day goal or camp: two rest days, then an easy week if it was clearly heavier than the rider's normal week. Only then specific work for the next goal. When the taper of the next goal starts inside that week, the two merge: no specific work is squeezed in between.
   - A camp or multi-day event before a later goal counts as load toward it: do not plan a multi-day block on top.
   - The dress rehearsal of the later goal falls in a camp or its rest days → ride it before those rest days, or make one camp day the long day. Say which you chose.
   - Too little time for recovery and specific preparation both → say so. Recommend from the priorities the rider gave, show the alternative, and let them decide.
   - Can it be reached at all: *Reachable build-up*, item 3, per goal, before the periods are proposed. Tight or not feasible → the options go with the proposal; work out the periods for the option you advise.
   - A camp or event with fixed days is what it is: the growth limit of *Weekly load*, item 6, does not apply to that week. Show its hours next to a normal week, and offer shorter or easier days inside it when the difference is large.
6. Periods, counting back from each goal (taper only for the main goal); between two goals use only the periods that fit:

| Period | Rule |
|---|---|
| Taper (main goal) | 10 to 14 days, volume −40 to −60 % against the rider's normal weeks (not against a camp week), short efforts stay. Low fitness (CTL about 30) → often the longer or deeper end; the choice follows from the estimate when the taper is filled (mode B, item 3) |
| Dress rehearsal | 3 to 4 weeks before the goal. Multi-day goal: a multi-day block, food and recovery as on the trip. One-day goal: the longest ride the build-up allows, with the terrain and food of the day itself. Short race: no long ride, but a hard group ride or a training race, in the place of one high session |
| Build | 6 to 8 weeks, specific to the goal it leads to (long climbs: climbing tempo, efforts at the end of long rides; short race: hard intervals; multi-day blocks only for a multi-day goal), test in the middle |
| Base | What remains, at least 4 weeks: build hours, long easy ride, key sessions still short |
| Restart | Only when a row of *Weekly load*, item 2, applies: as long as that phase |
| Lighter week | *Weekly load*, item 6 |
| Trips and holidays | Their own period (kind travel) |

7. The first period starts on the starting point of *Weekly load* (after a temporary phase: *After the phase* in its item 2); from there hours and load grow per its item 6, toward the hours in the profile.
8. Last 4 weeks much lower than the months before: find out why first (illness, injury, a chosen break, little time), because the reason decides the row in *Weekly load*. Weeks more than 3 weeks ahead are provisional: check them again when they come near.
9. Too few weeks: state what gets cut (usually part of Base) and what that costs.
10. Existing periods in the same months: never overwrite silently; show them next to the proposal and ask: keep, adjust (`update_period`) or replace (after yes, per *Goals*, item 6: end it early, or `delete_period` when nothing was ridden in it).
11. Write each period description on creation in the same form as the proposal: the goal it works toward, hours/week, load per week at the start and at the end (with its unit), key sessions per week, stored per *Training mix* (and the date they change, if they do), with intensity in % of FTP, lighter weeks, tests, and each multi-day block with its dates, dose and stimulus. Mode B works from this description later.

**The rider gets:** the table of goals with their demands and the verdict of *Reachable build-up*; then a table: period | for which goal | from–to | weeks | hours/week | load/week | focus | key sessions | lighter weeks | tests; below it 2 to 3 lines on how the periods fit the time before each goal (not on the training method, *Training mix*) and which assumptions were made. Under the first period: current, usual, peak and room, the start and why (*Weekly load*). The profile text for "Load reference", when it was worked out here, goes in the proposal too.

**After yes:** races via `plan_sessions` (type race, with their priority); `create_period` per period (kind training or travel); `update_period` / `delete_period` for existing ones; then `get_athlete_context` to verify, and propose filling the first period (mode B). The proposal also holds the lines for "Goal", "Season", "Risks for the goal" (*Reachable build-up*, item 5) and "Tests this season" in `profile.md`; save them after the same yes (*Keeping the rider's files current*, item 3).

## Rules
- Period dates or tests change in any mode → the "Season" and "Tests this season" lines of the profile go in the same proposal.
- Every write follows *Propose, then wait*; sessions reach the rider's device once they fall inside the upcoming sync window.
- Label every figure per *Numbers*; missing profile items stay missing and any assumption is labelled.

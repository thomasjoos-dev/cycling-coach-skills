---
name: cycling-coach-race-debrief
description: >-
  Reviews one race or multi-day block day by day: work done, fresh vs late power, decline across days, climbing, food vs plan and recovery between nights, ending with what to keep and change. Use after a race, sportive, stage event or riding trip, e.g. "How did my three days in the mountains go?", "Debrief last weekend's gran fondo", "What did the dress rehearsal teach me?", "Compare my climbing across the training camp". Reads first; stores one short note and the matching lines of the profile after the rider says yes.
license: Apache-2.0
---

Read `rules.md` next to this file first: it holds the shared rules, and names in *italics* are its sections.

Debrief one race or block day by day and turn it into lessons the rider can use.

## Before you start
- OpenAthlete: `get_athlete_context` (dates of a named period or race); `get_calendar` and `get_session` (planned intent: hours, targets, food plan); `get_activities` for the block dates.
- Per day: `get_activity` (duration, distance, elevation, avg and normalised power, RPE, feel, note) and `get_activity_streams` at 60 s (power, HR, cadence, altitude).
- `get_messages` with the activity `eventId`: the rider's food log line and comments. Food lines start with "Eaten:" / "Drunk:"; also accept the same label in the rider's own language.
- `get_metrics` for the nights before and after: HRV, sleep, resting HR. A recovery score may sit in the HRV note: take the percentage after "Whoop ·", whatever word sits between them.
- `profile.md`: "Durability" (earlier trips), "Goal", "Past goals", "Risks for the goal".
- Optional, read only: Strava for rides older than the rider's OpenAthlete history: `search_activities` (ride description = food and feel), `get_activity_streams` (`time`, `watts`, `heartrate`, `cadence`, `altitude`, `distance`, resolution about 1500), `get_activity_performance` (`best_efforts`, full resolution; a large call, so once per ride), Strava segments (`segment_id`). The rider's device platform (e.g. Garmin Connect) for HRV and sleep on older trips not in OpenAthlete.

## Steps
1. **Scope.** Take the block from the request: a period name, a race, or dates. Period or race: dates from `get_athlete_context`; otherwise search ride names in `get_activities`; only if that gives nothing, ask from when to when.
2. **Intent.** Read the period description and planned sessions: hours, targets, food plan. Dress rehearsal: which questions did it have to answer (climbing pace, food, recovery)? Nothing planned (older trip): say so and continue.
3. **Context before any judgement.** Check who the rider rode with, own pace or not, waiting or matching someone; read ride names and descriptions. Not stated: ask in one sentence. A ride with "recovery" (or equivalent) in the name was deliberately easy. Lower power or cadence on a climb ridden in a group or at someone else's pace is not fatigue.
4. **Per day** (with code if available; otherwise at 300 s, and say it is coarse):
   - Work: kJ, riding hours, elevation. OpenAthlete (60 s averages): power × 60 / 1000 per point. Strava (points by distance): weight each point by the time to the next point, max 60 s, so standstill does not count.
   - Best 5 and 20 min: fresh (starting under 2,000 kJ) and on the last climb of the day longer than 10 min.
   - "After 3,000 kJ" only if the day reaches it; that stretch is often flat riding home and then means nothing.
   - Climbs: Strava segments first when Strava is connected (one `get_activity_performance` per ride; same `segment_id` = same climb, also on another day). No segment: a climb starts where gradient stays above 3 % and ends at the top, excluding the approach. Per climb: duration, avg power, HR, cadence, steepest 500 m.
   - Cadence under 60 on sections of 8 % or more: mention, after the context check in step 3.
   - HR per watt: first vs last climb of the day, only if power is within 5 %; otherwise not comparable, say so. More than 5 % higher: mention.
   - Food: eaten vs planned, in g per hour. No food log line and nothing in the description: "missing".
   - Data errors: pauses (power 0) do not count as riding; a run of exactly identical power is a dropped signal; no HR: say so.
5. **Across days.**
   - Best 20 min per day: day 1 vs the last hard day. A recovery ride (by name, or clearly fewer hours and kJ) does not count.
   - Same climb on several days (same segment): power and HR per day; the strongest comparison.
   - Climbing power per day on comparable climbs.
   - Recovery per night: HRV and sleep vs baseline (30 days before); declining every night, or recovering? No recovery data for older trips on the device platform either: say once that recovery is missing and drop the column.
   - Compare with earlier trips in `profile.md` "Durability".
   - No judgement on one climb; look at the pattern across days.
6. **Lessons.** 2 to 3 things to keep and 2 to 3 to change, each with the figure that proves it. After a dress rehearsal, link each point to the A-race (food per hour, pace on the first climb of the day, gearing, sleep). Follow *Tone*.
7. **Note.** Show the note first: max 8 lines, with block name, days, key figures, lessons. Follow *Propose, then wait*; after yes, `plan_sessions`, type note, name "Debrief {block}", on the last day of the block.

## What the rider gets
1. One sentence: how the block went and the main lesson.
2. Table per day: day | hours | km | elevation | kJ | best 20 min | longest climb (min, W, cadence) | eaten g/h | HRV after. Drop a column that is empty for all days; state once what is missing.
3. Across days: decline or not, with figures.
4. Keep / change.
5. For the A-race or plan: what `cycling-coach-season-plan` or `cycling-coach-fuel-plan` should take along. Change nothing; refer to them.
6. For `profile.md`, the text to save: new facts (e.g. a line for "Durability"). Was this a goal under "Goal" → also close it per *Goals*, item 4: build-up from the periods in `get_calendar` that led to it (at most 92 days per call), main lesson from step 6, and your own proposal for the result. A dress rehearsal or an ordinary trip gets no row.
7. One closing question: is the result right, and may the note and the profile text be saved? *Goals*, item 5, follows after that answer.

Label every figure per *Numbers* (measured with source and date / calculated / estimated).

## Rules
- Strava and the device platform are read only.
- A % of FTP uses the FTP valid on that date (`get_metrics` `FTP_CYCLING`), never today's FTP for an older trip.
- `profile.md`: only the text shown, after the yes, per *Keeping the rider's files current*, item 3. Never change the plan. A product the rider no longer tolerates: *Keeping the rider's files current*.

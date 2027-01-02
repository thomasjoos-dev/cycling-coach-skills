---
name: cycling-coach-session-review
description: >-
  Judges one finished ride against what it was meant to train - intervals against their targets, an easy ride against its ceiling, a long ride against fade and decoupling - and checks fuel eaten against the plan. Use shortly after a ride, e.g. "How did this morning's threshold session go?", "Did I keep yesterday's recovery spin easy enough?", "Did I fade at the end of my long ride?", "Was today's workout what the plan asked for?". Also processes a finished FTP test from start to end - the new FTP, zones, planned load, profile - e.g. "I did my FTP test, what now?". Writes nothing to OpenAthlete without a yes, except the new FTP after an FTP test.
license: Apache-2.0
---

Read `rules.md` next to this file first: it holds the shared rules, and names in *italics* are its sections.

# Session review

Judge one completed ride against the purpose of its ride type and give a short verdict the rider can use at the next session.

## Before you start
- Call `get_athlete_context` for today's date, zones and FTP. No files are needed, unless the rider mentions something lasting (*Keeping the rider's files current*) or the ride was an FTP test: then read `profile.md`.
- One ride only. For trends, form or fitness over several rides, use `cycling-coach-training-review`.

## Steps
0. **Ill?** The rider or the ride note (read it first) says so, or an illness period is not yet confirmed as recovered → *Illness*. Start the answer with the advice of *Illness* (a pause, or easy riding with a light cold), then the review of what was ridden, without a point for next time. A session missed through illness is not "skipped": say it was right to leave it.
1. **Select the ride.** The rider names one → use it. Otherwise take the latest activity from `get_activities` over the last 3 days. Several rides on that day → ask which one. No ride in the last 3 days (today and the 3 days before) → say so, name the latest ride found (date, name) and ask whether that is the one.
2. **Find the plan.** Call `get_calendar` for that day. A planned session with status done → `get_session` for steps, targets, description and fuel plan. No planned session → say so and review the ride on its own: the checks in step 6 that need no target still apply, and there is no outcome category.
3. **Classify the ride type** from the session steps or description: intervals, easy/endurance, long ride, test, group ride. No plan → classify from the ride itself (duration, power stream, terrain) as unplanned, and do not invent an intended target. A group ride (name, note, or many power changes) is judged as tempo, not as an easy ride, whatever was planned. The type drives every step after this one. An FTP test → the whole checklist of *After an FTP test*, after step 7; what it gives, one table included, comes on top of the length below.
4. **Read the ride.** `get_activity` for duration, power, HR, load, RPE and note. `get_activity_streams` at 5 s for interval sessions, at 60 s for rides over 2 h, otherwise at 30 s. A stream call returns at most 2000 points; fetch longer rides in parts.
5. **Place the blocks.** Lay the planned workout steps on the timeline from ride start, warm-up first. Per work block: average power, HR at the end of the block, cadence. Alignment fails (started without the workout, pauses) → detect the blocks from the power stream and label the block values estimated.
6. **Judge against purpose.**
   - Per block: within target, below or above, with the difference in W and %.
   - Intervals, fade: first vs last block, power and HR. Same power with HR 5 bpm or more higher → report it.
   - Blocks held or not: *Workout targets*, item 5. Last hard interval not held → the point for next time is the lower target range from there, in % FTP and in watts.
   - Easy ride: time above the target's upper limit. Outdoors judge the average and the longer stretches (5 min or more), not short peaks on climbs.
   - Heart rate against the "Heart rate:" line of the description, when there is one: efforts of 3 min or more, from the third minute. Power on target but heart rate well above the zone → report it with the figures. It never decides the outcome category on its own.
   - A day inside a planned multi-day block: compare with the day before and say that tired legs were part of the plan.
   - Decoupling per *Heart rate drift*, items 1, 2 and 4. Usable → the figure in one short sentence, also under 5 %; above 5 % → ask whether it was warm, or they drank little or were tired. No FTP test within 8 weeks of the ride in OpenAthlete → look in "Test history" of `profile.md` too. Not usable → leave it out; the rider asks about it → say why.
   - Fuel: only when the session description has a fuel plan and the note has a line starting with "Eaten:" (or the same label in the rider's language, e.g. "Gegeten:"; format set by `cycling-coach-fuel-plan`) → planned vs eaten in g/h. Otherwise skip fuel silently unless it matters.
   - Feel: RPE and note against the intended effort of the session.
7. **Outcome of the planned session** (secondary to step 6). Completion = ridden duration / planned duration, in %.

   | Category | When |
   |---|---|
   | on plan | ≥ 90 % of planned duration and every block held (*Workout targets*, item 5) |
   | shortened | < 90 % of duration, structure otherwise followed |
   | changed | duration ok but one or more blocks not held or clearly above target (say which, and that the rest was fine if it was), or a different ride type ridden (e.g. group ride instead of easy) |
   | skipped | planned, no matching ride |

   A test: only its all-out part counts, for duration and blocks. Ridden in full → on plan, and say it when the warm-up or cool-down was shorter.

## What the rider gets
3 to 6 lines, in this order:
1. Ride type, outcome category with completion %, and a one-sentence reason (per *Tone*).
2. The blocks in one line, e.g. `3×8 min: 203 / 206 / 198 W (target 205)`.
3. What stood out: fade, too hard on an easy day, decoupling, fuel vs plan.
4. One point for next time, only if there is one.
5. RPE or note missing → a one-sentence request to enter it in OpenAthlete themselves.

## Rules
- Read only for OpenAthlete, except *After an FTP test* (the FTP at once, the rest after a yes). Never write RPE or the note: the rider enters them in OpenAthlete, where that combination triggers OpenAthlete's AI feedback (*Changing the plan*, item 4).
- No judgement on form or fitness from one ride; point to `cycling-coach-training-review`.
- Label every figure per *Numbers*; a ride without HR has an estimated load.
- No HR → say so; no decoupling and no HR fade.
- No power → judge on HR and duration only, and say block power is missing.

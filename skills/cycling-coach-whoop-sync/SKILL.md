---
name: cycling-coach-whoop-sync
description: Copies nightly recovery and sleep data from WHOOP into OpenAthlete as metrics, fills missed nights and safely rewrites the last one, so the other skills read recovery from OpenAthlete only. Use every morning, on a schedule, or before a week plan or review when nights are missing, e.g. "Push my WHOOP data to OpenAthlete", "My sleep from the last few days isn't showing, fix it", "Sync last night's recovery". Writes without asking, but only the listed metric types.
license: Apache-2.0
---

Read `rules.md` next to this file first: it holds the shared rules, and names in *italics* are its sections.

Copy WHOOP nights into OpenAthlete metrics, without interpretation.

**Requires** a WHOOP connector (MCP) of the rider's choice that offers `get_recoveries` and `get_sleeps`. This skill writes without a yes each time (*Changing the plan*, point 7), and only the metric types listed below plus `HR_REST`.

## Before you start
- OpenAthlete: `get_athlete_context` for today's date in the rider's time zone; `get_metrics` from 35 days back for `HR_REST` and the 9 metric types in the table below (10 types, the maximum per call), so night L can be compared value by value.
- WHOOP: `get_recoveries` and `get_sleeps` from the start date (ISO), `limit` 25, following `next_token` until exhausted.
- Connector unavailable or erroring: write nothing; say so in one line.

## Steps
1. **Start date.** L = latest `HRV_LAST_NIGHT_AVG` date within the last 35 days. None in those 35 days (first run): start 30 days back. Otherwise query from the day before L and keep nights dated L or later. Night L is rewritten only if a value differs from what is stored (WHOOP sometimes recalculates a night afterwards); identical values → leave it, even if the stored note is worded differently.
2. **Assemble nights.** Join recovery to sleep via recovery `sleep_id` = sleep `id`. Skip `nap: true`, `score_state` not `SCORED`, and sleep without a recovery.
3. **Date each night.** Date = sleep `end` (UTC) plus `timezone_offset`, as a local date (the morning of waking). Two nights on the same date: take the longest sleep.
4. **Map the fields.** Durations ms → hours: divide by 3,600,000, round to 2 decimals.

| OpenAthlete metric | WHOOP field | Note |
|---|---|---|
| `HRV_LAST_NIGHT_AVG` | `hrv_rmssd_milli`, 1 decimal | `Whoop · recovery {recovery_score}%`, score rounded to a whole number |
| `SLEEP_DURATION` | light + deep (slow wave) + REM | `Whoop` |
| `SLEEP_SCORE` | `sleep_performance_percentage` | `Whoop` |
| `SLEEP_DEEP_DURATION` | `total_slow_wave_sleep_time_milli` | `Whoop` |
| `SLEEP_REM_DURATION` | `total_rem_sleep_time_milli` | `Whoop` |
| `SLEEP_LIGHT_DURATION` | `total_light_sleep_time_milli` | `Whoop` |
| `SLEEP_AWAKE_DURATION` | `total_awake_time_milli` | `Whoop` |
| `SLEEP_RESPIRATION_AVG` | `respiratory_rate`, 2 decimals | `Whoop` |
| `SLEEP_SPO2_AVG` | `spo2_percentage`, 1 decimal | `Whoop` |

   - A field missing: omit that metric for that night (*Numbers*).
   - Skin temperature: never (OpenAthlete stores a deviation, WHOOP an absolute value).
   - `user_calibrating: true`: write the night anyway; append ` · calibrating` to the HRV note.
5. **Resting heart rate, weekly.** If the latest `HR_REST` is 7 days old or older, or there is none (another source writing it daily, e.g. a watch, means this step never runs: fine): take the median of `resting_heart_rate` over the last 7 scored nights. Fewer than 4 such nights: skip. Write `HR_REST` on today, rounded to a whole number, note `Whoop · median {n} nights`. Not daily, because resting HR feeds OpenAthlete's load calculation.
6. **Write.** `log_metrics`, max 30 measurements per call (about 3 nights), oldest night first. One value per day per metric type; rewriting overwrites. If `log_metrics` refuses a call, report which nights were and were not written; do not blindly retry.

## What the rider gets
One to three lines:
- `{n} nights written ({first}–{last}).` Count only new or changed nights. Add `Resting HR {x} bpm (median {n} nights).` only when step 5 wrote it.
- Skipped nights with the reason, if any.
- Nothing new: `Nothing new, last night {date} is already there.`

## Rules
- Only `log_metrics`, only the metric types in the table plus `HR_REST`. No sessions, no activities, no messages.
- No interpretation ("your HRV is low"); that belongs to the review skills.

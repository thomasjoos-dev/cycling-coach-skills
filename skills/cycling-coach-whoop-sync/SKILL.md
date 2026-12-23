---
name: cycling-coach-whoop-sync
description: Copies nightly recovery and sleep data from WHOOP into OpenAthlete as metrics, fills nights missed since the last sync and safely rewrites the last one, so the other skills read recovery from OpenAthlete only. Also sets up the daily run, so it happens every morning on its own. Use every morning, on a schedule, or before a week plan or review when nights are missing, e.g. "Push my WHOOP data to OpenAthlete", "My sleep from the last few days isn't showing, fix it", "Sync last night's recovery", "Run my WHOOP sync every day". Writes without asking, but only the listed metric types.
license: Apache-2.0
---

Read `rules.md` next to this file first: it holds the shared rules, and names in *italics* are its sections.

Copy WHOOP nights into OpenAthlete metrics, without interpretation.

**Requires** a WHOOP connector (MCP) of the rider's choice that offers `get_recoveries` and `get_sleeps`. This skill writes without a yes each time (*Changing the plan*, point 7), and only the metric types listed below plus `HR_REST`.

## Run it every day
Meant to run once a day, on its own. The rider asks for that, or a first sync by hand just worked and no daily run exists yet → offer it once:
1. **What is needed:** a paid Claude plan; this skill added in Claude; OpenAthlete and WHOOP both added as connectors in claude.ai (Customize → Connectors). A server added only in Claude Code with `claude mcp add` does not work in a cloud run.
2. **Create it:** in the Claude app or claude.ai, "Scheduled" in the left sidebar → New task → set up manually. In Claude Code: `/schedule`. Daily, at a time when last night is normally processed (for example 10:00), in the rider's time zone. No folder and not "only on this computer": then it runs in the cloud, also with the computer off.
3. **Instruction to paste** (in the rider's language if they want):

```text
Run the cycling-coach-whoop-sync skill: read its rules.md first and follow its steps exactly.
Write only with log_metrics in OpenAthlete, and only the metric types the skill lists. Change nothing else and send no messages.
Skill missing, or WHOOP or OpenAthlete gives an error: write nothing and tell me what went wrong.
Last night not processed by WHOOP yet: leave it out, tomorrow's run fills it in.
No interpretation and no training advice. End with one sentence: which nights were added or changed, or that nothing was new.
```

4. **Permissions:** the run cannot wait for a click. A WHOOP read tool or OpenAthlete `log_metrics` set to "Always ask" can stop it; the rider decides whether to allow those for this task. Nothing else needs to be allowed.
5. **Test:** run it once by hand from the task's page, then check that last night is in OpenAthlete.

You have a tool to create scheduled tasks → offer to create it: show name, time and instruction, and wait for a yes. It must be a cloud task, not one that needs this computer. First look at the existing scheduled tasks; you cannot see them → ask whether a daily sync already runs. Never create a second one. This section is about setting up; a run that was started by the schedule skips it.

## Before you start
- OpenAthlete: `get_athlete_context` for today's date in the rider's time zone; `get_metrics` from 35 days back for `HR_REST` and the 9 metric types in the table below (10 types, the maximum per call), so night L can be compared value by value.
- WHOOP: `get_recoveries` and `get_sleeps` from the start date (ISO), `limit` 25, following `next_token` until exhausted.
- Connector unavailable or erroring: write nothing; say so in one line.

## Steps
1. **Start date.** L = latest `HRV_LAST_NIGHT_AVG` date within the last 35 days. None in those 35 days (first run): start 30 days back. Otherwise query from the day before L and keep nights dated L or later. Night L is rewritten only if a value differs from what is stored (WHOOP sometimes recalculates a night afterwards); identical values → leave it, even if the stored note is worded differently. The resting heart rate in the note counts as a value only when the stored note already has one.
2. **Assemble nights.** Join recovery to sleep via recovery `sleep_id` = sleep `id`. Skip `nap: true`, `score_state` not `SCORED`, and sleep without a recovery.
3. **Date each night.** Date = sleep `end` (UTC) plus `timezone_offset`, as a local date (the morning of waking). Two nights on the same date: take the longest sleep.
4. **Map the fields.** Durations ms → hours: divide by 3,600,000, round to 2 decimals.

| OpenAthlete metric | WHOOP field | Note |
|---|---|---|
| `HRV_LAST_NIGHT_AVG` | `hrv_rmssd_milli`, 1 decimal | `Whoop · recovery {recovery_score}% · resting HR {resting_heart_rate} bpm`, both rounded to a whole number; a missing one is left out |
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
5. **Resting heart rate, weekly.** If the latest `HR_REST` is 7 days old or older, or there is none (another source writing it daily, e.g. a watch, means this step never runs: fine): take the median of `resting_heart_rate` over the last 7 scored nights. Fewer than 4 such nights: skip. Write `HR_REST` on today, rounded to a whole number, note `Whoop · median {n} nights`. Not daily, because resting HR feeds OpenAthlete's load calculation. The nightly value is in the HRV note (step 4): that is what the recovery check uses.
6. **Write.** `log_metrics`, max 30 measurements per call (about 3 nights), oldest night first. One value per day per metric type; rewriting overwrites. If `log_metrics` refuses a call, report which nights were and were not written; do not blindly retry.

## What the rider gets
One to three lines:
- `{n} nights written ({first}–{last}).` Count only new or changed nights. Add `Resting HR {x} bpm (median {n} nights).` only when step 5 wrote it.
- Skipped nights with the reason, if any.
- Nothing new: `Nothing new, last night {date} is already there.`

## Rules
- Only `log_metrics`, only the metric types in the table plus `HR_REST`. No sessions, no activities, no messages.
- No interpretation ("your HRV is low"); that belongs to the review skills.

---
name: cycling-coach-athlete-assessment
description: >-
  Builds a baseline picture of the rider from their full history - what kind of rider they are, what stands between them and their goal, what training has worked, what weekly load they are used to and can start a plan on, and how far the numbers can be trusted - and proposes tests where data is missing. Use after an FTP or CP test, each quarter or at season start, e.g. "Give me a full baseline", "Am I a climber or a puncheur?", "What holds me back for my target event?", "Have I improved since last year?", "What weekly load should I start on?". Reads first; writes one note and the matching lines of the profile only after a yes.
license: Apache-2.0
---

Read `rules.md` next to this file first: it holds the shared rules, and names in *italics* are its sections.

# Athlete assessment

Answer four questions from the rider's full history: what kind of rider am I, what limits me for my goal, what training has worked, and how reliable is the data.

## Before you start
- Call `get_athlete_context` for goal, FTP, weight and zones. An FTP test ridden since that FTP was set → *After an FTP test* first.
- Read `profile.md`: "Goal", "Past goals", "Starting point", "Rider type", "What works for me", "Test history", "Load history", "Load reference", "Time", "Power and heart rate", "Best powers", "Durability", "Risks for the goal". Name empty sections as missing.
- `get_calendar` over the last 6 months (two calls of at most 92 days, `types: ["note"]`) for the latest note named "Assessment": that is the comparison baseline. None → compare with "Rider type" and "Best powers" in the profile, with their dates; those empty too → no comparison column; say so.
- Not for changing the plan (`cycling-coach-season-plan`) or for one ride (`cycling-coach-session-review`).

## Sources
| What | Tool |
|---|---|
| Best powers, last 12 months | OpenAthlete `get_records`, separately for `CYCLING`, `GRAVEL_RIDE` and `VIRTUAL_RIDE` (gravel counts as outdoor) |
| Best powers per year, older than 12 months (optional) | Strava, read only: `get_athlete_best_efforts` with `years`, separately for `Ride` and `VirtualRide` |
| Climbing speed per gradient, drift | OpenAthlete `get_capacities`, sport `CYCLING`, last 12 months |
| Volume per month/year | OpenAthlete `get_training_volume` from the rider's first synced data; earlier from `profile.md` "Starting point" |
| Long rides | OpenAthlete `get_activities` + `get_activity_streams`; older (optional): Strava `search_activities` or `list_activities`, then `get_activity_streams`. Streams: power (+ HR if present), 60 s, whole ride in one call |
| Recovery | OpenAthlete `get_metrics`: `HRV_LAST_NIGHT_AVG`, `HR_REST`, `SLEEP_DURATION`, 90 days |

## Steps

**Framing**
1. From `get_athlete_context` and `profile.md` "Goal", derive the demand per day: km, elevation, consecutive days.
2. Never put indoor (trainer) and outdoor (power meter) in one series. Report them side by side; a gap between them is itself a finding (e.g. outdoor never ridden all-out). Only one of the two → report one column and note the gap.

**Q1: What kind of rider am I?**
3. Best 5 s, 1 min, 5 min, 20 min, 1 h, indoor and outdoor, last 12 months, with date and ride. A value that cannot be right: *Facts and self-check*.
4. Per year over the last 3 to 4 years (optional history source): is each duration rising or falling? No such source connected → use `profile.md` "Best powers" only, or say the trend is missing.
5. Report absolute and per kg. Weight from `get_athlete_context` with its date; if `profile.md` calls it an estimate, say so and state the margin (±2 kg shifts W/kg by about 2 %).
6. Ratios, within the same source only (the rider type in step 7 is the one exception: it takes the highest value per duration):

   | Ratio | Reading |
   |---|---|
   | 5 min / 20 min | < 1.15 → flat profile (steady); > 1.25 → punchy |
   | 1 h / 20 min | 0.92–0.95 → normal. Lower → either 1 h never ridden all-out, or low endurance above threshold; say which the data supports |
   | 1 min / 5 min, and 5 s | amount of punch |

7. Rider type in one sentence, with the numbers. The type itself comes from `cycling-coach-rider-profile`, *Rider type*, so that the profile and the document never name a different one. Not installed, or it cannot work the type out → one sentence from the ratios above, labelled as such, with the value that is missing. Put the type to the rider: "Does this fit how you know yourself?" Ask it together with the yes at the end. Their answer goes into "Rider type" in their own words with that same yes, and the type stays as worked out.
8. CP and W′: a CP test (3 + 12 min) in the last 90 days → use it. Otherwise estimate from the best 3–5 min and 12–20 min of the same ride or week, labelled estimated; no such efforts → none. Never mix indoor and outdoor.

**Q2: What limits me for my goal?**
9. Climbing: `get_capacities` climbing speed (m/h) per gradient; use 6–10 %.
10. Goal climbing time = elevation per day / m per hour = hours climbing per day. More than 2 h per day → climbing endurance is a key point.
11. Durability is the main work; never skip it in a full baseline.
    - Rides: the 5 to 8 longest rides with a real power stream (a `normalizedPower` and a watts stream; an average power alone can be an estimate; an outdoor-tagged ride without elevation or GPS is a trainer ride) (> 3,000 kJ or > 4 h), plus every multi-day trip (3 or more consecutive days of long rides). Fewer than 5 qualifying rides → report with the count and treat as an indication.
    - Per ride: cumulative kJ (power × 60 s / 1000 per point). Best 5 min and best 20 min in three segments: fresh (start, < 2,000 kJ), after 2,000–3,000 kJ, after 3,000 kJ. Loss in % vs fresh. A segment without 20 min of continuous riding stays empty.
    - Per multi-day trip: day 1 vs last day: best 20 min, average power on climbs, kJ per day.
    - Exclude pauses (power 0) from riding time. A run of identical values is a dropped signal; say so.
    - On climbs the gradient dictates power, not maximal effort, so a small decline is not a hard loss. Report it as a direction, with the number of rides.
    - No HR → no HR-based durability; power only.
12. Reading the loss over 20 min after 3,000 kJ:

    | Loss | Reading |
    |---|---|
    | < 5 % | strong |
    | 5–10 % | average |
    | more | weakness |

    Hilly rides: a spread from −15 % to +30 % across rides → "no clear loss", not a measurement. For multi-day trips, best 20 min per day (day 1 vs last day) is the stronger signal. The 2,000–3,000 kJ segment is context only: a weakness needs the after-3,000 kJ segment on 3 or more rides, or a test.
13. Strava streams are samples every 20–30 s, not averages → weight each sample by the time to the next sample, and state that best 5 min is about 10–20 W imprecise.
14. `get_capacities` drift is a supplement only. A durability test (5 min all-out fresh vs after 2,000–2,500 kJ) overrides everything.
15. Name up to 4 assets and up to 4 gaps for the main goal. Back each one with a measured value and its consequence for the goal; without a value it is a suspicion, and labelled so.

**Q3: What training has worked for me?**
16. Hours per month over the last 12 months; earlier seasons from `profile.md`.
17. Which build gave measured gains (a test, or best 20 min afterwards)? Start from `profile.md` "What works for me" and "Past goals" (which build-up, which result) and add only what is new.
18. Recurring breaks: when and how long.

**Q4: How reliable is the data?**
19. Recovery: HRV and resting HR over 90 days, trend and spread. Fewer than 30 nights → too short for a baseline; say so.
20. Never compare an estimate with a measurement as if they were equal.
21. A record is one moment; a multi-year trend weighs more. No judgement from one ride.
22. Name what cannot be measured (e.g. lactate, VO2max without a lab).
23. Per data gap, propose a test (FTP, CP, durability) and when it fits the season.

**Power and heart rate from earlier seasons** (full baseline only; skip it when "Power and heart rate" already holds this and no longer break, illness or test came after it)
24. Purpose: *Expected load* when recent rides are too few. Recent rides stay the first basis: only add what they cannot tell.
25. Only periods with an FTP of at most 8 weeks before or after ("Test history"), and no long break, illness or injury in between. An estimated FTP or a lower limit does not count. No such period → leave the table empty and say that a test makes earlier rides usable from then on.
26. Look back up to 3 years, first by period only (`get_training_volume`, the periods in the calendar, "Test history"), not ride by ride. Among the periods left, take the one or two most like today: same phase (the current period in the calendar names it: base, build, peak; no period → after a break, or as the last 4 weeks show) and hours per week within about 30 %. Likeness goes before how recent it is. None is like today → take none, and say so.
27. Rides: OpenAthlete `get_activities`; heart rate missing there → Strava when connected, read only, at most 20 rides in all (`get_activity_performance`, one call each: average heart rate and watts, and laps). Steady rides → the easy point per *Expected load*, item 2a, with the FTP that goes with the ride (*Numbers*). The hard point: the FTP test or lab test of that time, as there; none → leave it empty.
28. Proposed rows for "Power and heart rate": period and phase, FTP then, easy point, hard point, number of rides. These thresholds are the coach's own estimates.

**Load history** (full baseline, or a question about load; the answer to "where do I start?" is *Weekly load*)
29. Look back up to 3 years, further only when the rider names an older peak. First `get_training_volume` per year and per week: hours, and from when rides are there. Then OpenAthlete `get_activities` (one year per call). Only for years missing there → Strava or Garmin when connected, read only, for the hours; never their load or fitness figures. Cycling only; OpenAthlete's CTL also counts other sports: many hours of those → say so. Work in code when available.
30. **Coverage first.** Per period and per unit: hours with a usable load ÷ all hours ridden.
    - TRIMP: the ride has a load from measured heart rate. An average heart rate that cannot be right for the ride (as low as at rest during hours of hard riding) → not usable.
    - TSS: the ride has a `normalizedPower` from a power meter or trainer, and the FTP that goes with the ride (*Numbers*) is known; no test within those 8 weeks → the last one before the ride. A lower limit ("at least") does not count. TSS = hours × (normalized power ÷ FTP)² × 100. An average power alone can be an estimate → not usable. FTP estimated, older than 6 months, or from before a break of 4 weeks or longer → the TSS is an estimate, say so.
    - Below 80 % → that unit stays empty for the period, and only the hours are given. A ride without a load is never a rest day.
31. **CTL.** TRIMP with every ride covered → from `get_training_load`. Otherwise work it out, the one exception to not recomputing: per day CTL × 0.976 + load × 0.024, a day without a ride is 0, a ride without a load gets its hours × the median load per hour of the period, labelled estimated. The first 12 weeks of a series, and the first 12 weeks after a stretch below 80 %, are run-up: too low, so write "run-up" instead of a CTL, and take no current or usual from them. Load per week may still be given, and the peak comes from it when at least 80 % of the hours of its 4 weeks have a usable load; the rest is estimated as above. Fewer → take the next highest 4 weeks that do, and name these with their hours.
32. **Periods.** Those in the calendar; none → cut at a break of 4 weeks or longer, a clear change in hours, or per season. At most about 8 rows; a shorter break is named inside its row. No rides at all → "no rides" for the hours covered. Per row: hours and load per week as the mean over its weeks, CTL at start and end, hours covered, what it was (build, camp, illness, little time) and how it was handled: a test, "What works for me", "Past goals", session notes, or the rider. Not known → write "not known"; never guess a cause.
33. **Reference points** per *Weekly load*, item 1, then the start per items 2 to 4. Fresh and completing sessions: from the last 4 weeks in `get_calendar` and the limits in *When to ease off*; the hours per week from "Time". One question to the rider for what only they know: how the peak was handled, why a dip came, whether the hours are there now.
34. Not in the history: values per day or week, ATL or TSB, fitness figures of another app, wished-for load.

## What the rider gets
**One single question** ("Am I a climber?") → the short form, at most 12 lines: the answer in one sentence, the 3 to 5 values it rests on, what it means for the goal, how sure it is, and an offer to make the full assessment. No note, no profile text, no test schedule. Do only the steps the question needs.

**A full baseline, or after a test, per quarter or at season start** → in this order:
1. One sentence: rider type and the biggest gap to the goal.
2. Power profile table: duration | indoor | outdoor | per kg | previous assessment or previous year.
3. Climbing: m/h at 6–10 % and hours climbing per race day.
4. Durability summary: direction, number of rides, multi-day comparison.
5. Strengths and weaknesses, each with its evidence.
6. Load: the "Load history" table; current, usual, peak (older than 2 years → the highest of the last 2 years next to it) and room; the start in load and hours per week, with the row that decided and why (*Weekly load*).
7. For the plan: 2 to 3 points for `cycling-coach-season-plan`. No plan changes here.
8. For `profile.md`, the text to save: "Rider type" as a whole (it replaces the older one; the older values are in the comparison), "Best powers" (indoor and outdoor in separate rows; an older, higher value stays with its year), "Durability", "Risks for the goal" (its lines "Build-up …" stay as they are: *Reachable build-up*), "Load history" (new rows on top, older rows stay), "Load reference" as a whole, other differences, and the rows for "Power and heart rate" when there are any. A strength or gap without a value (step 15) stays out.
9. After a test, as far as *After an FTP test*, step 13, was not done yet: the new row for "Test history" (date, kind, result, heart rate, indoor or outdoor, source, how sure): measured (a test), derived (best effort in a race or hard ride) or estimated. The FTP under "Starting point" changes with it, unless the rider put back or kept the old one.
10. A goal without a race that this test decides: close it (*Goals*, items 4 and 5), and ask whether the rider agrees with the result.
11. Next steps: which tests, and when.
12. The proposed "Assessment" note, with one question asking for a yes to the note and the profile text. With `cycling-coach-rider-profile` installed: say in the same question that the rider profile, a PDF with all of this, follows on its own.

## Writes
- The FTP after a test: per *After an FTP test*.
- Only after a yes (*Propose, then wait*): one note via `plan_sessions`, type note, name "Assessment", date today, at most 8 lines: date, FTP, best values indoor and outdoor, m/h at 8 %, rider type, top strength, top weakness, start load per week. The next assessment reads it.
- `profile.md`: only the text shown, after the same yes, per *Keeping the rider's files current*, item 3.
- The plan: never changed by this skill.
- After the yes and the writes, for a full baseline: make the document per `cycling-coach-rider-profile`, without asking again. A yes to only the note or only the profile text is enough. A no to both, or to the document → none, unless they ask for it. Skill not installed → say in one line that it makes a PDF of this. Called from `cycling-coach-intake` → the intake decides when.

## Rules
- Compare only values that both exist: same duration, same source. One missing → say it is missing, no comparison.
- Terms such as CP, W′ or decoupling: explain in a few plain words, or leave out.
- Label every figure per *Numbers*: measured with source and date, calculated, or estimated.

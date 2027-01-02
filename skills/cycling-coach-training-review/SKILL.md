---
name: cycling-coach-training-review
description: >-
  Compares a recent stretch of training with the equally long stretch before it - plan adherence, intensity, load and recovery, and over a month or block whether the goal is still feasible - and ends with 2 to 3 concrete plan adjustments or an explicit "no change", plus a short note for the next review. Use weekly, monthly or at the end of a block, e.g. "Wrap up my week", "How did the last month compare to the one before?", "Am I on track for my goal?", "Review the last 60 days of training.". Reads first; writes the note and session changes only after a yes.
license: Apache-2.0
---

Read `rules.md` next to this file first: it holds the shared rules, and names in *italics* are its sections.

# Training review

Compare a window of training with the window before it, and carry the decisions to the next review.

## Before you start
- Call `get_athlete_context` for today, the goal, and the current period with its description.
- Read `profile.md`: "Goal", "Recovery limits", "Time", "Season", "Load reference", "Risks for the goal". "Recovery limits" empty → use the shared defaults in *When to ease off*.
- Not for a single ride: use `cycling-coach-session-review`.

## Windows
| Request | Review window |
|---|---|
| default | Monday of the current week through today; on Monday or Tuesday the last full week (Monday–Sunday) |
| "month" | 30 days |
| "block" | The running period from its first day through today; it started less than 2 weeks ago → the period before it, as a whole. No periods → 60 days. Name the dates |
| A number of days or weeks | as named |
| On track for a goal, no window named | 30 days |

- Comparison window: same length, immediately before.
- Recovery baseline: mean of the 30 days before the review window. Less than 30 days of data → say the baseline is weak.

## Steps
0. **Ill?** A pause per *Illness*, or an illness period not yet confirmed as recovered → the review may still look back, but ask first how the rider feels; still ill → its only adjustment is the pause, no other session. A light cold, or the start-up week → adjustments stay within *Illness* and the first row of *Training mix*; no swap toward a middle or high session. An illness period inside a window → its sessions do not count as missed, and say that hours, load and recovery of that window are not a fair comparison.
1. **Memory first.** `get_calendar` over the previous 14 days, for a longer window over that window and the 14 days before it (at most 92 days per call), for the latest note named "Weekly review" (or the same name in the rider's language, e.g. "Weekreview"). Check what was decided and report whether it happened. That note already covers the whole window → say so and report only what changed since. No such note → say this is the first review and skip this check.
2. **Recovery freshness.** `get_metrics` `HRV_LAST_NIGHT_AVG`: last 2 nights missing → suggest running the rider's recovery sync first (*Where things live*), or continue and state they are missing.
3. **Gather, for both windows:**
   - `get_calendar`: planned vs ridden, status per session.
   - `get_training_volume` per week: hours, km, elevation.
   - `get_activities`: duration, power, HR, load per ride.
   - `get_training_load`: CTL, ATL, TSB on the first and last day of each window.
   - `get_metrics`: `HRV_LAST_NIGHT_AVG`, `SLEEP_DURATION`, `SLEEP_SCORE`, `HR_REST`, plus the 30 days before the window; HRV for the 90 nights and `HR_REST` for the 33 nights up to today (for *When to ease off*).
   - Recovery score (optional): only if present, in the note on the `HRV_LAST_NIGHT_AVG` metric. Take the percentage that follows "Whoop ·", whatever word sits between them. None present → ignore that limit.
4. **Calculate, for both windows:**
   - Plan adherence: sessions ridden / planned, hours ridden / planned. Per session: done, missed, changed.
   - Intensity: share of riding time low, middle and high, with the limits of *Training mix*, summed over rides: `get_activity_streams` at 30 s, averaged per 5 minutes, so that short peaks and gusts do not count as middle or high. Use the FTP that goes with the ride (*Numbers*), not the numbered zones: riders have different zone sets. No power → heart rate, and say so. A planned interval counts as a whole by its average power, not per 5 minutes. A group ride counts as it was ridden; without power and heart rate it counts as middle, even if planned as easy.
   - Ridden vs intended mix: the intended mix comes from the period description; none there → *Training mix*. First compare the key sessions (middle and high: planned / ridden), then the shares. Pyramidal: more middle than high. Polarized: more high than middle. Window under 2 weeks, or up to about 5 hours a week → judge the key sessions only and leave the shares out of the table. In every window: more than about 10 % of an easy ride in middle or high → name that first. Mismatch → swap a coming key session for the missing type; never add a missed one on top.
   - Recovery: mean HRV and sleep of the window vs the baseline.
   - Load: from `get_training_load` only, never recomputed. Done load per week against what that week should hold per *Weekly load* (the period description, a temporary phase, the starting point or growth): clearly over or under → name it; over it is no reason to cut an easy ride (*Before cutting a session*). TSB < −20 → heavy (expected inside a planned multi-day block). TSB > +10 → fresh. CTL rise > 5 per week → fast build; with a low CTL this flag comes late, so look at the growth in % too (not for the step up to the starting point of *Weekly load*, items 2 to 5). The first 3 weeks on a starting point end in or just after the window → do the check of *Weekly load*, item 5, over all 3 weeks (`get_calendar` for those 21 days), and say what follows. Planned days still to come: *Expected load*, never OpenAthlete's planned or projected figures. A session ridden outside the range of its expected load → *Expected load*, item 7. An FTP test in or up to 4 weeks before the window that corrected the FTP → these comparisons on hours, for the weeks *After an FTP test*, step 11, names; say why the load moved.
   - Window of 30 days or longer, or the rider asks about it: the trend of *Heart rate drift*. It has its own 84 days up to the last day of the window, whatever the window: fetch `get_activities` for all of them, and the FTP tests and `get_calendar` (plans, notes, illness, breaks, blocks; at most 92 days per call) from 8 weeks before the first day up to today. Shorter → leave it out.
5. **Ease off.** Any limit in *When to ease off* met (limits from `profile.md` "Recovery limits", otherwise the shared defaults; judged on today's values, fetched up to today, also when the window ended earlier) → one adjustment is the mild step of *When to ease off* for the high sessions in the coming 7 days (`get_calendar` for those days); none planned → say so, no adjustment needed for it; easy rides stay. Long HRV decline flagged → name it in the summary with both means and ask what is going on; it is not an adjustment by itself.
   - A multi-day block inside the window: its fatigue was planned. Judge it on how the days went and on whether recovery comes back in the two rest days after it, not on a low TSB or night during it.
   - A multi-day block starting in the coming 7 days: do the recovery check of *Hard days in a row*, item 5. Limit met → one adjustment is postponing or shortening the block; writing it goes through `cycling-coach-week-plan` (same week) or `cycling-coach-season-plan` (another week).
6. **The goal.** Window of 30 days or longer, or the rider asks whether they are on track → the full check of *Reachable build-up*, with item 2 over this window. Shorter → only its signal, over the last 2 normal weeks, also when they lie before the window; not met → a short week is still named in step 4, without a word about the goal. Another plan needed → offer `cycling-coach-season-plan`; the periods are not changed here for it.
7. **Adjust.** At most 3 adjustments, each with a day and a concrete change (e.g. "Wednesday: replace tempo with 1 h Z2"), or explicitly "no adjustment". One that makes a session easier or shorter, or drops it → first *Before cutting a session*, and show its figures. A lighter week is due per *Weekly load*, item 6, and not planned → that is one adjustment: name its load and offer `cycling-coach-week-plan` for the sessions. No limit met and no other adjustment asks for less → check *Room for more* (`get_calendar` for the last 35 days, and up to the end of the 3rd week ahead); its step fits → it is one of the adjustments, and the rider may take the others without it. They must fit the current period from `get_athlete_context` and the rules in `profile.md`.
8. **Data quality.** Too little data (e.g. 2 nights of recovery) → say the comparison is weak.

## What the rider gets
In this order, short:
1. One line: the window in one sentence.
2. Table: this window | previous | difference. Rows: hours, sessions ridden/planned, low / middle / high (%) and key sessions middle / high (ridden/planned), CTL, TSB, HRV, sleep.
   *Heart rate drift* worked out: one line under the table per place (indoors, outdoors) that has a trend: both medians, the number of rides, the first and last day of each period, and lower, higher or no clear change. Lower → add that cooler weather can do this too, when the later period was the cooler season. Higher → that line ends with the question whether those rides were warmer, or ridden with less to drink or more tired; it comes on top of the question for a yes. No trend in either place → one line: too few usable rides, with the numbers.
3. After the full check: one line on schedule or not, and per goal one line with the verdict, its figures and whether it changed; tight or not feasible → the options. Rider asked about the goal → this comes first. After a signal that is met: one line. Signal not met → nothing.
4. 2 to 4 points that stand out, each with its reason.
   One of these points says whether the key sessions and the easy riding went as planned, in terms of the rides themselves ("both tempo sessions ridden, the easy rides were too hard"), not of the method.
5. At most 3 adjustments with their day, or "no adjustment". A lighter or dropped session: with its cost and the form with and without it.
6. The proposed "Weekly review" note, the line for "Risks for the goal" when the verdict is new or changed, and, with adjustments, the session changes as a table; then one question asking for a yes.

## Writes
Only after a yes (*Propose, then wait*), except the FTP of a test ridden in the window (*After an FTP test*):
- Note: `plan_sessions`, type note, name "Weekly review", dated the last day of the window, at most 5 lines: decisions and why (*Memory between chats*).
- Profile: only the line of *Reachable build-up*, item 5 (*Keeping the rider's files current*, item 3).
- Period: only the load or hours a step of *Room for more* goes over, with `update_period`.
- Session changes: `update_session` or `move_sessions` (*Changing the plan*, item 2). Saved sessions reach the rider's device immediately; say so.

## Rules
- Never lower the plan without a yes.
- Label every figure per *Numbers*; a ride without HR has an estimated load.

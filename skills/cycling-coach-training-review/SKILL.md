---
name: cycling-coach-training-review
description: >-
  Compares a recent stretch of training with the equally long stretch before it - plan adherence, intensity, load and recovery - and ends with 2 to 3 concrete plan adjustments or an explicit "no change", plus a short note for the next review. Use weekly, monthly or at the end of a block, e.g. "Wrap up my week", "How did the last month compare to the one before?", "Am I on track for my goal?", "Review the last 60 days of training.". Reads first; writes the note and session changes only after a yes.
license: Apache-2.0
---

Read `rules.md` next to this file first: it holds the shared rules, and names in *italics* are its sections.

# Training review

Compare a window of training with the window before it, and carry the decisions to the next review.

## Before you start
- Call `get_athlete_context` for today, the goal, and the current period with its description.
- Read `profile.md`: "Recovery limits", "Time", "Season". "Recovery limits" empty → use the shared defaults in *When to ease off*.
- Not for a single ride: use `cycling-coach-session-review`.

## Windows
| Request | Review window |
|---|---|
| default | Monday of the current week through today; on Monday or Tuesday the last full week (Monday–Sunday) |
| "month" | 30 days |
| "block" | 60 days |

- Comparison window: same length, immediately before.
- Recovery baseline: mean of the 30 days before the review window. Less than 30 days of data → say the baseline is weak.

## Steps
1. **Memory first.** `get_calendar` over the previous 14 days for the latest note named "Weekly review" (or the same name in the rider's language, e.g. "Weekreview"). Check what was decided and report whether it happened. That note already covers the window → say so and report only what changed since. No such note → say this is the first review and skip this check.
2. **Recovery freshness.** `get_metrics` `HRV_LAST_NIGHT_AVG`: last 2 nights missing → suggest running the rider's recovery sync first (*Where things live*), or continue and state they are missing.
3. **Gather, for both windows:**
   - `get_calendar`: planned vs ridden, status per session.
   - `get_training_volume` per week: hours, km, elevation.
   - `get_activities`: duration, power, HR, load per ride.
   - `get_training_load`: CTL, ATL, TSB on the first and last day of each window.
   - `get_metrics`: `HRV_LAST_NIGHT_AVG`, `SLEEP_DURATION`, `SLEEP_SCORE`, `HR_REST`, plus the 30 days before the window; HRV for the 90 nights up to the window's last day (for both HRV checks).
   - Recovery score (optional): only if present, in the note on the `HRV_LAST_NIGHT_AVG` metric. Take the percentage that follows "Whoop ·", whatever word sits between them. None present → ignore that limit.
4. **Calculate, for both windows:**
   - Plan adherence: sessions ridden / planned, hours ridden / planned. Per session: done, missed, changed.
   - Intensity: time per power zone summed over rides, from `get_activity_streams` at 30 s with the OpenAthlete zones (HR zones when there is no power). Report the share Z1–Z2 vs Z3 and above. Group rides count as tempo, even if planned as easy.
   - Recovery: mean HRV and sleep of the window vs the baseline.
   - Load: from `get_training_load` only, never recomputed. Done load per week against that week's `recommendedLoad`: outside the range → name it. TSB < −20 → heavy (expected inside a planned multi-day block). TSB > +10 → fresh. CTL rise > 5 per week → fast build. A projected value is labelled as a projection.
   - Rides over 2 h: decoupling, first hour vs last hour, from `get_activity_streams` at 60 s. No power → no power-based decoupling.
5. **Ease off.** Any limit in *When to ease off* met (limits from `profile.md` "Recovery limits", otherwise the shared defaults; HRV per the 7-night check, at the window's last day) → one adjustment is a lighter version of the next hard session or long ride. Long HRV decline flagged → name it in the summary with both means and ask what is going on; it is not an adjustment by itself.
   - A multi-day block inside the window: its fatigue was planned. Judge it on how the days went and on whether recovery comes back in the two rest days after it, not on a low TSB or night during it.
   - A multi-day block starting in the coming 7 days: do the recovery check of *Hard days in a row*, item 5. Limit met → one adjustment is postponing or shortening the block; writing it goes through `cycling-coach-week-plan` (same week) or `cycling-coach-season-plan` (another week).
6. **Adjust.** 2 to 3 adjustments, each with a day and a concrete change (e.g. "Wednesday: replace tempo with 1 h Z2"), or explicitly "no adjustment". They must fit the current period from `get_athlete_context` and the rules in `profile.md`.
7. **Data quality.** Too little data (e.g. 2 nights of recovery) → say the comparison is weak.

## What the rider gets
In this order, short:
1. One line: the window in one sentence.
2. Table: this window | previous | difference. Rows: hours, sessions ridden/planned, time Z3+, CTL, TSB, HRV, sleep.
3. 2 to 4 points that stand out, each with its reason.
4. 2 to 3 adjustments with their day, or "no adjustment".
5. The proposed "Weekly review" note and, with adjustments, the session changes as a table; then one question asking for a yes.

## Writes
Only after a yes (*Propose, then wait*):
- Note: `plan_sessions`, type note, name "Weekly review", dated the last day of the window, at most 5 lines: decisions and why (*Memory between chats*).
- Session changes: `update_session` or `move_sessions` (*Changing the plan*, item 2). Saved sessions reach the rider's device immediately; say so.

## Rules
- Never lower the plan without a yes.
- Label every figure per *Numbers*; a ride without HR has an estimated load.

---
name: cycling-coach-fuel-plan
description: >-
  Turns planned rides into an eat-and-drink schedule built only from the rider's own products, logs what was actually eaten, spots fuelling patterns over weeks, and plans multi-day blocks per day. Use before rides, after them or for a camp, e.g. "What should I take on Saturday's 4-hour ride?", "I had one bar, two gels and a bottle of mix today", "Is my fuelling working?", "Make a fuel plan for my 5-day training camp.". Reads first; writes session fuel text or a ride note only after a yes.
license: Apache-2.0
---

Read `rules.md` next to this file first: it holds the shared rules, and names in *italics* are its sections.

# Fuel plan

Plan, log and review the rider's fuelling with their own products only.

## Before you start
- Pick the mode from the request, or ask:

  | Mode | For |
  |---|---|
  | A. Plan | fuel for one or more planned sessions |
  | B. Log | record what was eaten on a ride |
  | C. Patterns | is the fuelling working over weeks |
  | D. Multi-day | a camp or block, per day |

- Mode A or D: `get_athlete_context` first. Ill, or an illness period per *Illness* → no fuel plan for rides in a pause; say why. Logging and patterns still work.
- Read `fuel-products.md`: "On the bike" (product, unit, carbs, salt, caffeine), "After the ride", "Bottles" (sizes and cage count), "Before the start", "What I don't tolerate", "My rules" (carbs and fluid per hour by ride type).
- File missing, or still the unfilled template (placeholders, no carbs values) → ask which products the rider uses. "Bottles" sizes or cage count missing → ask once; never assume. "My rules" missing for a ride type → ask the rider's target; never use built-in values.
- Use only products and values from `fuel-products.md`. A product without a carbs value → ask. Leave out anything under "What I don't tolerate".

## A. Plan
1. **Sessions.** `get_calendar` for the day(s) the rider names (default: next 7 days); `get_session` per session for duration, intensity and any fuel text in the description. Indoor/outdoor: `VIRTUAL_RIDE` = indoor; otherwise the session or period description; otherwise ask. No duration or intensity → ask, or plan from duration only and say so.
2. **Targets.**
   - Carbs per hour from "My rules" by duration and intensity; higher intensity or heat → top of the range. Two rows fit with different values (a hard session that is also short) → name both and ask which one counts; never pick one silently.
   - Fluid per hour from "My rules": indoor or heat → top of the range; cold and easy → bottom; otherwise the middle. State which you took.
   - Total carbs = target per hour × hours, rounded to whole products. Total fluid = ml per hour × hours, rounded to whole bottles.
3. **Bottles** (sizes and cage count from "Bottles").
   - Name every bottle and its content (drink mix or water), also when water alone is enough.
   - Never fewer bottles than the fluid target needs. Choose the smallest number that covers it, within the cage count, and say why that size.
   - Outdoor: once the fluid target is over 1 litre, use the largest listed size. Target above cages × largest size → plan a refill stop with its moment and what to carry for it (e.g. "after 2 h: refill bottle 2, pre-portioned mix in a bag").
   - Indoor: cages do not limit; bottles stand next to the trainer. The smallest listed size is enough; count enough to meet the fluid target.
   - Bottle size sets the drink-mix carbs (per-size values in the "On the bike" unit column). Choose the combination that best meets carbs per hour, with as little solid food as possible on rides under 2 h.
4. **Timeline.**
   - Order: follow the "When I use it" column in fuel-products.md. Where it says nothing, drink mix runs through the whole ride and solid food comes before gels.
   - Steps of 20 to 30 minutes, starting at minute 30, e.g. "0–60 min: bottle 1 (mix, size, g) · 45 min: half bar · 90 min: gel".
   - Pre-ride meal with carbs 2–3 h before: rides from 2 h, intensive sessions, tests.
   - Follow "Before the start". If it includes a bottle before the start: subtract its fluid from the first hour's fluid target (the first bottle on the ride may empty more slowly); keep the per-hour carbs target unchanged and do not subtract pre-start carbs; move the first intake to around minute 45; show the day total, pre-start plus on the ride, in g and ml.
   - After the ride: the recovery product from "After the ride", per its rule.
   - Little salt in the products → in warm weather or on rides from 3 h, say extra salt is needed and ask what the rider uses.
5. **Writing into the session.**
   - Put the current description and the proposed one side by side; the proposed fuel text is the exact text that will be saved.
   - Replace only the fuel part of the description (it starts with "Fuel:" or is the drink sentence); keep the rest word for word, in the language of the existing description.
   - No fuel instructions in workout steps: a step note only shows at the start of a step, and device fuel reminders are not assumed.
   - After writing, call `get_session` to verify.

## B. Log
1. Find the ride: `get_activities` over recent days, or the named ride.
2. Work out what the rider reports from `fuel-products.md`; unknown product → ask its carbs. A product with several units or versions and none named → ask once, and show the line for the most likely one meanwhile.
3. Write one line in this fixed format: `Eaten: <product> <unit> <g>, ... = <total> g / <duration> (<g/h> g/h)`. Add `Drunk: <litres> l` only if the rider says what they drank.
4. Show the line. The session had a fuel plan → also the difference with it. No fuel plan → no remark on too much or too little; "My rules" is not a plan. The rider asks whether it was enough → compare with "My rules" and name the row used.
5. Do not set RPE unless the rider gives it (RPE plus note triggers OpenAthlete's AI feedback).

## C. Patterns
1. Window 4 to 8 weeks; rides of 75 min and longer.
2. Logged intake: `get_messages` per activity, or the activity note. Read lines starting with "Eaten:" and "Drunk:", or the same labels in the rider's language (e.g. "Gegeten:", "Gedronken:").
3. Per ride: planned g/h (from the session), eaten g/h (from the Eaten line), and how it went: decoupling in the last hour (`get_activity_streams`, 60 s; no HR → no decoupling for that ride), RPE, note.
4. Report the number of rides with a log, eaten vs planned, and whether higher-carb rides ended better. No Eaten lines → report zero logs and no pattern. 5 rides or fewer → say it is an impression, not a pattern.
5. Give 1 or 2 proposals for "My rules"; save them after a yes, per *Keeping the rider's files current*, item 3.

## D. Multi-day
1. Periods and races from `get_athlete_context` and `get_calendar`.
2. Per day: duration and elevation (from the session or race), carbs per hour, products for the day, what goes in the pockets, what to buy or refill at a stop.
3. Per day also: breakfast 2–3 h before (carb-rich), recovery within 1 h after the ride (the "After the ride" product plus a meal), dinner. General advice, no diet.
4. Block total: the number of bars, gels and drink-mix portions to bring.

## What the rider gets
- A: a table per session: day | session | duration | target g/h | total g | what and when | fluid (total ml and every bottle). Then the current and the proposed description side by side, with the exact fuel text that will be saved. Ask for a yes.
- B: the Eaten line (and Drunk line if given), and the difference with the plan if there was one. Ask for a yes.
- C: the count of rides with a log, eaten vs planned, the link with how rides went, 1–2 rule proposals.
- D: a table per day, then the block totals. Ask for a yes before writing to sessions.

## Writes
All only after a yes (*Propose, then wait*):
- A, D: `update_session`, fuel part of the description only. Saved sessions reach the rider's device immediately; say so.
- B: first `get_messages` for the ride: an Eaten line already there → do not log twice, ask. Then `update_activity` with field `description` = the Eaten line (the field posts it as a message in the ride's thread, visible to a coach if the rider has one; *Changing the plan*, item 4).
- `fuel-products.md`: only per *Keeping the rider's files current*. A product tried once is not lasting; a carbs value the rider reads from the packaging is.

## Rules
- No medical or diet advice. Stomach problems → recommend a sports dietitian.
- Label every figure per *Numbers*.

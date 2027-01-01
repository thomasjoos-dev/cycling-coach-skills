---
name: cycling-coach-rider-profile
description: Makes the rider profile, a well laid out PDF of 5 to 11 pages with charts - the rider's goal, what type of rider they are, strong and weak sides, where they stand against earlier, their season, what they train and why, and the months ahead. Runs by itself after a full assessment or the intake, once the rider said yes to saving. Also use when the rider asks for the document itself, e.g. "Make my rider profile", "Give me that PDF again", "Put my assessment in a document", "Update my profile PDF". Not for a single question such as "Am I a climber?" (cycling-coach-athlete-assessment), and not for updating profile.md.
license: Apache-2.0
---

Read `rules.md` next to this file first: it holds the shared rules, and names in *italics* are its sections, or sections of this file.

# Rider profile

You choose the story and write the words; the script `scripts/rider_profile.py` works out the rider type and draws the pages. Nothing goes to OpenAthlete.

## Before you start
- **After a full assessment or the intake** in this chat: use its values. Do not ask for permission again.
- **The rider asks for it:** `profile.md` and an "Assessment" note of the last 92 days, with no break or illness after it → use those, and fetch what the pages need. Otherwise say that the picture is out of date and offer `cycling-coach-athlete-assessment` first; the rider wants it now anyway → make it, with the date of the values in it.
- A test was ridden that OpenAthlete does not hold yet → first steps 1 to 5 of *After an FTP test*, then the document with the new FTP. A test alone does not ask for a new assessment: the rest of the last one still counts.
- No `profile.md` → `cycling-coach-intake` first.
- Every figure comes from a tool result of this chat or from `profile.md`. A page without data is left out, never filled.

## Rider type
Used here and by the assessment. It compares the rider with themself: which type suits them best, not how strong they are.

1. Write a JSON file with one key, `power`:

   | Key | Value |
   |---|---|
   | `5s`, `1min`, `5min`, `20min`, `60min` | Best power in W over the last 12 months: per duration simply the highest from `get_records` for `CYCLING`, `GRAVEL_RIDE` and `VIRTUAL_RIDE`. An assessment of this chat → its 12 months. `60min` may be left out. A value that cannot be right → *Facts and self-check* |
   | `kg` | The weight from `get_athlete_context`, or else `profile.md` |
   | `sex` | `m` or `f`, from `get_athlete_context`, or else `profile.md` "Starting point". Not known → leave it out; the script then uses a middle value. Never guess it from a name |
   | `late_loss_pct`, `late_loss_rides` | Loss over 20 minutes after 3,000 kJ, and on how many rides, as the assessment works it out. Fewer than 3 rides, or "no clear loss" → leave both out |
   | `multi_day_loss_pct` | Loss in best 20 minutes from the first to the last full day of a trip of 3 days or more; a gain is negative. A first day with less than half the riding time of the others does not count: take the next one |

2. `python3 scripts/rider_profile.py types FILE.json` gives `fits_best`, and `missing`: what it had to take as average.
3. One type → name it. Two → name both. Three → name the first two and say the third is close. `all_rounder` → nothing stands out. The type as one word is not enough: add what it means on the road.
4. `profile.md` names another type (worked out by hand, or older) → the script's type goes in the document, and the new line is proposed for the profile. The same rider in other words ("strong, heavy rider with a sprint") may stay next to it.
5. A value is missing, or a longer duration is higher than a shorter one → the script refuses. Leave the type out and say which value is missing.
6. Never show scores, also not when asked for the chart: say that it is an estimate, and explain in words what counts for each type. Do not name a "weakest type": the model is not reliable for that. A weak side comes from the assessment, with its value.
7. **The rider decides whether it fits.** They say it does not → keep the chart as it is and put their view in the text, in their own words ("You see yourself more as a climber: long climbs are where you drop your friends"). Propose it for "In your own words" under "Rider type" in `profile.md`, per *Keeping the rider's files current*. Never change a value to get another type.

The limits and weights are our own estimates; only the effect of body mass comes from research. They are in the script, with the source.

## Pages
One message per page: the title says it, a chart or table shows it. In this order; a page whose data is missing is dropped.

| Page | Block kinds | Condition |
|---|---|---|
| Cover | | always |
| Goals: the main goal with its facts, why it matters, other goals | `timeline`, `goal` | a goal ahead |
| What kind of rider: three figures, the power curve | `tiles`, `curve` | power data |
| Strong and weak sides: the rider types, and the last 3 months against the best ever | `type_web` when the type was worked out, `power_web` with 5 or more durations; neither → a `table` of strengths and gaps with their values | an assessment. The lead, one sentence, names where there is most to gain, with its value; never "weak" on its own |
| Where you stand: then and now | `compare`, `bars` | a fair comparison: same duration and same source, or the same kind of test. Kinds of test differ → say so in the source line |
| Your season: hours per month, what happened | `columns`, `table` | always; cycling only, `get_training_volume` also counts other sports |
| What the goal asks: best 20 minutes per day for a multi-day goal; power per hour or per quarter of the race for a race | `columns` | measured on a ride like the goal |
| What you train: at most 4 points, most important first, each with what it should bring for each goal; then how the rider sees whether it works | `work`, `callout` | gaps from the assessment |
| The months ahead: periods | `timeline`, `table` | periods in OpenAthlete |
| Your weeks: planned hours per week, what each day holds | `columns`, `table` | sessions planned for 4 weeks or more |
| Fresh at the start: expected fitness, fatigue and form up to the goal | `form`, `table`, `callout` | see *Expected form* |

- The training points are the gaps of the assessment, with its values. The bar shows now against what the rider reached before or what the plan holds; or what the goal asks when you worked that out ("about 6 hours, estimated"). None of these → no bar, never a target you made up. What it should bring is an expectation: say so in the source line.
- Indoors and outdoors: one best value per duration, without splitting them in the text. Only where a comparison needs it (then against now, tests) do both sides come from the same source, named in the source line.
- No comparison with other riders.
- Health: leave illness, injury, medication and the rider's other medical details out. A gap in the season is "seven weeks without riding". This also holds for why a goal matters. Only when the rider asks to have it in: in their own words. Weight appears with the watts per kilo; a target weight only when it is one of their goals.

## Expected form
One point a week up to the goal: what the plan does with fitness, fatigue and form. Only when sessions are planned right up to the goal (a planned break is fine) and *Expected load* can be worked out. Planned up to an earlier goal → the chart ends there. Otherwise leave the page out and say why.

1. Put a part `form` in the data:
   - `done`: the last 8 completed days from `get_training_load` (`daily`), `[date, load, fitness, fatigue]`. Today counts only when it is over.
   - `loads`: per planned session and race `[date, load, low, high]`, per *Expected load*, items 1 to 5: its line in the session, otherwise worked out. Never OpenAthlete's `estimatedLoad` or its projection. A race without a power target: the load per hour over the rider's own latest 3 races of that kind together (fewer → those) × the hours expected; no such race → basis c with the threshold heart rate zone. Either way ± 25 %, and the source line calls it a rough estimate.
   - `goals`: `[date, name]`, the first race with priority A, and at most two other races before it. A goal over several days → its first day. Later goals stay out.
2. `python3 scripts/rider_profile.py form DATA.json` does the check of *Expected load*, item 6, and refuses when it fails: then the whole page stays out, and you say why. Otherwise it gives fitness, fatigue, form and its range on the morning of each goal, and the days with the highest fitness and the lowest form. Take the figures of the page from there.
3. The table holds now (`first` in the output), each goal, and the day with the lowest form when it falls between two points of the chart; the text then says so. With the range, and "−" as minus sign. The range only covers how hard the sessions turn out, and near a goal low and high loads partly cancel out: both ends the same → write "about +6".
4. The text says what the line really does: where the rider builds, where it stays level, where they freshen up. The source line says it is an expectation, from which day. The callout explains the three words in everyday language, and that rounding can make form differ by 1 from the sum. Low form after a planned heavy block or a race is normal: say so.
5. Form on the main goal lower than *Before cutting a session* asks for → say it in the chat and offer `cycling-coach-season-plan`. This skill changes no plan.

## Words
- The rider's language (*Tone*), addressed as "you", informal. Titles of 2 to 5 words that say what is true of this rider: "You come from higher", not "Current status".
- No small heading above a title, on any page: no page label, no "Chart 3", nothing in small capitals. So a title has to be clear on its own ("Two points to train", not "Two points"), and a goal block says what it is in its title ("Main goal: …", "Why it matters: …").
- Plain and short: one idea per sentence, 1 to 3 sentences with a chart. A term such as FTP is explained the first time, in half a sentence.
- Concrete figures instead of praise. No slogans, no "not only … but also", no dashes as punctuation, no rows of three for the sound of it.
- Honest: an estimate is called one in the text, with its margin when there is one. "This shows what you rode, not what you could do" where efforts were not all-out. A cause is a fact only when the rider said so; otherwise "probably".
- The training method is not explained (*Training mix*).

## Make it
1. Copy the form of `scripts/example.json`: it holds every kind of block. Numbers as numbers (`1173`, `2.5`), not as text, so the script writes them the way the language does. Inside text, write them that way yourself. English and Dutch have built-in labels; for another language add `labels`, built like `LABELS['en']` in the script.
2. `python3 scripts/rider_profile.py build DATA.json "OUT.pdf"`. Keep the data file in a temporary folder, and delete it once the rider is happy with the document: it holds health data.
   - `FIX …` → shorten the text or move a block, and build again until none is left.
   - `No Chrome, Edge or Chromium here` → it wrote a web page instead. Give the rider that file and say: open it, print, save as PDF, with background graphics on. The layout was not checked then: say so. Do not install anything without asking.
   - No Python → say so; the assessment in the chat stands on its own.
3. **Check every figure** in the document against its source: value, date, unit, label (*Facts and self-check*). Also the sums behind differences and percentages, and that titles say what the chart shows.
4. Look at every page when you can turn the PDF into images: nothing overlaps, no page is less than a third full. Otherwise join it with another.

## Give it
- Claude Code: save it in the working folder as "Rider profile [name] [date].pdf", in the rider's language. A file with that name → add a number, never overwrite. claude.ai: as a download.
- From the intake: one line in its closing, plus one on printing when it became a web page. Otherwise in at most 6 lines: that it is there, what it says in one sentence, what was left out and why, which figures are estimates, and the question whether the rider recognises themself. A correction → change the text and build again.
- It holds health data: say once that it is theirs to keep private. Never send or publish it on your own.

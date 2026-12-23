---
name: cycling-coach-intake
description: Takes a rider from a fresh install to a first season plan in one guided conversation - checks that OpenAthlete is connected and which data reaches it, asks only what the data cannot tell, writes the rider's profile and fuel files, then runs the baseline assessment and proposes a first season plan. Use when a rider starts out, sets a new goal or wants their setup checked, e.g. "Help me get started", "Set up my coach", "I have a new goal for next season", "Check my setup", "Continue my intake". Also use right after the skills are installed, when the rider asks what this coach can do or how to start, and for any first coaching request when no profile.md exists yet. Writes only after the rider says yes.
license: Apache-2.0
---

Read `rules.md` next to this file first: it holds the shared rules, and names in *italics* are its sections.

Guide a rider from a fresh install to a profile, a goal and a first season plan in OpenAthlete. There are two yes moments: the profile files first, the season plan second. Each yes covers only what was shown just before it.

## Before you start
- Look for `profile.md` and `fuel-products.md` in the project files (claude.ai) or the working folder (Claude Code). The empty versions are `profile-template.md` and `fuel-products-template.md` next to this file; the coach instruction for the project is `project-instructions.md`.
- Also read what OpenAthlete already holds (`get_athlete_context`, and `get_calendar` from today to the A-race): an A-race, periods, planned sessions, notes. A rider may have planned before. What exists is the starting point: confirm it with the rider instead of asking again, and never create it a second time.
- Answer in the language the rider writes in until the profile says otherwise.
- Then pick where to start:

| What you find | Start at |
|---|---|
| No profile, or still the template | Phase 1 |
| "Check my setup" | Phase 1 only; no profile yet → end by offering the intake |
| Profile filled, but no note named "Assessment" in OpenAthlete (`get_calendar`, last 92 days, `types: ["note"]`) | Phase 4 ("continue my intake") |
| Profile filled and an "Assessment" note exists, rider names a new goal | Phase 2, goal questions only, then phases 4 and 5 |

## Phase 1: Setup check
Run the checks in order. Report one table: check | status | what to do. A blocking item stops the intake until the rider has fixed it; then run the checks again.

1. **OpenAthlete connector** (blocking). Call `get_athlete_context`. Fails or the tool is missing → give the steps for the rider's environment only (you usually know whether this is claude.ai or Claude Code; otherwise ask):
   - No account yet: create one at openathlete.org (free).
   - claude.ai: Customize → Connectors → "+" → Add custom connector. Name: OpenAthlete. URL: `https://api.openathlete.org/mcp`. Sign in on the OpenAthlete page and allow read and write. A free Claude plan allows one custom connector.
   - Claude Code: `claude mcp add --transport http openathlete https://api.openathlete.org/mcp`, then `/mcp` to sign in.
   - New account → the next step is connecting the device at openathlete.org/connect (check 3), so the rider does it in one go.
   - The rider uses WHOOP on a free Claude plan → say now that its connector would be a second one, which needs a paid plan (check 6).
2. **Write access** (blocking for phase 5). `get_athlete_context` reports it (`access.canWrite`). False → reconnect and allow writing.
3. **New rides arrive.** `get_activities` over the last 14 days; report which sources are connected (`get_athlete_context`) and where the recent rides came from. None → ask whether the rider has been riding. If so, ask which device or app records the rides, and point to openathlete.org/connect:
   - Garmin, COROS, Suunto: rides come in, planned workouts go out to the device.
   - Polar, Apple Watch: rides come in; planned workouts are not sent.
   - Strava: rides come in; no workouts out.
   - Wahoo, Zwift: not supported directly. Route them through Strava, or upload FIT files.
4. **History.** `get_training_volume` by year. Less than 2 years of data → offer once to bring older rides in (the assessment compares years); less than 3 months → recommend it. One way in, inside OpenAthlete: connect Strava (brings the full history), import from TrainingPeaks, or upload FIT, GPX or TCX files (up to 20 MB each). Garmin alone brings 30 days. Not blocking: the assessment says how far back it can look.
5. **FTP and zones** from `get_athlete_context`. Missing → ask in phase 2; without a value the plan starts with a test. Sessions are worked out on power with heart rate as a check (*Workout targets*), so also check that there are heart rate zones for cycling; missing → say so.
6. **Recovery.** `get_metrics` `HRV_LAST_NIGHT_AVG` and `SLEEP_DURATION` over the last 14 days. None → by tracker:
   - Garmin: turn on "Import metrics" in OpenAthlete's Garmin connection.
   - COROS, Suunto, Polar, Apple Watch: sleep and HRV come with the connection.
   - WHOOP: a WHOOP connector in Claude plus `cycling-coach-whoop-sync`. There is no official WHOOP connector: the rider picks one they trust. A second custom connector needs a paid Claude plan. Once a first sync works, offer to let it run every day: `cycling-coach-whoop-sync`, *Run it every day*.
   - No tracker: fine. The skills then work without recovery signals and say so.

Never ask for a password, token or code in the chat. Recommend only OpenAthlete's own connector; for any other connector, say it is third-party and the rider decides.

## Phase 2: Conversation
1. Show what the data already says, in at most 6 lines: hours per week over the last 12 months, number of rides, FTP and its date, weight and its date, best 20 min (`get_records`), planned races, recovery source.
2. Ask only what is missing, 2 to 3 questions at a time, in this order:
   - **Goals:** each event, training camp or target of the season, with its date, distance, elevation and number of days; which one comes first; what counts most; why it matters.
   - **Time:** hours per week that are realistic, fixed days, indoor or outdoor, rest days.
   - **Equipment:** head unit or watch, power meter outdoors (on which bikes), trainer and whether it measures power.
   - **Background:** training that worked before, injuries, health issues or breaks that still matter, earlier tests or lab values.
   - **Fuel:** products used on the bike with carbs per unit, bottle sizes and cage count, anything the stomach does not tolerate.
   - **Preferences:** the language to answer in, and anything else the coach should know.
3. "I don't know" is a fine answer: the line stays empty after its colon (drop the [brackets]). Never fill a gap with a guess.
4. Health: no diagnosis or medical advice. Write down what the rider says; if it matters for training, suggest checking with a doctor.

## Phase 3: Profile files (yes 1)
1. Fill `profile.md` and `fuel-products.md` with the headings of the two templates, unchanged and in the same order, so the other skills find each section. Values from data name their source and date. Put the rider's language and other wishes under "Preferences".
2. Show both files in full and ask for a yes.
3. After yes:
   - claude.ai: create both as files the rider can download (with the file tools when available, otherwise as two code blocks to copy), and tell the rider to add them to the project files, replacing any older version. Then give the text below the line in `project-instructions.md` as one code block, to paste into the project's Instructions field: it lets the coach answer loose questions with the same rules.
   - Claude Code: write them in the working folder, plus the text below the line in `project-instructions.md` as `CLAUDE.md`. An existing file → ask before overwriting.
4. The chat is already long → suggest a new chat in the same project with "Continue my intake": phase 4 starts from the saved profile.

## Phase 4: Baseline (no write)
Follow `cycling-coach-athlete-assessment` with the new profile and goal. Show the rider only a summary of at most 6 lines: what kind of rider, the gap to the goal, what worked before, what data is missing, which tests are needed. Offer the full report, then go on whether or not the rider wants it. The "Assessment" note and the assessment's text for `profile.md` ("Durability", "Risks for the goal") wait for yes 2.

## Phase 5: First season plan (yes 2)
1. No A-race and no periods yet → follow `cycling-coach-season-plan`, mode D (set up): the main goal as A-race, the other goals next to it, periods up to each goal, lighter weeks and tests. Then mode B (fill a period) for the first 2 to 4 weeks only.
2. A season already in OpenAthlete → follow mode A (track) against the goal and the rider's answers, and propose only changes. Existing race, periods and sessions are never created again.
3. Goal facts already in `profile.md` count as given: mode D confirms them and asks only what is still missing (other races, trips without a bike). Session names and descriptions in the rider's language.
4. Later weeks come from `cycling-coach-week-plan` as the season runs.
5. Show one proposal: the goals, the period table, the sessions of the first weeks (new or changed), the "Assessment" note, the profile additions from phase 4, and new text for "Season" and "Tests this season" in `profile.md`. Say that saved sessions reach the rider's device.
6. After yes: write in this order, each as its skill describes it, skipping what already exists: race, periods, sessions, assessment note; then add the profile text to `profile.md` (Claude Code) or give the updated file (claude.ai). Then `get_calendar` and `get_training_load` to check what was saved, and report it.

## Close
Three lines at most: what now stands in OpenAthlete; what the rider does next (ride, log feel and RPE after each ride, a weekly review on Sunday, a week plan when the next weeks need filling); where the profile files are.

## Rules
- Two yes moments. Nothing goes to OpenAthlete before yes 2; no file is saved before yes 1.
- The assessment and season-plan skills not installed → say which one is missing and stop after phase 3.
- Label every figure per *Numbers*; follow *Facts and self-check*.

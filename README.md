# cycling-coach-skills

Eleven Claude skills for a cyclist who coaches themself on [OpenAthlete](https://openathlete.org). Claude does the reading, the sums and the first draft. Every decision about your training stays yours: the skills propose, and they write to your calendar only after you say yes. Two values go into OpenAthlete on their own, and you always hear about it: your FTP after a test you rode in full, and your WHOOP data if you set up that sync.

## The skills

| Skill | What it does | Writes to OpenAthlete |
|---|---|---|
| `cycling-coach-intake` | Start here. Checks your connections, asks what the data cannot tell, writes your profile files, then runs the baseline and proposes a first season plan | Your goal, periods and first sessions, after two yeses |
| `cycling-coach-ask` | Answers loose questions with your data: ride hard today?, what does a number mean, how much did I ride, what now when ill | Nothing |
| `cycling-coach-season-plan` | Sets up a season toward one or more goals, checks whether the build-up is on schedule and the goal still feasible, fills a period with key sessions, re-plans when you are ill or a goal moves | Races, periods and sessions, after your yes |
| `cycling-coach-week-plan` | Builds or reworks one week inside the current period, from load and recovery | Sessions, after your yes |
| `cycling-coach-fuel-plan` | Turns planned rides into an eat-and-drink schedule from your own products, logs what you ate, plans multi-day blocks | Fuel text on a session or ride, after your yes |
| `cycling-coach-session-review` | Judges one finished ride against what it was meant to train | Nothing, except your new FTP after a test |
| `cycling-coach-training-review` | Compares a recent stretch with the stretch before: adherence, intensity, load, recovery. Over a month or block also: is the goal still feasible? | A review note and any session changes, after your yes |
| `cycling-coach-race-debrief` | Looks back on a race or multi-day trip, day by day | One note, after your yes |
| `cycling-coach-athlete-assessment` | A baseline picture: what kind of rider you are, what stands between you and your goal, what weekly load you can start on, how far the data can be trusted | One note, after your yes |
| `cycling-coach-rider-profile` | Turns the assessment into a document you can read and keep: a PDF with charts of your goal, your type of rider, where you stand and what you train. Made on its own after a full assessment | Nothing |
| `cycling-coach-whoop-sync` | Copies nightly recovery and sleep from WHOOP into OpenAthlete as metrics, every day on its own once you schedule it | Metrics, without asking (that is its job) |

## How it fits together

Two places, each with its own job:

- **OpenAthlete is the record.** Your rides, plan, zones, load and recovery live there. Whatever device you use, the skills read its data from OpenAthlete.
- **Claude is the assistant.** The skills hold the working method, `profile.md` and `fuel-products.md` hold what is personal to you, and the OpenAthlete connector lets Claude read and write. A new chat starts empty, so anything worth keeping is saved in OpenAthlete or in your files. Tell the coach something lasting, such as a new training day or a race that moved, and it proposes the new line for your profile.
- **Your goals have a history.** OpenAthlete holds the race and the plan; your profile holds why the goal matters, and afterwards how you built up to it and how it went.

Most skills follow the same loop: read from OpenAthlete, propose in the chat, wait for your yes, write back.

| When | Skill |
|---|---|
| Once, at the start or with a new goal | `cycling-coach-intake` |
| At season start and each quarter | `cycling-coach-athlete-assessment` (with `cycling-coach-rider-profile` after it), `cycling-coach-season-plan` |
| Every week | `cycling-coach-training-review`, then `cycling-coach-week-plan` |
| Before a ride | `cycling-coach-fuel-plan` |
| After a ride | `cycling-coach-session-review` |
| After a race or multi-day trip | `cycling-coach-race-debrief` |
| Any time, for a loose question | `cycling-coach-ask` |
| Every morning, only with a WHOOP band | `cycling-coach-whoop-sync` |

## How sessions are built

- **On power.** Every step has a target in % of your FTP, indoors and outdoors, so targets move along when your FTP changes. After an FTP test the coach puts the new value in OpenAthlete and tells you; say so and it goes back. All-out tests are the exception: those you ride on feel.
- **A start that fits you.** Where a plan begins comes from what you ride now, what you are used to over a year, and the most you have handled well. The coach works out the load of each week itself and says why.
- **Load from your own rides.** What a session will cost is worked out from how your heart rate answers to power in your recent rides, not from a general guess. A lab report or old FTP tests help: add them in the intake.
- **With heart rate as a check.** The description of each session gives the heart rate zone in bpm per part of the ride, from your cycling zones in OpenAthlete, and says what to do when it does not match.
- **No power meter?** Then heart rate becomes the target.
- **The mix fits your goal.** Most riding is easy. The season plan decides how much tempo and how many harder intervals come on top, from your goal and how far away it is: more steady climbing tempo for a gran fondo, more short, hard work before a criterium. The training review shows whether you rode it that way. Want to know why? Just ask.
- **Hard days in a row only on purpose.** An ordinary week never has two hard days in a row. Preparing for a stage event or a training camp, the season plan can hold a multi-day block, sized to your level, with two rest days before and after it. A long one-day goal gets long single rides instead.

## For AI assistants

If you are Claude (or another assistant) helping someone install this:
1. Install the skills: the plugin in Claude Code, or the zips from the latest release in claude.ai.
2. Check that the OpenAthlete connector works (`get_athlete_context`). If not, give the steps below; never ask for a password or token in the chat.
3. Run `cycling-coach-intake`. It does the rest: checks the connections, asks the rider what the data cannot tell, writes `profile.md` and `fuel-products.md`, runs the baseline and proposes a first season plan. Do not ask the rider to fill in the templates by hand.

## What you need

- A free [OpenAthlete](https://openathlete.org) account. It is where everything lives: your rides, plan, zones, load and recovery. Connect your device or Strava there so new rides arrive on their own.
- Claude: [claude.ai](https://claude.ai) (with code execution turned on, which skills need) or [Claude Code](https://claude.com/claude-code).
- For the rider profile as a PDF: Python 3 and Chrome, Edge or Chromium where Claude runs. Without a browser you get a web page that you save as a PDF yourself.
- Optional: a WHOOP connector of your choice, for `cycling-coach-whoop-sync`. WHOOP does not publish one itself. A free Claude plan allows one custom connector, so OpenAthlete plus WHOOP needs a paid plan. The other skills work without WHOOP.

You do not fill in any files by hand. The intake asks what your data cannot tell and writes your `profile.md` and `fuel-products.md` for you. The empty versions are in `templates/` if you want to see them.

## Setup in claude.ai

1. Download the skill zips from the [latest release](https://github.com/thomasjoos-dev/cycling-coach-skills/releases/latest) and upload each one in Settings, under Skills.
2. Add the OpenAthlete connector: Customize → Connectors → Add custom connector, URL `https://api.openathlete.org/mcp`. Sign in on the OpenAthlete page and allow reading and writing.
3. Create a project, start a chat in it and say "Help me get started".

The intake checks your connections, asks about your goal and your week, and gives you your profile files plus a short coach instruction: add the files to the project and paste the instruction into the project's Instructions field, so you can also just chat with your coach. Then it runs a baseline assessment and proposes a first season plan. The intake writes nothing without your yes.

## WHOOP every day

With a WHOOP band you let `cycling-coach-whoop-sync` run by itself, so last night's recovery is in OpenAthlete each morning. You need a paid Claude plan, the skill installed, and OpenAthlete and WHOOP both added as connectors in claude.ai (Customize → Connectors).

1. Say "Sync my WHOOP data" once in a chat and check in OpenAthlete that your nights are there.
2. In the Claude app or claude.ai, open **Scheduled** in the left sidebar, choose New task and set it up manually. In Claude Code, use `/schedule`.
3. Choose daily, at a time when WHOOP has normally processed your night, for example 10:00. Add no folder and do not limit it to your computer: then it runs in the cloud, also with your computer off.
4. Paste this instruction:

```text
Run the cycling-coach-whoop-sync skill: read its rules.md first and follow its steps exactly.
Write only with log_metrics in OpenAthlete, and only the metric types the skill lists. Change nothing else and send no messages.
Skill missing, or WHOOP or OpenAthlete gives an error: write nothing and tell me what went wrong.
Last night not processed by WHOOP yet: leave it out, tomorrow's run fills it in.
No interpretation and no training advice. End with one sentence: which nights were added or changed, or that nothing was new.
```

5. A scheduled run cannot wait for your click. If the WHOOP read tools or OpenAthlete `log_metrics` are set to "Always ask", the run can stop there. You decide whether to allow them; the sync needs nothing else.
6. Run it once by hand from the task's page and check last night in OpenAthlete.

The sync only copies figures and does not warn you. Ask "Can I go hard today?" or plan your week to have them judged. A server you added only with `claude mcp add` is not available in a cloud run.

## Setup in Claude Code

```bash
claude plugin marketplace add thomasjoos-dev/cycling-coach-skills
```

```bash
claude plugin install cycling-coach@cycling-coach-skills
```

```bash
claude mcp add --transport http openathlete https://api.openathlete.org/mcp
```

Then make an empty working folder, start Claude Code there, run `/mcp` to sign in to OpenAthlete, and say "Help me get started". The intake saves your profile files and a `CLAUDE.md` with the coach instruction in that folder.

## Your data

The skills are text files, plus one script that draws your rider profile on your own computer or in Claude's workspace. They collect nothing and send nothing. Your data moves only between the services you connect yourself:

- **OpenAthlete** holds your plan, rides and metrics.
- **Your WHOOP connector**, if you use one, reads your recovery and sleep.
- **Claude** (Anthropic) reads what the skills fetch, during your chat.

Heart rate, HRV, sleep, weight and test results are health data. Keep your filled-in files and your rider profile private: not in a public fork, not in a shared folder. The `.gitignore` here ignores `private/` and `*.local.md` in case you work inside a clone.

## Not medical advice

These skills give training and fuelling suggestions based on your own data. They are not medical advice and they are no substitute for a doctor, a dietitian or a qualified coach. You train at your own risk. When you are ill, injured or unsure, ask a professional.

## Where this comes from

Written by a self-coached cyclist for their own training on OpenAthlete, then generalised for other riders. The working method is partly inspired by public coaching tools; the text and rules in this repository are written from scratch.

This project is independent. It is not affiliated with or endorsed by OpenAthlete, WHOOP or Anthropic; their names are used only to say what the skills work with.

## Testing and reviewing

This is an early version, open for testing and review. So far one rider has tested it, on their own data.

Known limits:
- **Cycling only.** The skills have no rules for running or other sports. If you also run, check how a plan or review treats those sessions before you say yes: they may be ignored or counted as rides.
- The rider type is an estimate: its limits are our own, checked on invented riders and two real ones. Tell the coach when it does not fit you.
- Most tests were dry runs. Writing to OpenAthlete is less tested, so read each proposal before you approve it.
- Season planning has rough edges: a multi-day race is stored as one date, and the limit on weekly growth can clash with the target hours of a period.

Good places to start:
1. Run the intake from an empty folder or project: "Help me get started".
2. Ask for a week plan and a review of a recent ride, and check the figures against OpenAthlete.
3. Read `rules.md`: every skill follows it, so a wrong rule there counts eleven times.

Found something? Open an [issue](https://github.com/thomasjoos-dev/cycling-coach-skills/issues/new/choose) with what you asked, what the skill answered and what you expected. Issues are public: leave out your filled-in profile and your health data. Pull requests are welcome; edit `rules.md` and `templates/` at the top level, then run `./build.sh`, because the copies inside `skills/` are generated.

## License

[Apache-2.0](LICENSE). See [NOTICE](NOTICE).

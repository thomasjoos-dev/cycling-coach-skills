# cycling-coach-skills

Ten Claude skills for a cyclist who coaches themself on [OpenAthlete](https://openathlete.org). Claude does the reading, the sums and the first draft. Every decision about your training stays yours: the skills propose, and they write to your calendar only after you say yes.

## The skills

| Skill | What it does | Writes to OpenAthlete |
|---|---|---|
| `cycling-coach-intake` | Start here. Checks your connections, asks what the data cannot tell, writes your profile files, then runs the baseline and proposes a first season plan | Your goal, periods and first sessions, after two yeses |
| `cycling-coach-ask` | Answers loose questions with your data: ride hard today?, what does a number mean, how much did I ride, what now when ill | Nothing |
| `cycling-coach-season-plan` | Sets up a season toward a goal, checks whether the build-up is on schedule, fills a period with key sessions | Periods and sessions, after your yes |
| `cycling-coach-week-plan` | Builds or reworks one week inside the current period, from load and recovery | Sessions, after your yes |
| `cycling-coach-fuel-plan` | Turns planned rides into an eat-and-drink schedule from your own products, logs what you ate, plans multi-day blocks | Fuel text on a session or ride, after your yes |
| `cycling-coach-session-review` | Judges one finished ride against what it was meant to train | Nothing |
| `cycling-coach-training-review` | Compares a recent stretch with the stretch before: adherence, intensity, load, recovery | A review note and any session changes, after your yes |
| `cycling-coach-race-debrief` | Looks back on a race or multi-day trip, day by day | One note, after your yes |
| `cycling-coach-athlete-assessment` | A baseline picture: what kind of rider you are, what stands between you and your goal, how far the data can be trusted | One note, after your yes |
| `cycling-coach-whoop-sync` | Copies nightly recovery and sleep from WHOOP into OpenAthlete as metrics | Metrics, without asking (that is its job) |

## How it fits together

Two places, each with its own job:

- **OpenAthlete is the record.** Your rides, plan, zones, load and recovery live there. Whatever device you use, the skills read its data from OpenAthlete.
- **Claude is the assistant.** The skills hold the working method, `profile.md` and `fuel-products.md` hold what is personal to you, and the OpenAthlete connector lets Claude read and write. A new chat starts empty, so anything worth keeping is saved in OpenAthlete or in your files.

Most skills follow the same loop: read from OpenAthlete, propose in the chat, wait for your yes, write back.

| When | Skill |
|---|---|
| Once, at the start or with a new goal | `cycling-coach-intake` |
| At season start and each quarter | `cycling-coach-athlete-assessment`, `cycling-coach-season-plan` |
| Every week | `cycling-coach-training-review`, then `cycling-coach-week-plan` |
| Before a ride | `cycling-coach-fuel-plan` |
| After a ride | `cycling-coach-session-review` |
| After a race or multi-day trip | `cycling-coach-race-debrief` |
| Any time, for a loose question | `cycling-coach-ask` |
| Every morning, only with a WHOOP band | `cycling-coach-whoop-sync` |

## For AI assistants

If you are Claude (or another assistant) helping someone install this:
1. Install the skills: the plugin in Claude Code, or the zips from the latest release in claude.ai.
2. Check that the OpenAthlete connector works (`get_athlete_context`). If not, give the steps below; never ask for a password or token in the chat.
3. Run `cycling-coach-intake`. It does the rest: checks the connections, asks the rider what the data cannot tell, writes `profile.md` and `fuel-products.md`, runs the baseline and proposes a first season plan. Do not ask the rider to fill in the templates by hand.

## What you need

- A free [OpenAthlete](https://openathlete.org) account. It is where everything lives: your rides, plan, zones, load and recovery. Connect your device or Strava there so new rides arrive on their own.
- Claude: [claude.ai](https://claude.ai) (with code execution turned on, which skills need) or [Claude Code](https://claude.com/claude-code).
- Optional: a WHOOP connector of your choice, for `cycling-coach-whoop-sync`. WHOOP does not publish one itself. A free Claude plan allows one custom connector, so OpenAthlete plus WHOOP needs a paid plan. The other skills work without WHOOP.

You do not fill in any files by hand. The intake asks what your data cannot tell and writes your `profile.md` and `fuel-products.md` for you. The empty versions are in `templates/` if you want to see them.

## Setup in claude.ai

1. Download the skill zips from the [latest release](https://github.com/thomasjoos-dev/cycling-coach-skills/releases/latest) and upload each one in Settings, under Skills.
2. Add the OpenAthlete connector: Customize → Connectors → Add custom connector, URL `https://api.openathlete.org/mcp`. Sign in on the OpenAthlete page and allow reading and writing.
3. Create a project, start a chat in it and say "Help me get started".

The intake checks your connections, asks about your goal and your week, and gives you your profile files plus a short coach instruction: add the files to the project and paste the instruction into the project's Instructions field, so you can also just chat with your coach. Then it runs a baseline assessment and proposes a first season plan. It writes nothing without your yes.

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

The skills are text files: they collect and store nothing. Your data moves only between the services you connect yourself:

- **OpenAthlete** holds your plan, rides and metrics.
- **Your WHOOP connector**, if you use one, reads your recovery and sleep.
- **Claude** (Anthropic) reads what the skills fetch, during your chat.

Heart rate, HRV, sleep, weight and test results are health data. Keep your filled-in files private: not in a public fork, not in a shared folder. The `.gitignore` here ignores `private/` and `*.local.md` in case you work inside a clone.

## Not medical advice

These skills give training and fuelling suggestions based on your own data. They are not medical advice and they are no substitute for a doctor, a dietitian or a qualified coach. You train at your own risk. When you are ill, injured or unsure, ask a professional.

## Where this comes from

Written by a self-coached cyclist for their own training on OpenAthlete, then generalised for other riders. The working method is partly inspired by public coaching tools; the text and rules in this repository are written from scratch.

This project is independent. It is not affiliated with or endorsed by OpenAthlete, WHOOP or Anthropic; their names are used only to say what the skills work with.

## Testing and reviewing

This is an early version, open for testing and review. So far one rider has tested it, on their own data.

Known limits:
- **Cycling only.** The skills have no rules for running or other sports. If you also run, check how a plan or review treats those sessions before you say yes: they may be ignored or counted as rides.
- Most tests were dry runs. Writing to OpenAthlete is less tested, so read each proposal before you approve it.
- Season planning has rough edges: a multi-day race is stored as one date, and the 10 % weekly growth limit can clash with the target hours of a period.

Good places to start:
1. Run the intake from an empty folder or project: "Help me get started".
2. Ask for a week plan and a review of a recent ride, and check the figures against OpenAthlete.
3. Read `rules.md`: every skill follows it, so a wrong rule there counts ten times.

Found something? Open an [issue](https://github.com/thomasjoos-dev/cycling-coach-skills/issues/new/choose) with what you asked, what the skill answered and what you expected. Issues are public: leave out your filled-in profile and your health data. Pull requests are welcome; edit `rules.md` and `templates/` at the top level, then run `./build.sh`, because the copies inside `skills/` are generated.

## License

[Apache-2.0](LICENSE). See [NOTICE](NOTICE).

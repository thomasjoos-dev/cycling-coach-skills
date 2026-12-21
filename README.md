# cycling-coach-skills

Eight Claude skills for a cyclist who coaches themself on [OpenAthlete](https://openathlete.org). Claude does the reading, the sums and the first draft. Every decision about your training stays yours: the skills propose, and they write to your calendar only after you say yes.

## The skills

| Skill | What it does | Writes to OpenAthlete |
|---|---|---|
| `cycling-coach-season-plan` | Sets up a season toward a goal, checks whether the build-up is on schedule, fills a period with key sessions | Periods and sessions, after your yes |
| `cycling-coach-week-plan` | Builds or reworks one week inside the current period, from load and recovery | Sessions, after your yes |
| `cycling-coach-fuel-plan` | Turns planned rides into an eat-and-drink schedule from your own products, logs what you ate, plans multi-day blocks | Fuel text on a session or ride, after your yes |
| `cycling-coach-session-review` | Judges one finished ride against what it was meant to train | Nothing |
| `cycling-coach-training-review` | Compares a recent stretch with the stretch before: adherence, intensity, load, recovery | A review note and any session changes, after your yes |
| `cycling-coach-race-debrief` | Looks back on a race or multi-day trip, day by day | One note, after your yes |
| `cycling-coach-athlete-assessment` | A baseline picture: what kind of rider you are, what stands between you and your goal, how far the data can be trusted | One note, after your yes |
| `cycling-coach-whoop-sync` | Copies nightly recovery and sleep from WHOOP into OpenAthlete as metrics | Metrics, without asking (that is its job) |

## What you need

- An [OpenAthlete](https://openathlete.org) account with your rides in it, and its connector added to Claude. You connect your own account; this repository holds no keys or tokens.
- Claude: a project in [claude.ai](https://claude.ai), or [Claude Code](https://claude.com/claude-code).
- Optional: a WHOOP connector of your choice, for `cycling-coach-whoop-sync`. WHOOP does not publish one itself; any connector that can read recovery and sleep works. The other seven skills work without WHOOP.
- Your three files, filled in from the templates in `templates/`:
  - `instructions.md`: shared rules for all skills (when to ease off, how numbers are reported, how plans change).
  - `profile.md`: your goal, zones, recovery limits, time per week, equipment, test history.
  - `fuel-products.md`: what you eat and drink on the bike, and your bottles.

Leave a heading empty rather than guessing. The skills say what is missing instead of inventing it.

## Setup in claude.ai

1. Create a project.
2. Paste everything below the line in your filled `instructions.md` into the project's Instructions field.
3. Upload your filled `profile.md` and `fuel-products.md` as project files.
4. Download the skill zips from the [latest release](https://github.com/thomasjoos-dev/cycling-coach-skills/releases/latest) and upload each one in Settings, under Skills.
5. Add the OpenAthlete connector, and a WHOOP connector if you use one.
6. Start a chat in the project and ask, for example, "Review my week".

## Setup in Claude Code

```bash
claude plugin marketplace add thomasjoos-dev/cycling-coach-skills
```

```bash
claude plugin install cycling-coach@cycling-coach-skills
```

Then make a working folder outside this repository, save your filled `instructions.md` there as `CLAUDE.md`, and put `profile.md` and `fuel-products.md` next to it. Add the OpenAthlete MCP server (and a WHOOP one if you use it), and start Claude Code in that folder.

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

## Feedback

Found a skill that gets a number wrong, or a rule that does not fit your riding? Open an [issue](https://github.com/thomasjoos-dev/cycling-coach-skills/issues) with what you asked, what the skill answered and what you expected.

## License

[Apache-2.0](LICENSE). See [NOTICE](NOTICE).

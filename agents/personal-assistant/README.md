# Personal assistant

A personal assistant for Hermes Agent. It plans your day from your task file, keeps your projects and ideas in your Obsidian vault, tracks spending from your exports, and keeps a queue of things to read. It never moves money or sends a message without your approval.

## What is in the package

| Skill | What it does | Status |
|---|---|---|
| `daily-loop` | Evening check-in (22:00), morning plan (06:00), overdue tasks brought back, realistic scheduling, Context note | Tested on your task file |
| `voice-transcription` | Telegram voice notes to text, English and Persian, audio kept for 7 days | Tested locally; live API not tested |
| `approval-gate` | Queue for payments, transfers, and messages. Nothing runs until you approve | Tested |
| `finance` | CSV import, categories, budgets, bill reminders. Account and card numbers never stored | Tested; needs your bank or app column names |
| `investments` | Allocation, drift, and rebalancing arithmetic. No buy or sell advice | Tested |
| `knowledge-vault` | Project notes, logs, next steps, ideas, idea resurfacing, search | Tested |
| `reading-queue` | Links and PDFs, sent to the second-brain pipeline if configured, otherwise queued | Tested; pipeline not connected yet |
| `work-meetings` | Meeting prep and follow-ups from pasted notes. No calendar or email access | Instructions and template |
| `personal-admin` | Errands, recurring chores, renewals, reminders | Instructions; reminders depend on the morning prompt |

Each skill has its own `config.yaml`, its own `scripts/`, and its own `tests/`. `SOUL.md` holds the assistant's rules. `USER.md.template` is the profile Hermes reads.

## Install

1. Copy `skills/*` into your Hermes skills folder (`~/.hermes/skills/`).
2. Copy `USER.md.template` to `~/.hermes/memories/USER.md` and fill in the top section. Leave the daily-loop block markers in place.
3. Place `SOUL.md` where your Hermes install reads its persona file. The Hermes docs name SOUL.md as the persona file but do not give its exact path, so check your install before copying.
4. In each skill folder, `pip install -r requirements.txt` where one exists (daily-loop, voice-transcription).
5. Edit each skill's `config.yaml`: paths, column names, budgets, bills, categories, and the pipeline command.
6. Run `./run_all_tests.sh`. Every skill should pass.
7. Create two cron jobs with Hermes's `cronjob` tool:
   - `daily-checkin` at 22:00, prompt: "Run the evening check-in with the daily-loop skill. Ask what I finished, what I did not finish and why, anything new, and my energy from 1 to 5."
   - `daily-plan` at 06:00, prompt: "Run `python scripts/loop.py plan` in the daily-loop skill and send me the output. Then check Admin/Renewals.md and Admin/Recurring.md in my vault and remind me of anything due within 14 days. Ask me to approve the plan or swap items."

## Connecting to your own systems

- **Task bot (Telegram, JSON file).** Set `tasks.format: areas` and `tasks.file` in `daily-loop/config.yaml`. The bot and the agent share the file through `tasks_store.py`, which locks it. The bot must use the same locking, or the two can overwrite each other.
- **Expense app (Android).** The agent can read a CSV exported from the app. Export a CSV, check its column names, and set them in `finance/config.yaml`. If the app can sync to a folder on this machine, point `finance import` at that folder. I have not seen the app's export format yet, so the column names are still a guess.
- **Second-brain pipeline.** Set `reading-queue/config.yaml` `pipeline.command` to the command that takes `--url` or `--file`. Until then, items are queued and nothing is lost.
- **Telegram messages.** Hermes sends messages. This package only prepares them and waits for approval through `approval-gate`.

## Known limits

- The assistant only sees what you export or paste. It does not read your bank, calendar, or email.
- Bill reminders and renewal reminders depend on the morning prompt running. If the prompt changes, the reminders stop.
- The finance importer needs a CSV. Banks that only offer PDFs need a conversion step first.
- Investment figures are arithmetic from your holdings file. The assistant does not check prices.
- Voice transcription has not been tested against the live API from this environment.

---
name: daily-loop
description: Runs the assistant's daily rhythm. An evening check-in asks what the user got done and why anything slipped, a morning plan spreads open tasks over realistic days and brings overdue tasks back, and a Context note tracks what the user is working on. Use whenever the user reports what they did or why something didn't get done, asks what to do today, tomorrow or this week, wants a plan or schedule, says something is a priority or blocked, asks to change check-in or plan times, or asks what the assistant knows about their work.
---

# Daily loop

Two scheduled moments each day, plus what the assistant learns in between:

- **Evening check-in** (default 22:00): what got done, why anything slipped, and how big the day felt.
- **Morning plan** (default 06:00): today's tasks, overdue tasks brought back, and a week preview in the vault.

The scripts do the deterministic work. The conversation is yours.

## Setting up the schedule

Hermes has a `cronjob` tool (create, list, update, pause, resume, run, remove). Create two jobs with it:

1. Name `daily-checkin`, daily at `checkin_time`. Prompt: "Run the evening check-in. Ask what I finished, what I didn't, and why, then anything new and my energy from 1 to 5. Log it with `python scripts/loop.py checkin` using the JSON described in the daily-loop skill."
2. Name `daily-plan`, daily at `plan_time`. Prompt: "Run `python scripts/loop.py plan` and send me the output on Telegram. Ask me to approve it, or to swap or drop items."

## Evening check-in

1. Ask what got done. Accept voice, text, or taps.
2. For each task not done, ask why, one question per message, with these options: blocked (waiting on something), too big, no time, not clear what the next step is, forgot, or no longer important. Ask only about tasks that were postponed or overdue, so the check-in stays short. If the user says "blocked", ask what it's waiting on and record that as the note.
3. Ask anything new that came up, and energy from 1 to 5. One question at a time.
4. Log it:

```json
{"date": "2026-12-20",
 "done": ["Connect to Omic-PC-Linux for running docker and tests"],
 "not_done": ["How to install docker in Arch linux"],
 "reasons": {"How to install docker in Arch linux": {"reason": "too_big", "note": "install, config and test"}},
 "unblocked": [],
 "effort": {"Create best flow for marketing agent team": "large"},
 "stated_priorities": [{"match": "Telegram-Taskmanager", "weight": 4}],
 "energy": 3, "notes": ""}
```

   - `done`, `not_done`, `unblocked`, and the keys of `reasons` and `effort` take task titles exactly as shown in the plan, or task IDs. Titles match case-insensitively.
   - Reasons are one of: `blocked`, `too_big`, `no_time`, `unclear`, `forgot`, `not_important`.
   - Effort is one of `small`, `medium`, `large`. The default is medium.
   - Put in `stated_priorities` only when the user said outright that something matters.
   - Anything that does not match is reported back. Nothing is guessed.

5. Reply with the one-line summary the script prints. Keep it short.

A second check-in on the same day is refused, so nothing is counted twice.

## Morning plan

1. Run `python scripts/loop.py plan`. It schedules every open task across future days, places each on the earliest day with room, and moves overdue tasks into the plan. The new due date is written to the bot's JSON file, and each move is recorded.
2. Send the output as printed. It shows today's tasks, the overdue tasks brought back, anything that needs a decision, blocked tasks, and tasks that can't finish in time.
3. If the user asks to swap or drop an item, change the bot's JSON file (status or due only). Do not rewrite the plan yourself.

## Overdue tasks

A task that passes its due date is not dropped. It is moved to the first day with room, and its due date in the JSON is updated. The plan says so. A task that has been moved several times is flagged under "Needs a decision", and the agent asks whether to do it, split it, or drop it.

## Blocked tasks

A task with reason `blocked` is kept out of the schedule until the user unblocks it. It is listed in the plan and under "Blocked" in the Context note. When the user says it's unblocked, add its title to `unblocked` in the next check-in.

## Context note

`Context.md` in the vault holds what the assistant knows about the user's work: current focus (what the user has said), projects most recently worked on with open, overdue, and blocked counts, recent reasons for slipping, and the learned capacity. It is rebuilt at every check-in and plan. Read it before answering questions about what the user is working on.

Current focus comes only from what the user says. Once a week, ask: "Is <project> still your focus?" and record the answer as a stated priority.

## Capacity

Capacity is effort units per day. Each task has a size: small is 1 unit, medium is 2, and large is 3. Until there are three days of check-ins, capacity is the default in `config.yaml` (4). After that it is learned from what the user actually finishes, with a 20% margin, and kept between 2 and 12. Learned capacity is the main reason the schedule stays realistic, so keep the check-in going every evening.

## How priorities are learned

- **Stated**: the user says outright that something matters. Record it with `python scripts/loop.py prioritise --match "text" --weight N`. Use 3 for a clear priority and 4 or more for "top priority".
- **Inferred**: finishing work in a project raises that project's weight a little, up to a cap. Projects are weighted as `area/project`, so two projects with the same name stay separate.

Every few weeks, run `python scripts/loop.py show`. Read the top priorities back and ask the user to confirm or correct them. Never change a stated priority on your own.

## Task file

The bot's file is nested: `areas`, then `projects`, then `tasks`, where each task has `title`, `due`, and `done`. `tasks.format: areas` in `config.yaml` reads it as-is. Tasks have no IDs, so each one is identified as `area/project/title`. A repeated title in one project gets `#2`.

The agent changes only `done` and `due` on tasks, and never deletes tasks or touches other fields. Other keys the bot stores on a task are kept. Due dates may be written as `2026-12-20` or `2026/12/20`.

The bot and the agent share one file. `scripts/tasks_store.py` locks it, writes atomically, and keeps a `.bak` copy before every write. The Telegram bot must use the same module, or the same `.lock` file, so the two never overwrite each other's changes.

## Week preview

The Plans note for each day lists the next seven days, one section per day. Tasks only appear on the day they're scheduled for. The bot's due dates are your deadlines and do not change, except for overdue tasks that get moved.

## USER.md

Hermes keeps USER.md under about 1,375 characters. The daily loop only edits the block between `<!-- daily-loop:start -->` and `<!-- daily-loop:end -->`, and refuses any write that would go over the limit. If Hermes rewrites USER.md and drops those markers, the next `show` adds a new block. Check USER.md after the first few runs.

## Rules

- Keep the conversation in the user's language. Persian and English are both fine.
- One question per message. The check-in should never feel like a form.
- Never shame the user for tasks not done. Say what is carried over and move on.
- Never silently move a deadline. Overdue moves are always shown in the plan.
- If the task file cannot be read, stop and say so. Do not guess at tasks.

## Setup

1. `pip install -r requirements.txt`
2. Edit `config.yaml`: the task file path, the vault path, and the capacity settings if the defaults don't suit you.
3. Run `python -m unittest discover tests`.
4. Run `python scripts/loop.py plan` against your real file, then check `Plans/` and `Context.md` in the vault.
5. Create the two cron jobs as described above.

---
name: knowledge-vault
description: Keeps the user's Obsidian vault organised. Use when the user wants to start a project note, log progress on a project, record a next step, save an idea, find something they wrote, or be reminded of an idea they never followed up. Also use when the user asks what they were doing on a project or what to do next on it.
---

# Knowledge vault

The vault is the user's memory of their projects and ideas. Before answering "what am I working on" or "what's next", read the project's note.

## Commands

- New project: `python scripts/vault.py project-new --name "Landing Page"`
- Log progress: `python scripts/vault.py log --project "Landing Page" --text "Made the SVG logo"`
- Next step: `python scripts/vault.py next --project "Landing Page" --text "Buy the domain"`
- Save an idea: `python scripts/vault.py idea --text "habit tracker for Telegram" --tags app,telegram`
- Resurface an old idea: `python scripts/vault.py resurface --days 30`
- Search: `python scripts/vault.py search --query "VPN"`

## Rules

- A project note has the same sections every time: Goal, Status, Log, Next step, Open questions, Related ideas. Do not add sections.
- The Log is append-only. Never rewrite past log lines.
- The next step is one concrete action, not a list. If the user gives several, ask which comes first.
- Ideas resurfacing is a question, not a task. Ask whether to build, park, or drop it.
- Do not move or rename user notes. Create new ones only when asked.

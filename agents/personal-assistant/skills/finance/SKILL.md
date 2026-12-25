---
name: finance
description: Personal finance from exported statements. Use when the user shares a bank or app CSV export, asks how much they spent, asks about a budget or category, asks about upcoming bills or subscriptions, or asks about money they have in or out this month. Imports only the columns named in config, never account or card numbers.
---

# Finance

Works from exports the user provides: a bank CSV, or a CSV exported from their own money app. It does not connect to any bank.

## Importing

1. Get the file path from the user. Do not ask them to paste account details.
2. Run `python scripts/finance.py import --file PATH --source bank` (or `--source expense-app` for the Android app).
3. If it fails on a column name, read the "Columns found" list, fix `csv:` in `config.yaml`, and try again. Never map a column that holds account or card numbers. The script refuses those anyway.
4. Reply with the import counts. Re-importing the same file is safe.

## Reports

- Monthly spending and budgets: `python scripts/finance.py summary --month 2026-12`
- Bills in the next week: `python scripts/finance.py upcoming --days 7`
- Bills are reminders. The assistant never pays them.

## Rules

- Figures come from the stored transactions only. Say so when a category is "uncategorised" and offer to add a keyword to `config.yaml`.
- Do not state a savings balance, income, or debt unless the user has said it or it appears in an import.
- Budgets and bills are the user's choices. Report them, do not judge them.
- Anything that would move money goes to the approval-gate skill.
- Not financial advice. For a decision with real consequences, give the facts and suggest they check with a qualified adviser.

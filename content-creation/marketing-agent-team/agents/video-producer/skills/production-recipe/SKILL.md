---
name: production-recipe
description: Hold the tool-specific production steps, settings, and versions for each route, kept apart from the lasting rules because tools change often. Use this whenever a production tool, model, command, or setting is needed, or when a production step fails for reasons that may come from a tool change. Trigger on questions about which tool, model, or setting to use.
---

# Production Recipe

## Purpose

Keep the perishable details in one place. Rules in the other skills are stable. The commands, model names, and settings here change over time, and each entry shows when it was last verified.

## How to use

1. Read `references/recipe.md` for the route you are running.
2. Use the listed tool and settings. If a step fails, check its "last verified" date. If the date is old, test the step once with a small input before the full run.
3. If a step has changed, update `references/recipe.md` with the new step, the new date, and what changed, before continuing.

## Maintenance

- Verify each recipe once per month, or after any failure that may come from a tool change.
- Record each change in the recipe's change log, with the date and the reason.
- Keep the recipe free of secrets. Keys are read from `config/.env` only.

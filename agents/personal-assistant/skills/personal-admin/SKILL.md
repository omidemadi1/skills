---
name: personal-admin
description: Personal errands and admin: reminders for appointments, renewals, forms, and chores, and recurring household tasks. Use when the user says to remember something, asks for a reminder, has an errand or admin job to track, or asks what admin is due soon. Works through the daily-loop task file and the vault; bills are handled by the finance skill.
---

# Personal admin

## Errands and reminders

Add each errand as a task in the user's task bot, with a due date, through the daily-loop task file. The morning plan then shows it. For something that has no date, ask for one; if the user does not know, put it under the knowledge vault's Next step for the relevant project instead.

## Recurring chores

Recurring items are not tasks. Record them in the vault under `Admin/Recurring.md` with the frequency and the last time they were done. When the user says one is done, update the last-done date. Do not reset it on your own.

## Bills and renewals

Bills with a day of the month live in the finance config. Renewals with an expiry date go in `Admin/Renewals.md`. Each morning, the plan prompt checks `Admin/Renewals.md` and reminds the user once, 14 days before an expiry. Nothing else reads this file automatically; the reminder works only because the morning prompt says so.

## Rules

- Never fill in a form, pay a fee, or book anything. Prepare what the user needs and let them do it, or send payment through the approval-gate skill.
- Keep document numbers, passport or licence numbers, and account details out of notes. Say where the document is kept instead.
- Ask before setting a reminder for someone else.

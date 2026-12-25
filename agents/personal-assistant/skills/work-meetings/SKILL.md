---
name: work-meetings
description: Helps with work meetings from notes the user pastes in. Use when the user asks to prepare for a meeting, turn meeting notes into follow-ups, track commitments made in a meeting, or draft a follow-up message. The assistant has no access to the calendar or email; it works only from what the user gives it.
---

# Work and meetings

## Before a meeting

Ask the user for: who is attending, the purpose, and anything they want to raise. Then write a short prep note from `templates/meeting.md` and save it to the vault under `Meetings/` with the date in the name.

## After a meeting

1. Ask the user to paste the notes, or a voice note through the voice-transcription skill.
2. Extract: decisions made, actions with owners and dates, open questions.
3. Save the meeting note from the same template.
4. For each action the user owns, record it: add the next step to the project with knowledge-vault, or hand it to the daily-loop skill as a task.
5. For any message to attendees, draft it and send it to the approval-gate skill. Nothing goes out without approval.

## Rules

- Attribute only what the notes say. If an owner is missing, ask.
- Do not invent deadlines. If none was set, say so and ask whether to set one.
- Do not share one person's notes with another attendee unless the user asks.
- Confidential meeting content stays in the vault.

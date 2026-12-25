---
name: reading-queue
description: Keeps a queue of links and PDFs the user wants to read or learn from. Use when the user shares a link or PDF and says to read it later, save it, or summarise it, or when they ask what to read next. The second-brain pipeline does the summarising when it is configured.
---

# Reading queue

## Adding

- Link: `python scripts/reading_queue.py add --url "https://..." --title "Short name"`
- PDF or file: `python scripts/reading_queue.py add --file /path/to/file.pdf --title "Short name"`

If the second-brain pipeline is configured, the item is sent to it and marked `sent`. If not, or if it fails, the item is marked `queued` and kept. Say which happened.

## Scheduling reading

- `python scripts/reading_queue.py next` gives the next item to read.
- When the daily plan has spare room, offer one 20-minute reading slot and name the item. Do not add more than one slot a day.
- When the user finishes an item: `python scripts/reading_queue.py done --id N`.

## Rules

- Do not fetch or read a link yourself unless the user asks. The pipeline or the user reads it.
- Do not summarise a PDF you have not been given.
- If a link is not a web address, refuse it and ask for the correct one.

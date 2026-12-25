---
name: voice-transcription
description: Transcribe voice notes and audio into text (English and Persian) and file them in the Obsidian inbox, with automatic audio cleanup. Use whenever the user sends a Telegram voice message, an audio file or recording, or asks to transcribe, dictate, or convert speech to text, even if they only say "here's a voice note" or "listen to this." Also use when they want to change how long audio is kept or how transcription works.
---

# Voice transcription

Turns a voice note into text and saves it to the Obsidian inbox. The transcript is the permanent record. The audio is kept for a short time and then deleted.

## Flow

1. A Telegram voice message arrives. Take its `file_id` from the update.
2. Run:
   `python scripts/transcribe.py --telegram-file-id <file_id>`
   For an audio file already on disk, use `--file <path>` instead.
3. The script downloads the audio, sends it to the transcription API, writes `Inbox/<timestamp> voice.md` in the vault, and prints the transcript.
4. Reply on Telegram with the transcript and say it is filed in the inbox.
5. If the script exits with code 1, reply with the error line it printed and ask the user to send the note again.

## Settings

All settings live in `config.yaml`:

- `transcription.model`: the API model. `gpt-4o-transcribe` is the default. `whisper-1` is the older alternative.
- `transcription.language`: leave as `null` so English and Persian are detected per note. Set `en` or `fa` only if you always speak one language.
- `transcription.vocabulary_hint`: a short hint that helps with names of projects and tools.
- `audio.retention_days`: how long audio is kept. Set `0` to delete audio right after transcription.
- `obsidian.vault_path`, `inbox_folder`, `audio_folder`: where notes and audio are written.

Secrets live in `.env`: `OPENAI_API_KEY` and `TELEGRAM_BOT_TOKEN`. Never print either value in a reply or a log.

## Rules

- Send audio only to the transcription provider in `config.yaml`. Do not send it anywhere else.
- Do not change or summarise the transcript before filing it. Store exactly what the API returned.
- If the transcript is empty or obviously wrong (for example, silence or garbled text), say so and ask the user to re-record rather than filling in guesses.
- Mixed English and Persian in the same sentence is the hardest case. Say so if accuracy looks weak, and suggest setting `language` if one language dominates.
- When the user asks to change retention, edit `retention_days` in `config.yaml`. Confirm the new value back to them.

## Retention and cleanup

`scripts/cleanup_audio.py` deletes audio older than `retention_days`. It only touches files linked from notes in the inbox, and it marks each note as `audio_status: deleted`. Transcripts are never deleted. `transcribe.py` runs the cleanup after each note. For a daily sweep, add `python scripts/cleanup_audio.py` to cron.

## Privacy

Audio is sent to the transcription provider to be processed. Voice notes may contain financial details, so check the provider's data-retention settings for the API account. The transcript and any kept audio stay in the vault on your machine.

## Setup

1. `pip install -r requirements.txt`
2. Copy `.env.example` to `.env` and fill in both keys.
3. Set `obsidian.vault_path` in `config.yaml`.
4. Run `python -m unittest discover tests` to check the local logic.
5. Send one short test voice note in English and one in Persian, then check the transcripts. Live transcription needs the real API and is not covered by the tests.

---
name: voice-and-subtitles
description: Produce the voiceover in the market language, the timed subtitles in the correct text direction, and the background music from licensed sources. Use this for every video, whatever the route, and whenever voice, subtitles, or music need to be generated, fixed, or re-timed. Trigger on requests for narration, captions, subtitle timing, or background music.
---

# Voice and Subtitles

## Procedure

1. Read `language` and `direction` from `config/market.yaml`. Choose a TTS voice for that language from the provider's list. Record the voice ID in the manifest.
2. Generate the voiceover from the `voiceover` text of each shot, in order. Keep pauses between shots as the script indicates.
3. Measure each shot's voice duration. If a shot's voice is longer than its `duration_s` by more than one second, shorten the voiceover text in the package and report it to the Scriptwriter as a revision. Do not speed up the voice past natural speed.
4. Write an SRT subtitle file from the voice timings. Each cue is one sentence or one short phrase, at most two lines.
5. For `rtl` markets, set the subtitle direction in the file (use the Unicode right-to-left mark where the renderer needs it), and check that numbers and English brand names keep their order.
6. Choose background music only from the licensed library recorded in `references/assets.md`. Set the music level below the voice, with ducking under speech.
7. Run `subtitle_check.py` from the Reviewer on the SRT file before assembly.

## Rules

- Never use a voice that imitates a real person.
- Disclose synthetic voices in the package (`compliance.ai_disclosure: true`).
- If no licensed music is available, produce the video with no music.
- Keep the voice and subtitles in the market language, even when the design notes are in English.

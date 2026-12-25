---
name: editing-and-assembly
description: Join the clips, screen captures, slides, voice, subtitles, and music into one finished video at the correct aspect ratio and loudness, then render the final file. Use this as the last production step for every route, and whenever a rendered video must be re-assembled after a segment is regenerated. Trigger on requests to edit, join, render, or export a video.
---

# Editing and Assembly

## Procedure

1. Build an edit list from the Production Package: for each shot in order, its visual file, its duration, its voice track, and its subtitle cue times.
2. Normalize the visual files to the aspect ratio in `meta.aspect_ratio` (for example 9:16). Use the safe-zone layout from `Design.md`.
3. Place on-screen text as an overlay using the shot's `on_screen_text`. Use the market font and the direction from `meta.direction`.
4. Join the shots with the transitions from `Design.md`. Use only the transitions listed there.
5. Mix audio: normalize the voice, duck the music under speech, and target -14 LUFS integrated loudness.
6. Burn in subtitles only if the platform requires it. Otherwise upload them as a subtitle track.
7. Render to H.264 MP4 at the target resolution, with the cover frame selected at a clear frame inside the first ten seconds.
8. Save the edit list next to the render, so a segment can be replaced later without rebuilding everything.

## Tools

- Use `ffmpeg` for concatenation, loudness normalization, and encoding.
- Use Remotion for renders driven by the code route, when the visual layer is code.
- Record the exact command or template version in `production-recipe`.

## Rules

- Re-render only the segments that changed, using the edit list. Do not rebuild the whole video for a single failed shot.
- The render must match `target_length_s` within two seconds. If it does not, report the mismatch to the Reviewer.

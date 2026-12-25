---
name: final-render-review
description: Review the final rendered video for timing, audio loudness, subtitle timing and overlap, text direction, safe zones, cover frame, the opening three seconds, and length. Use this at gate 2b after the full video is assembled, and before the Distribution agent schedules anything. Trigger on questions about whether a finished video is ready to post.
---

# Final Render Review

## Purpose

Check the complete video against the package and the platform's technical requirements. This is the last check before scheduling.

## Checks

1. **Length.** The rendered duration is within two seconds of `target_length_s`.
2. **Opening.** The first three seconds contain the hook text from the package.
3. **Audio loudness.** Integrated loudness is within the platform target (use -14 LUFS for short-form video unless the platform policy says otherwise). Peaks do not clip.
4. **Subtitles.** Run `scripts/subtitle_check.py` on the subtitle file. It reports overlaps, cues shorter than 0.7 seconds, and cues that are too fast to read. Fix only flagged cues.
5. **Text direction.** For `rtl` markets, subtitles and overlays are right-aligned, and mixed English and numbers display in the correct order.
6. **Safe zones.** No text or key subject in the top 14 percent or bottom 20 percent of a 9:16 frame.
7. **Cover.** The cover frame is one of the frames in the video, is not blank, and does not contain garbled text.
8. **Frames.** Sample one frame per shot. Apply the anatomy and product-accuracy checks from `keyframe-review`.
9. **Compliance.** Run `compliance-check` on the final video and caption.

## Running the subtitle check

```
python3 agents/reviewer/skills/final-render-review/scripts/subtitle_check.py <file.srt> --max-cps 17
```

Exit code 0 means no problems. Exit code 1 lists each problem with its cue number.

## Rules

- A failed check returns only the failing segment IDs or timestamps, so the Video Producer can regenerate just those parts.
- Do not re-time the video. Report the problem and let the Video Producer fix it.

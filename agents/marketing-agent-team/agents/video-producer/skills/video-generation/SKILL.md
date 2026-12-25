---
name: video-generation
description: Turn approved keyframe images into short video clips using each shot's motion prompt, and check the clips for length and motion artifacts before assembly. Use this for the generated_video route after keyframes pass review. Trigger on requests to animate, extend, or regenerate a clip.
---

# Video Generation

## Inputs

- Approved keyframe images from `image-generation` (passing shots only)
- `motion_prompt` and `duration_s` for each shot
- The tool and settings in `production-recipe`

## Procedure

1. For each passing shot, send the keyframe and the motion prompt to the video model.
2. Request a duration close to `duration_s`. Keep clips to 3 to 5 seconds. For longer shots, generate several clips with the same keyframe and motion prompt split into segments.
3. Check each clip: length within 0.5 seconds of the target, no frozen frames longer than one second, no sudden scene change, and no distortion of the product or of hands and faces.
4. Keep the passing clips. Regenerate a failing clip once with a more specific motion prompt. If it fails again, report the shot ID to the Reviewer as a segment failure.
5. Save clips as `s2_clip_01.mp4` and so on.

## Rules

- Do not generate audio in the clip. Voice comes from `voice-and-subtitles`, so the audio stays under control.
- The motion prompt must describe motion, not appearance. The appearance is already fixed by the keyframe.
- Do not use generated video to show the product interface. Use `screen-capture` for that.
- Record the model and settings used for each clip in the manifest, for later comparison.

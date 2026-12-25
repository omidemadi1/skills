# Google AI Pro Account Limits, AI Credits & Optimization Rules

## 1. Monthly AI Credit Pool (Google AI Pro Tier)
A **Google AI Pro** subscription grants **`1,000 AI Credits per month`** shared across Google Flow and Whisk (separate from Google AI Ultra, which grants 12,500–25,000 credits/month).
- **Credit Reset:** Credits reset on your monthly billing cycle date; unused credits **do not roll over** to the next month.
- **Credit Balance Check:** Always check the remaining credit counter inside Flow's top-right profile/settings menu before starting a multi-shot sequence.

## 2. Approximate Credit Consumption per Action in Flow
*(Note: Google adjusts exact credit weights periodically as models update, but standard consumption tiers are:)*
- **`Veo 3 - Fast` (Video, 5s–8s):** ~`20 AI Credits` per generation (~50 fast clips/month capacity).
- **`Veo 3 - Quality` (Video + Full Audio, 5s–8s):** ~`100 AI Credits` per generation (~10 quality clips/month capacity).
- **Scenebuilder `Extend` (+4s–8s):** Consumes the same credit rate as a new generation for the selected model tier (`Fast` vs `Quality`).
- **Image Generation (`Imagen 4` in Flow / `Gemini Web`):** Very low / negligible credit cost in Flow (and covered under daily Gemini Pro image limits in Gemini Web).
- **MusicFX / Lyria (`labs.google/fx/tools/music-fx`):** Operates on a separate daily generation allowance in Labs rather than draining Flow's 1,000 video AI Credits.

## 3. Daily Rate Limits & Technical Constraints
- **Concurrent Generations:** Maximum `2 to 4` parallel jobs running simultaneously in Flow.
- **Clip Duration Cap:** Single generations max out at **8 seconds**; longer scenes require chaining extensions in Scenebuilder (up to ~60 seconds practical timeline coherence before visual drift accumulates).
- **Resolution & Watermark:** Outputs export at `720p` native with `1080p` upscaling available in Flow; all outputs carry invisible **SynthID** watermarking.
- **Strict Content & Likeness Guardrails:** Flow blocks uploads of real celebrity faces, copyrighted characters, NSFW/suggestive imagery, and photorealistic minors. Always use original fictional personas or abstract/object-centric ingredients to prevent silent generation failures (which can still consume time or trigger cooldowns).

## 4. Mandatory Credit-Saving Protocol for the Agent
1. **Never generate 4 variations at once:** Always set `Outputs per prompt = 1`.
2. **Prototype in `Fast`, finalize in `Quality`:** Spend 20 credits on `Veo 3 Fast` to verify camera angle and Start-to-End frame transition. Only switch to `Veo 3 Quality` (100 credits) once the prompt and frames are proven.
3. **Lock Start/End Frames via Still Images First:** Generating 3–4 still images to get the exact composition costs almost zero credits compared to regenerating broken video clips.

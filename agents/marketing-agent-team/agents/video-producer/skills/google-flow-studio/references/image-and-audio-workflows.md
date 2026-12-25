# Image Generation & Music/Audio Creation Workflows

## Part 1: High-Control Image Generation (Flow Imagen 4 & Gemini Web)

### A. Inside Google Flow (`Create Image` Mode)
Use Flow's built-in image generator when creating keyframes for video so everything stays inside one project workspace:
1. Select **`Create Image`** in the Flow mode dropdown.
2. Choose Aspect Ratio (`9:16` or `16:9`) and set Outputs to `1` or `2`.
3. Use the **5-Part Still Image Formula**:
   `[Framing & Lens] + [Subject & Pose/State] + [Exact Color & Material Palette] + [Lighting Setup] + [Background & Depth of Field]`
4. Once generated, hover over the winning image and click **`Use as Frame`** or **`Add to Ingredients`** to feed it directly into `Frames to Video`.

### B. Using Gemini Web (`gemini.google.com`) for Iterative Keyframe Prep
Use Gemini Web when you need conversational editing ("keep the exact jacket and room lighting, but change her pose to looking at the mirror") to produce matching **Start Frame** and **End Frame** pairs before uploading them to Flow.

---

## Part 2: Music & Audio Generation (Flow Audio + MusicFX / Lyria)

### A. Native Synchronized Audio in Google Flow (Veo 3)
When using **Veo 3** inside Flow, audio is generated simultaneously with video:
- Append an **`Audio:`** cue at the very end of your video prompt to control sound effects, ambience, and subtle musicality.
- **Examples:**
  - `Audio: Soft rustling of heavy linen fabric, quiet morning room tone, distant faint birdsong, no speech.`
  - `Audio: Gentle tactile hum of glowing filaments resonating in a quiet room, subtle warm analog synth pad swell.`

### B. Standalone Music & Soundtracks via Google MusicFX / Lyria (`labs.google/fx/tools/music-fx`)
For custom background music tracks, podcast intros, reels audio, or looping soundbeds:
1. Open **`https://labs.google/fx/tools/music-fx`** (powered by Google **Lyria**) with the same Google AI Pro account.
2. **Track Length & Looping:**
   - Set track duration (`30s`, `45s`, or `70s`) via the settings slider.
   - Toggle **`Loop`** ON when generating background beds for social media or product showcases so the end beat seamlessly matches the downbeat.
3. **Music Prompt Formula:**
   `[Genre & Sub-genre] + [Lead & Supporting Instruments] + [Tempo (BPM) & Groove] + [Mood & Mix Texture] + [Vocal/Instrumental Constraint]`
   - *Example:* `"Minimalist warm ambient electronica, soft felt piano chords, subtle muted analog marimba pulse, 85 BPM, calm editorial luxury mood, clean warm studio mix, strictly instrumental, no vocals."`
4. **MusicFX DJ Mode (Live Stem & Mood Shaping):**
   - Switch to **MusicFX DJ** when you need to blend 2–3 musical concepts (e.g., `Warm Felt Piano` 60% + `Soft Vinyl Crackle` 20% + `Deep Sub Bass` 20%) and export a continuous evolving track.
5. **Download:** Export as high-quality `.wav` or `.mp3` and combine with exported Flow video clips in your editor.

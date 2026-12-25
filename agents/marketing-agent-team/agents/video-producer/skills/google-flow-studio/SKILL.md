---
name: google-flow-studio
description: End-to-end UI workflow, prompt engineering, and quota management skill for generating images, videos (Text-to-Video, Image-to-Video, First-to-Last Frame Interpolation), and music/audio using Google Flow (Labs), Gemini Web, and MusicFX/Lyria under a Google AI Pro subscription. Use whenever creating visual, video, or audio content without APIs.
---

# Google Flow & Gemini Creative Studio Skill (Web UI Workflow)

## Core Mission
Execute or orchestrate professional multimedia production (Images, Videos, and Audio/Music) exclusively through Google's web interfaces (**Google Flow**, **Gemini Web**, and **MusicFX/Lyria**), maximizing quality while strictly respecting **Google AI Pro** credit and rate limits.

---

## Mandatory Execution Pipeline

### Step 0: Quota & Cost Pre-Check (Before Any Generation)
Before planning heavy video or audio batches, consult `references/ai-pro-quotas-and-limits.md`:
- Verify monthly AI Credit budget (`1,000 AI Credits/month` on Google AI Pro) and daily rate limits.
- **Draft-First Rule:** Always prototype motion and framing using **Veo Fast** (lower credit cost) before committing credits to **Veo Quality** (highest credit cost).
- Lock visual consistency via static images first before generating video.

### Step 1: Project Initialization & Workspace Setup
Consult `references/flow-ui-and-settings.md` for exact UI navigation:
1. Open Google Flow (`labs.google/fx/tools/flow`) and create a dedicated **Project** (`+ New Project`) named `<project-slug>_<YYYY-MM-DD>`.
2. Configure global project settings before generating:
   - **Aspect Ratio:** `16:9` (Landscape/YouTube/Web) or `9:16` (Vertical/Reels/Shorts/TikTok).
   - **Outputs per prompt:** Set to `1` during iteration (to conserve AI Pro credits) or `2` only when selecting final hero shots.
   - **Model Tier:** Select `Veo 3 Fast` for drafts/tests, `Veo 3 Quality` for final delivery.

### Step 2: Asset Generation Routing
Select the required modality workflow and follow its dedicated reference:

1. **Image Generation (Keyframes, Ingredients & Stills):**
   - Follow `references/image-and-audio-workflows.md` (Section 1).
   - Generate crisp, un-watermarked-looking high-res keyframes using **Imagen 4** inside Flow ("Create Image" / Ingredients generator) or Gemini Web.
   - Download and catalog keyframes as `frame_01_start.png`, `frame_02_end.png`, etc., to serve as anchors for video generation.

2. **Video Generation — Mode A: Text-to-Video:**
   - Follow `references/flow-ui-and-settings.md` (Section 2).
   - Used for establishing shots or standalone scenes with no prior visual anchor.

3. **Video Generation — Mode B: Image-to-Video (Single Frame & First-to-Last Frame):**
   - **Single Start Frame:** Upload 1 reference image to animate forward.
   - **First-to-Last Frame Interpolation (Start + End Frame Lock):** Follow `references/frames-to-video-interpolation.md` strictly. Upload both `Start Frame` and `End Frame` in **Frames to Video** mode and write a **Bridge/Transition Prompt** describing the exact physical path, camera movement, and state change connecting Frame A to Frame B.

4. **Music & Audio Generation:**
   - Follow `references/image-and-audio-workflows.md` (Section 2).
   - Use **Google Flow native audio** (for synchronized SFX/ambience/dialogue in Veo 3) and **MusicFX / Lyria** (for standalone background tracks, stems, and looping music beds).

### Step 3: Scenebuilder Assembly & Export
- Arrange generated clips on Flow's **Scenebuilder** timeline.
- Use **Extend** (+4s to +8s) to continue motion seamlessly from the final frame of a clip, or **Jump To** to cut to a new angle using saved **Ingredients**.
- Export final clips at maximum available resolution (`1080p` upscaled or native `720p`/`1080p` depending on model tier) and log all prompts, seed frames, and credit consumption in `outputs/<project-slug>/production_log.md`.

---

## Hard Rules
- **No API / SDK Code:** Never output Python/Node API scripts or `GEMINI_API_KEY` instructions. All steps must target the Web UI.
- **No Buzzword Prompts:** Never use words like "photorealistic", "8k", "masterpiece", or "hyperrealistic". Describe physical lenses, lighting direction, textures, and exact motion vectors.
- **Negative Prompt Hygiene:** Never write negative commands ("no blur", "no text", "don't morph") inside Flow prompts; Flow/Veo treats mentioned nouns as objects to render. Describe only what *should* be visible.

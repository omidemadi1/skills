---
name: video-script-analyzer
description: Extract and analyze the scriptwriting methodology, viral content mechanics, and comparative case-study lessons taught by the speaker inside uploaded educational/breakdown videos—strictly ignoring the presenter's own video delivery or editing—and generate a comprehensive, actionable English Markdown (.md) replication guide. Use whenever the user uploads tutorial, educational, or creator breakdown videos explaining why a piece of content went viral or outperformed another, and wants to extract the taught framework into a Markdown guide.
---
# Video Script Analyzer

Extract and systematize the **educational teachings, scriptwriting formulas, and comparative case-study breakdowns** explained by the speaker inside uploaded videos—**never** the presenter's own meta-script, intro hook, camera cuts, or delivery style—and generate a complete, actionable English Markdown (`.md`) guide so the user can replicate the taught methodology.

## Core Distinction: Subject Lesson vs. Meta-Video (MANDATORY)

When processing any uploaded video, separate **Layer A (The Presenter's Own Video)** from **Layer B (The Lesson & Case Studies Taught Inside the Video)**:

  * **IGNORE Layer A (Meta-Video):** Do NOT analyze how the tutorial instructor hooked you, how fast they cut their own talking-head shots, their background music, or their own CTA.
  * **EXTRACT Layer B (Taught Content):** Focus 100% on the **content, examples, or viral videos the speaker is dissecting and teaching about** (e.g., why Video A got 10M views while Video B failed, what exact words/adjectives/structures made the case study work, and the rules the instructor gives to replicate it).

## When to Use

  * The user uploads one or more tutorial, educational, or creator-breakdown videos explaining how a high-performing video was scripted, why one video got significantly more views than another, or what specific storytelling/hook/word-choice techniques drove success.
  * The user invokes `@video-script-analyzer` or asks to extract the methodology taught in the video into an English `.md` guide.

## Workflow

### 1\. Preprocess & Load the Video Content (Speech + Visuals)

Use the appropriate approach for your current environment:

  * **In IDE / Agentic / Local Shell environments (e.g., Antigravity IDE) where `google:load_video` is unavailable:**
    1. Run `scripts/preprocess_video.sh` first to extract lightweight assets (16kHz mono `audio.wav`, key JPEG frames under `frames/`, and optional `audio.txt` via Whisper if installed):
       ```bash
       bash scripts/preprocess_video.sh <path-to-video> [output-dir] [fps|scene]
       ```
       - Default mode is `0.5` fps (1 frame every 2 seconds) to catch rapid case-study cuts, split-screen comparisons, and text overlays.
       - Use `scene` as the 3rd argument for scene-change detection mode (`threshold=0.25`) if cuts are irregular.
    2. Read the generated transcript (`<output-dir>/audio.txt`, or transcribe `<output-dir>/audio.wav` if Whisper was not installed) and inspect the extracted images in `<output-dir>/frames/` using `read_file`.
    3. If `scripts/preprocess_video.sh` cannot be run (e.g., `ffmpeg` is missing), fall back to calling `read_file` directly on the video file path provided by the user.
  * **In Gemini Web/App environment where `google:load_video` is available:**
    1. Call `google:load_video` first with `include_asr=True` to get the full spoken transcript of the instructor's explanation.
    2. Call `google:load_video` with `include_frames=True` (e.g., `fps=0.5` or `1`) to inspect on-screen examples, comparative case studies, highlighted script lines, text overlays, and visual annotations shown by the instructor.
  * Verify your understanding against the **Subject Lesson vs. Meta-Video** rule before synthesizing anything.

### 2\. Analyze the Taught Methodology & Case Studies

Extract every concrete detail from the instructor's teaching:

  * **Comparative Case Studies / Viral Examples:** What specific videos, scripts, or before/after examples did the speaker compare or analyze? Why did the winning version succeed where the weaker version failed?
  * **Exact Verbal & Psychological Mechanism:** What specific word choices (e.g., sensory/unexpected adjectives), framing shifts, curiosity gaps, or script formulas did the instructor credit for the viral performance?
  * **Taught Script Blueprint & Structure:** Reconstruct the exact step-by-step script architecture explained in the lesson (Hook -> Context/Tension -> Body/Proof -> Re-hook -> Payoff/CTA) using only the rules taught by the speaker.
  * **Taught Pacing, Rhythm & Retention Rules:** Capture any explicit rules mentioned about sentence length, open loops, contrast, pattern interrupts, or emotional triggers.
  * **Taught Visual-to-Script Pairing:** Document how the instructor explains matching spoken words with visual proof, B-roll, or on-screen text in the analyzed case studies.

### 3\. Load the Output Reference Template

Before generating the final `.md` file, read `references/script-guide-template.md` using `skills:get_skill_resources` (or `read_file` in IDE environments) so the generated document strictly follows the required English layout and section hierarchy.

### 4\. Generate the English Markdown Guide

Create a downloadable `.md` file using `file_gen` (or write/save the file directly in your IDE workspace, or provide the complete Markdown inline if explicitly requested) strictly in **English**.

  * Populate every section defined in `references/script-guide-template.md` with concrete, specific findings from the **taught methodology and case-study breakdowns** inside the video(s).
  * Quote or translate (into English) the exact "before vs. after" or "winning vs. losing" script examples dissected by the instructor.
  * If multiple videos are uploaded in one batch, synthesize their shared taught frameworks into a unified methodology while highlighting technique variations across individual lessons.
  * Provide fill-in-the-blank templates and a ready-to-use AI prompt tailored to the extracted technique.

## Gotchas

  * **Never Analyze the Presenter's Own Delivery (CRITICAL):** If a creator makes a 60-second Reel teaching why a cooking video got 5M views, your report must be 100% about **how to script viral cooking/niche videos using that taught secret**—never about how the Reel creator filmed themselves talking to the camera.
  * **Always Inspect Frames Alongside Audio:** Instructors frequently show side-by-side examples, view counts, or highlighted script text on screen without reading every word aloud. Always inspect visual frames alongside the spoken explanation.
  * **Language Strictness:** Even when the uploaded video is in Persian (or another language) and the user chats in Persian, the generated `.md` guide must be written entirely in clear, professional English.
  * **Concrete Over Generic:** Replace generic advice ("use better words") with the exact formula and before/after examples taught in the video.

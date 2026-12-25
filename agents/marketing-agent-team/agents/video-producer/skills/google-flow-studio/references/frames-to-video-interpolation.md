# First-to-Last Frame Video Interpolation Guide (Frames to Video)

## How It Works
Google Flow's **Frames to Video** mode allows you to lock **both the opening frame (Frame 0) and the closing frame (Final Frame)** of a video clip. Instead of inventing how the scene ends, the model calculates the physical motion, lighting shift, and camera trajectory required to smoothly transform the Start Frame into the End Frame.

## Step-by-Step UI Execution
1. Switch the Flow prompt bar mode to **`Frames to Video`**.
2. Click the **first `+` frame slot** (left) and upload or select your **`Start Frame`** image.
3. Click the **second `+` frame slot** (right — appears once the first frame is loaded or via the "Add end frame" toggle) and upload your **`End Frame`** image.
   - *Requirement:* Both images **must share the exact same Aspect Ratio** (`16:9` or `9:16`) and consistent lighting/color palette; otherwise, Flow will produce a jarring crossfade/morph instead of real 3D motion.
4. Select model (`Veo 3 Fast` first to verify the transition path, then `Veo 3 Quality`).
5. Enter a **Transition Bridge Prompt** in the text box and click **Generate**.

## How to Write a "Transition Bridge Prompt"
Do **not** re-describe static details that are already visible in both images. Focus **80% of the prompt on the physical action and camera path connecting Frame A to Frame B**:

### Formula:
`[Camera Trajectory] + [Subject / Object Motion Path] + [Environmental / Lighting Shift] + [Motion Tempo]`

### Proven Examples:
- **Product / Material Transformation:**
  > "Smooth, continuous dolly-in as the loose glowing terracotta threads in mid-air gently weave inward and settle into the structured silhouette of the tailored blazer. Soft morning sidelight remains steady, gradual rack focus, slow and deliberate 24fps motion."
- **Character / Human Action:**
  > "Locked-off tripod medium shot. The woman slowly turns her head from the closet toward the bedroom mirror, raising her right hand smoothly to adjust the collar of the jacket. Natural window light shifts subtly across the fabric folds, calm unhurried pace."
- **Camera Reveal / Spatial Transition:**
  > "Slow pedestal-up and push-in from the tabletop flat-lay up toward the sunlit window, smoothly revealing the full room background while keeping the foreground garments crisp. Gentle natural light flare, fluid cinematic camera movement."

## Common Failure Modes & Fixes
- **Issue: Image morphs/dissolves like a slideshow instead of moving in 3D space.**
  - *Fix:* The Start and End frames are too different geometrically (e.g., jumping from a wide shot to an extreme close-up with different backgrounds). Regenerate the End Frame using the Start Frame as an Ingredient so background geometry stays anchored.
- **Issue: Extra limbs or warped objects mid-transition.**
  - *Fix:* Slow down the implied action in the prompt ("slow, unhurried movement") and ensure hands/objects do not cross over complex patterns between the two frames.

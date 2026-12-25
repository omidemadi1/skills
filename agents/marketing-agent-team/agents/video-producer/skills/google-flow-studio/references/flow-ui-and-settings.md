# Google Flow UI Navigation, Project Setup & Model Settings

## 1. Project Creation & Organization
1. Navigate to `https://labs.google/fx/tools/flow` and sign in with the Google AI Pro account.
2. Click **`+ New Project`** on the dashboard.
3. Rename the project immediately at the top-left header using a structured slug (e.g., `dresroza-launch-reel`).
4. **Asset Bin (Ingredients):** Before writing video prompts, upload all brand references, character/persona stills, or product shots into the project's **Ingredients** panel so they remain accessible across every scene in the timeline.

## 2. Generation Modes in the Prompt Bar
Inside a Flow project, the bottom control bar contains a mode selector dropdown:
- **`Text to Video`:** Generates a clip purely from text. Best for abstract motion, environments, and initial ideation.
- **`Frames to Video`:** Unlocks two image upload slots at the bottom-left of the prompt box (`Start Frame` and optional `End Frame`).
- **`Ingredients to Video`:** Lets you attach up to 3 visual reference assets (e.g., `[Subject]`, `[Outfit/Object]`, `[Environment]`) so the model preserves their visual identity across different camera angles.
- **`Create Image`:** Generates still images directly inside Flow using **Imagen 4**, which can immediately be promoted to `Ingredients` or `Start/End Frames`.

## 3. Model Selection & Quality Settings (Gear / Settings Icon)
Click the **Settings / Sliders icon** on the right side of the prompt bar to configure:

| Parameter | Available Options | When to Use |
| :--- | :--- | :--- |
| **Model** | `Veo 3 - Fast` / `Veo 2 - Fast` | **Default for testing.** Uses significantly fewer AI Credits (~20 credits/clip), generates faster, ideal for checking motion physics and camera paths. |
| **Model** | `Veo 3 - Quality` (with Audio) | **Final hero renders.** Highest visual fidelity, realistic lighting/textures, and native synchronized audio generation (~100 credits/clip). |
| **Aspect Ratio** | `16:9` (Landscape) / `9:16` (Portrait) | Match target platform before generating. Changing ratio later forces re-cropping or regeneration. |
| **Outputs per Prompt** | `1`, `2`, `3`, `4` | Keep at **`1`** on AI Pro accounts to prevent burning 4x credits on a single untested prompt. |
| **Clip Duration** | Base `5s` – `8s` (Model dependent) | Base generations run **5 to 8 seconds**. To create longer sequences (15s–60s+), add the clip to **Scenebuilder** and use the **`Extend`** button on the timeline clip edge (+4s to +8s per extension). |

## 4. Camera Controls (UI Menu)
Flow includes built-in camera motion presets next to the prompt box. Select **only one** primary motion per clip to avoid erratic movement:
- **Zoom / Push:** `Dolly In`, `Dolly Out`
- **Lateral:** `Truck Left`, `Truck Right`
- **Vertical:** `Pedestal Up`, `Pedestal Down`
- **Rotation:** `Pan Left`, `Pan Right`, `Tilt Up`, `Tilt Down`
- **Dynamic:** `Orbit Left`, `Orbit Right`, `Static / Locked Tripod`

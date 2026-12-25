---
name: image-generation
description: Produce the still keyframe image for each shot of a generated video or static slide, using the shot's image prompt and attached reference images, while keeping product visuals accurate and text out of the image. Use this whenever a shot needs a generated image, a background, a character still, or a slide visual. Trigger on requests to create, regenerate, or fix keyframes or slide images.
---

# Image Generation

## Inputs

- `image_prompt` from the shot in the Production Package
- `reference_ids` pointing to files in `references/` (product captures, brand assets)
- `brand/Design.md` for palette and style

## Procedure

1. Build the request from the shot's `image_prompt`. Add the style and palette from `Design.md`. Keep the prompt in English, since image models work best with English prompts.
2. Attach each reference image listed in `reference_ids`. If a product screen is in the shot, a reference capture must be attached. Do not allow the model to draw the product interface from text alone.
3. Ask for no text in the image. Put on-screen text in the editor later.
4. Generate at the aspect ratio in `meta.aspect_ratio`. Leave the safe zones empty of important detail.
5. Save the image with the shot ID in the file name, for example `s2_keyframe.png`.
6. Send the set of keyframes to Reviewer gate 2a.

## Rules

- Never generate a person's face for a real individual without their consent. Use a reference the owner provided, or a clearly fictional character.
- Keep the same character and style across shots. Attach the same character reference to every shot where that character appears.
- A failed keyframe is regenerated with the review note added to the prompt. Do not regenerate passing shots.

## Output

- One image file per shot, in `render/<idea_id>/keyframes/`
- A manifest listing shot ID, file path, and the prompt used

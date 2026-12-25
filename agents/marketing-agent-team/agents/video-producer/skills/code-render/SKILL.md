---
name: code-render
description: Produce explainer videos programmatically from a scene specification using Remotion (React-based) or Manim (math and diagram animations), with the layout, timing, and text direction set in code. Use this for the code_render route, for concept explanations, diagrams, data visualizations, and step-by-step processes. Trigger on requests to make an animated explainer, diagram, or chart video.
---

# Code Render

## When to use

Use this route for explainers: concepts, processes, data, and diagrams. It produces deterministic output, so a text fix means a re-render, not a new generation.

## Inputs

- `scene_spec` for each shot: the elements to draw, their positions, the timing, and the text
- `brand/Design.md` for palette, fonts, and motion rules
- `meta.direction` for text layout

## Procedure

1. Choose the framework. Use Remotion for layouts that mix text, images, and short animations. Use Manim for math, graphs, and precise geometric animation.
2. Map each scene spec to a template component. Templates are versioned in the project, so a change to a template affects the whole series in a predictable way.
3. Set the text direction on the root container. Use a bidirectional-aware layout for `rtl`.
4. Render each scene to a clip, then join them with `editing-and-assembly`.
5. Save the scene specs alongside the renders, so a fix can be applied and re-rendered without rewriting the scene.

## Rules

- Keep the design system in one place. Colors, fonts, and spacing come from `Design.md`, not from each scene.
- Do not draw product screens with code. Use `screen-capture` for that.
- Render at the target aspect ratio and frame rate in `meta`.

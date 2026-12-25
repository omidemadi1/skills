---
name: route-selection
description: Choose the content type and production route for a short-form video idea, so the script matches what the production pipeline can actually make. Use this before writing any script, for every idea, because the route limits what the script can show. Trigger on questions about whether a topic should be a demo, an explainer, a narrative, or a text-led post, or how a video should be produced.
---

# Route Selection

## Purpose

Decide what kind of content to make and how it will be produced. The choice must come before writing. A script that needs footage the pipeline cannot create is wasted work.

## Content types and routes (version 1, digital products)

| Content type | Use when | Route | Who produces it |
|---|---|---|---|
| `demo` | Showing the app doing something | `screen_capture` | Video Producer, from scripted steps in a test account |
| `explainer` | Explaining a concept, process, or number | `code_render` | Video Producer, from scene JSON with Remotion or Manim |
| `narrative` | A story with a character or a problem and a resolution | `generated_video` | Video Producer, from keyframes and clips |
| `text_led` | A tip, a list, or a claim that reads well as text | `static_slides` | Video Producer, from slides rendered as images |

## Procedure

1. Read the idea's `format` from the slot and the `angle` from the brief.
2. Start with the slot format. Check it against the table. If the slot format is `demo` and the angle needs a concept explanation, choose `explainer` only if the explanation is the main point. Otherwise keep `demo`.
3. Check the route against the product brief:
   - `screen_capture` requires `demo.available: true`, or a feature that can be shown in a test account without personal data.
   - `narrative` must not show the product interface unless it is captured by `screen_capture`. Generated interface images are not accurate.
4. Check whether the route needs real footage or a real person. If the narrative needs a real person speaking, mark the route as needing a task.
5. Return the content type, the route, and a one-line reason.

## When the route cannot carry the content

If the chosen route cannot show what the angle needs, select the next option in the table. Return `CK no, first time`. If the second option also fails, return `CK no, second time`, which sends the idea back to the Trend Scout.

## Output

```
content_type: demo | explainer | narrative | text_led
route: screen_capture | code_render | generated_video | static_slides
needs_real_person_or_footage: yes | no
reason: <one line>
```

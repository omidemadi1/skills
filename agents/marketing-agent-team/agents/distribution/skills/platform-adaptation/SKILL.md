---
name: platform-adaptation
description: Adapt a finished video and its caption for each social network, including aspect ratio, caption length, hashtag rules, and cover choice, using the market configuration. Use this before scheduling every post, and whenever the same content must go to a different network. Trigger on questions about formatting, cropping, captions, or hashtags for a specific platform.
---

# Platform Adaptation

## Purpose

The same video can perform differently on each network because format, length, and caption conventions differ. This skill makes the adjustments without changing the content or the message.

## Procedure

1. Read the target network from the cadence slot.
2. Check the video's aspect ratio against the network's preferred format. If the video is 9:16 and the network supports it, keep it. If the network needs a different ratio, crop from the safe-zone layout in `Design.md` and never crop out the CTA text.
3. Check the video length against the network's maximum. If the video is too long, do not cut the script silently. Create a revision request for the Scriptwriter.
4. Adapt the caption:
   - keep the CTA sentence
   - shorten the caption to the network's visible length
   - move long text to the first line only if the network shows it before the "more" button
5. Apply hashtags from the market's conventions in `market.yaml` (for example, a fixed set of two to three tags). Never add hashtags that are not related to the content.
6. Choose the cover frame for the network. Use the frame the Video Producer selected, unless the network needs a different thumbnail size.
7. Save the adapted caption and crop next to the render, with the network name in the file name.

## Rules

- The CTA text and tracked link must stay the same across networks, so the post can still be attributed.
- Use the AI-disclosure label on every network that offers one, whenever `compliance.ai_disclosure` is true.
- Do not copy one network's conventions into another (for example, a long caption on a network that cuts captions after a short line).

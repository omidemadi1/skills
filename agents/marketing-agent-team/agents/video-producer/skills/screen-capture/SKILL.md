---
name: screen-capture
description: Record the product's real interface by running scripted steps in a seeded test account, so a demo video shows accurate screens with no personal data. Use this for the screen_capture route, for every demo of a digital product, and whenever a video must show how the product actually works. Trigger on requests to record, capture, or demonstrate an app or web product.
---

# Screen Capture

## Why this route

For software, a real capture is the only reliable proof. Generated interfaces are often wrong in small details, and wrong details erode trust. Every demo of the product uses this route.

## Inputs

- `capture_steps` for the shot, written in English, one action per step (for example, "open the export menu", "select PDF", "wait for the progress bar")
- The seeded test account and its data, from `config/product-brief.yaml` (`demo.test_account`) and `config/.env`
- The app version listed in the brief

## Procedure

1. Confirm the app version in the environment matches `product.current_version`. If it does not, stop and report to the Reviewer.
2. Reset the test account to the seeded state, so each capture is the same.
3. Run the steps with a scripted browser or device recorder. Record the screen at the target resolution, with a short pause before and after each action.
4. Hide the cursor movement that is not part of the demo, and remove any notification bars.
5. Check each clip for personal data, real email addresses, tokens, or keys. If any appear, discard the clip and fix the seeded data.
6. Save the captures as `s2_capture.mp4`, and log the version and steps used.

## Rules

- Never record a real user's account or data.
- Never record credentials on screen. Use a login that is already signed in, or hide the field.
- If the demo requires a step that cannot be scripted (for example, a manual login with a second factor), create a task with the exact steps for the owner to record, or change the demo to avoid that step.
- Keep captures under 15 seconds per shot. Use several shots for longer flows.

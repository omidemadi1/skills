# Technique library

Each entry is a language-neutral rule. Examples are shown in English and should be rewritten natively in the market language. Evidence starts as `instructor claim` and is upgraded by the Analyst through `technique-evidence`.

Technique IDs are used in the Production Package field `hook.technique`.

## Hooks

### `withheld-subject` (evidence: instructor claim)
Open a story or problem without naming the product. The product appears later as the answer.
- Use when: the audience is cold and the product is unfamiliar.
- Example shape: "One morning, a user lost a whole week of work. Here's what happened next..."
- Failure mode: the story is generic and does not connect to the product's outcome.

### `open-loop` (evidence: instructor claim)
End each beat on an unresolved point, so the viewer continues to the next beat.
- Use when: the video has four or more beats.
- Example shape: "The first attempt failed, but..."
- Failure mode: every beat ends on a cliffhanger, which makes the video tiring. Resolve one loop per beat.

### `direct-problem` (evidence: instructor claim)
Name a specific problem the viewer has, in the first sentence.
- Use when: the audience already knows the problem and wants a fix.
- Example shape: "Your exports keep crashing at 90 percent?"
- Failure mode: the problem is vague.

### `counterintuitive-warning` (evidence: instructor claim)
Warn against a common mistake, then show the correct approach.
- Use when: the content is educational or a tutorial.
- Example shape: "Stop doing X before you start a project. Here is what to do instead."
- Failure mode: the mistake is not common, so viewers do not recognise themselves.

## Structure

### `rule-of-three` (evidence: instructor claim)
Show three attempts or three examples. The third one turns the story.
- Use when: a narrative or a comparison.
- Failure mode: three attempts that repeat the same point.

### `concrete-proof` (evidence: instructor claim)
Replace a summary with one specific, sensory or measurable detail that proves the claim.
- Use when: any proof beat.
- Example shape: "The file opened in 2 seconds, not 40."
- Failure mode: a detail that cannot be verified. Use only details that are in the product brief or can be captured on screen.

### `before-after-contrast` (evidence: instructor claim)
Show the common approach, then the better approach, using the same situation.
- Use when: explaining why a product is better.
- Failure mode: a straw-man comparison. Use an approach that real users actually take.

### `itemized-breakdown` (evidence: instructor claim)
Break a total into named parts. Use it only when the parts are real and the total is correct.
- Use when: the offer has several components or the price needs justification.
- Failure mode: precision that is not real. This misleads buyers and can violate platform rules. The Reviewer checks this.

### `identity-payoff` (evidence: instructor claim)
End by linking the product to a value the viewer wants to hold.
- Use when: the funnel goal is `trust` or `direct_sale`.
- Failure mode: a value statement the product does not deliver.

## Notes

This library is the starting set. It is built from three lessons. Expand it by distilling the full corpus of lessons into rules of this same form. Record each new technique with an ID, a rule, a use case, a failure mode, and its evidence level.

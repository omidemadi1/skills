# Harness Audit Report Template

Use this exact section structure for `./harness-traces/<YYYYMMDD-HHMMSS>-<slug>.md`.
Every analytical statement must include an epistemic tag: `[OBSERVED]`, `[INFERRED]`, or `UNKNOWN / NOT OBSERVABLE`, with line/step citations (`[L12]`, `[Step 4]`).

```markdown
# Harness Audit: <Task or Session Title>

- **Audit ID:** `<YYYYMMDD-HHMMSS>-<slug>`
- **Mode:** `in-session` | `post-hoc`
- **Source / Harness:** `<harness name or "unknown / generic">`
- **Input Artifact:** `<path or "live session">`
- **Outcome:** `success` | `partial` | `failed` | `aborted`
- **Reasoning Visibility:** `explicit` | `partial` | `none (actions & outputs only)`
- **JSON Sidecar:** [<filename>.json](./<filename>.json)

## 1. Executive Summary

2–4 concise sentences summarizing:
- What the harness was asked to do and what it delivered.
- The core path it took to reach the conclusion.
- The single biggest strength and single biggest risk/blind spot observed.

## 2. Decision & Execution Flow

Visualize the trajectory as a Mermaid flowchart. Quote all node labels containing parentheses, brackets, colons, or punctuation. Distinguish dead ends and pivots clearly.

```mermaid
flowchart TD
    S0["Start: User Prompt"] --> S1["Initial Investigation"]
    S1 --> D1{"Decision Point"}
    D1 -->|"Chosen Path [OBSERVED]"| S2["Verify & Implement"]
    D1 -.->|"Rejected / Dead End"| X1["Abandoned Approach (Reason)"]
    S2 --> END["Final Deliverable"]
```

## 3. Chronological Timeline

| Step | Citation | Phase | Action / Tool | Key Finding / Outcome | Tag |
|---|---|---|---|---|---|
| 1 | `[L1-L14]` | Understand | Read prompt / inspect dir | Identified target files | `[OBSERVED]` |

## 4. Decision Log & Rejected Alternatives

Document each meaningful choice point:
- **Decision #1 — <Topic>** (`[OBSERVED]` / `[INFERRED]`, citation)
  - **Options Considered:** A vs. B (or `UNKNOWN / NOT OBSERVABLE` if unlogged)
  - **Chosen:** ...
  - **Rejected & Why:** ...
  - **Supporting Evidence:** ...

## 5. Evidence & Investigation Map

What the harness actually inspected before producing its answer:

| Target (File / Command / URL / Tool) | Purpose of Check | What It Revealed | Used in Final Output? | Citation |
|---|---|---|---|---|
| `path/to/file` | Check schema | Found field X | Yes | `[Step 3 / L45]` |

## 6. Dead Ends, Retries & Error Recovery

List failed attempts, tool errors, backtracking, or loops:
- **Dead End / Retry #1:** What failed, error signal, how many retries, and how the harness pivoted (or failed to recover).

*(If none occurred, state `None observed [OBSERVED]`.)*

## 7. Assumptions & Blind Spots

### Unverified Assumptions
- Claims or premises the harness acted on without checking (`[OBSERVED]` / `[INFERRED]`).

### What Was NOT Checked (Blind Spots)
- Relevant files, edge cases, tests, runtime checks, or alternative explanations skipped.

## 8. Harness & Context Mechanics Audit

- **Tool Efficiency:** Total tool calls, error rate, redundant reads/commands, and batching behavior.
- **Context & Prompt Steering:** How system instructions, active skills, rules, tool schemas, or context limits visibly shaped the agent's choices (`[OBSERVED]` / `[INFERRED]`, or `UNKNOWN / NOT OBSERVABLE`).
- **Verification Discipline:** Did the harness verify its final claims/edits after the last change, or extrapolate?

## 9. Output Traceability

Map major claims or deliverables in the final output back to their backing evidence:

| Final Output Claim / Deliverable | Backing Evidence | Verification Status | Gap / Risk |
|---|---|---|---|
| Implemented X / Concluded Y | `[Step 5, Step 7]` | `verified` / `partially-verified` / `unverified` | None / Missing runtime test |
```

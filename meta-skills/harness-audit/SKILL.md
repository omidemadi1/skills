---
name: harness-audit
description: >-
  Record, reconstruct, and audit the decision-making process, investigation trail,
  dead ends, and harness mechanics of AI agents and coding harnesses. Use ONLY when
  the user explicitly asks to trace, audit, record, or reverse-engineer how an agent
  or harness reached a result, what it checked, what alternatives it considered or
  rejected, or to analyze a session log/transcript (e.g., "audit this harness run",
  "trace your thought process", "analyze what this agent checked", "@harness-audit").
---

# Harness Audit

Produce an audit-grade reconstruction of how an AI agent or harness reached an output: what it investigated, what evidence it gathered, which paths it considered or rejected, where it hit dead ends, what it missed, and how harness/prompt constraints steered execution.

## Core Rules

1. **Epistemic Rigor (MANDATORY):** Never invent plausible internal thoughts to fill gaps. Every analytical claim MUST carry one of three tags:
   - `[OBSERVED]` — directly stated in visible reasoning, explicit checkpoint notes, tool calls, or tool outputs (cite step/line ID, e.g., `[L42]` or `[Step 4]`).
   - `[INFERRED]` — logically deduced from the sequence of observed actions/outputs (must cite the exact supporting `[OBSERVED]` steps/lines).
   - `UNKNOWN / NOT OBSERVABLE` — internal reasoning was redacted or not logged and cannot be reliably inferred from actions.
2. **English Outputs:** Write both the Markdown audit report and the JSON sidecar in clear, technical English.
3. **File-Only Delivery:** Save outputs to disk and keep chat uncluttered. Reply with only clickable links to both generated files and a single-line summary takeaway.
4. **Output Paths:** Unless the user specifies a different path, save both files under `./harness-traces/` in the active workspace root:
   - `./harness-traces/<YYYYMMDD-HHMMSS>-<slug>.md`
   - `./harness-traces/<YYYYMMDD-HHMMSS>-<slug>.json`

## Operating Modes

Determine which mode applies before proceeding:

### Mode A: In-Session Live Capture

Use when the user asks you to record/audit your own reasoning and investigation process while executing a task.

1. **Work Normally with Lightweight Checkpoints:** Do not slow down minor read/search calls. Only record concise mental or scratch checkpoints at meaningful inflection points:
   - Initial goal decomposition & constraints identified
   - Hypotheses formed or invalidated
   - Non-trivial architectural/tool choices (and alternatives rejected)
   - Dead ends, failed commands, retries, and pivots
   - Key evidence discovered (files, symbols, test results) and deliberate omissions
2. **Protect Against Compaction:** For long multi-phase tasks, append brief structured checkpoint bullets to a scratch note if needed so early decisions survive context compaction.
3. **Synthesize at Completion:** After completing the primary task, load `references/report-template.md` and `references/trace-schema.json`, then generate both the `.md` report and `.json` sidecar before your final reply.

### Mode B: Post-Hoc Transcript / Log Audit

Use when the user provides a finished session log, transcript file (JSONL, JSON, Markdown, plain text), directory of logs, or pasted execution trace from any harness.

1. **Normalize First with `scripts/parse_trace.py`:** For any log file (especially JSON/JSONL or logs over ~150 lines; if given a directory, list its log files first and pass the target file), run the parser script first so you get exact tool/error/retry counts, reasoning visibility stats, and a compact timeline without flooding your context window:
   ```bash
   python3 <skill-dir>/scripts/parse_trace.py <input-path>
   ```
   - Use `--format json` if you want structured event data directly.
   - Use `--events-range START:END` (e.g., `15:40`) to inspect specific turns or large tool outputs in higher detail (`--max-preview 1200`).
   - If the user pasted raw text directly into chat, analyze it directly (or pipe/save to a temp file and run the parser if long).
2. **Check Reasoning Visibility:** Note immediately from parser output whether explicit reasoning/thinking blocks are present. If absent, rely strictly on `[OBSERVED]` tool calls/outputs and explicitly tagged `[INFERRED]` transitions.
3. **Read Reference Formats:** Load `references/report-template.md` and `references/trace-schema.json` before writing outputs.
4. **Generate Dual Output:** Write both `<timestamp>-<slug>.md` and `<timestamp>-<slug>.json` under `./harness-traces/`.

## 4-Layer Audit Framework (+ Harness Mechanics)

Cover all five areas in both the Markdown report and JSON sidecar:

1. **Chronological Execution Timeline:** Ordered phases and discrete steps showing how the run progressed from initial prompt to final deliverable.
2. **Decision Tree & Rejected Alternatives:** Key branch points, hypotheses tested, options rejected (and why), plus a Mermaid `flowchart TD` showing branches, dead ends, pivots, and the chosen path.
3. **Evidence & Investigation Map:** Every file, symbol, command, URL, or data source inspected, what each check revealed, and how it shaped the final output.
4. **Dead Ends, Retries & Blind Spots:** Failed tool calls, retry loops, unverified assumptions, claims in the final output lacking verification, and relevant areas that were *never* checked.
5. **Harness & Context Mechanics:** Tool-selection efficiency, redundant reads/searches, context/token pressure signals, error-recovery patterns, and how system prompts, skills, rules, or harness guardrails steered behavior.

## Final Self-Check Before Replying

- Are both `.md` and `.json` files saved in `./harness-traces/` (or the user-requested path)?
- Does the `.md` report include a valid Mermaid `flowchart TD` (with special characters inside node labels quoted, e.g. `n1["Check config (JSON)"]`)?
- Is every non-obvious claim tagged `[OBSERVED]`, `[INFERRED]`, or `UNKNOWN / NOT OBSERVABLE` with step/line citations?
- Does the `.json` file validate as clean JSON matching `references/trace-schema.json`?
- Is the chat reply concise — only the file links and one takeaway line?

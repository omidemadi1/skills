---
name: playbook
description: Turns a task an agent executed (install, setup, configuration, deployment, migration, fix; local or over SSH) into a minimal, replayable step-by-step playbook .md file with a Mermaid flowchart showing the execution path and error branches, so a person can follow it by hand later without the agent. Use whenever the user says "playbook", "document what you did", "write this up as steps", "so I can redo this myself", "record the process", or finishes any multi-step system or dev task and wants it captured, even if they never say the word "playbook".
---

# Playbook

Convert what an agent executed into a **Mermaid flowchart** plus the **fewest actions a person must perform** to get the same result. The reader opens the file, sees the execution path and where errors branched off, and follows the steps top to bottom. Nothing else is in it.

A playbook is not a log, a report, or a troubleshooting write-up. The step list contains only the actions that *change* things to reach the goal; failed attempts and deviations belong strictly in the flowchart's branch nodes.

## What goes in

- **Mermaid flowchart** at the top (right under the title): maps the sequential working steps and marks where the execution branched off due to an error or condition (e.g., an error node leading to the fix/workaround, or a dead-end attempt).
- Actions that change the system or produce the result: installs, edits, file contents, settings, UI clicks, downloads.
- A command that only *reads* (find a PID, list a disk) **only if** a later step needs its output (`fuser -v /dev/video0` then `kill -9 <PID>`).
- Placeholders for anything the reader must fill in.

## What never goes in

- **Connecting to the machine.** No `ssh ...`, no "log in", no "open a terminal". The reader already knows how to reach their machine. Write commands as typed on the target.
- **Verification and testing.** No "Verify" / "Test" / "Confirm" steps, no expected output, no log greps, no `systemctl status`, no `hello-world` runs, no "should return nothing". Exception: when the task itself is to run or launch something, that action is a normal step.
- **Access and privilege checks** (`sudo -v`, `whoami`, "confirm sudo access"). Just use `sudo` where needed.
- **Context about the machine**: OS, distro, hostname, IP, username, versions, hardware, uid. The one exception is a requirement that changes the steps (e.g. "Debian only" because commands differ), stated in the title.
- **Report sections**: Problem, Target, Diagnosis, Root Cause, Results, Verification, Notes, Summary, Why.
- **Explanations and rationale.** Not "X was missing because...". If a command needs a label, use a short trailing `# comment` (a few words).
- **Failed attempts in the numbered list.** Keep failed attempts, retries, and the errors that caused deviations out of the numbered steps—show those branches only in the Mermaid flowchart.
- Exploration and diagnostics that no later step depends on.
- Optional extras the user did not ask for ("optional: install a GUI viewer").
- Prerequisites section, unless there is a real item the reader must obtain first (a download, a BIOS setting). Never list generic things (SSH, sudo, internet).

## Workflow

1. **Collect** what was actually executed in the session—both the working path and any errors or dead ends where the workflow branched.
2. **Reduce to the working path** using the lists above. For a fix, this usually shrinks to a few steps: the action that fixed it, plus any lookup it depends on.
3. **Map the Mermaid flowchart.**
   - Use `flowchart TD` inside a ` ```mermaid ` fenced block immediately after the `##` title.
   - Keep node labels short (action or step number + label).
   - Represent deviations explicitly: show the step or trigger where the path branched, the specific error or condition on the edge/node (e.g., `-->|Error: port in use| E1[Kill existing PID]`), and how it either resolved back into the main path or terminated as a dead end.
   - If the execution had zero errors or branches, still include a clean linear `flowchart TD` of the steps.
4. **Rewrite each working action as a human step.**
   - Commands as typed on the target machine. Remove transport wrappers (`ssh user@host "..."`, `docker exec`, `sudo -S` password piping, heredocs through ssh).
   - Split `&&` / `;` / pipe chains into separate steps when each does a distinct thing. Merge trivially related commands (two `pacman -S` calls) only when a comment isn't needed to tell them apart.
   - Long or complex command strings and inline scripts are not pasted. Give the file path plus what goes in it. Short config (about 10 lines or fewer) goes in a fenced block; larger content becomes "Insert the JSON config in this file". The step must still be doable by a person.
   - Drop agent-only flags like `--noconfirm` unless they matter to a human.
   - UI actions use breadcrumbs: `Datacenter > Node > Disks > Create`.
5. **Generalize.** Machine-specific values and PIDs become `<Angle-Case-Placeholders>`. Never write real passwords, tokens or keys; use `<API-Token>`. If the user's own files contain secrets, mention it in one line after delivering.
6. **Save** as `.md`, Title Case name for the task (`Install Docker on Debian.md`), in `/mnt/user-data/outputs/`, and present it. Reply in one or two sentences.

## Format

Terse. No intro paragraph, no closing summary.

- Title as `##` (e.g. `## Fix Webcam Not Opening`).
- ` ```mermaid ` flowchart directly below the title, separated from the steps by `---` (or `###` phase headers when the task has clearly separate stages).
- Numbered steps; nested numbered sub-steps for actions inside a step.
- Commands in inline backticks; multi-line commands and file contents in fenced blocks with a language tag.
- `==highlighted line==` only for something the reader would otherwise get wrong (a replace-this warning, a required reboot). Never for verification.
- Mark a step `(unverified)` only if it never ran successfully.
- Small tasks: flowchart + flat numbered list with no phase headers.

## Updating an existing playbook

Edit in place: update the Mermaid flowchart and changed steps, keep numbering clean, leave no old method or "previously" notes. One file per task.

## Self-check before delivering

- Does the ` ```mermaid ` flowchart appear right under the title and clearly label any error or condition that caused a branch?
- Is there any ssh/connect step, sudo check, or verify/test step? Delete it.
- Is there any failed attempt or prose explanation *why* in the numbered steps? Delete it (keep error branches in the flowchart only).
- Is there any OS, hostname, IP, username, or version info? Delete it.
- Is every remaining numbered step something that changes the system or feeds the next step?
- Any secret or real token? Replace it.

See `references/example.md` for before/after.

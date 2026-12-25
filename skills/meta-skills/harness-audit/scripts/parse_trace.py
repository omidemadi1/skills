#!/usr/bin/env python3
"""Normalize AI agent / harness transcripts (JSONL, JSON, Markdown, plain text)
into a compact timeline, tool/error metrics, and reasoning-visibility summary.

Stdlib-only. Designed to keep analyzer context windows small on large traces.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

PATH_RE = re.compile(r"(?:~|/|\./|\.\./)[A-Za-z0-9_.\-/]+(?:\.[A-Za-z0-9]+)?")
URL_RE = re.compile(r"https?://[^\s)\]>\"']+")
ERROR_TEXT_RE = re.compile(
    r"(?:command exited with code [1-9]\d*|traceback \(most recent call last\)|"
    r"\berror\b[:\s]|\bexception\b[:\s]|\bfailed\b[:\s]|\bpermission denied\b)",
    re.IGNORECASE,
)
ROLE_HEADER_RE = re.compile(
    r"^(?:#{1,4}\s*)?(?:\*\*)?"
    r"(user|human|assistant|model|agent|system|developer|thinking|thought|reasoning|"
    r"tool(?:\s*call|\s*result|\s*output)?|action|observation|error)"
    r"(?:\*\*)?\s*[:\-]\s*(.*)$",
    re.IGNORECASE,
)

CONTAINER_KEYS = (
    "messages",
    "events",
    "turns",
    "history",
    "steps",
    "transcript",
    "items",
    "records",
)


def truncate(text: str, max_len: int) -> str:
    """Collapse excessive whitespace and truncate text to max_len characters."""
    cleaned = re.sub(r"\s+", " ", text).strip()
    if max_len <= 0 or len(cleaned) <= max_len:
        return cleaned
    return cleaned[: max(0, max_len - 3)] + "..."


def stringify_value(val: Any) -> str:
    """Convert arbitrary JSON content into readable text."""
    if val is None:
        return ""
    if isinstance(val, str):
        return val
    if isinstance(val, list):
        parts = [stringify_value(item) for item in val]
        return "\n".join(p for p in parts if p)
    if isinstance(val, dict):
        for key in ("text", "thinking", "reasoning", "content", "output", "message", "summary"):
            if key in val and isinstance(val[key], (str, list, dict)):
                extracted = stringify_value(val[key])
                if extracted:
                    return extracted
        return json.dumps(val, ensure_ascii=False)
    return str(val)


def is_error_payload(obj: dict[str, Any], text: str) -> bool:
    """Detect whether a structured event or text block represents an error."""
    if obj.get("is_error") is True or obj.get("error"):
        return True
    status = str(obj.get("status", "")).lower()
    if status in {"error", "failed", "failure"}:
        return True
    exit_code = obj.get("exit_code", obj.get("exitCode"))
    if isinstance(exit_code, int) and exit_code != 0:
        return True
    return bool(ERROR_TEXT_RE.search(text))


def normalize_structured_record(obj: Any, citation: str) -> list[dict[str, Any]]:
    """Extract one or more normalized events from a parsed JSON object."""
    if not isinstance(obj, dict):
        text = stringify_value(obj)
        return [
            {
                "citation": citation,
                "kind": "other",
                "role": "unknown",
                "tool": None,
                "target": None,
                "is_error": bool(ERROR_TEXT_RE.search(text)),
                "text": text,
            }
        ]

    # Unwrap common nested envelopes (e.g. Claude Code {"type": ..., "message": {...}}, Codex {"payload": {...}})
    outer_type = str(obj.get("type", obj.get("event", ""))).lower()
    inner = obj.get("message") if isinstance(obj.get("message"), dict) else None
    if inner is None and isinstance(obj.get("payload"), dict):
        inner = obj["payload"]

    target_obj = inner if inner is not None else obj
    role = str(target_obj.get("role") or obj.get("role") or outer_type or "unknown").lower()

    events: list[dict[str, Any]] = []

    # 1. Explicit reasoning / thinking fields on the record
    for rkey in ("thinking", "reasoning", "reasoning_content", "thought"):
        if target_obj.get(rkey):
            rtext = stringify_value(target_obj[rkey])
            if rtext.strip():
                events.append(
                    {
                        "citation": citation,
                        "kind": "thinking",
                        "role": role,
                        "tool": None,
                        "target": None,
                        "is_error": False,
                        "text": rtext,
                    }
                )

    # 2. Explicit OpenAI-style tool_calls array
    tool_calls = target_obj.get("tool_calls") or obj.get("tool_calls")
    if isinstance(tool_calls, list):
        for tc in tool_calls:
            if not isinstance(tc, dict):
                continue
            fn = tc.get("function") if isinstance(tc.get("function"), dict) else tc
            tname = str(fn.get("name") or tc.get("name") or "unknown_tool")
            targs = fn.get("arguments") or tc.get("input") or tc.get("args") or ""
            arg_str = stringify_value(targs)
            events.append(
                {
                    "citation": citation,
                    "kind": "tool_call",
                    "role": "assistant",
                    "tool": tname,
                    "target": extract_primary_target(arg_str),
                    "is_error": False,
                    "text": f"{tname}({arg_str})",
                }
            )

    # 3. Single function/tool call record (Codex / flat event streams)
    if outer_type in {"function_call", "tool_call", "tool_use"} or target_obj.get("type") in {
        "function_call",
        "tool_call",
        "tool_use",
    }:
        tname = str(target_obj.get("name") or target_obj.get("tool") or target_obj.get("tool_name") or "unknown_tool")
        targs = target_obj.get("arguments") or target_obj.get("input") or target_obj.get("args") or ""
        arg_str = stringify_value(targs)
        events.append(
            {
                "citation": citation,
                "kind": "tool_call",
                "role": "assistant",
                "tool": tname,
                "target": extract_primary_target(arg_str),
                "is_error": False,
                "text": f"{tname}({arg_str})",
            }
        )
        return events

    # 4. Single tool result record
    inner_type = str(target_obj.get("type", "")).lower()
    if outer_type in {"function_call_output", "tool_result", "tool_output"} or inner_type in {
        "function_call_output",
        "tool_result",
        "tool_output",
    } or role == "tool":
        tname = target_obj.get("name") or target_obj.get("tool") or target_obj.get("tool_name")
        out_text = stringify_value(
            target_obj.get("output") or target_obj.get("content") or target_obj.get("result") or target_obj
        )
        err = is_error_payload(target_obj, out_text) or is_error_payload(obj, out_text)
        events.append(
            {
                "citation": citation,
                "kind": "tool_result",
                "role": "tool",
                "tool": str(tname) if tname else None,
                "target": extract_primary_target(out_text),
                "is_error": err,
                "text": out_text,
            }
        )
        return events

    # 5. Content blocks list (Anthropic / multimodal messages)
    content = target_obj.get("content")
    if isinstance(content, list):
        for block in content:
            if not isinstance(block, dict):
                btext = stringify_value(block)
                if btext.strip():
                    events.append(
                        {
                            "citation": citation,
                            "kind": classify_role(role),
                            "role": role,
                            "tool": None,
                            "target": extract_primary_target(btext),
                            "is_error": is_error_payload(target_obj, btext),
                            "text": btext,
                        }
                    )
                continue

            btype = str(block.get("type", "")).lower()
            if btype in {"thinking", "reasoning"}:
                btext = stringify_value(block.get("thinking") or block.get("reasoning") or block.get("text") or block)
                events.append(
                    {
                        "citation": citation,
                        "kind": "thinking",
                        "role": role,
                        "tool": None,
                        "target": None,
                        "is_error": False,
                        "text": btext,
                    }
                )
            elif btype in {"tool_use", "tool_call", "function_call"}:
                tname = str(block.get("name") or block.get("tool") or "unknown_tool")
                targs = stringify_value(block.get("input") or block.get("arguments") or "")
                events.append(
                    {
                        "citation": citation,
                        "kind": "tool_call",
                        "role": "assistant",
                        "tool": tname,
                        "target": extract_primary_target(targs),
                        "is_error": False,
                        "text": f"{tname}({targs})",
                    }
                )
            elif btype in {"tool_result", "tool_output"}:
                tname = block.get("name") or block.get("tool")
                btext = stringify_value(block.get("content") or block.get("output") or block)
                err = is_error_payload(block, btext)
                events.append(
                    {
                        "citation": citation,
                        "kind": "tool_result",
                        "role": "tool",
                        "tool": str(tname) if tname else None,
                        "target": extract_primary_target(btext),
                        "is_error": err,
                        "text": btext,
                    }
                )
            else:
                btext = stringify_value(block)
                if btext.strip():
                    events.append(
                        {
                            "citation": citation,
                            "kind": classify_role(role),
                            "role": role,
                            "tool": None,
                            "target": extract_primary_target(btext),
                            "is_error": is_error_payload(block, btext),
                            "text": btext,
                        }
                    )
        if events:
            return events

    # 6. Plain string content or fallback record
    if content is not None or not events:
        text = stringify_value(content if content is not None else target_obj)
        if text.strip() or not events:
            events.append(
                {
                    "citation": citation,
                    "kind": classify_role(role),
                    "role": role,
                    "tool": target_obj.get("tool") or target_obj.get("name"),
                    "target": extract_primary_target(text),
                    "is_error": is_error_payload(target_obj, text) or is_error_payload(obj, text),
                    "text": text,
                }
            )
    return events


def classify_role(role: str) -> str:
    """Map varied role strings to normalized event kinds."""
    r = role.lower()
    if any(k in r for k in ("think", "reason", "thought")):
        return "thinking"
    if any(k in r for k in ("user", "human")):
        return "user"
    if any(k in r for k in ("assistant", "model", "agent")):
        return "assistant"
    if any(k in r for k in ("system", "developer")):
        return "system"
    if "tool" in r:
        return "tool_result" if "result" in r or "out" in r else "tool_call"
    if "error" in r:
        return "error"
    return "other"


def extract_primary_target(text: str) -> str | None:
    """Extract the most likely file path or URL from a tool argument/text."""
    if not text:
        return None
    url_match = URL_RE.search(text)
    if url_match:
        return url_match.group(0)
    path_match = PATH_RE.search(text)
    if path_match:
        return path_match.group(0)
    return None


def parse_jsonl(lines: list[str]) -> list[dict[str, Any]]:
    events: list[dict[str, Any]] = []
    for idx, raw in enumerate(lines, start=1):
        stripped = raw.strip()
        if not stripped:
            continue
        citation = f"L{idx}"
        try:
            obj = json.loads(stripped)
            events.extend(normalize_structured_record(obj, citation))
        except json.JSONDecodeError:
            events.append(
                {
                    "citation": citation,
                    "kind": "error" if ERROR_TEXT_RE.search(stripped) else "other",
                    "role": "raw",
                    "tool": None,
                    "target": extract_primary_target(stripped),
                    "is_error": bool(ERROR_TEXT_RE.search(stripped)),
                    "text": stripped,
                }
            )
    return events


def parse_json_doc(raw_text: str) -> list[dict[str, Any]]:
    data = json.loads(raw_text)
    events: list[dict[str, Any]] = []
    if isinstance(data, list):
        for idx, item in enumerate(data, start=1):
            events.extend(normalize_structured_record(item, f"item:{idx}"))
        return events
    if isinstance(data, dict):
        for key in CONTAINER_KEYS:
            if isinstance(data.get(key), list):
                for idx, item in enumerate(data[key], start=1):
                    events.extend(normalize_structured_record(item, f"{key}:{idx}"))
                return events
        return normalize_structured_record(data, "root")
    return normalize_structured_record(data, "root")


def parse_text_or_markdown(lines: list[str]) -> list[dict[str, Any]]:
    events: list[dict[str, Any]] = []
    cur_kind = "other"
    cur_role = "raw"
    cur_start = 1
    buf: list[str] = []

    def flush(end_line: int) -> None:
        nonlocal buf
        text = "\n".join(buf).strip()
        if not text:
            buf = []
            return
        cit = f"L{cur_start}" if cur_start == end_line else f"L{cur_start}-L{end_line}"
        events.append(
            {
                "citation": cit,
                "kind": cur_kind,
                "role": cur_role,
                "tool": None,
                "target": extract_primary_target(text),
                "is_error": bool(ERROR_TEXT_RE.search(text)),
                "text": text,
            }
        )
        buf = []

    for idx, line in enumerate(lines, start=1):
        m = ROLE_HEADER_RE.match(line.strip())
        if m:
            flush(idx - 1)
            raw_role = m.group(1).lower()
            cur_role = raw_role
            if raw_role in {"action", "tool", "tool call", "tool_call"}:
                cur_kind = "tool_call"
            elif raw_role in {"observation", "tool result", "tool output", "tool_result"}:
                cur_kind = "tool_result"
            else:
                cur_kind = classify_role(raw_role)
            cur_start = idx
            remainder = m.group(2).strip()
            if remainder:
                buf.append(remainder)
        else:
            buf.append(line.rstrip("\n"))

    flush(len(lines))
    return events


def detect_and_parse(raw_text: str, suffix: str) -> tuple[str, list[dict[str, Any]]]:
    stripped = raw_text.lstrip()
    lines = raw_text.splitlines()

    if suffix == ".jsonl":
        return "jsonl", parse_jsonl(lines)

    if suffix == ".json" or stripped.startswith("{") or stripped.startswith("["):
        # Distinguish single JSON document from JSONL (multiple JSON objects per line)
        try:
            events = parse_json_doc(raw_text)
            return "json", events
        except json.JSONDecodeError:
            non_empty = [ln for ln in lines if ln.strip()]
            json_lines = 0
            for ln in non_empty[:10]:
                try:
                    json.loads(ln)
                    json_lines += 1
                except json.JSONDecodeError:
                    pass
            if json_lines >= max(1, len(non_empty[:10]) // 2):
                return "jsonl", parse_jsonl(lines)

    fmt = "markdown" if suffix == ".md" else "text"
    return fmt, parse_text_or_markdown(lines)


def compute_metrics(events: list[dict[str, Any]]) -> dict[str, Any]:
    kind_counts: Counter[str] = Counter()
    tools: dict[str, dict[str, int]] = defaultdict(lambda: {"calls": 0, "errors": 0})
    referenced_paths: list[str] = []
    seen_targets: set[str] = set()
    suspected_retries: list[dict[str, Any]] = []
    redundant_checks: list[dict[str, Any]] = []

    last_tool_sig: tuple[str, str] | None = None
    last_tool_errored = False
    successful_sigs: dict[tuple[str, str], str] = {}
    last_called_tool: str | None = None
    thinking_chars = 0

    for idx, ev in enumerate(events, start=1):
        ev["step"] = idx
        kind = ev["kind"]
        kind_counts[kind] += 1
        if kind == "thinking":
            thinking_chars += len(ev["text"])

        if ev.get("target") and ev["target"] not in seen_targets:
            seen_targets.add(ev["target"])
            referenced_paths.append(ev["target"])

        for match in PATH_RE.findall(ev["text"]):
            if match not in seen_targets and len(referenced_paths) < 100:
                seen_targets.add(match)
                referenced_paths.append(match)

        if kind == "tool_call":
            tname = ev.get("tool") or "unknown_tool"
            tools[tname]["calls"] += 1
            last_called_tool = tname
            sig = (tname, ev.get("target") or truncate(ev["text"], 120))
            if last_tool_sig == sig and last_tool_errored:
                suspected_retries.append(
                    {"step": idx, "citation": ev["citation"], "tool": tname, "signature": sig[1]}
                )
            elif sig in successful_sigs:
                redundant_checks.append(
                    {
                        "step": idx,
                        "citation": ev["citation"],
                        "tool": tname,
                        "first_seen": successful_sigs[sig],
                        "signature": sig[1],
                    }
                )
            last_tool_sig = sig
            last_tool_errored = False
        elif kind == "tool_result":
            tname = ev.get("tool") or last_called_tool or "unknown_tool"
            if ev.get("is_error"):
                tools[tname]["errors"] += 1
                last_tool_errored = True
            elif last_tool_sig is not None:
                successful_sigs.setdefault(last_tool_sig, ev["citation"])

    thinking_count = kind_counts.get("thinking", 0)
    if thinking_count > 0:
        reasoning_visibility = "explicit"
    else:
        reasoning_visibility = "none"

    return {
        "total_events": len(events),
        "event_counts": dict(kind_counts),
        "reasoning_visibility": reasoning_visibility,
        "thinking_blocks": thinking_count,
        "thinking_chars": thinking_chars,
        "total_tool_calls": sum(v["calls"] for v in tools.values()),
        "failed_tool_calls": sum(v["errors"] for v in tools.values()),
        "tools_by_name": dict(tools),
        "suspected_retries": suspected_retries,
        "redundant_checks": redundant_checks,
        "referenced_targets": referenced_paths[:50],
    }


def render_markdown(
    source_name: str,
    fmt: str,
    metrics: dict[str, Any],
    events: list[dict[str, Any]],
    max_preview: int,
    event_range: tuple[int, int] | None,
) -> str:
    out: list[str] = [
        f"# Normalized Trace Summary: `{source_name}`",
        "",
        f"- **Detected Format:** `{fmt}`",
        f"- **Total Normalized Events:** {metrics['total_events']}",
        f"- **Reasoning Visibility:** `{metrics['reasoning_visibility']}` "
        f"({metrics['thinking_blocks']} blocks, {metrics['thinking_chars']} chars)",
        f"- **Total Tool Calls / Errors:** {metrics['total_tool_calls']} / {metrics['failed_tool_calls']}",
        f"- **Suspected Retries:** {len(metrics['suspected_retries'])}",
        f"- **Redundant Identical Checks:** {len(metrics['redundant_checks'])}",
        "",
        "## Tool Usage Breakdown",
        "",
    ]
    if metrics["tools_by_name"]:
        out.extend(["| Tool | Calls | Errors |", "|---|---|---|"])
        for tname, counts in sorted(metrics["tools_by_name"].items(), key=lambda kv: -kv[1]["calls"]):
            out.append(f"| `{tname}` | {counts['calls']} | {counts['errors']} |")
    else:
        out.append("_No explicit structured tool calls detected._")

    out.extend(["", "## Suspected Retries & Redundant Checks", ""])
    if metrics["suspected_retries"] or metrics["redundant_checks"]:
        for r in metrics["suspected_retries"]:
            out.append(f"- **Retry** at step {r['step']} (`{r['citation']}`): `{r['tool']}` -> `{r['signature']}`")
        for r in metrics["redundant_checks"]:
            out.append(
                f"- **Redundant** at step {r['step']} (`{r['citation']}`, first at `{r['first_seen']}`): "
                f"`{r['tool']}` -> `{r['signature']}`"
            )
    else:
        out.append("_None detected automatically._")

    out.extend(["", "## Referenced Targets (Sample)", ""])
    if metrics["referenced_targets"]:
        for tgt in metrics["referenced_targets"][:30]:
            out.append(f"- `{tgt}`")
    else:
        out.append("_No file paths or URLs extracted._")

    start_idx, end_idx = event_range if event_range else (1, len(events))
    sliced = [ev for ev in events if start_idx <= ev["step"] <= end_idx]

    out.extend(["", f"## Normalized Timeline (Steps {start_idx}–{end_idx})", ""])
    out.append("| Step | Citation | Kind | Tool / Target | Err | Preview |")
    out.append("|---|---|---|---|---|---|")
    for ev in sliced:
        tool_col = ev.get("tool") or ev.get("role") or "-"
        if ev.get("target") and ev["target"] not in str(tool_col):
            tool_col = f"{tool_col}: `{truncate(ev['target'], 40)}`"
        err_col = "ERR" if ev.get("is_error") else "-"
        preview = truncate(ev["text"], max_preview).replace("|", "\\|")
        out.append(f"| {ev['step']} | `{ev['citation']}` | `{ev['kind']}` | {tool_col} | {err_col} | {preview} |")

    return "\n".join(out) + "\n"


def parse_range(spec: str | None) -> tuple[int, int] | None:
    if not spec:
        return None
    parts = spec.split(":", 1)
    if len(parts) != 2:
        raise argparse.ArgumentTypeError("Range must be START:END (e.g. 1:50)")
    return int(parts[0]), int(parts[1])


def main() -> int:
    parser = argparse.ArgumentParser(description="Normalize agent/harness logs for harness-audit.")
    parser.add_argument("input", help="Path to transcript/log file, or '-' for stdin.")
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown")
    parser.add_argument("--max-preview", type=int, default=200, help="Max preview chars per event.")
    parser.add_argument("--events-range", type=parse_range, default=None, help="Slice steps START:END.")
    parser.add_argument("--output", default="-", help="Output path or '-' for stdout.")
    args = parser.parse_args()

    if args.input == "-":
        raw_text = sys.stdin.read()
        source_name = "stdin"
        suffix = ""
    else:
        path = Path(args.input)
        if not path.exists():
            print(f"Error: input path does not exist: {path}", file=sys.stderr)
            return 1
        if path.is_dir():
            print(f"Error: expected a file or '-', got directory: {path}", file=sys.stderr)
            return 1
        raw_text = path.read_text(encoding="utf-8", errors="replace")
        source_name = str(path)
        suffix = path.suffix.lower()

    fmt, events = detect_and_parse(raw_text, suffix)
    metrics = compute_metrics(events)

    if args.format == "json":
        start_idx, end_idx = args.events_range if args.events_range else (1, len(events))
        sliced_events = [
            {**ev, "text": truncate(ev["text"], args.max_preview)}
            for ev in events
            if start_idx <= ev["step"] <= end_idx
        ]
        rendered = json.dumps(
            {
                "source": source_name,
                "format_detected": fmt,
                "metrics": metrics,
                "events": sliced_events,
            },
            indent=2,
            ensure_ascii=False,
        )
    else:
        rendered = render_markdown(source_name, fmt, metrics, events, args.max_preview, args.events_range)

    if args.output == "-":
        sys.stdout.write(rendered)
    else:
        Path(args.output).write_text(rendered, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

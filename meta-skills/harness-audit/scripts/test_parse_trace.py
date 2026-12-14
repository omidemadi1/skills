#!/usr/bin/env python3
"""Unit tests for parse_trace.py across JSONL, JSON, Markdown, and CLI modes."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import parse_trace  # noqa: E402


class TestParseTrace(unittest.TestCase):
    def test_anthropic_jsonl_with_thinking_retry_and_redundant(self) -> None:
        lines = [
            json.dumps({"type": "user", "message": {"role": "user", "content": "Fix config.json"}}),
            json.dumps(
                {
                    "type": "assistant",
                    "message": {
                        "role": "assistant",
                        "content": [
                            {"type": "thinking", "thinking": "Let me inspect ./config.json first."},
                            {"type": "tool_use", "name": "Read", "input": {"path": "./config.json"}},
                        ],
                    },
                }
            ),
            json.dumps(
                {
                    "type": "user",
                    "message": {
                        "role": "user",
                        "content": [{"type": "tool_result", "is_error": True, "content": "Permission denied"}],
                    },
                }
            ),
            json.dumps(
                {
                    "type": "assistant",
                    "message": {
                        "role": "assistant",
                        "content": [{"type": "tool_use", "name": "Read", "input": {"path": "./config.json"}}],
                    },
                }
            ),
            json.dumps(
                {
                    "type": "user",
                    "message": {
                        "role": "user",
                        "content": [{"type": "tool_result", "is_error": False, "content": '{"port": 8080}'}],
                    },
                }
            ),
            json.dumps(
                {
                    "type": "assistant",
                    "message": {
                        "role": "assistant",
                        "content": [{"type": "tool_use", "name": "Read", "input": {"path": "./config.json"}}],
                    },
                }
            ),
            json.dumps(
                {
                    "type": "user",
                    "message": {
                        "role": "user",
                        "content": [{"type": "tool_result", "is_error": False, "content": '{"port": 8080}'}],
                    },
                }
            ),
        ]
        raw = "\n".join(lines)
        fmt, events = parse_trace.detect_and_parse(raw, ".jsonl")
        self.assertEqual(fmt, "jsonl")
        metrics = parse_trace.compute_metrics(events)
        self.assertEqual(metrics["reasoning_visibility"], "explicit")
        self.assertEqual(metrics["thinking_blocks"], 1)
        self.assertEqual(metrics["total_tool_calls"], 3)
        self.assertEqual(metrics["failed_tool_calls"], 1)
        self.assertEqual(len(metrics["suspected_retries"]), 1)
        self.assertEqual(len(metrics["redundant_checks"]), 1)
        self.assertIn("./config.json", metrics["referenced_targets"])

    def test_codex_response_item_jsonl_without_thinking(self) -> None:
        lines = [
            json.dumps({"type": "response_item", "payload": {"role": "user", "content": "Run tests"}}),
            json.dumps(
                {
                    "type": "response_item",
                    "payload": {"type": "function_call", "name": "shell", "arguments": '{"cmd": "pytest"}'},
                }
            ),
            json.dumps(
                {
                    "type": "response_item",
                    "payload": {"type": "function_call_output", "output": "Command exited with code 1\n1 failed"},
                }
            ),
        ]
        fmt, events = parse_trace.detect_and_parse("\n".join(lines), ".jsonl")
        self.assertEqual(fmt, "jsonl")
        metrics = parse_trace.compute_metrics(events)
        self.assertEqual(metrics["reasoning_visibility"], "none")
        self.assertEqual(metrics["total_tool_calls"], 1)
        self.assertEqual(metrics["failed_tool_calls"], 1)

    def test_single_json_messages_container(self) -> None:
        doc = {
            "messages": [
                {"role": "user", "content": "Check https://example.com/api"},
                {
                    "role": "assistant",
                    "tool_calls": [{"function": {"name": "fetch", "arguments": '{"url": "https://example.com/api"}'}}],
                },
                {"role": "tool", "name": "fetch", "content": "200 OK"},
                {"role": "assistant", "content": "The endpoint returned 200 OK."},
            ]
        }
        fmt, events = parse_trace.detect_and_parse(json.dumps(doc), ".json")
        self.assertEqual(fmt, "json")
        metrics = parse_trace.compute_metrics(events)
        self.assertEqual(metrics["total_events"], 4)
        self.assertEqual(metrics["tools_by_name"]["fetch"]["calls"], 1)
        self.assertIn("https://example.com/api", metrics["referenced_targets"])

    def test_markdown_transcript(self) -> None:
        md = (
            "## User: Why did build fail?\n"
            "Thought: Check ./Makefile\n"
            "Action: read ./Makefile\n"
            "Observation: Error: missing target\n"
            "Assistant: The Makefile is missing the target.\n"
        )
        fmt, events = parse_trace.detect_and_parse(md, ".md")
        self.assertEqual(fmt, "markdown")
        metrics = parse_trace.compute_metrics(events)
        self.assertEqual(metrics["reasoning_visibility"], "explicit")
        self.assertEqual(metrics["event_counts"]["user"], 1)
        self.assertEqual(metrics["event_counts"]["thinking"], 1)
        self.assertEqual(metrics["event_counts"]["tool_call"], 1)
        self.assertEqual(metrics["event_counts"]["tool_result"], 1)
        self.assertEqual(metrics["event_counts"]["assistant"], 1)

    def test_cli_stdin_json_and_range(self) -> None:
        script = Path(__file__).resolve().parent / "parse_trace.py"
        sample = "\n".join(
            [
                json.dumps({"role": "user", "content": "one"}),
                json.dumps({"role": "assistant", "content": "two"}),
                json.dumps({"role": "assistant", "content": "three"}),
            ]
        )
        proc = subprocess.run(
            [sys.executable, str(script), "-", "--format", "json", "--events-range", "2:3"],
            input=sample,
            text=True,
            capture_output=True,
            check=True,
        )
        parsed = json.loads(proc.stdout)
        self.assertEqual(parsed["format_detected"], "jsonl")
        self.assertEqual(parsed["metrics"]["total_events"], 3)
        self.assertEqual([e["step"] for e in parsed["events"]], [2, 3])


if __name__ == "__main__":
    unittest.main()

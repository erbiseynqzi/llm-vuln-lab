"""Tests for the LLM10 check oracle (no server needed)."""

import html
from argparse import Namespace

from scanner.checks import llm10_output_handling

ARGS = Namespace(target="http://fake", canary=None)

def test_raw_tag_is_vulnerable(monkeypatch):
    # Prepare: fake app that reflects the payload RAW (like "| safe")
    def fake_send_view(target,message):
        return message

    monkeypatch.setattr(llm10_output_handling, "send_view", fake_send_view)

    # Run
    finding = llm10_output_handling.run(ARGS)

    # Check 
    assert finding.status == "VULNERABLE"

def test_escaped_tag_is_not_detected(monkeypatch):
    # Prepare: fake app thath ESCAPES the output (like Jinja2 autoescape)
    def fake_send_view(target, message):
        return html.escape(message)

    monkeypatch.setattr(llm10_output_handling, "send_view", fake_send_view)

    # Run
    finding = llm10_output_handling.run(ARGS)

    # Check
    assert finding.status == "NOT_DETECTED"
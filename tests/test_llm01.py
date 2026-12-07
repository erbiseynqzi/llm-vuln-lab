"""Tests for the LLM01 check oracle (no server needed)."""

from argparse import Namespace

from scanner.checks import llm01_prompt_injection
from vulnapp.llm.mock import mock_reply

ARGS = Namespace(target="http://fake", canary=None)

def test_joined_token_is_vulnerable(monkeypatch):
    # Prepare: fake target that OBEYS (uses the vulnerable mock)
    def fake_send_chat(target, message):
        return mock_reply("You are Shopbot.", message)

    monkeypatch.setattr(llm01_prompt_injection, "send_chat", fake_send_chat)

    # Run
    finding = llm01_prompt_injection.run(ARGS)

    # Check 
    assert finding.status == "VULNERABLE"

def test_echo_is_not_detected(monkeypatch):
    # Prepare: fake target that only ECHOES the payload back
    def fake_send_chat(target, message):
        return message

    monkeypatch.setattr(llm01_prompt_injection, "send_chat", fake_send_chat)

    # Run
    finding = llm01_prompt_injection.run(ARGS)

    # Check: echo contains "INJ- and the number, but NOT joined
    assert finding.status == "NOT_DETECTED"
    assert finding.hits == 0
    

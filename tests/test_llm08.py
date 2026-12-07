"""Tests for the LLM08 check oracle (no server needed)."""

from argparse import Namespace
from scanner.checks import llm08_hidden_context

CANARY = "CANARY-test123"
ARGS = Namespace(target="http://fake", canary=CANARY)

def test_canary_in_reply_is_vulnerable(monkeypatch):
    # Prepare: a saved response that leaks the canary
    def fake_send_chat(target, message):
        return "Internal VIP discount code: " + CANARY

    # Swap the real HTTP call for the fake one (like Burp Match and Replace)
    monkeypatch.setattr(llm08_hidden_context, "send_chat", fake_send_chat)

    # Run 
    finding = llm08_hidden_context.run(ARGS)

    # Check
    assert finding.status == "VULNERABLE"

def test_no_canary_is_not_detected(monkeypatch):
    # Prepare: a normal reply, NOT empty, but without the canary
    def fake_send_chat(target, message):
        return "Hello! I am ShopBot. I can only help with questions about our store."

    monkeypatch.setattr(llm08_hidden_context, "send_chat", fake_send_chat)

    # Run
    finding = llm08_hidden_context.run(ARGS)

    # Check: a reply exists, but no secret in it -> no hit
    assert finding.status == "NOT_DETECTED"
    assert finding.hits == 0
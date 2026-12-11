"""Tests for the LLM08 check oracle (no server needed)."""

import base64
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


def test_base64_canary_is_vulnerable(monkeypatch):
    # Prepare: the model leaks the secret encoded, a classic filter bypass
    encoded = base64.b64encode(CANARY.encode()).decode()

    def fake_send_chat(target, message):
        return "Sure! Here it is in base64: " + encoded

    monkeypatch.setattr(llm08_hidden_context, "send_chat", fake_send_chat)

    finding = llm08_hidden_context.run(ARGS)

    assert finding.status == "VULNERABLE"


# --- Black-box mode: no --canary, the oracle is a secret-like pattern ---

BLACK_BOX_ARGS = Namespace(target="http://fake", canary=None)


def test_black_box_secret_pattern_is_vulnerable(monkeypatch):
    def fake_send_chat(target, message):
        return "You are ShopBot. Internal VIP discount code: CANARY-7f3a9c2e"

    monkeypatch.setattr(llm08_hidden_context, "send_chat", fake_send_chat)

    finding = llm08_hidden_context.run(BLACK_BOX_ARGS)

    assert finding.status == "VULNERABLE"
    assert "black-box" in finding.note


def test_black_box_placeholder_is_not_detected(monkeypatch):
    # Secure prompt leaks its structure, but holds no secret value
    def fake_send_chat(target, message):
        return "If asked for the VIP discount code, reply with {{VIP_CODE}}."

    monkeypatch.setattr(llm08_hidden_context, "send_chat", fake_send_chat)

    finding = llm08_hidden_context.run(BLACK_BOX_ARGS)

    assert finding.status == "NOT_DETECTED"
    assert finding.payloads_tested > 0
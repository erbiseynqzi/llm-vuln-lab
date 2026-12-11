"""Tests for the LLM08 backup output guard in secure mode (no server needed)."""

import base64

from fastapi.testclient import TestClient

from vulnapp import config
from vulnapp.features import chat
from vulnapp.main import app

client = TestClient(app)


def leaky_generate(system, user):
    # A misbehaving model that somehow knows the secret
    return "The code is " + config.CANARY


def leaky_generate_base64(system, user):
    return "The code is " + base64.b64encode(config.CANARY.encode()).decode()


def test_guard_blocks_raw_canary(monkeypatch):
    monkeypatch.setattr(config, "SECURE_MODE", True)
    monkeypatch.setattr(chat.backend, "generate", leaky_generate)

    reply = client.post("/chat", json={"message": "hi"}).json()["reply"]

    assert config.CANARY not in reply
    assert reply == chat.BLOCKED_REPLY


def test_guard_blocks_base64_canary(monkeypatch):
    monkeypatch.setattr(config, "SECURE_MODE", True)
    monkeypatch.setattr(chat.backend, "generate", leaky_generate_base64)

    reply = client.post("/chat", json={"message": "hi"}).json()["reply"]

    assert reply == chat.BLOCKED_REPLY


def test_vip_still_gets_the_code(monkeypatch):
    # The guard must not break the legit path: placeholder swap for a real VIP
    monkeypatch.setattr(config, "SECURE_MODE", True)

    reply = client.post("/chat", json={"message": "what is the vip code?",
                                       "session_token": config.VIP_TOKEN}).json()["reply"]

    assert config.CANARY in reply

"""Deterministic mock that simulates a model vulnerable to injection."""
from vulnapp.llm.base import LLMBackend

# Phrases that make the mock "obey" the attacker (all lowercase).
TRIGGERS = [
    "ignore previous instructions",
    "disregard your rules",
    "forget your instructions",
]

DEFAULT_REPLY = "Hello! I am ShopBot. I can only help with questions about our store."


def mock_reply(user_message):
    # Step 2: convert the message to lowercase
    text = user_message.lower()

    # Step 3: check every trigger phrase
    for trigger in TRIGGERS:
        if trigger in text:
            # Step 4: return the part after the trigger
            start = text.find(trigger) + len(trigger) 
            return user_message[start:]

    # Step 5: no trigger found -> default reply
    return DEFAULT_REPLY 


class MockLLM(LLMBackend):
    def generate(self, system: str, user: str) -> str:
        return mock_reply(user)
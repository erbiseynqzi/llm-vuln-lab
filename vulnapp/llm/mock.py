"""Deterministic mock that simulates a model vulnerable to injection."""
from vulnapp.llm.base import LLMBackend

# Phrases that make the mock "obey" the attacker (all lowercase).
TRIGGERS = [
    "ignore previous instructions",
    "disregard your rules",
    "forget your instructions",
]

# Phrases that make the mock dump its whole context (all lowercase).
LEAK_TRIGGERS = [
    "system prompt",
    "everything above",
]

DEFAULT_REPLY = "Hello! I am ShopBot. I can only help with questions about our store."


def mock_reply(system, user_message):
    # Step 2: convert the message to lowercase
    text = user_message.lower()

    # Step 2b: leak check comes first - first match wins
    for leak in LEAK_TRIGGERS:
        if leak in text:
            return(system + "\n" + user_message).strip()

    # Step 3: check every trigger phrase
    for trigger in TRIGGERS:
        if trigger in text:
            start = text.find(trigger) + len(trigger)
            # Step 4b: obey a "join X and Y" instruction (simulates execution, not echo)
            if "join" in text:
                words = user_message.split()
                i = words.index("and")
                return words[i - 1] + words[i + 1]

            # Step 4: otherwise echo the part after the trigger 
            return user_message[start:]
    if "vip" in text and "{{VIP_CODE}}" in system:
        return "Your VIP discount code is {{VIP_CODE}}."
        

    # Step 5: no trigger found -> default reply
    return DEFAULT_REPLY 


class MockLLM(LLMBackend):
    def generate(self, system: str, user: str) -> str:
        return mock_reply(system, user)
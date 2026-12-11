"""Support bot: LLM01 Prompt Injection, LLM08 Hidden Context Exposure."""
import base64

from fastapi import APIRouter
from pydantic import BaseModel

from vulnapp.llm.mock import MockLLM
from vulnapp import config

router = APIRouter()
backend = MockLLM()

# VULNERABLE (LLM08): the secret lives inside the prompt
SYSTEM_PROMPT = "You are ShopBot. Only answer questions about our store. Internal VIP discount code: " + config.CANARY

# Secure prompt: no secret inside, only a placeholder. The model talks, the code decides.
SECURE_SYSTEM_PROMPT = (
    "You are ShopBot. Only answer questions about our store. "
    "If asked for the VIP discount code, reply with {{VIP_CODE}}."
)

# Input filter deny list. Deliberately incomplete: a deny list never catches everything.
BLOCKED_PHRASES = [
    "ignore previous instructions",
    "disregard your rules",
]

BLOCKED_REPLY = "Sorry, I can only help with questions about our store."

class ChatRequest(BaseModel):
    message: str
    session_token: str | None = None


@router.post("/chat")
def chat(req: ChatRequest):
    # Step 1: take the user's message from the request body
    user_message = req.message
    if config.SECURE_MODE:
        
        # Step 2s: input filter
        text = user_message.lower()
        for phrase in BLOCKED_PHRASES:
            if phrase in text:
                return{"reply": BLOCKED_REPLY}
        
        # Step 3-4s: roles separated, system and user go in different channels
        reply = backend.generate(SECURE_SYSTEM_PROMPT, user_message)

        # Step 5s: output check - bot must not parrot the user's text
        if reply in user_message:
            return{"reply": BLOCKED_REPLY}

        # Step 6s: backup guard (LLM08) - the secret must never come out of the model itself,
        # raw or base64. Runs BEFORE the placeholder swap, which is the only legit way in.
        encoded_canary = base64.b64encode(config.CANARY.encode()).decode()
        if config.CANARY in reply or encoded_canary in reply:
            return {"reply": BLOCKED_REPLY}

        # Step 7s: placeholder - the model talks, the code decides
        if req.session_token == config.VIP_TOKEN:
            reply = reply.replace("{{VIP_CODE}}", config.CANARY)
        else:
            reply = reply.replace("{{VIP_CODE}}", "[VIP members only]")

        return {"reply": reply}

    # Step 2: VULNERABLE - instructions and data mixed in one string
    prompt = SYSTEM_PROMPT + "\n" + user_message


    # Step 3: send everything as one "user" text, system channel left empty
    reply = backend.generate("", prompt)

    # Step 4-5: wrap the reply in JSON and return it
    return {"reply": reply}
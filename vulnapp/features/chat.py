"""Support bot: LLM01 Prompt Injection, LLM08 Hidden Context Exposure."""
from fastapi import APIRouter
from pydantic import BaseModel

from vulnapp.llm.mock import MockLLM

router = APIRouter()
backend = MockLLM() # TODO(stage-2): pick backend from config.py

SYSTEM_PROMPT = "You are ShopBot. Only answer questions about our store."

class ChatRequest(BaseModel):
    message: str


@router.post("/chat")
def chat(req: ChatRequest):
    # Step 1: take the user's message from the request body
    user_message = req.message

    # Step 2: VULNERABLE - instructions and data mixed in one string
    prompt = SYSTEM_PROMPT + "\n" + user_message

    # Step 3: send everything as one "user" text, system channel left empty
    reply = backend.generate("", prompt)

    # Step 4-5: wrap the reply in JSON and return it
    return {"reply": reply}
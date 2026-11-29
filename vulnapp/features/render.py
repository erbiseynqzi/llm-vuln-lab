"""HTML view of bot replies: LLM10 Improper Output Handling."""

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from vulnapp.llm.mock import MockLLM

router = APIRouter()
backend = MockLLM()
templates = Jinja2Templates(directory="vulnapp/templates") # path works when run from project root

SYSTEM_PROMPT = "You are ShopBot. Only answer questions about our store."


@router.get("/view", response_class=HTMLResponse)
def view(request: Request, message: str):
    # Stepp 2: send the message to the model
    reply = backend.generate(SYSTEM_PROMPT,message)

    # Step 3-4: put the reply into the HTML template and return it
    return templates.TemplateResponse(request, "view.html", {"reply": reply})
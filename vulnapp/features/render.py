"""HTML view of bot replies: LLM10 Improper Output Handling."""

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from vulnapp.llm.mock import MockLLM
from vulnapp import config

router = APIRouter()
backend = MockLLM()
templates = Jinja2Templates(directory="vulnapp/templates") # path works when run from project root

SYSTEM_PROMPT = "You are ShopBot. Only answer questions about our store."


@router.get("/view", response_class=HTMLResponse)
def view(request: Request, message: str):
    # Stepp 2: send the message to the model
    reply = backend.generate(SYSTEM_PROMPT,message)

    # Step 3: pick the template by mode
    if config.SECURE_MODE:
        template_name = "view_secure.html"
    else:
        template_name = "view.html"

    # Step 4: render and return
    return templates.TemplateResponse(request, template_name, {"reply": reply})
"""HTML view of bot replies: LLM10 Improper Output Handling."""

from pathlib import Path

import nh3
from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from vulnapp.llm.mock import MockLLM
from vulnapp import config


router = APIRouter()
backend = MockLLM()
# Path relative to this file, so the server works from any folder
TEMPLATE_DIR = Path(__file__).parent.parent / "templates"
templates = Jinja2Templates(directory=TEMPLATE_DIR)

SYSTEM_PROMPT = "You are ShopBot. Only answer questions about our store."

# Allowlist: formatting tags only. Everything else is stripped by nh3.
ALLOWED_TAGS = {"b", "i", "em", "strong"}

# Browser-level last line of defense: this page loads nothing, so allow nothing.
CSP_POLICY = "default-src 'none'; base-uri 'none'; form-action 'none'"

@router.get("/view", response_class=HTMLResponse)
def view(request: Request, message: str):
    # Step 1: send the message to the model
    reply = backend.generate(SYSTEM_PROMPT, message)

    # Step 2: the template prints the reply as HTML ("| safe"), so the mode decides what reaches it
    if config.SECURE_MODE:
        # Sanitize: keep formatting tags, strip everything else. CSP as the last line of defense.
        reply = nh3.clean(reply, tags=ALLOWED_TAGS)
        headers = {"Content-Security-Policy": CSP_POLICY}
    else:
        # VULNERABLE (LLM10): the raw model output goes straight into the page
        headers = {}

    # Step 3: render and return
    return templates.TemplateResponse(request, "view.html", {"reply": reply}, headers=headers)
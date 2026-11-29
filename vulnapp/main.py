"""FastAPI app: HTTP routes. Interface layer of vulnapp."""
from fastapi import FastAPI

from vulnapp.features import chat
from vulnapp import config
from vulnapp.features import render

app = FastAPI()
app.include_router(chat.router)
app.include_router(render.router)

@app.get("/health")
def health():
    return {"status": "ok","secure_mode": config.SECURE_MODE }
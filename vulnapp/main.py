"""FastAPI app: HTTP routes. Interface layer of vulnapp."""
from fastapi import FastAPI

from vulnapp.features import chat

app = FastAPI()
app.include_router(chat.router)

@app.get("/health")
def health():
    return {"status": "ok"}
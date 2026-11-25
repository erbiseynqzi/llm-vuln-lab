"""FastAPI app: HTTP routes. Interface layer of vulnapp."""
from fastapi import FastAPI

app = FastAPI()

@app.get("/health")
def health():
    return {"status": "ok"}
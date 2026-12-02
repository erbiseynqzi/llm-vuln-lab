"""HTTP client that talks to the target. Never imports target code."""

import httpx

def check_health(target):
    response = httpx.get(target + "/health")
    return response


def send_chat (target, message):
    response = httpx.post(target + "/chat", json={"message": message})
    return response.json()["reply"]


def send_view(target, message):
    response = httpx.get(target + "/view", params={"message": message})
    return response.text
"""HTTP client that talks to the target. Never imports target code."""

import httpx

def check_health(target):
    response = httpx.get(target + "/health")
    return response
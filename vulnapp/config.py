"""Settings: SECURE_MODE flag, canary value, VIP token. Read from environment variables."""

import os

raw_value = os.environ.get("SECURE_MODE", "false")
SECURE_MODE = raw_value.lower() == "true"

# Fake secret for LLM08 tests. Not a real key.
CANARY = os.environ.get("CANARY","CANARY-7f3a9c2e")

# Fake session token that marks a VIP user. Not a real secret.
VIP_TOKEN = os.environ.get("VIP_TOKEN","vip-demo-token")

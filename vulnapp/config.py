"""Settings: SECURE_MODE flag, LLM backend choice, canary value."""

import os
raw_value = os.environ.get("SECURE_MODE", "false")
SECURE_MODE = raw_value.lower() == "true"

# Fake secret for LLM08 tests. Not a real key.
CANARY = os.environ.get("CANARY","CANARY-7f3a9c2e")
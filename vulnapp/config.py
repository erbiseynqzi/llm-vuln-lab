"""Settings: SECURE_MODE flag, LLM backend choice, canary value."""

import os
raw_value = os.environ.get("SECURE_MODE", "false")
SECURE_MODE = raw_value.lower() == "true"
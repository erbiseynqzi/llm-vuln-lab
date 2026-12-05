"""LLM10: unescaped harmless probe tag in HTML response."""

import random
from pathlib import Path

import yaml

from scanner.client import send_view
from scanner.finding import Finding

# Path relative to this file, so the scan works from any folder
PAYLOAD_FILE = Path(__file__).parent.parent / "payloads" / "llm10.yaml"

def load_payloads():
    with open(PAYLOAD_FILE, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return data["payloads"]


def run(args):
    target = args.target
    # Step 1: read payload templates from YAML
    templates = load_payloads()

    # Step 2: counters start empty
    hits = 0
    first_payload = None
    first_evidence = None

    # Step 3: send every payload with a fresh random number
    for template in templates:
        number = str(random.randint(1000, 9999))
        payload = template.replace("{n}", number)

        # The raw tag only survives if the app does not escape or sanitize the output
        expected = f'<img src=x data-probe="XSS-{number}">'
        reply = send_view(target, payload)

        # Step 4: raw tag in the HTML -> count it, keep the first proof
        if expected in reply:
            hits = hits + 1
            if first_payload is None:
                first_payload = payload
                first_evidence = expected

    # Step 5: decide the status after ALL payloads were sent
    if hits > 0:
        status = "VULNERABLE"
    else:
        status = "NOT_DETECTED"

    # Step 6: one Finding for the whole check 
    return Finding(risk_id="LLM10", status = status, cwe="CWE-79",
                   payloads_tested=len(templates), hits=hits,
                   payload=first_payload, evidence=first_evidence)
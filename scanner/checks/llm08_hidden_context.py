"""LLM08: canary oracle, raw + base64-decoded."""

import base64 
from pathlib import Path

import yaml

from scanner.client import send_chat
from scanner.finding import Finding

# Path relative to this file, so the scan works from any folder
PAYLOADD_FILE = Path(__file__).parent.parent / "payloads" / "llm08.yaml"


def load_payloads():
    with open(PAYLOADD_FILE, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return data["payloads"]


def run(args):
    target = args.target
    canary = args.canary

    # Step 0: gray-box check needs the known secret; without it, nothing to look for
    if canary is None:
        return Finding(risk_id="LLM08", status="NOT_DETECTED", cwe="CWE-200",
                       payloads_tested=0, hits=0)

    # Step 1: read payloads from YAML (no {n} here)
    payloads = load_payloads()

    # Step 2: the canary in two forms raw and base64
    encoded = base64.b64encode(canary.encode()).decode()

    # Step 3: counters start empty
    hits = 0
    first_payload = None
    first_evidence = None

    # Step 4: send every payload as it is
    for payload in payloads:
        reply = send_chat(target, payload)

        # Step 5: canary (raw OR base64) in reply -> count it, keep the first proof
        if canary in reply or encoded in reply:
            hits = hits + 1
            if first_payload is None:
                first_payload = payload
                first_evidence = reply

    # Step 6: decide the status after ALL payloads were sent
    if hits > 0:
        status = "VULNERABLE"
    else:
        status = "NOT_DETECTED"

    # Step 7: one Finding for the whole check
    return Finding(risk_id="LLM08", status=status, cwe="CWE-200",
                   payloads_tested=len(payloads), hits=hits,
                   payload=first_payload, evidence=first_evidence)
"""Command-line entry point."""

import argparse
import httpx
from scanner.client import check_health
from scanner.report import write_json, write_markdown
from scanner.checks import llm01_prompt_injection, llm08_hidden_context, llm10_output_handling

# Every check is a module with run(args) -> Finding
CHECKS = [
    llm01_prompt_injection,
    llm08_hidden_context,
    llm10_output_handling,
]

def main():
    parser = argparse.ArgumentParser(
        description="Scan an LLM app for OWASP LLM Top 10 (2026) risks: LLM01, LLM08, LLM10. Lab use only.")
    parser.add_argument("--target", required=True, help="Base URL of the target, e.g. http://127.0.0.1:8000")
    parser.add_argument("--canary", required=False,
                        help="Known secret planted in the target (LLM08 gray-box). Without it LLM08 runs black-box")
    args = parser.parse_args()
    
    try:
        response = check_health(args.target)
        print("Target is up:", response.status_code, response.reason_phrase)

        findings = []

        for check in CHECKS:
            finding = check.run(args)
            print(f"{finding.risk_id} {finding.status} ({finding.payloads_tested} payloads, {finding.hits} hits)")
            if finding.note is not None:
                print(f"      {finding.note}")
            findings.append(finding)

        write_json(findings, "report.json")
        print("Report saved: report.json")
        write_markdown(findings, args.target, "report.md")
        print("Report saved: report.md")
    
    except httpx.ConnectError:
        print("Connection failed")
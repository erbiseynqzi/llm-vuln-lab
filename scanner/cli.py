"""Command-line entry point."""

import argparse
import httpx
from scanner.client import check_health
from scanner.report import write_json
from scanner.report import write_markdown
from scanner.checks import llm01_prompt_injection, llm10_output_handling, llm08_hidden_context

# Every check is a module with run(target) -> Finding
CHECKS = [
    llm01_prompt_injection,
    llm10_output_handling,
    llm08_hidden_context
]

def main():
    parser = argparse.ArgumentParser(description="A scanner tool for LLM vulnerabilities")
    parser.add_argument("--target", required=True, help="In order to set targets")
    parser.add_argument("--canary", required=False, help="Known secret planted in the target (gray-box LLM08)")
    args = parser.parse_args()
    
    try:
        response = check_health(args.target)
        print("Target is up:", response.status_code, response.reason_phrase)

        findings = []

        for check in CHECKS:
            finding = check.run(args)
            print(f"{finding.risk_id} {finding.status} ({finding.payloads_tested} payloads, {finding.hits} hits)")
            findings.append(finding)

        write_json(findings, "report.json")
        print("Report saved: report.json")
        write_markdown(findings, args.target, "report.md")
        print("Report saved: report.md")
    
    except httpx.ConnectError:
        print("Connection failed")
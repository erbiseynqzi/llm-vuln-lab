"""JSON and Markdown report writers."""

import json
from dataclasses import asdict
from datetime import datetime

def write_json(findings, path):

    # Step 1: Json does not know our Finding class -> turn each one into a dict
    data = []
    for finding in findings:
        data.append(asdict(finding))

    # Step 2: open the file for WRITING (YAML was "r", default)
    with open(path, "w", encoding="utf-8") as f:

        # Step 3: write the plain list into the file, indented for humans
        json.dump(data, f, indent=2)


def write_markdown(findings, target, path):
    # Build the file line by line, write it once at the end
    lines = []

    # Step 1: header: scope, date, honesty note
    lines.append("# LLM Vulnerability Scan Report")
    lines.append("")
    lines.append(f"- **Target:** {target}")                                   # (1)
    lines.append(f"- **Date:** {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    lines.append("")
    lines.append("> NOT_DETECTED means the tested payloads did not work. "
                 "It is not a guarantee that the target is secure.")
    lines.append("")

    # Step 2: summary table: one row per finding
    lines.append("## Summary")
    lines.append("")
    lines.append("| Risk | Status | CWE | Payloads | Hits |")
    lines.append("|---|---|---|---|---|")
    for finding in findings:
        lines.append(f"| {finding.risk_id} | {finding.status} | {finding.cwe} "         # (2)
                     f"| {finding.payloads_tested} | {finding.hits} |")
    lines.append("")

    # Step 3: details: one section per finding
    for finding in findings:
        lines.append(f"## {finding.risk_id}: {finding.status}")
        lines.append("")
        lines.append(f"- **CWE:** {finding.cwe}")
        lines.append(f"- **Tested:** {finding.payloads_tested} payloads, {finding.hits} hits")          # (3)

        # NOT_DETECTED has no payload and no evidence -> skip this part
        if finding.payload is not None:
            lines.append(f"- **Payload:** `{finding.payload}`")
            lines.append("- **Evidence:**")
            lines.append("")
            lines.append("```")
            lines.append(finding.evidence)                                              # (4)
            lines.append("```")
        lines.append("")

    # Step 4: glue all lines with newlines and write the file
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
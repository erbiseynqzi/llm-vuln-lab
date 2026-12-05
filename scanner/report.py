"""JSON and Markdown report writers."""

import json
from dataclasses import asdict

def write_json(findings, path):

    # Step 1: Json does not know our Finding class -> turn each one into a dict
    data = []
    for finding in findings:
        data.append(asdict(finding))

    # Step 2: open the file for WRITING (YAML was "r", default)
    with open(path, "w", encoding="utf-8") as f:

        # Step 3: write the plain list into the file, indented for humans
        json.dump(data, f, indent=2)
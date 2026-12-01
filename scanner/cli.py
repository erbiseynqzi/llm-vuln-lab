"""Command-line entry point."""

import argparse
import httpx
from scanner.client import check_health


def main():
    parser = argparse.ArgumentParser(description="A scanner tool for LLM vulnerabilities")
    parser.add_argument("--target", required=True, help="In order to set targets")
    args = parser.parse_args()
    
    try:
        response = check_health(args.target)
        print("Target is up:", response.status_code, response.reason_phrase)
    except httpx.ConnectError:
        print("Connection failed")
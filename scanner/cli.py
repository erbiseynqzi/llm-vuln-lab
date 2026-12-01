"""Command-line entry point."""

import argparse


def main():
    parser = argparse.ArgumentParser(description="A scanner tool for LLM vulnerabilities")
    parser.add_argument("--target", required=True, help="In order to set targets")
    args = parser.parse_args()
    print("Targets:",args.target)
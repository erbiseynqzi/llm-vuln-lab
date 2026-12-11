"""Finding model: risk ID, status (VULNERABLE / NOT_DETECTED), CWE, evidence."""

from dataclasses import dataclass


@dataclass
class Finding:
    risk_id: str
    status: str
    cwe: str
    payloads_tested: int
    hits: int
    payload: str | None = None
    evidence: str | None = None
    note: str | None = None  # detection method / confidence, shown in the report
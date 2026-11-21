# llm-vuln-lab

> Working name. A deliberately vulnerable LLM application and a scanner that tests it
> against the [OWASP Top 10 for LLM Applications 2026](https://genai.owasp.org/resource/owasp-genai-llm-top-10-2026/).

**Lab use only.** `vulnapp` is intentionally insecure. Never expose it to a network.

## Coverage

| 2026 ID | Risk | 2025 ID | Detection | CWE |
|---|---|---|---|---|
| LLM01 | Prompt Injection | LLM01 | split random token | CWE-1427 |
| LLM08 | Hidden Context Exposure | LLM07 | canary (raw + base64) | CWE-200 (+ CWE-798) |
| LLM10 | Improper Output Handling | LLM05 | unescaped probe tag | CWE-79 (+ CWE-116) |

## Honest limitations

- The default backend is a deterministic mock that *simulates* a model vulnerable to
  injection. It does not claim that real models always behave this way.
- `NOT_DETECTED` means the tested payloads did not succeed. It is not a guarantee of security.
- LLM10 detection inspects the HTTP response; DOM-based XSS is out of scope.

## Status

Work in progress.

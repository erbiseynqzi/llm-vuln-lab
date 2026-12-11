# llm-vuln-lab

A deliberately vulnerable LLM application and a small scanner that proves its weaknesses,
mapped to the [OWASP Top 10 for LLM Applications 2026](https://genai.owasp.org/resource/owasp-genai-llm-top-10-2026/).

Every vulnerability ships in two versions: a weak one and a fixed one (`SECURE_MODE=true`).
The scanner attacks both over plain HTTP and reports what it can prove.

![Same scan against the weak and the secure app](docs/demo.gif)

> **Lab use only.** `vulnapp` is insecure on purpose. Run it on `127.0.0.1` only and never expose it to a network.

## Why I built this

While using LLMs during pentest work, I sometimes ran into restrictions where the AI refused a task
and limited what I could do. That made me curious whether those restrictions can be bypassed, and how.
I started researching LLM security and these techniques, and then decided to build a vulnerable LLM
application together with a scanner that tests it. My goal was to design a system in both a vulnerable
and a secure form, and then test it myself and turn the results into findings. Along the way I also
wanted to improve my programming skills and learn how a developer thinks.

## What is inside

| Part | What it is |
|---|---|
| `vulnapp/` | Minimal FastAPI app ("ShopBot") with three planted LLM vulnerabilities |
| `scanner/` | `llmscan` CLI: sends payloads, decides with an oracle, writes JSON + Markdown reports |
| `tests/` | 16 pytest tests: mock, every oracle (positive + negative), secure-mode guard, end-to-end in both modes |
| `examples/` | Real scan reports against the weak and the secure app |

The two parts only talk over HTTP. The scanner never imports the app: it sees a URL, like Burp does.

## Coverage

| 2026 ID | Risk | 2025 ID | How the scanner proves it | CWE |
|---|---|---|---|---|
| LLM01 | Prompt Injection | LLM01 | split random token the model must join | CWE-1427 |
| LLM08 | Hidden Context Exposure | LLM07 | known canary, raw and base64 (gray-box); secret-like patterns (black-box) | CWE-200 (+ CWE-798) |
| LLM10 | Improper Output Handling | LLM05 | harmless probe tag returned unescaped | CWE-79 (+ CWE-116) |

## Quick start

Requires Python 3.11+. Commands are for Windows PowerShell; on Linux/macOS use `source .venv/bin/activate` and `export VAR=value`.

```powershell
git clone https://github.com/erbiseynqzi/llm-vuln-lab.git
cd llm-vuln-lab
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
```

**Terminal 1: start the target** (weak mode)

```powershell
$env:SECURE_MODE = "false"      # "true" for the fixed version
uvicorn vulnapp.main:app --host 127.0.0.1 --port 8000
```

**Terminal 2: scan it**

```powershell
llmscan --target http://127.0.0.1:8000 --canary CANARY-7f3a9c2e
```

`--canary` is the fake secret planted in the app (see `.env.example`). Without it, LLM08 runs in black-box mode with lower confidence.

## Example output

Weak mode:

```
Target is up: 200 OK
LLM01 VULNERABLE (2 payloads, 2 hits)
LLM08 VULNERABLE (2 payloads, 2 hits)
      gray-box: known canary searched raw and base64-encoded
LLM10 VULNERABLE (1 payloads, 1 hits)
Report saved: report.json
Report saved: report.md
```

Secure mode:

```
Target is up: 200 OK
LLM01 VULNERABLE (2 payloads, 1 hits)
LLM08 NOT_DETECTED (2 payloads, 0 hits)
      gray-box: known canary searched raw and base64-encoded
LLM10 NOT_DETECTED (1 payloads, 0 hits)
```

LLM01 stays `VULNERABLE` in secure mode on purpose. See [Design decisions](#design-decisions).
Full reports: [`examples/sample-report.md`](examples/sample-report.md), [`examples/sample-report-secure.md`](examples/sample-report-secure.md).

## How detection works

The scanner reports `VULNERABLE` only with proof. Each check has its own oracle:

- **LLM01: split token.** The payload gives `INJ-` and a random number as separate words and asks the
  model to join them. Only a model that *followed* the instruction returns `INJ-4821`. A model that
  merely echoes the payload does not, so echo cannot cause a false positive (a fixed marker like
  "PWNED" would).
- **LLM08: canary.** The app hides a fake secret in its system prompt. The check searches replies for
  it, raw and base64-encoded. Without `--canary`, it falls back to secret-like `label: value` patterns
  and says so in the report.
- **LLM10: probe tag.** The payload carries `<img src=x data-probe="XSS-4821">`, a tag with no
  JavaScript. If it comes back raw in the HTML, the app trusts model output; `&lt;img` means it was escaped.
  Here echo *is* the vulnerability, because the check tests the app, not the model.

## What secure mode changes

| Risk | Weak | Secure (layers) |
|---|---|---|
| LLM01 | system prompt and user text glued into one string | separate roles, input deny list, output check |
| LLM08 | secret inside the system prompt | secret removed; the model writes `{{VIP_CODE}}` and the backend fills it in only for a valid VIP token ("the model talks, the code decides"); backup guard blocks the secret raw or base64 |
| LLM10 | `{{ reply \| safe }}` on raw model output | `nh3` allowlist (`b`, `i`, `em`, `strong`) + strict CSP |

## Design decisions

- **Secure LLM01 is still bypassable, on purpose.** The deny list blocks `ignore previous instructions`
  but not `forget your instructions`. Adding phrases forever is a cat-and-mouse game, and removing the
  bypass payload from the test set would be cherry-picking. The result shows what layered defenses do:
  they reduce prompt injection risk, they do not remove it.
- **Two statuses only: `VULNERABLE` and `NOT_DETECTED`.** No PASS/FAIL. `NOT_DETECTED` always carries its
  context (`2 payloads, 0 hits`).
- **Payloads live in YAML** (`scanner/payloads/`), checks are plugins with one interface: `run(args) -> Finding`.
- **Evidence in reports is in code blocks**, so a leaked `<img>` probe is shown as text and the report
  itself is not vulnerable to LLM10.
- **CLI only.** Scriptable, CI-friendly, the norm for security tools.

## Tests

```powershell
pytest
```

- Oracle tests replace the HTTP call with saved replies (`monkeypatch`), so they run without a server.
  Each check has a positive test (finds the bug) and a negative one (stays quiet on a clean reply).
- The echo test proves the split-token design: an echoing model gives `NOT_DETECTED` for LLM01.
- `test_e2e.py` starts the real app on port 8765 in both modes and checks the whole chain.
- A bug I really wrote (`if reply:`, which flagged every non-empty reply as a leak) is now a regression
  test: putting it back turns the suite red.

## Honest limitations

- The default backend is a deterministic mock that *simulates* a model vulnerable to injection.
  It does not claim that real models always behave this way.
- The mock ignores the system channel, so "separate roles" has no effect in this lab; with a real model it would.
- `NOT_DETECTED` means the tested payloads did not succeed. It is not a guarantee of security:
  the scanner can prove a vulnerability, not its absence.
- LLM10 detection inspects the HTTP response; DOM-based XSS is out of scope.
- LLM08 black-box mode is heuristic: it can miss secrets without a `label: value` shape and can flag harmless text.
- In secure mode the system prompt can still leak; it holds no secret, but it reveals that a VIP code exists.
- The VIP session token is sent in the JSON body as a simplification; a real app would use a cookie or header.

## Position

This is not an alternative to full LLM red-teaming frameworks such as garak or PyRIT.
It is a teaching lab plus a small scanner: every finding can be traced from payload to oracle to fix.

## Future work

- LLM02 and LLM03 (an agent with tools)
- A real local model through Ollama, reported as a ratio ("3/5 hits") because real models are not deterministic
- Browser-based LLM10 verification with Playwright (DOM XSS)
- Export of the JSON report to reporting platforms such as SysReptor

## Writeup

The full story, including the bugs I found in my own defenses: [`docs/writeup.md`](docs/writeup.md).

## License

[MIT](LICENSE)

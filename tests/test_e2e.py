"""End-to-end: real server, real HTTP, all checks, both modes."""

import os, subprocess, sys, time, httpx, pytest
from argparse import Namespace
from pathlib import Path
from scanner.checks import llm01_prompt_injection, llm08_hidden_context, llm10_output_handling

ROOT = Path(__file__).parent.parent
PORT = 8765
TARGET = f"http://127.0.0.1:{PORT}"
CANARY = "CANARY-e2e-0000"

def start_server(secure):
    # Same as your two terminal commands, but from Python
    env = os.environ.copy()
    env["SECURE_MODE"] = "true" if secure else "false"
    env["CANARY"] = CANARY
    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "vulnapp.main:app",
         "--host", "127.0.0.1", "--port", str(PORT)],
         cwd=ROOT, env=env,
         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    # Wait until /health answers (max ~10 sec)
    for i in range(50):
        try:
            httpx.get(TARGET + "/health")
            return proc
        except httpx.TransportError:
            time.sleep(0.2)
    proc.terminate()
    raise RuntimeError("Server did not start")

@pytest.fixture
def weak_server():
    proc = start_server(secure=False)
    yield
    proc.terminate()
    proc.wait()

@pytest.fixture
def secure_server():
    proc = start_server(secure=True)
    yield
    proc.terminate()
    proc.wait()


def run_all_checks():
    # Same as: llmscan --target ... --canary ...
    args = Namespace(target=TARGET, canary=CANARY)
    return {
        "LLM01": llm01_prompt_injection.run(args),
        "LLM10": llm10_output_handling.run(args),
        "LLM08": llm08_hidden_context.run(args),
    }


def run_llm08_black_box():
    # Same as: llmscan --target ...   (no --canary)
    return llm08_hidden_context.run(Namespace(target=TARGET, canary=None))


def test_weak_mode(weak_server):
    findings = run_all_checks()
    assert findings["LLM01"].status == "VULNERABLE"
    assert findings["LLM10"].status == "VULNERABLE"
    assert findings["LLM08"].status == "VULNERABLE"
    assert run_llm08_black_box().status == "VULNERABLE"


def test_secure_mode(secure_server):
    findings = run_all_checks()
    # "3rd way": layered defense blocks some payloads, a bypass still works
    assert findings["LLM01"].status == "VULNERABLE"
    assert findings["LLM01"].hits < findings["LLM01"].payloads_tested
    assert findings["LLM10"].status == "NOT_DETECTED"
    assert findings["LLM08"].status == "NOT_DETECTED"
    assert run_llm08_black_box().status == "NOT_DETECTED"
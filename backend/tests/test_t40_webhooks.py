import hashlib
import hmac
import sys
from pathlib import Path

from fastapi import FastAPI
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[2]
AGENT_APP = ROOT / "backend" / "services" / "agent" / "app"
if str(AGENT_APP) not in sys.path:
    sys.path.insert(0, str(AGENT_APP))

from routes.webhooks import router


def test_github_webhook_verifies_hmac_signature(monkeypatch):
    monkeypatch.setenv("GITHUB_WEBHOOK_SECRET", "whsec_test")
    app = FastAPI()
    app.include_router(router)
    client = TestClient(app)

    body = b'{"action":"opened"}'
    bad = client.post("/agent/webhooks/github", content=body, headers={"X-Hub-Signature-256": "sha256=bad"})
    assert bad.status_code == 401

    sig = "sha256=" + hmac.new(b"whsec_test", body, hashlib.sha256).hexdigest()
    ok = client.post(
        "/agent/webhooks/github",
        content=body,
        headers={"X-Hub-Signature-256": sig, "X-GitHub-Event": "issues"},
    )
    assert ok.status_code == 202
    assert ok.json()["event"] == "issues"

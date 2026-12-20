import json
import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

ROOT = Path(__file__).resolve().parents[2]
AGENT_APP = ROOT / "backend" / "services" / "agent" / "app"
if str(AGENT_APP) not in sys.path:
    sys.path.insert(0, str(AGENT_APP))

from tools import get_tool_risk
from tools.image import generate_image
from tools.pdf_rag import query_pdf_rag
from tools.web_fetch import web_fetch


def test_extra_tools_risk_levels():
    assert get_tool_risk("web_fetch") == "safe"
    assert get_tool_risk("query_pdf_rag") == "safe"
    assert get_tool_risk("generate_image") == "safe"


@pytest.mark.asyncio
async def test_web_fetch_rejects_bad_scheme_and_strips_html():
    bad = json.loads(await web_fetch.ainvoke({"url": "ftp://example.com"}))
    assert bad["ok"] is False

    fake_res = MagicMock()
    fake_res.url = "https://example.com"
    fake_res.status_code = 200
    fake_res.headers = {"content-type": "text/html"}
    fake_res.text = "<html><script>x()</script><body><h1>Hello</h1><p>World</p></body></html>"

    fake_client = AsyncMock()
    fake_client.get.return_value = fake_res
    fake_client.__aenter__.return_value = fake_client

    with patch("tools.web_fetch.httpx.AsyncClient", return_value=fake_client):
        ok = json.loads(await web_fetch.ainvoke({"url": "https://example.com"}))
    assert ok["ok"] is True
    assert "Hello World" in ok["content"]
    assert "x()" not in ok["content"]


def test_generate_image_returns_encoded_url():
    res = json.loads(generate_image.invoke({"prompt": "neon city"}))
    assert res["ok"] is True
    assert "neon%20city" in res["image_url"]


@pytest.mark.asyncio
async def test_query_pdf_rag_handles_missing_qdrant_gracefully():
    res = json.loads(await query_pdf_rag.ainvoke({"query": "architecture"}))
    assert "chunks" in res

import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

ROOT = Path(__file__).resolve().parents[2]
AGENT_APP = ROOT / "backend" / "services" / "agent" / "app"
if str(AGENT_APP) not in sys.path:
    sys.path.insert(0, str(AGENT_APP))

from deploy.shipper import deploy_preview, rollback_deploy


@pytest.mark.asyncio
async def test_deploy_and_rollback_with_mocked_provider():
    fake_res = MagicMock()
    fake_res.raise_for_status = MagicMock()
    fake_client = AsyncMock()
    fake_client.post.return_value = fake_res
    fake_client.__aenter__.return_value = fake_client

    with patch("deploy.shipper.httpx.AsyncClient", return_value=fake_client):
        dep = await deploy_preview("vercel", "feat/ui", "abc123", "https://api.vercel.com/hook")
        assert dep["ok"] is True
        assert "feat-ui" in dep["preview_url"]

        rb = await rollback_deploy("vercel", "prev000", "https://api.vercel.com/rollback")
        assert rb["ok"] is True
        assert rb["rolled_back_to"] == "prev000"

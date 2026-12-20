import sys
import types
from pathlib import Path
from unittest.mock import MagicMock

from langgraph.checkpoint.memory import MemorySaver

ROOT = Path(__file__).resolve().parents[2]
AGENT_APP = ROOT / "backend" / "services" / "agent" / "app"
if str(AGENT_APP) not in sys.path:
    sys.path.insert(0, str(AGENT_APP))

# Stub shared.redis.rediss so importing react_graph does not require live Redis
fake_shared = types.ModuleType("shared")
fake_redis_pkg = types.ModuleType("shared.redis")
fake_rediss_mod = types.ModuleType("shared.redis.rediss")
fake_rediss_mod.redis_client = MagicMock()
sys.modules.setdefault("shared", fake_shared)
sys.modules.setdefault("shared.redis", fake_redis_pkg)
sys.modules.setdefault("shared.redis.rediss", fake_rediss_mod)

from workflows.react_graph import _normalize_postgres_url, build_react_graph, create_checkpointer


def test_normalize_postgres_url_strips_sqlalchemy_driver():
    assert (
        _normalize_postgres_url("postgresql+psycopg2://u:p@host:5432/db")
        == "postgresql://u:p@host:5432/db"
    )
    assert (
        _normalize_postgres_url("postgresql+asyncpg://u:p@host:5432/db")
        == "postgresql://u:p@host:5432/db"
    )


def test_create_checkpointer_falls_back_to_memory_without_url(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    saver = create_checkpointer(database_url="")
    assert isinstance(saver, MemorySaver)


def test_build_react_graph_preserves_checkpointer_reference():
    saver = MemorySaver()
    g1 = build_react_graph(checkpointer=saver)
    g2 = build_react_graph(checkpointer=saver)
    assert g1.checkpointer is saver
    assert g2.checkpointer is saver

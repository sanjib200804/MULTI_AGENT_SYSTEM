import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AUTH_DIR = ROOT / "backend" / "services" / "auth"
if str(AUTH_DIR) not in sys.path:
    sys.path.insert(0, str(AUTH_DIR))

from app.core.rbac import generate_api_key, has_permission, hash_api_key


def test_rbac_permissions_enforce_roles():
    assert has_permission("owner", "manage_billing") is True
    assert has_permission("admin", "manage_members") is True
    assert has_permission("admin", "manage_billing") is False
    assert has_permission("member", "run") is True
    assert has_permission("viewer", "write") is False
    assert has_permission("viewer", "read") is True


def test_api_key_generation_and_hashing():
    raw, digest = generate_api_key()
    assert raw.startswith("ag_")
    assert hash_api_key(raw) == digest

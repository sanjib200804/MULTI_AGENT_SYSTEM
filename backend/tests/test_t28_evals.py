import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EVALS_DIR = ROOT / "backend" / "evals"
if str(EVALS_DIR) not in sys.path:
    sys.path.insert(0, str(EVALS_DIR))

from run_eval import run_task_suite


def test_eval_task_suite_dry_run_passes():
    results = run_task_suite(dry_run=True)
    assert len(results) == 3
    assert all(r["ok"] for r in results)
    assert all(r["cost_usd"] == 0.0 for r in results)

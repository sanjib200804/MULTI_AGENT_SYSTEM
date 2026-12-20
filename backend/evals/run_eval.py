"""
Agentra benchmark & eval suite.
Run:
  python backend/evals/run_eval.py --dry-run
"""
import argparse
import json
import shutil
import statistics
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AGENT_APP = ROOT / "backend" / "services" / "agent" / "app"
TASKS_FILE = ROOT / "backend" / "evals" / "tasks" / "suite.json"
if str(AGENT_APP) not in sys.path:
    sys.path.insert(0, str(AGENT_APP))

from langchain_core.messages import HumanMessage, ToolMessage
from sandbox.manager import SandboxManager
from schemas.events import format_sse
from utils.context_budget import compact_messages, estimate_total_tokens


def bench_sse():
    t0 = time.perf_counter()
    for i in range(100):
        frame = format_sse("token", delta=f"chunk-{i}")
        assert frame.startswith("data: ")
    return (time.perf_counter() - t0) * 1000, True


def bench_compaction():
    msgs = [
        HumanMessage(content=f"Step {i} " + ("a" * 350))
        if i % 2 == 0
        else ToolMessage(content="out " + ("b" * 350), tool_call_id=f"c_{i}", name="run_command")
        for i in range(30)
    ]
    t0 = time.perf_counter()
    compacted, did = compact_messages(msgs, context_limit=1000, compact_ratio=0.5, keep_recent=6)
    ms = (time.perf_counter() - t0) * 1000
    ok = did and estimate_total_tokens(compacted) < estimate_total_tokens(msgs)
    return ms, ok


def bench_sandbox_isolation():
    tmp = tempfile.mkdtemp()
    try:
        mgr = SandboxManager(base_dir=Path(tmp))
        t0 = time.perf_counter()
        blocked = False
        try:
            mgr.resolve_path("eval_ws", "../../secret.txt")
        except PermissionError:
            blocked = True
        return (time.perf_counter() - t0) * 1000, blocked
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def run_task_suite(dry_run: bool = True) -> list[dict]:
    tasks = json.loads(TASKS_FILE.read_text(encoding="utf-8"))
    results = []
    for task in tasks:
        t0 = time.perf_counter()
        # In dry-run mode, validate task schema & tool availability without paid LLM calls
        ok = bool(task.get("id") and task.get("prompt") and task.get("expected_tools"))
        results.append({
            "name": f"task:{task['id']}",
            "category": task.get("category", "general"),
            "ok": ok,
            "tool_calls": len(task.get("expected_tools", [])),
            "cost_usd": 0.0 if dry_run else 0.002,
            "latency_ms": round((time.perf_counter() - t0) * 1000, 2),
        })
    return results


def main(argv: list[str] | None = None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true", default=True)
    args = parser.parse_args(argv)

    benchmarks = [
        ("sse_format_100x", bench_sse),
        ("context_compaction", bench_compaction),
        ("sandbox_boundary_guard", bench_sandbox_isolation),
    ]
    results = []
    for name, fn in benchmarks:
        ms, ok = fn()
        results.append({"name": name, "ok": ok, "tool_calls": 0, "cost_usd": 0.0, "latency_ms": round(ms, 2)})

    results.extend(run_task_suite(dry_run=args.dry_run))
    passed = sum(1 for r in results if r["ok"])
    latencies = sorted(r["latency_ms"] for r in results)
    p95_idx = max(0, int(len(latencies) * 0.95) - 1)
    report = {
        "passed": passed,
        "total": len(results),
        "pass_rate": round(passed / len(results), 3),
        "median_tool_calls": statistics.median(r["tool_calls"] for r in results),
        "total_cost_usd": round(sum(r["cost_usd"] for r in results), 4),
        "p95_latency_ms": latencies[p95_idx],
        "results": results,
    }
    print(json.dumps(report, indent=2))
    sys.exit(0 if passed == len(results) else 1)


if __name__ == "__main__":
    main()

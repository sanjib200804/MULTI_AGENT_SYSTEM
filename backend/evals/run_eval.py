"""
Lightweight local benchmark suite for Agentra core subsystems.
Run: python backend/evals/run_eval.py
"""
import json
import os
import shutil
import statistics
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AGENT_APP = ROOT / "backend" / "services" / "agent" / "app"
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


def main():
    benchmarks = [
        ("sse_format_100x", bench_sse),
        ("context_compaction", bench_compaction),
        ("sandbox_boundary_guard", bench_sandbox_isolation),
    ]
    results = []
    for name, fn in benchmarks:
        ms, ok = fn()
        results.append({"name": name, "ok": ok, "latency_ms": round(ms, 2)})

    passed = sum(1 for r in results if r["ok"])
    report = {
        "passed": passed,
        "total": len(results),
        "pass_rate": round(passed / len(results), 3),
        "median_latency_ms": round(statistics.median(r["latency_ms"] for r in results), 2),
        "results": results,
    }
    print(json.dumps(report, indent=2))
    sys.exit(0 if passed == len(results) else 1)


if __name__ == "__main__":
    main()

import json
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AGENT_APP = ROOT / "backend" / "services" / "agent" / "app"
if str(AGENT_APP) not in sys.path:
    sys.path.insert(0, str(AGENT_APP))

from sandbox.manager import SandboxManager
from schemas.events import format_sse


def test_stream_command_yields_incremental_lines_and_sse_formats():
    tmp = tempfile.mkdtemp()
    try:
        mgr = SandboxManager(base_dir=Path(tmp))
        lines = list(mgr.stream_command("t18_ws", 'python -c "print(1); print(2)"'))
        assert lines == ["1", "2"]

        frame = format_sse("tool.output", call_id="c1", delta="1\n")
        payload = json.loads(frame[6:].strip())
        assert payload["type"] == "tool.output"
        assert payload["delta"] == "1\n"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

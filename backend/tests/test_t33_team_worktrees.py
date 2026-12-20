import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AGENT_APP = ROOT / "backend" / "services" / "agent" / "app"
if str(AGENT_APP) not in sys.path:
    sys.path.insert(0, str(AGENT_APP))

from workflows.team_graph import TeamBoard, TeamTask, create_role_worktree, merge_role_branch


def test_parallel_worktree_tasks_and_merge():
    tmp = tempfile.mkdtemp()
    try:
        repo = Path(tmp)
        subprocess.run(["git", "init"], cwd=str(repo), check=True, capture_output=True)
        subprocess.run(["git", "config", "user.email", "team@agentra.dev"], cwd=str(repo), check=True)
        subprocess.run(["git", "config", "user.name", "Agentra Team"], cwd=str(repo), check=True)
        (repo / "README.md").write_text("init\n", encoding="utf-8")
        subprocess.run(["git", "add", "-A"], cwd=str(repo), check=True)
        subprocess.run(["git", "commit", "-m", "init"], cwd=str(repo), check=True, capture_output=True)

        wt_be = create_role_worktree(repo, "backend", "feat/be")
        wt_fe = create_role_worktree(repo, "frontend", "feat/fe")

        (wt_be / "api.py").write_text("ok = True\n", encoding="utf-8")
        subprocess.run(["git", "add", "-A"], cwd=str(wt_be), check=True)
        subprocess.run(["git", "commit", "-m", "be"], cwd=str(wt_be), check=True, capture_output=True)

        (wt_fe / "ui.jsx").write_text("export default null;\n", encoding="utf-8")
        subprocess.run(["git", "add", "-A"], cwd=str(wt_fe), check=True)
        subprocess.run(["git", "commit", "-m", "fe"], cwd=str(wt_fe), check=True, capture_output=True)

        assert merge_role_branch(repo, "feat/be") is True
        assert merge_role_branch(repo, "feat/fe") is True
        assert (repo / "api.py").exists()
        assert (repo / "ui.jsx").exists()

        board = TeamBoard(team_run_id="tr_1", tasks=[TeamTask(id="1", role="backend", title="API", status="done")])
        assert board.to_dict()["tasks"][0]["role"] == "backend"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

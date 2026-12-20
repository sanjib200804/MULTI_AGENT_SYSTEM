import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class TeamTask:
    id: str
    role: str
    title: str
    status: str = "queued"
    branch: str = ""
    worktree_path: str = ""
    blocker: str = ""


@dataclass
class TeamBoard:
    team_run_id: str
    tasks: list[TeamTask] = field(default_factory=list)
    handoffs: list[dict[str, str]] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "team_run_id": self.team_run_id,
            "tasks": [t.__dict__ for t in self.tasks],
            "handoffs": self.handoffs,
        }


def create_role_worktree(repo_root: Path, role: str, branch: str) -> Path:
    """Create an isolated git worktree for a specialist agent role."""
    wt_dir = repo_root / ".agentra_worktrees" / role
    wt_dir.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["git", "worktree", "add", "-b", branch, str(wt_dir)],
        cwd=str(repo_root),
        check=True,
        capture_output=True,
        text=True,
    )
    return wt_dir


def merge_role_branch(repo_root: Path, branch: str) -> bool:
    """Merge a completed worker branch back into the current branch."""
    proc = subprocess.run(
        ["git", "merge", "--no-ff", branch, "-m", f"merge({branch}): integrate agent work"],
        cwd=str(repo_root),
        capture_output=True,
        text=True,
    )
    return proc.returncode == 0

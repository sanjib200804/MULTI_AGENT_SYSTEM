import json
import subprocess
from langchain_core.tools import tool

from sandbox.manager import sandbox_manager, truncate_output


def _run_git(workspace_id: str, args: list[str], timeout_s: int = 30) -> dict:
    root = sandbox_manager.get_workspace_root(workspace_id)
    try:
        proc = subprocess.run(
            ["git", *args],
            cwd=str(root),
            capture_output=True,
            text=True,
            timeout=timeout_s,
        )
        return {
            "ok": proc.returncode == 0,
            "exit_code": proc.returncode,
            "stdout": truncate_output(proc.stdout),
            "stderr": truncate_output(proc.stderr),
        }
    except Exception as err:
        return {"ok": False, "exit_code": -1, "stdout": "", "stderr": str(err)}


@tool
def git_status(workspace_id: str) -> str:
    """Show git status (short format) inside the isolated workspace."""
    return json.dumps(_run_git(workspace_id, ["status", "--short"]))


@tool
def git_diff(workspace_id: str, staged: bool = False) -> str:
    """Show git diff (unstaged or staged) inside the isolated workspace."""
    args = ["diff", "--staged"] if staged else ["diff"]
    return json.dumps(_run_git(workspace_id, args))


@tool
def git_branch(workspace_id: str, name: str | None = None, checkout: bool = True) -> str:
    """List branches, or create/checkout a branch inside the isolated workspace."""
    if not name:
        return json.dumps(_run_git(workspace_id, ["branch", "--list"]))
    args = ["checkout", "-b", name] if checkout else ["branch", name]
    return json.dumps(_run_git(workspace_id, args))


@tool
def git_commit(workspace_id: str, message: str, add_all: bool = True) -> str:
    """Stage changes (optional) and create a git commit inside the isolated workspace."""
    if not (message or "").strip():
        return json.dumps({"ok": False, "error": "Commit message cannot be empty"})
    if add_all:
        add_res = _run_git(workspace_id, ["add", "-A"])
        if not add_res["ok"]:
            return json.dumps(add_res)
    return json.dumps(_run_git(workspace_id, ["commit", "-m", message.strip()]))


@tool
def git_push(workspace_id: str, remote: str = "origin", branch: str = "HEAD") -> str:
    """Push a branch to a remote repository."""
    return json.dumps(_run_git(workspace_id, ["push", remote, branch], timeout_s=60))


@tool
def git_create_pr(workspace_id: str, title: str, body: str = "", base: str = "main") -> str:
    """Create a GitHub Pull Request using `gh pr create` inside the workspace."""
    root = sandbox_manager.get_workspace_root(workspace_id)
    try:
        proc = subprocess.run(
            ["gh", "pr", "create", "--title", title, "--body", body, "--base", base],
            cwd=str(root),
            capture_output=True,
            text=True,
            timeout=60,
        )
        return json.dumps({
            "ok": proc.returncode == 0,
            "exit_code": proc.returncode,
            "stdout": truncate_output(proc.stdout),
            "stderr": truncate_output(proc.stderr),
        })
    except Exception as err:
        return json.dumps({"ok": False, "exit_code": -1, "stdout": "", "stderr": str(err)})


@tool
def git_clone(workspace_id: str, repo_url: str, branch: str | None = None) -> str:
    """Clone an HTTPS git repository into the isolated workspace."""
    if not repo_url or not repo_url.startswith("https://"):
        return json.dumps({"ok": False, "error": "Only https:// repository URLs are allowed"})
    args = ["clone", "--depth", "1"]
    if branch:
        args.extend(["--branch", branch])
    args.extend([repo_url, "."])
    return json.dumps(_run_git(workspace_id, args, timeout_s=60))


GIT_TOOLS = [
    git_status,
    git_diff,
    git_branch,
    git_commit,
    git_push,
    git_create_pr,
    git_clone,
]

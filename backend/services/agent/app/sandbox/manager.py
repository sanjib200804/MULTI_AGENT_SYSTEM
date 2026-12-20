import io
import os
import re
import subprocess
import tarfile
import time
from pathlib import Path
from typing import Any

DEFAULT_BASE_DIR = Path(__file__).resolve().parents[2] / "workspaces"
MAX_OUTPUT_CHARS = 8000
MAX_READ_LINES = 400
DEFAULT_TIMEOUT_S = 30
MAX_TIMEOUT_S = 120


def sanitize_workspace_id(workspace_id: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_-]", "_", (workspace_id or "default").strip())
    return cleaned[:64] or "default"


def truncate_output(text: str, max_chars: int = MAX_OUTPUT_CHARS) -> str:
    if not text or len(text) <= max_chars:
        return text or ""
    head = int(max_chars * 0.6)
    tail = int(max_chars * 0.35)
    omitted = len(text) - head - tail
    return (
        f"{text[:head]}\n"
        f"... [truncated {omitted} chars] ...\n"
        f"{text[-tail:]}"
    )


class SandboxManager:
    """
    Manages isolated per-session workspaces for file operations, command execution,
    and MinIO/S3 snapshot persistence.
    """

    def __init__(self, base_dir: Path | None = None):
        env_base = os.getenv("SANDBOX_BASE_DIR")
        self.base_dir = Path(env_base) if env_base else (base_dir or DEFAULT_BASE_DIR)
        self.base_dir.mkdir(parents=True, exist_ok=True)
        self.mode = os.getenv("SANDBOX_MODE", "local").strip().lower()
        self.docker_image = os.getenv("SANDBOX_DOCKER_IMAGE", "agentra-sandbox:latest")
        self.manager_url = (os.getenv("SANDBOX_MANAGER_URL") or "http://sandbox-manager:8004").rstrip("/")
        self.manager_token = os.getenv("SANDBOX_MANAGER_TOKEN") or "dev-sandbox-token"

    def get_workspace_root(self, workspace_id: str) -> Path:
        safe_id = sanitize_workspace_id(workspace_id)
        root = (self.base_dir / safe_id).resolve()
        root.mkdir(parents=True, exist_ok=True)
        return root

    def resolve_path(self, workspace_id: str, rel_path: str) -> Path:
        """Resolve a relative path strictly inside the workspace root."""
        root = self.get_workspace_root(workspace_id)
        raw = (rel_path or ".").replace("\\", "/").lstrip("/")
        candidate = (root / raw).resolve()
        try:
            candidate.relative_to(root)
        except ValueError as exc:
            raise PermissionError(f"Path escapes workspace boundary: {rel_path}") from exc
        return candidate

    def run_command(
        self,
        workspace_id: str,
        command: str,
        timeout_s: int = DEFAULT_TIMEOUT_S,
    ) -> dict[str, Any]:
        root = self.get_workspace_root(workspace_id)
        timeout = max(1, min(int(timeout_s or DEFAULT_TIMEOUT_S), MAX_TIMEOUT_S))
        started = time.perf_counter()

        try:
            if self.mode == "daemon":
                import httpx

                res = httpx.post(
                    f"{self.manager_url}/sandboxes/{sanitize_workspace_id(workspace_id)}/exec",
                    headers={"X-Sandbox-Token": self.manager_token},
                    json={"command": command, "timeout_s": timeout},
                    timeout=timeout + 10,
                )
                res.raise_for_status()
                data = res.json()
                data["stdout"] = truncate_output(data.get("stdout", ""))
                data["stderr"] = truncate_output(data.get("stderr", ""))
                return data
            if self.mode == "docker":
                cmd = [
                    "docker",
                    "run",
                    "--rm",
                    "--network",
                    "none",
                    "--memory",
                    "512m",
                    "--cpus",
                    "1",
                    "--pids-limit",
                    "128",
                    "--user",
                    "sandbox",
                    "-v",
                    f"{root}:/workspace",
                    "-w",
                    "/workspace",
                    self.docker_image,
                    "bash",
                    "-lc",
                    command,
                ]
                proc = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    timeout=timeout,
                )
            else:
                proc = subprocess.run(
                    command,
                    shell=True,
                    cwd=str(root),
                    capture_output=True,
                    text=True,
                    timeout=timeout,
                )

            return {
                "ok": proc.returncode == 0,
                "exit_code": proc.returncode,
                "stdout": truncate_output(proc.stdout),
                "stderr": truncate_output(proc.stderr),
                "duration_ms": round((time.perf_counter() - started) * 1000, 1),
                "mode": self.mode,
            }
        except subprocess.TimeoutExpired:
            return {
                "ok": False,
                "exit_code": -1,
                "stdout": "",
                "stderr": f"Command timed out after {timeout}s",
                "duration_ms": round((time.perf_counter() - started) * 1000, 1),
                "mode": self.mode,
            }
        except Exception as err:
            return {
                "ok": False,
                "exit_code": -1,
                "stdout": "",
                "stderr": str(err),
                "duration_ms": round((time.perf_counter() - started) * 1000, 1),
                "mode": self.mode,
            }

    def save_snapshot(self, workspace_id: str, version: int = 1) -> dict[str, Any]:
        """Archive workspace directory to tar.gz and upload to S3/MinIO."""
        root = self.get_workspace_root(workspace_id)
        safe_id = sanitize_workspace_id(workspace_id)
        buffer = io.BytesIO()
        with tarfile.open(fileobj=buffer, mode="w:gz") as tar:
            tar.add(root, arcname=".")
        data = buffer.getvalue()

        bucket = os.getenv("AWS_BUCKET_NAME")
        if not bucket:
            return {"ok": False, "error": "AWS_BUCKET_NAME is not configured", "size_bytes": len(data)}

        from config.s3 import s3

        key = f"workspaces/{safe_id}/snapshot-v{version}.tar.gz"
        s3.put_object(
            Bucket=bucket,
            Key=key,
            Body=data,
            ContentType="application/gzip",
        )
        return {"ok": True, "storage_key": key, "size_bytes": len(data)}

    def restore_snapshot(self, workspace_id: str, version: int = 1) -> dict[str, Any]:
        """Download tar.gz snapshot from S3/MinIO and extract safely into workspace root."""
        bucket = os.getenv("AWS_BUCKET_NAME")
        if not bucket:
            return {"ok": False, "error": "AWS_BUCKET_NAME is not configured"}

        from config.s3 import s3

        root = self.get_workspace_root(workspace_id)
        safe_id = sanitize_workspace_id(workspace_id)
        key = f"workspaces/{safe_id}/snapshot-v{version}.tar.gz"
        obj = s3.get_object(Bucket=bucket, Key=key)
        data = obj["Body"].read()
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
            tar.extractall(path=root, filter="data")
        return {"ok": True, "storage_key": key, "restored_bytes": len(data)}

    def stream_command(
        self,
        workspace_id: str,
        command: str,
        timeout_s: int = DEFAULT_TIMEOUT_S,
    ):
        """Yield incremental output lines from a command inside the workspace."""
        root = self.get_workspace_root(workspace_id)
        timeout = max(1, min(int(timeout_s or DEFAULT_TIMEOUT_S), MAX_TIMEOUT_S))
        proc = subprocess.Popen(
            command,
            shell=True,
            cwd=str(root),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
        try:
            if proc.stdout:
                for line in proc.stdout:
                    yield line.rstrip("\r\n")
            proc.wait(timeout=timeout)
        finally:
            if proc.poll() is None:
                proc.kill()


sandbox_manager = SandboxManager()

from abc import ABC, abstractmethod
import os
import subprocess
import time
from typing import Any, Iterator


class SandboxRuntime(ABC):
    """Swappable sandbox runtime interface (Docker, gVisor, Sysbox, Kubernetes)."""

    @abstractmethod
    def create(self, workspace_id: str, ttl_seconds: int = 1800, network_enabled: bool = False) -> dict[str, Any]:
        ...

    @abstractmethod
    def exec(self, workspace_id: str, command: str, timeout_s: int = 30) -> dict[str, Any]:
        ...

    @abstractmethod
    def stream_logs(self, workspace_id: str) -> Iterator[str]:
        ...

    @abstractmethod
    def destroy(self, workspace_id: str) -> dict[str, Any]:
        ...

    @abstractmethod
    def cleanup_expired(self) -> int:
        ...


class DockerSandboxRuntime(SandboxRuntime):
    """Docker-backed runtime with non-root, resource limits, read-only rootfs, and TTL."""

    def __init__(self, image: str | None = None):
        self.image = image or os.getenv("SANDBOX_DOCKER_IMAGE", "agentra-sandbox:latest")
        self.sessions: dict[str, dict[str, Any]] = {}

    def _container_name(self, workspace_id: str) -> str:
        safe = "".join(c if c.isalnum() or c in "-_" else "_" for c in workspace_id)[:48]
        return f"agentra_sb_{safe}"

    def create(self, workspace_id: str, ttl_seconds: int = 1800, network_enabled: bool = False) -> dict[str, Any]:
        name = self._container_name(workspace_id)
        volume = f"agentra_ws_{name}"
        cmd = [
            "docker", "run", "-d", "--rm",
            "--name", name,
            "--user", "sandbox",
            "--read-only",
            "--tmpfs", "/tmp:rw,noexec,nosuid,size=64m",
            "--memory", "512m",
            "--cpus", "1",
            "--pids-limit", "128",
            "-v", f"{volume}:/workspace",
            "-w", "/workspace",
        ]
        if not network_enabled:
            cmd.extend(["--network", "none"])
        cmd.extend([self.image, "sleep", str(ttl_seconds)])

        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if proc.returncode != 0:
            return {"ok": False, "error": proc.stderr.strip()}

        self.sessions[workspace_id] = {
            "container": name,
            "expires_at": time.time() + ttl_seconds,
        }
        return {"ok": True, "workspace_id": workspace_id, "container": name}

    def exec(self, workspace_id: str, command: str, timeout_s: int = 30) -> dict[str, Any]:
        info = self.sessions.get(workspace_id)
        if not info:
            created = self.create(workspace_id)
            if not created.get("ok"):
                return created
            info = self.sessions[workspace_id]

        started = time.perf_counter()
        proc = subprocess.run(
            ["docker", "exec", info["container"], "bash", "-lc", command],
            capture_output=True,
            text=True,
            timeout=max(1, min(timeout_s, 120)),
        )
        return {
            "ok": proc.returncode == 0,
            "exit_code": proc.returncode,
            "stdout": proc.stdout,
            "stderr": proc.stderr,
            "duration_ms": round((time.perf_counter() - started) * 1000, 1),
            "mode": "daemon",
        }

    def stream_logs(self, workspace_id: str) -> Iterator[str]:
        info = self.sessions.get(workspace_id)
        if not info:
            return iter([])
        proc = subprocess.run(["docker", "logs", "--tail", "100", info["container"]], capture_output=True, text=True, timeout=10)
        return iter((proc.stdout or "").splitlines())

    def destroy(self, workspace_id: str) -> dict[str, Any]:
        info = self.sessions.pop(workspace_id, None)
        if not info:
            return {"ok": True, "destroyed": False}
        subprocess.run(["docker", "rm", "-f", info["container"]], capture_output=True, text=True, timeout=15)
        return {"ok": True, "destroyed": True, "container": info["container"]}

    def cleanup_expired(self) -> int:
        now = time.time()
        expired = [ws for ws, info in self.sessions.items() if info["expires_at"] <= now]
        for ws in expired:
            self.destroy(ws)
        return len(expired)

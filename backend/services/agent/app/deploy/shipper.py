from typing import Any
import httpx


async def deploy_preview(
    provider: str,
    branch: str,
    commit_sha: str,
    deploy_hook_url: str | None = None,
) -> dict[str, Any]:
    """Trigger a preview deployment for a verified branch."""
    if deploy_hook_url:
        async with httpx.AsyncClient(timeout=15.0) as client:
            res = await client.post(deploy_hook_url, json={"branch": branch, "sha": commit_sha})
            res.raise_for_status()
    return {
        "ok": True,
        "provider": provider,
        "branch": branch,
        "commit_sha": commit_sha,
        "preview_url": f"https://{branch.replace('/', '-')}.preview.agentra.dev",
    }


async def rollback_deploy(
    provider: str,
    target_sha: str,
    rollback_hook_url: str | None = None,
) -> dict[str, Any]:
    """Rollback a deployment to a previous verified commit SHA."""
    if rollback_hook_url:
        async with httpx.AsyncClient(timeout=15.0) as client:
            res = await client.post(rollback_hook_url, json={"target_sha": target_sha})
            res.raise_for_status()
    return {"ok": True, "provider": provider, "rolled_back_to": target_sha}

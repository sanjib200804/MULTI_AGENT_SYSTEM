import json
import os
from dataclasses import dataclass, field
from typing import Any

from core.telemetry import log_event


@dataclass
class MCPServerConfig:
    name: str
    command: str
    args: list[str] = field(default_factory=list)
    env: dict[str, str] = field(default_factory=dict)
    enabled: bool = True


def parse_mcp_servers_from_env(raw_json: str | None = None) -> list[MCPServerConfig]:
    """
    Parse MCP_SERVERS_JSON env var into typed MCPServerConfig entries.
    Expected format:
    [
      {"name": "github", "command": "npx", "args": ["-y", "@modelcontextprotocol/server-github"]}
    ]
    """
    raw = raw_json if raw_json is not None else os.getenv("MCP_SERVERS_JSON", "")
    raw = (raw or "").strip()
    if not raw:
        return []

    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError as err:
        log_event("mcp.config_error", error=str(err))
        return []

    if not isinstance(parsed, list):
        return []

    configs: list[MCPServerConfig] = []
    for item in parsed:
        if not isinstance(item, dict):
            continue
        name = str(item.get("name") or "").strip()
        command = str(item.get("command") or "").strip()
        if not name or not command:
            continue
        configs.append(
            MCPServerConfig(
                name=name,
                command=command,
                args=[str(a) for a in (item.get("args") or [])],
                env={str(k): str(v) for k, v in (item.get("env") or {}).items()},
                enabled=bool(item.get("enabled", True)),
            )
        )
    return configs


async def load_mcp_tools(configs: list[MCPServerConfig] | None = None) -> list[Any]:
    """
    Discover tools from configured MCP stdio servers using the official `mcp` SDK.
    Gracefully returns an empty list if no servers are configured or `mcp` is not installed.
    """
    server_configs = [c for c in (configs if configs is not None else parse_mcp_servers_from_env()) if c.enabled]
    if not server_configs:
        return []

    try:
        from langchain_core.tools import StructuredTool
        from mcp import ClientSession, StdioServerParameters  # type: ignore
        from mcp.client.stdio import stdio_client  # type: ignore
    except ImportError:
        log_event(
            "mcp.sdk_missing",
            message="Install the `mcp` package (`pip install mcp`) to enable external MCP servers.",
        )
        return []

    discovered_tools: list[Any] = []
    for cfg in server_configs:
        try:
            params = StdioServerParameters(
                command=cfg.command,
                args=cfg.args,
                env={**os.environ, **cfg.env} if cfg.env else None,
            )
            async with stdio_client(params) as (read, write):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    listed = await session.list_tools()
                    for remote_tool in listed.tools:
                        tool_name = f"mcp_{cfg.name}_{remote_tool.name}"
                        description = remote_tool.description or f"MCP tool {remote_tool.name} from {cfg.name}"

                        def _make_runner(server_params, remote_name: str):
                            async def _run(**kwargs: Any) -> str:
                                async with stdio_client(server_params) as (r, w):
                                    async with ClientSession(r, w) as s:
                                        await s.initialize()
                                        res = await s.call_tool(remote_name, arguments=kwargs)
                                        parts = [getattr(c, "text", str(c)) for c in (res.content or [])]
                                        return "\n".join(parts)
                            return _run

                        discovered_tools.append(
                            StructuredTool.from_function(
                                coroutine=_make_runner(params, remote_tool.name),
                                name=tool_name,
                                description=description,
                            )
                        )
            log_event("mcp.server_loaded", server=cfg.name, tools_count=len(discovered_tools))
        except Exception as err:
            log_event("mcp.server_error", server=cfg.name, error=str(err))

    return discovered_tools

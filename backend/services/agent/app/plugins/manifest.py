from typing import Literal
from pydantic import BaseModel


class PluginManifest(BaseModel):
    id: str
    name: str
    version: str = "1.0.0"
    kind: Literal["mcp", "skill", "agent"]
    entrypoint: str
    enabled: bool = True


def validate_plugin_manifest(raw: dict) -> PluginManifest:
    return PluginManifest.model_validate(raw)

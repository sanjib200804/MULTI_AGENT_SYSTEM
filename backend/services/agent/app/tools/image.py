import json
import urllib.parse
from langchain_core.tools import tool


@tool
def generate_image(prompt: str, width: int = 1024, height: int = 1024) -> str:
    """Generate an image URL from a text prompt."""
    clean = (prompt or "").strip()
    if not clean:
        return json.dumps({"ok": False, "error": "Prompt cannot be empty"})
    encoded = urllib.parse.quote(clean)
    url = f"https://image.pollinations.ai/prompt/{encoded}?width={width}&height={height}&nologo=true"
    return json.dumps({"ok": True, "prompt": clean, "image_url": url})

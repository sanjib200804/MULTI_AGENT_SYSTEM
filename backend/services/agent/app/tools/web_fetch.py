import json
import re
import httpx
from langchain_core.tools import tool

MAX_FETCH_BYTES = 100_000
MAX_TEXT_CHARS = 8_000


def _strip_html(raw: str) -> str:
    text = re.sub(r"<script[^>]*>.*?</script>", " ", raw, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"<style[^>]*>.*?</style>", " ", text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"<[^>]+>", " ", text)
    return " ".join(text.split())


@tool
async def web_fetch(url: str, timeout_s: int = 15) -> str:
    """Fetch a web page over HTTP(S) and return clean, size-capped text content."""
    if not url or not url.startswith(("http://", "https://")):
        return json.dumps({"ok": False, "error": "URL must start with http:// or https://"})

    timeout = max(2, min(int(timeout_s or 15), 30))
    try:
        async with httpx.AsyncClient(timeout=timeout, follow_redirects=True) as client:
            res = await client.get(url, headers={"User-Agent": "AgentraBot/1.0"})
            res.raise_for_status()
            raw = res.text[:MAX_FETCH_BYTES]
            ctype = res.headers.get("content-type", "")
            text = _strip_html(raw) if "html" in ctype.lower() else raw
            return json.dumps({
                "ok": True,
                "url": str(res.url),
                "status_code": res.status_code,
                "content": text[:MAX_TEXT_CHARS],
            })
    except Exception as err:
        return json.dumps({"ok": False, "url": url, "error": str(err)})

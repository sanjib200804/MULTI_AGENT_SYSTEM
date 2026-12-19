import json
import os
from langchain_core.tools import tool


@tool
def web_search(query: str, max_results: int = 5) -> str:
    """Search the web for up-to-date facts, news, documentation, or current events using Tavily."""
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        return json.dumps({"error": "TAVILY_API_KEY is not configured", "results": []})

    try:
        from tavily import TavilyClient

        client = TavilyClient(api_key=api_key)
        response = client.search(query=query, max_results=max(1, min(max_results, 10)))
        results = [
            {
                "title": item.get("title", ""),
                "url": item.get("url", ""),
                "content": (item.get("content") or "")[:500],
            }
            for item in response.get("results", [])
        ]
        return json.dumps({"query": query, "results": results})
    except Exception as err:
        return json.dumps({"error": str(err), "results": []})

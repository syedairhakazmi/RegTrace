import os
from dotenv import load_dotenv

load_dotenv()

def web_search(query: str, max_results: int = 5) -> list:
    """Search the web. Tries Tavily first, falls back to DuckDuckGo (both free)."""
    print(f"\n[Web Search] Searching: '{query[:60]}'")

    tavily_key = os.getenv("TAVILY_API_KEY")

    # ── Try Tavily first ───────────────────────────────────────
    if tavily_key and tavily_key != "your_tavily_key_here":
        try:
            from tavily import TavilyClient
            client = TavilyClient(api_key=tavily_key)
            response = client.search(query, max_results=max_results)
            results = [
                {"title": r.get("title", ""), "url": r.get("url", ""), "content": r.get("content", "")}
                for r in response.get("results", [])
            ]
            print(f"[Web Search] Tavily returned {len(results)} results.")
            return results
        except Exception as e:
            print(f"[Web Search] Tavily failed ({e}), trying DuckDuckGo...")

    # ── Fallback: DuckDuckGo (completely free, no key needed) ──
    try:
        from duckduckgo_search import DDGS
        with DDGS() as ddgs:
            raw = list(ddgs.text(query, max_results=max_results))
        results = [
            {"title": r.get("title", ""), "url": r.get("href", ""), "content": r.get("body", "")}
            for r in raw
        ]
        print(f"[Web Search] DuckDuckGo returned {len(results)} results.")
        return results
    except Exception as e:
        print(f"[Web Search] DuckDuckGo also failed: {e}")
        return []

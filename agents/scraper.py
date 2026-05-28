from datetime import datetime
from ddgs import DDGS
from config import LINKEDIN_CREATORS, MAX_RESULTS_PER_CREATOR


def scrape_linkedin_posts() -> list[dict]:
    """Search DuckDuckGo for recent LinkedIn posts from the top 9 AI creators."""
    all_posts = []

    for creator in LINKEDIN_CREATORS:
        print(f"    Searching: {creator['name']}...")
        posts = _search_creator(creator)
        all_posts.extend(posts)
        if not posts:
            print(f"    No results found for {creator['name']} — skipping.")

    return all_posts


def _search_creator(creator: dict) -> list[dict]:
    """Run searches for a single creator and return post snippets."""
    # Broad queries — no strict site: filter so DuckDuckGo doesn't block
    queries = [
        f'"{creator["search_name"]}" linkedin post AI 2026',
        f'"{creator["search_name"]}" linkedin.com AI',
    ]

    seen_urls: set[str] = set()
    results = []

    for query in queries:
        if len(results) >= MAX_RESULTS_PER_CREATOR:
            break
        try:
            with DDGS() as ddgs:
                raw = list(
                    ddgs.text(
                        query,
                        max_results=MAX_RESULTS_PER_CREATOR,
                        timelimit="w",
                    )
                )
            for item in raw:
                url = item.get("href", "")
                if url in seen_urls:
                    continue
                seen_urls.add(url)
                results.append(
                    {
                        "creator": creator["name"],
                        "profile": creator["profile"],
                        "title": item.get("title", ""),
                        "snippet": item.get("body", ""),
                        "url": url,
                        "scraped_at": datetime.now().isoformat(),
                    }
                )
                if len(results) >= MAX_RESULTS_PER_CREATOR:
                    break
        except Exception as exc:
            print(f"    Warning: search failed for {creator['name']}: {exc}")

    return results

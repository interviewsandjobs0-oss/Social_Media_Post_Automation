import json
from anthropic import Anthropic
from config import RESEARCH_MODEL

_client = Anthropic()


def analyze_posts(scraped_posts: list[dict]) -> dict:
    """Analyze scraped LinkedIn post snippets using Claude Sonnet 4.6.

    Returns a structured analysis dict covering trending topics, styles,
    visual patterns, and a recommended angle for a new post.
    """
    if not scraped_posts:
        return _fallback_analysis()

    posts_json = json.dumps(scraped_posts, indent=2, ensure_ascii=False)

    prompt = f"""You are a senior social media research analyst specialising in AI content on LinkedIn.

Below are recent LinkedIn post snippets scraped from the top 9 AI thought leaders over the last 3 days.
Some snippets may be partial (search engine excerpts). Extract as much signal as possible.

SCRAPED POSTS:
{posts_json}

Analyse these posts and return ONLY a valid JSON object — no markdown fences, no preamble — with exactly these fields:

{{
  "trending_topics": ["5–7 specific AI topics being actively discussed right now"],
  "dominant_styles": ["writing styles observed: e.g. personal story, data-driven, listicle, question-hook, prediction, hot-take"],
  "visual_patterns": "what kinds of images, charts, or documents appeared (infer from context if not explicit)",
  "engagement_signals": "what content patterns seem to generate discussion or reaction based on the posts",
  "key_themes": "2–3 sentence narrative summary of the main conversation across all creators this week",
  "recommended_angle": "one specific, differentiated angle for a NEW LinkedIn post that adds to the conversation without duplicating any of the scraped posts",
  "tone_guidance": "the tone that would work best given the current conversation: e.g. authoritative, contrarian, educational, conversational, urgent"
}}"""

    response = _client.messages.create(
        model=RESEARCH_MODEL,
        max_tokens=2048,
        messages=[{"role": "user", "content": prompt}],
    )

    return _parse_json(response.content[0].text)


def _fallback_analysis() -> dict:
    """Used when no posts were scraped — instructs Opus to use general AI knowledge."""
    return {
        "trending_topics": [
            "large language model advances",
            "AI agents and autonomy",
            "enterprise AI adoption",
            "AI regulation and safety",
            "open-source vs closed models",
        ],
        "dominant_styles": ["educational", "personal story", "data-driven"],
        "visual_patterns": "clean infographics, product screenshots, abstract tech visuals",
        "engagement_signals": "practical takeaways and personal opinions generate the most discussion",
        "key_themes": "No recent posts could be scraped. Use your knowledge of current AI LinkedIn discourse to generate a relevant, timely post.",
        "recommended_angle": "A fresh perspective on how AI agents are changing knowledge work — practical, specific, and opinionated",
        "tone_guidance": "conversational and direct",
    }


def _parse_json(raw: str) -> dict:
    text = raw.strip()
    if text.startswith("```"):
        parts = text.split("```")
        text = parts[1] if len(parts) > 1 else text
        if text.startswith("json"):
            text = text[4:]
    return json.loads(text.strip())

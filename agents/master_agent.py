import base64
import json
from anthropic import Anthropic
from config import MASTER_MODEL, MAX_IMAGE_RETRIES
from image_generator import generate_image

_client = Anthropic()


def create_linkedin_post(research_analysis: dict) -> dict:
    """Write a unique LinkedIn post and generate + review an image.

    Flow:
      1. Opus writes the post text and initial image prompt.
      2. Gemini generates the image.
      3. Opus reviews the image (vision).  If it rejects, it refines the prompt.
      4. Steps 2–3 repeat up to MAX_IMAGE_RETRIES times.
      5. On the final attempt Opus accepts regardless.

    Returns a dict with post text, image bytes, base64 image, and metadata.
    """
    post_data = _write_post(research_analysis)
    post_data = _run_image_loop(post_data)
    return post_data


def _write_post(research_analysis: dict) -> dict:
    """Opus 4.6 writes the LinkedIn post text and the first image prompt."""
    analysis_text = json.dumps(research_analysis, indent=2, ensure_ascii=False)

    prompt = f"""You are a top-tier LinkedIn content creator in the AI space with 200k+ followers.

Based on the research analysis below, create a brand-new, original LinkedIn post — not a summary or paraphrase of what others wrote, but a fresh perspective that adds to the conversation.

RESEARCH ANALYSIS:
{analysis_text}

Return ONLY a valid JSON object (no markdown fences, no preamble) with exactly these fields:

{{
  "post_title": "Punchy headline, 5–10 words",
  "post_text": "The full LinkedIn post. 200–350 words. Rules: strong first line with no 'excited to share' opener; short paragraphs with white space; max 3 hashtags at the very end; human voice, not corporate-speak; ends with a clear call-to-action or open question.",
  "image_prompt": "Detailed Gemini Imagen 4 prompt for a professional LinkedIn social image. Specify: visual style (photorealistic / editorial / illustrated), mood, colour palette, composition, subject matter that directly relates to the post topic. Avoid text in the image.",
  "image_alt_tag": "Descriptive alt text for the generated image (1–2 sentences).",
  "image_filename": "kebab-case-descriptive-filename.jpg"
}}"""

    response = _client.messages.create(
        model=MASTER_MODEL,
        max_tokens=4096,
        messages=[{"role": "user", "content": prompt}],
    )

    return _parse_json(response.content[0].text)


def _run_image_loop(post_data: dict) -> dict:
    """Generate image, let Opus review it, retry up to MAX_IMAGE_RETRIES times."""
    image_prompt = post_data["image_prompt"]
    max_attempts = MAX_IMAGE_RETRIES + 1  # e.g. 3 total

    for attempt in range(1, max_attempts + 1):
        is_final = attempt == max_attempts
        print(f"    Generating image — attempt {attempt}/{max_attempts}...")

        image_bytes = generate_image(image_prompt)
        image_b64 = base64.b64encode(image_bytes).decode("utf-8")

        if is_final:
            print("    Final attempt — image accepted automatically.")
            post_data.update(
                {
                    "image_bytes": image_bytes,
                    "image_b64": image_b64,
                    "image_attempts": attempt,
                }
            )
            return post_data

        # Opus reviews the image
        print("    Opus reviewing image quality...")
        accepted, refined_prompt = _review_image(
            image_b64, image_prompt, post_data
        )

        if accepted:
            print(f"    Image accepted on attempt {attempt}.")
            post_data.update(
                {
                    "image_bytes": image_bytes,
                    "image_b64": image_b64,
                    "image_attempts": attempt,
                }
            )
            return post_data

        print(f"    Image rejected — refining prompt for next attempt...")
        image_prompt = refined_prompt or image_prompt

    # Should never reach here, but safety net
    post_data.setdefault("image_bytes", b"")
    post_data.setdefault("image_b64", "")
    post_data.setdefault("image_attempts", max_attempts)
    return post_data


def _review_image(
    image_b64: str, prompt_used: str, post_data: dict
) -> tuple[bool, str]:
    """Ask Opus to evaluate the generated image.

    Returns (accepted: bool, refined_prompt: str).
    refined_prompt is empty string if accepted.
    """
    review_prompt = f"""You are reviewing an AI-generated image intended for a LinkedIn post.

POST TITLE: {post_data.get('post_title', '')}
POST TEXT (first 200 chars): {post_data.get('post_text', '')[:200]}
IMAGE PROMPT USED: {prompt_used}

Evaluate the image on:
1. Professional quality suitable for LinkedIn
2. Visual relevance to the post topic
3. Clean, uncluttered composition
4. No inappropriate or confusing elements

Return ONLY valid JSON (no markdown fences):
{{
  "accepted": true or false,
  "reason": "one-sentence explanation",
  "refined_prompt": "improved Imagen 4 prompt if not accepted; empty string if accepted"
}}"""

    response = _client.messages.create(
        model=MASTER_MODEL,
        max_tokens=512,
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": review_prompt},
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": "image/jpeg",
                            "data": image_b64,
                        },
                    },
                ],
            }
        ],
    )

    review = _parse_json(response.content[0].text)
    accepted = bool(review.get("accepted", False))
    refined = review.get("refined_prompt", "")
    return accepted, refined


def _parse_json(raw: str) -> dict:
    text = raw.strip()
    if text.startswith("```"):
        parts = text.split("```")
        text = parts[1] if len(parts) > 1 else text
        if text.startswith("json"):
            text = text[4:]
    return json.loads(text.strip())

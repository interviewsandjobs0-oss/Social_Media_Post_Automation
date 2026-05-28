---
name: make-social-on-demand
description: Use when the user says "let's create a linkedin post", "create a linkedin post", "generate a linkedin post", or similar requests to generate social media content for LinkedIn. Triggers the multi-agent LinkedIn post automation pipeline that researches top AI creators, writes an original post, and generates a matching image.
---

# LinkedIn Post Generator

Use this skill whenever the user asks to create a LinkedIn post.

## How to trigger the pipeline

Run the pipeline script from the project root:

```bash
python pipeline.py
```

This executes the full 3-stage multi-agent pipeline:

1. **Research Agent (Sonnet 4.6)** — searches DuckDuckGo for the last 3 days of posts from 9 top AI LinkedIn creators and analyses trending topics, styles, and engagement signals
2. **Master Agent (Opus 4.6)** — writes a unique, original LinkedIn post and a detailed image generation prompt
3. **Image loop** — Gemini Imagen 4 generates the image; Opus reviews it and refines the prompt if needed (max 2 retries, 3 total Gemini calls)

## After the pipeline completes

The script prints the full result. Present it to the user:

- Show the **post title** and full **post text**
- Confirm the **image has been saved** and show its file path
- Show the **image alt tag**
- Tell the user the **schema payload JSON** has been saved to `output/posts/`
- Ask: "Would you like to approve this post, regenerate it, or make any changes?"

## Important rules

- Always run `python pipeline.py` from the project root directory
- Do **not** publish to LinkedIn automatically — this step is review only
- Output images are saved to `output/images/`
- Output payload JSON files are saved to `output/posts/`
- The payload follows the schema in `references/schema.md`
- Make.com routing is documented in `references/make-routing.md` (future integration)

## Payload schema reference

See `references/schema.md` for the full field definitions.
Current routing for this workflow: `post_to_linkedin_page: true`, all others `false`.

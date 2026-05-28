# Make Social On Demand Schema

## Current payload schema

```json
{
  "schema_version": "2.2",
  "workflow": "linkedin-post-automation",
  "run_id": "social-2026-04-29-004",
  "generated_at": "2026-04-29T04:13:00Z",
  "test_mode": true,
  "user_instructions": "Create a realistic AI industry news social post. If multiple social platforms are selected, tailor each post to the platform instead of reusing identical copy.",
  "post_title": "OpenAI expands, AI spend surges, and the AI power race heats up",
  "image_filename": "ai-industry-roundup-2026-04-29-final.jpg",
  "image_mime_type": "image/jpeg",
  "image_b64": "<raw base64 bytes>",
  "image_alt_tag": "AI industry roundup social graphic with a realistic newsroom background and bold editorial headline overlay",
  "routing": {
    "upload_to_wordpress": true,
    "post_to_linkedin_page": true,
    "post_to_linkedin_profile": true,
    "post_to_facebook": true,
    "post_to_instagram": true,
    "post_to_twitter": true
  },
  "platform_posts": {
    "linkedin_page": {
      "enabled": true,
      "post_text": "Platform-specific post for LinkedIn company page"
    },
    "linkedin_profile": {
      "enabled": true,
      "post_text": "Platform-specific post for personal LinkedIn profile"
    },
    "facebook": {
      "enabled": true,
      "post_text": "Platform-specific post for Facebook page"
    },
    "instagram": {
      "enabled": true,
      "post_text": "Platform-specific caption for Instagram"
    },
    "twitter": {
      "enabled": true,
      "post_text": "Platform-specific post for Twitter (X)"
    }
  },
  "source_urls": [
    "https://example.com/story-1",
    "https://example.com/story-2"
  ]
}
```

## Field meanings

### Top level

- `schema_version`: Current payload contract version.
- `workflow`: Stable workflow identifier.
- `run_id`: Unique request id for debugging and replay checks.
- `generated_at`: ISO timestamp for the generated payload.
- `test_mode`: Boolean for safe testing and run verification.
- `user_instructions`: The original on-demand user intent in plain English.
- `post_title`: Headline/title for the creative.

### Image fields

- `image_filename`: Name Make should use when uploading media.
- `image_mime_type`: Usually `image/jpeg`, `image/png`, or `image/webp`.
- `image_b64`: Raw base64 image bytes. Do not prepend `data:image/...`.
- `image_alt_tag`: Alt text for platforms or CMS media libraries.

### Routing fields

- `routing.upload_to_wordpress`
- `routing.post_to_linkedin_page`
- `routing.post_to_linkedin_profile`
- `routing.post_to_facebook`
- `routing.post_to_instagram`
- `routing.post_to_twitter`

These booleans decide which Make routes should execute.

### Platform posts

Each platform has its own object:

- `enabled`: Mirror of whether this platform should publish.
- `post_text`: Final platform-specific copy.

### Source URLs

Use `source_urls` for story/article provenance when relevant.

## Working guidance

- Keep `platform_posts` populated with unique text when multiple routes are true.
- For single-platform runs, it is fine to leave the other platform entries disabled.
- Keep the payload lean. Do not reintroduce unused nested campaign metadata unless it becomes operationally necessary.

## Known-good routing examples

### LinkedIn page only

```json
{
  "routing": {
    "upload_to_wordpress": true,
    "post_to_linkedin_page": true,
    "post_to_linkedin_profile": false,
    "post_to_facebook": false,
    "post_to_instagram": false,
    "post_to_twitter": false
  }
}
```

### LinkedIn page + Facebook page

```json
{
  "routing": {
    "upload_to_wordpress": true,
    "post_to_linkedin_page": true,
    "post_to_linkedin_profile": false,
    "post_to_facebook": true,
    "post_to_instagram": false,
    "post_to_twitter": false
  }
}
```

### All social routes on

```json
{
  "routing": {
    "upload_to_wordpress": true,
    "post_to_linkedin_page": true,
    "post_to_linkedin_profile": true,
    "post_to_facebook": true,
    "post_to_instagram": true,
    "post_to_twitter": true
  }
}
```

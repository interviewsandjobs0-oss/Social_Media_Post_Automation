# Make Router Configuration

## Correct router design

Use a normal router with independent branches, not an if/else chain.

Recommended flow:

1. Webhook receives payload
2. Convert `image_b64` to binary
3. Optional WordPress upload
4. Router with separate branches for each destination

## Branch filters

### LinkedIn company page

Filter:
- `routing.post_to_linkedin_page = true`

Map copy from:
- `platform_posts.linkedin_page.post_text`

### LinkedIn personal profile

Filter:
- `routing.post_to_linkedin_profile = true`

Map copy from:
- `platform_posts.linkedin_profile.post_text`

### Facebook page

Filter:
- `routing.post_to_facebook = true`

Map copy from:
- `platform_posts.facebook.post_text`

### Instagram

Filter:
- `routing.post_to_instagram = true`

Map copy from:
- `platform_posts.instagram.post_text`

### Twitter (X)

Filter:
- `routing.post_to_twitter = true`

Map copy from:
- `platform_posts.twitter.post_text`

## Common mistake

Do not configure the Facebook branch like:

- `post_to_linkedin_page = false AND post_to_facebook = true`

That creates a priority chain and prevents multi-channel fan-out.

## Boolean gotcha

Confirm whether Make captured values as:

- boolean `true`
- or string `"true"`

If strings are captured, compare against `"true"` instead of boolean true.

## Recommended mapping fields

### WordPress upload

- binary data: `image_b64` after base64-to-binary conversion
- filename: `image_filename`
- title: `post_title`
- alt text: `image_alt_tag`

### LinkedIn modules

- file name: `image_filename`
- binary/media: converted image data
- title: `post_title`
- alt text: `image_alt_tag`
- content: platform-specific `post_text`

### Facebook module

- photo binary: converted image data
- file name: `image_filename`
- caption/message: `platform_posts.facebook.post_text`

### Instagram module

- caption: `platform_posts.instagram.post_text`
- if Instagram requires a URL instead of binary in the final scenario, upload to WordPress first and map the resulting media URL.

### Twitter (X) module

- post text/status: `platform_posts.twitter.post_text`
- if your X connector supports media upload directly, map the converted image data and `image_filename`
- if your X connector expects a URL instead of binary, upload media first and map the resulting public media URL into the X step

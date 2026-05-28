"""Image generation via Pollinations.ai — free, no API key required.

Uses the Flux model (high quality, good for editorial/social images).
API docs: https://image.pollinations.ai
"""
import io
import urllib.parse
import urllib.request


POLLINATIONS_URL = "https://image.pollinations.ai/prompt/{prompt}"
IMAGE_WIDTH = 1024
IMAGE_HEIGHT = 1024
IMAGE_MODEL = "flux"  # flux | turbo | dreamshaper


def generate_image(prompt: str) -> bytes:
    """Generate a JPEG image from a text prompt using Pollinations.ai.

    Returns raw image bytes (JPEG).
    Raises RuntimeError on HTTP failure.
    """
    encoded = urllib.parse.quote(prompt, safe="")
    url = (
        f"https://image.pollinations.ai/prompt/{encoded}"
        f"?width={IMAGE_WIDTH}&height={IMAGE_HEIGHT}"
        f"&model={IMAGE_MODEL}&nologo=true&enhance=true"
    )

    req = urllib.request.Request(url, headers={"User-Agent": "LinkedIn-Post-Bot/1.0"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        if resp.status != 200:
            raise RuntimeError(
                f"Pollinations.ai returned HTTP {resp.status} for the image request."
            )
        data = resp.read()

    return _ensure_jpeg(data)


def _ensure_jpeg(data: bytes) -> bytes:
    if data[:2] == b"\xff\xd8":
        return data
    try:
        from PIL import Image
        buf_in = io.BytesIO(data)
        img = Image.open(buf_in).convert("RGB")
        buf_out = io.BytesIO()
        img.save(buf_out, format="JPEG", quality=90)
        return buf_out.getvalue()
    except Exception:
        return data

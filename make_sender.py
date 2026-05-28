"""Send an approved payload to a Make.com webhook.

Uses only Python stdlib — no extra dependencies.
"""
import json
import urllib.error
import urllib.request


def send_to_make(payload: dict, webhook_url: str) -> bool:
    """POST the payload JSON to the Make.com webhook URL.

    Returns True on HTTP 2xx, False on any error.
    Prints a one-line status either way.
    """
    # Log a trimmed version — image_b64 is too large to print
    log_payload = {k: v for k, v in payload.items() if k != "image_b64"}
    log_payload["image_b64"] = f"<{len(payload.get('image_b64', ''))} chars, omitted>"

    print(f"\n  Sending payload to Make.com...")
    print(f"  Webhook: {webhook_url}")
    print(f"  run_id : {payload.get('run_id', 'unknown')}")
    print(f"  routing: {payload.get('routing', {})}")

    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        webhook_url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            status = resp.status
            body = resp.read().decode("utf-8", errors="replace")
            if 200 <= status < 300:
                print(f"  ✓ Make.com accepted the payload (HTTP {status}): {body[:80]}")
                return True
            else:
                print(f"  ✗ Make.com returned HTTP {status}: {body[:120]}")
                return False
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        print(f"  ✗ HTTP error {exc.code}: {body[:120]}")
        return False
    except urllib.error.URLError as exc:
        print(f"  ✗ Connection error: {exc.reason}")
        return False
    except Exception as exc:
        print(f"  ✗ Unexpected error: {exc}")
        return False

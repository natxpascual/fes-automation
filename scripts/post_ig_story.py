"""Post the next 9x16 card in round-robin order to Instagram Stories via Meta Graph API."""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

API_VERSION = "v21.0"
BASE_URL = f"https://graph.facebook.com/{API_VERSION}"
ROOT = Path(__file__).resolve().parent.parent
JPG_DIR = ROOT / "cards" / "9x16_jpg"
STATE_PATH = ROOT / "story_state.json"


def _load_dotenv(env_path: Path) -> None:
    """Load simple KEY=VALUE pairs from .env if not already in os.environ."""
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        os.environ.setdefault(key.strip(), val.strip().strip('"').strip("'"))


def _api_request(method: str, path: str, params: dict[str, str]) -> dict:
    url = f"{BASE_URL}/{path.lstrip('/')}"
    if method == "GET":
        url = f"{url}?{urllib.parse.urlencode(params)}"
        req = urllib.request.Request(url, method="GET")
    else:
        data = urllib.parse.urlencode(params).encode("utf-8")
        req = urllib.request.Request(url, data=data, method="POST")

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Graph API {method} {path} failed ({exc.code}): {body}") from exc


def _resolve_base_url(cli_base_url: str | None) -> str:
    if cli_base_url:
        return cli_base_url.rstrip("/")
    env_base = os.environ.get("IMAGE_BASE_URL", "").strip()
    if env_base:
        return env_base.rstrip("/")
    repo = os.environ.get("GITHUB_REPOSITORY", "").strip()
    branch = os.environ.get("GITHUB_REF_NAME", "main").strip() or "main"
    if repo:
        return f"https://raw.githubusercontent.com/{repo}/{branch}/cards/9x16_jpg"
    return "https://raw.githubusercontent.com/<OWNER>/<REPO>/main/cards/9x16_jpg"


def _load_state() -> dict:
    if STATE_PATH.exists():
        return json.loads(STATE_PATH.read_text(encoding="utf-8"))
    return {"next_index": 0, "last_posted_file": None, "last_posted_at": None, "total_posted": 0}


def _wait_until_finished(creation_id: str, access_token: str, max_attempts: int = 10) -> None:
    """Poll container status until FINISHED (Meta usually finishes in 1-5s for JPEGs)."""
    for attempt in range(1, max_attempts + 1):
        res = _api_request(
            "GET",
            creation_id,
            {"fields": "status_code", "access_token": access_token},
        )
        status = res.get("status_code")
        if status == "FINISHED":
            return
        if status == "ERROR":
            raise RuntimeError(f"Media container {creation_id} returned ERROR: {res}")
        print(f"Container {creation_id} status={status} (attempt {attempt}/{max_attempts}); waiting 3s...")
        time.sleep(3)
    raise TimeoutError(f"Media container {creation_id} did not finish in time.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Post next 9x16 card to Instagram Stories.")
    parser.add_argument("--dry-run", action="store_true", help="Print selected card and URL without posting.")
    parser.add_argument("--base-url", help="Override public HTTPS base URL for cards/9x16_jpg.")
    args = parser.parse_args()

    _load_dotenv(ROOT / ".env")

    cards = sorted(JPG_DIR.glob("*.jpg"))
    if not cards:
        print(f"Error: No .jpg files found in {JPG_DIR}. Run scripts/prepare_story_jpegs.py first.", file=sys.stderr)
        return 1

    state = _load_state()
    idx = int(state.get("next_index", 0)) % len(cards)
    selected = cards[idx]
    base_url = _resolve_base_url(args.base_url)
    image_url = f"{base_url}/{urllib.parse.quote(selected.name)}"
    next_idx = (idx + 1) % len(cards)

    print(f"Selected card [{idx + 1}/{len(cards)}]: {selected.name}")
    print(f"Image URL: {image_url}")
    print(f"Next index after post: {next_idx}")

    if args.dry_run:
        print("[DRY RUN] Skipping Meta Graph API call and state update.")
        return 0

    ig_user_id = os.environ.get("IG_USER_ID", "").strip()
    access_token = os.environ.get("IG_ACCESS_TOKEN", "").strip()
    if not ig_user_id or not access_token:
        print("Error: IG_USER_ID and IG_ACCESS_TOKEN must be set in environment or .env.", file=sys.stderr)
        return 1

    print("1/3 Creating Instagram Story media container...")
    container = _api_request(
        "POST",
        f"{ig_user_id}/media",
        {
            "image_url": image_url,
            "media_type": "STORIES",
            "access_token": access_token,
        },
    )
    creation_id = container["id"]
    print(f"Created container ID: {creation_id}")

    print("2/3 Checking container readiness...")
    _wait_until_finished(creation_id, access_token)

    print("3/3 Publishing Story...")
    published = _api_request(
        "POST",
        f"{ig_user_id}/media_publish",
        {
            "creation_id": creation_id,
            "access_token": access_token,
        },
    )
    print(f"Published Story media ID: {published.get('id')}")

    state["next_index"] = next_idx
    state["last_posted_file"] = selected.name
    state["last_posted_at"] = datetime.now(timezone.utc).isoformat()
    state["total_posted"] = int(state.get("total_posted", 0)) + 1
    STATE_PATH.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    print(f"Updated {STATE_PATH.name}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Exchange a short-lived Meta User Token for a never-expiring Page Access Token and IG_USER_ID."""

from __future__ import annotations

import getpass
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API_VERSION = "v21.0"
BASE_URL = f"https://graph.facebook.com/{API_VERSION}"
ROOT = Path(__file__).resolve().parent.parent
ENV_PATH = ROOT / ".env"


def _get_json_url(url: str) -> dict:
    req = urllib.request.Request(url, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Graph API error {exc.code}: {body}") from exc


def _get_json(path: str, params: dict[str, str]) -> dict:
    url = f"{BASE_URL}/{path.lstrip('/')}?{urllib.parse.urlencode(params)}"
    return _get_json_url(url)


def _fetch_all_pages(user_token: str) -> list[dict]:
    """Fetch all Facebook Pages across all pagination cursors."""
    pages: list[dict] = []
    data = _get_json(
        "me/accounts",
        {
            "fields": "id,name,access_token,instagram_business_account{id,username}",
            "limit": "100",
            "access_token": user_token,
        },
    )
    pages.extend(data.get("data", []))
    next_url = data.get("paging", {}).get("next")
    while next_url:
        data = _get_json_url(next_url)
        pages.extend(data.get("data", []))
        next_url = data.get("paging", {}).get("next")
    return pages


def main() -> int:
    print("=== Meta Instagram Graph API Token Setup ===\n")
    app_id = input("Meta App ID: ").strip()
    app_secret = getpass.getpass("Meta App Secret (hidden): ").strip()
    short_token = getpass.getpass("Short-lived User Access Token (hidden): ").strip()

    if not app_id or not app_secret or not short_token:
        print("Error: App ID, App Secret, and Short-lived Token are all required.", file=sys.stderr)
        return 1

    print("\n1/3 Exchanging for 60-day User Token...")
    long_user = _get_json(
        "oauth/access_token",
        {
            "grant_type": "fb_exchange_token",
            "client_id": app_id,
            "client_secret": app_secret,
            "fb_exchange_token": short_token,
        },
    )
    long_user_token = long_user["access_token"]

    print("2/3 Fetching all connected Facebook Pages...")
    accounts = _fetch_all_pages(long_user_token)
    if not accounts:
        print(
            "\nNote: /me/accounts returned 0 pages (common if the Page is in a Meta Business Portfolio "
            "without 'business_management' permission)."
        )
        manual_page_id = input("Enter your Facebook Page ID directly (from Graph API Explorer): ").strip()
        if not manual_page_id:
            print("Error: No Facebook Page ID provided.", file=sys.stderr)
            return 1
        chosen = _get_json(
            manual_page_id,
            {
                "fields": "id,name,access_token,instagram_business_account{id,username}",
                "access_token": long_user_token,
            },
        )
        if "access_token" not in chosen:
            print(
                "Error: Could not retrieve a Page Access Token for that Page ID. "
                "Make sure you generated a User Token with 'pages_show_list', 'pages_read_engagement', "
                "'instagram_basic', 'instagram_content_publish' (and 'business_management' if in Business Manager).",
                file=sys.stderr,
            )
            return 1
    elif len(accounts) == 1:
        chosen = accounts[0]
    else:
        print(f"\nFound {len(accounts)} Facebook Pages. Select the Page connected to your Instagram account:")
        for idx, page in enumerate(accounts, start=1):
            ig = page.get("instagram_business_account")
            ig_label = f" -> IG: @{ig.get('username', ig.get('id'))}" if ig else " (no IG linked)"
            print(f"  [{idx}] {page.get('name')} (ID: {page.get('id')}){ig_label}")
        sel = int(input("Enter number: ").strip()) - 1
        chosen = accounts[sel]

    page_id = chosen["id"]
    page_name = chosen.get("name", page_id)
    page_token = chosen["access_token"]

    print(f"3/3 Fetching Instagram Business/Creator ID for Page '{page_name}'...")
    page_info = _get_json(
        page_id,
        {
            "fields": "instagram_business_account{id,username}",
            "access_token": page_token,
        },
    )
    ig_account = page_info.get("instagram_business_account")
    if not ig_account or "id" not in ig_account:
        print(
            f"Error: Page '{page_name}' ({page_id}) has no linked instagram_business_account.",
            file=sys.stderr,
        )
        return 1

    ig_user_id = ig_account["id"]
    ig_username = ig_account.get("username", "unknown")

    ENV_PATH.write_text(
        f"IG_USER_ID={ig_user_id}\nIG_ACCESS_TOKEN={page_token}\n",
        encoding="utf-8",
    )

    print(f"\nSuccess! Linked Instagram account: @{ig_username} (IG_USER_ID: {ig_user_id})")
    print(f"Saved credentials locally to {ENV_PATH} (gitignored).")
    print("\nNext step: Add these two Repository Secrets in GitHub (Settings -> Secrets and variables -> Actions):")
    print(f"  - IG_USER_ID       = {ig_user_id}")
    print("  - IG_ACCESS_TOKEN  = (copy value from your local .env file)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

import os
import requests
from . import Listing

# Reddit API credentials — set via env vars or pass directly
# Register an app at https://www.reddit.com/prefs/apps (script type)
CLIENT_ID = os.getenv("REDDIT_CLIENT_ID", "")
CLIENT_SECRET = os.getenv("REDDIT_CLIENT_SECRET", "")
USER_AGENT = "warhammer-search/1.0"

SUBREDDITS = ["Warhammer", "Warhammer40k", "ageofsigmar", "minipainting", "brushforhire"]


def _get_token() -> str | None:
    if not CLIENT_ID or not CLIENT_SECRET:
        return None
    resp = requests.post(
        "https://www.reddit.com/api/v1/access_token",
        data={"grant_type": "client_credentials"},
        auth=(CLIENT_ID, CLIENT_SECRET),
        headers={"User-Agent": USER_AGENT},
        timeout=10,
    )
    if resp.ok:
        return resp.json().get("access_token")
    return None


def search(query: str, max_results: int = 20) -> list[Listing]:
    token = _get_token()
    if not token:
        print(
            "[Reddit] No API credentials found. "
            "Set REDDIT_CLIENT_ID and REDDIT_CLIENT_SECRET env vars.\n"
            "  Register at: https://www.reddit.com/prefs/apps"
        )
        return []

    headers = {"Authorization": f"Bearer {token}", "User-Agent": USER_AGENT}
    results = []

    for sub in SUBREDDITS:
        if len(results) >= max_results:
            break
        url = f"https://oauth.reddit.com/r/{sub}/search"
        params = {"q": query, "restrict_sr": 1, "sort": "new", "limit": 10}
        try:
            resp = requests.get(url, headers=headers, params=params, timeout=10)
            resp.raise_for_status()
        except requests.RequestException as e:
            print(f"[Reddit/{sub}] Request failed: {e}")
            continue

        for post in resp.json().get("data", {}).get("children", []):
            d = post["data"]
            results.append(
                Listing(
                    title=d.get("title", ""),
                    price="N/A",
                    source=f"Reddit/r/{sub}",
                    url="https://reddit.com" + d.get("permalink", ""),
                )
            )
            if len(results) >= max_results:
                break

    return results

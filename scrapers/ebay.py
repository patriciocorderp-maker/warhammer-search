import os
import requests
from . import Listing

# Free eBay Developer App ID — register at https://developer.ebay.com/
APP_ID = os.getenv("EBAY_APP_ID", "")

FINDING_API = "https://svcs.ebay.com/services/search/FindingService/v1"


def search(query: str, max_results: int = 20) -> list[Listing]:
    if not APP_ID:
        print(
            "[eBay] No API key found. Set EBAY_APP_ID env var.\n"
            "  Get a free key at: https://developer.ebay.com/"
        )
        return []

    params = {
        "OPERATION-NAME": "findItemsByKeywords",
        "SERVICE-VERSION": "1.0.0",
        "SECURITY-APPNAME": APP_ID,
        "RESPONSE-DATA-FORMAT": "JSON",
        "keywords": query,
        "paginationInput.entriesPerPage": min(max_results, 100),
        "sortOrder": "BestMatch",
    }

    try:
        resp = requests.get(FINDING_API, params=params, timeout=15)
        resp.raise_for_status()
        data = resp.json()
    except Exception as e:
        print(f"[eBay] Request failed: {e}")
        return []

    try:
        items = (
            data["findItemsByKeywordsResponse"][0]
            .get("searchResult", [{}])[0]
            .get("item", [])
        )
    except (KeyError, IndexError):
        return []

    results = []
    for item in items[:max_results]:
        title = item.get("title", [""])[0]
        url = item.get("viewItemURL", [""])[0]
        price_info = item.get("sellingStatus", [{}])[0].get("currentPrice", [{}])[0]
        price = f"${price_info.get('__value__', 'N/A')}" if price_info else "N/A"
        condition = (
            item.get("condition", [{}])[0].get("conditionDisplayName", [""])[0]
            if item.get("condition")
            else None
        )
        shipping = (
            item.get("shippingInfo", [{}])[0]
            .get("shippingServiceCost", [{}])[0]
            .get("__value__", None)
        )
        shipping_str = f"${shipping}" if shipping else None

        results.append(
            Listing(
                title=title,
                price=price,
                source="eBay",
                url=url,
                condition=condition,
                shipping=shipping_str,
            )
        )

    return results

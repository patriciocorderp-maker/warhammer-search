"""
Shopify-based hobby stores that expose the public /search/suggest.json endpoint.
Add more stores by extending STORES — any Shopify store works.
"""

import requests
from concurrent.futures import ThreadPoolExecutor, as_completed
from . import Listing

STORES = [
    {
        "name": "Goblin Gaming (UK)",
        "base_url": "https://www.goblingaming.co.uk",
        "currency": "£",
    },
    {
        "name": "Mighty Lancer Games (UK)",
        "base_url": "https://www.mightylancergames.co.uk",
        "currency": "£",
    },
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/124.0.0.0 Safari/537.36",
}


def _search_store(store: dict, query: str, limit: int) -> list[Listing]:
    url = f"{store['base_url']}/search/suggest.json"
    params = {
        "q": query,
        "resources[type]": "product",
        "resources[limit]": min(limit, 10),
    }
    try:
        resp = requests.get(url, params=params, headers=HEADERS, timeout=15)
        resp.raise_for_status()
        data = resp.json()
    except Exception as e:
        print(f"[{store['name']}] Request failed: {e}")
        return []

    products = data.get("resources", {}).get("results", {}).get("products", [])
    results = []
    currency = store["currency"]

    for p in products:
        title = p.get("title", "")
        price_raw = p.get("price", "")
        handle = p.get("handle", "")
        product_url = f"{store['base_url']}/products/{handle}"

        try:
            price_str = f"{currency}{float(price_raw):.2f}"
        except (ValueError, TypeError):
            price_str = price_raw or "N/A"

        results.append(
            Listing(
                title=title,
                price=price_str,
                source=store["name"],
                url=product_url,
            )
        )

    return results


def search(query: str, max_results: int = 20) -> list[Listing]:
    per_store = max(1, max_results // len(STORES))
    all_results: list[Listing] = []

    with ThreadPoolExecutor(max_workers=len(STORES)) as pool:
        futures = {
            pool.submit(_search_store, store, query, per_store): store
            for store in STORES
        }
        for future in as_completed(futures):
            try:
                all_results.extend(future.result())
            except Exception:
                pass

    return all_results[:max_results]

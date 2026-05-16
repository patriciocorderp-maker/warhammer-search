"""
Chilean Warhammer stores:
  - Piedra Bruja (Santiago, Shopify)
  - TopGames Chile (Santiago, WooCommerce)
  - Hangar 019 (Santiago, PrestaShop)
"""

import requests
from bs4 import BeautifulSoup
from concurrent.futures import ThreadPoolExecutor, as_completed
from . import Listing

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "es-CL,es;q=0.9,en;q=0.8",
}


def _clp(raw) -> str:
    try:
        return f"${int(raw):,}".replace(",", ".")
    except (ValueError, TypeError):
        return str(raw) if raw else "N/A"


# ── Piedra Bruja ─────────────────────────────────────────────────────────────

def _piedra_bruja(query: str, limit: int) -> list[Listing]:
    url = "https://piedrabruja.cl/search/suggest.json"
    params = {"q": query, "resources[type]": "product", "resources[limit]": min(limit, 10)}
    try:
        resp = requests.get(url, params=params, headers=HEADERS, timeout=15)
        resp.raise_for_status()
        products = resp.json().get("resources", {}).get("results", {}).get("products", [])
    except Exception as e:
        print(f"[Piedra Bruja] Request failed: {e}")
        return []

    return [
        Listing(
            title=p.get("title", ""),
            price=_clp(p.get("price")),
            source="Piedra Bruja (Santiago)",
            url="https://piedrabruja.cl/products/" + p.get("handle", ""),
        )
        for p in products
    ]


# ── TopGames Chile ────────────────────────────────────────────────────────────

def _topgames(query: str, limit: int) -> list[Listing]:
    url = "https://topgames.cl/"
    params = {"s": query, "post_type": "product"}
    try:
        resp = requests.get(url, params=params, headers=HEADERS, timeout=15)
        resp.raise_for_status()
    except Exception as e:
        print(f"[TopGames Chile] Request failed: {e}")
        return []

    soup = BeautifulSoup(resp.text, "lxml")
    results = []

    for item in soup.select("li.product"):
        title_el = item.select_one(".woocommerce-loop-product__title, h2")
        price_el = item.select_one(".woocommerce-Price-amount")
        link_el = item.select_one("a")

        if not title_el:
            continue
        results.append(
            Listing(
                title=title_el.get_text(strip=True),
                price=price_el.get_text(strip=True) if price_el else "N/A",
                source="TopGames Chile (Santiago)",
                url=link_el["href"] if link_el else "",
            )
        )
        if len(results) >= limit:
            break

    return results


# ── Hangar 019 ────────────────────────────────────────────────────────────────

def _hangar019(query: str, limit: int) -> list[Listing]:
    url = "https://www.hangar019.cl/buscar"
    params = {"controller": "search", "search_query": query}
    try:
        resp = requests.get(url, params=params, headers=HEADERS, timeout=15)
        resp.raise_for_status()
    except Exception as e:
        print(f"[Hangar 019] Request failed: {e}")
        return []

    soup = BeautifulSoup(resp.text, "lxml")
    results = []

    for item in soup.select(".ajax_block_product"):
        title_el = item.select_one(".product-name")
        price_el = item.select_one(".price")
        link_el = item.select_one("a")

        if not title_el:
            continue
        results.append(
            Listing(
                title=title_el.get_text(strip=True),
                price=price_el.get_text(strip=True) if price_el else "N/A",
                source="Hangar 019 (Santiago)",
                url=link_el["href"].split("?")[0] if link_el else "",
            )
        )
        if len(results) >= limit:
            break

    return results


# ── Public entry point ────────────────────────────────────────────────────────

_SCRAPERS = [_piedra_bruja, _topgames, _hangar019]


def search(query: str, max_results: int = 20) -> list[Listing]:
    per_store = max(1, max_results // len(_SCRAPERS))
    all_results: list[Listing] = []

    with ThreadPoolExecutor(max_workers=len(_SCRAPERS)) as pool:
        futures = {pool.submit(fn, query, per_store): fn for fn in _SCRAPERS}
        for future in as_completed(futures):
            try:
                all_results.extend(future.result())
            except Exception:
                pass

    return all_results[:max_results]

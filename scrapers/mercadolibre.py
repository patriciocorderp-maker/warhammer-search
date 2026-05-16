import requests
from bs4 import BeautifulSoup
from . import Listing

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "es-CL,es;q=0.9",
}


def search(query: str, max_results: int = 20) -> list[Listing]:
    slug = query.strip().replace(" ", "-")
    url = f"https://listado.mercadolibre.cl/{slug}"

    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        resp.raise_for_status()
    except requests.RequestException as e:
        print(f"[MercadoLibre CL] Request failed: {e}")
        return []

    soup = BeautifulSoup(resp.text, "lxml")
    results = []

    for item in soup.select(".ui-search-layout__item"):
        title_el = item.select_one(".poly-component__title, .ui-search-item__title")
        price_el = item.select_one(
            ".poly-price__current .andes-money-amount__fraction, "
            ".price-tag-fraction"
        )
        link_el = item.select_one("a.poly-component__title, a")

        if not title_el:
            continue

        price = f"${price_el.get_text(strip=True)}" if price_el else "N/A"
        raw_url = link_el["href"] if link_el else ""
        clean_url = raw_url.split("?")[0].split("#")[0]

        results.append(
            Listing(
                title=title_el.get_text(strip=True),
                price=price,
                source="MercadoLibre CL",
                url=clean_url,
            )
        )
        if len(results) >= max_results:
            break

    return results

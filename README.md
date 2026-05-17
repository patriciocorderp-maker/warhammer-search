# Warhammer Search CLI

Search for Warhammer boxes, figures, codexes, and rulebooks across multiple stores — including Santiago / Chile-based shops and MercadoLibre.

## Sources

| Key | Store | Region | Credentials needed |
|-----|-------|--------|--------------------|
| `stores` | Goblin Gaming + Mighty Lancer Games | UK | None |
| `chile` | Piedra Bruja · TopGames Chile · Hangar 019 | Santiago, CL | None |
| `ml` | MercadoLibre Chile | Chile | None |
| `ebay` | eBay (Finding API) | Global | `EBAY_APP_ID` |
| `reddit` | Reddit buy/sell posts | Global | `REDDIT_CLIENT_ID` + `REDDIT_CLIENT_SECRET` |

## Setup

```bash
git clone https://github.com/patriciocorderp-maker/warhammer-search.git
cd warhammer-search
pip install -r requirements.txt
```

### Optional API keys (set as env vars)

```bash
# Free eBay key — register at https://developer.ebay.com/
export EBAY_APP_ID="your-app-id"

# Free Reddit credentials — register at https://www.reddit.com/prefs/apps (script type)
export REDDIT_CLIENT_ID="your-client-id"
export REDDIT_CLIENT_SECRET="your-client-secret"
```

## Usage

```bash
# Search all sources
python main.py "space marines"

# Chile only
python main.py "necrons" --sources chile ml

# UK hobby stores only
python main.py "tau" --sources stores

# Limit results and export to CSV
python main.py "age of sigmar" --max 10 --export results.csv

# With eBay (needs EBAY_APP_ID)
python main.py "warhammer codex" --sources ebay chile ml
```

## Project structure

```
warhammer-search/
├── main.py                  # CLI entry point
├── requirements.txt
└── scrapers/
    ├── __init__.py          # Listing dataclass
    ├── hobby_stores.py      # Goblin Gaming + Mighty Lancer (Shopify API)
    ├── chile_stores.py      # Piedra Bruja, TopGames Chile, Hangar 019
    ├── mercadolibre.py      # MercadoLibre Chile (HTML scrape)
    ├── ebay.py              # eBay Finding API
    └── reddit.py            # Reddit OAuth API
```

## Adding more Shopify stores

Any Warhammer hobby store running on Shopify can be added to `scrapers/hobby_stores.py` (for UK/international) or `scrapers/chile_stores.py` (for Chile). Just extend the `STORES` list:

```python
{
    "name": "Store Name (Region)",
    "base_url": "https://www.example.com",
    "currency": "$",
}
```

## Notes

- **Games Workshop** and **Amazon** are behind bot-detection / AWS WAF and require a headless browser (Playwright) to scrape — not included.
- **Goblin Gaming** has GW trade restrictions that limit shipping to certain countries; verify Chile eligibility before ordering.
- Prices on MercadoLibre CL are in CLP and vary by individual seller.

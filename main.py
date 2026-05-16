#!/usr/bin/env python3
"""
Warhammer Search CLI
Search for Warhammer boxes and figures across eBay, hobby stores, Chile, and Reddit.

Usage:
    python main.py "space marines"
    python main.py "necrons" --sources chile ml
    python main.py "age of sigmar starter" --max 10 --export results.csv

Sources:
    ebay    eBay listings            (requires free EBAY_APP_ID — developer.ebay.com)
    stores  UK hobby stores          (Goblin Gaming + Mighty Lancer, no credentials)
    chile   Santiago / Chile stores  (Piedra Bruja, TopGames, Hangar 019 — no credentials)
    ml      MercadoLibre Chile       (no credentials)
    reddit  Reddit buy/sell posts    (requires REDDIT_CLIENT_ID + REDDIT_CLIENT_SECRET)
"""

import argparse
import csv
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed

from rich.console import Console
from rich.table import Table
from rich import box as rbox

from scrapers import Listing
from scrapers import ebay, hobby_stores, chile_stores, mercadolibre, reddit

console = Console()

SOURCE_MAP = {
    "ebay": ("eBay", ebay.search),
    "stores": ("UK Hobby Stores", hobby_stores.search),
    "chile": ("Chile Stores", chile_stores.search),
    "ml": ("MercadoLibre CL", mercadolibre.search),
    "reddit": ("Reddit", reddit.search),
}


def run_search(query: str, sources: list[str], max_results: int) -> list[Listing]:
    all_results: list[Listing] = []

    with ThreadPoolExecutor(max_workers=len(sources)) as pool:
        futures = {
            pool.submit(SOURCE_MAP[s][1], query, max_results): s for s in sources
        }
        for future in as_completed(futures):
            src = futures[future]
            try:
                results = future.result()
                all_results.extend(results)
                label = SOURCE_MAP[src][0]
                console.print(f"  [green]✓[/green] {label}: {len(results)} results")
            except Exception as e:
                console.print(f"  [red]✗[/red] {SOURCE_MAP[src][0]}: {e}")

    return all_results


def print_table(results: list[Listing]) -> None:
    table = Table(
        title="Warhammer Search Results",
        box=rbox.ROUNDED,
        show_lines=True,
        expand=True,
    )
    table.add_column("Source", style="cyan", no_wrap=True, min_width=22)
    table.add_column("Title", style="white", max_width=52)
    table.add_column("Price", style="green", no_wrap=True, min_width=10)
    table.add_column("Condition", style="yellow", no_wrap=True, min_width=10)
    table.add_column("URL", style="blue", max_width=40, overflow="fold")

    for r in results:
        table.add_row(r.source, r.title, r.price, r.condition or "-", r.url)

    console.print(table)


def export_csv(results: list[Listing], path: str) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Source", "Title", "Price", "Condition", "Shipping", "URL"])
        for r in results:
            writer.writerow([r.source, r.title, r.price, r.condition, r.shipping, r.url])
    console.print(f"\n[bold]Exported {len(results)} results →[/bold] [cyan]{path}[/cyan]")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Search Warhammer items across stores and communities.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("query", help='Search query, e.g. "space marines starter box"')
    parser.add_argument(
        "--sources",
        nargs="+",
        choices=list(SOURCE_MAP.keys()),
        default=list(SOURCE_MAP.keys()),
        metavar="SOURCE",
        help="Sources: ebay stores chile ml reddit (default: all)",
    )
    parser.add_argument(
        "--max",
        type=int,
        default=20,
        metavar="N",
        help="Max results per source (default: 20)",
    )
    parser.add_argument(
        "--export",
        metavar="FILE.csv",
        help="Export results to a CSV file",
    )

    args = parser.parse_args()

    console.rule("[bold magenta]Warhammer Search[/bold magenta]")
    console.print(f'\n[bold]Query:[/bold] "{args.query}"')
    console.print(f"[bold]Sources:[/bold] {', '.join(args.sources)}\n")

    with console.status("[bold green]Searching all sources...[/bold green]"):
        results = run_search(args.query, args.sources, args.max)

    if not results:
        console.print("\n[red]No results found.[/red]")
        sys.exit(1)

    console.print(f"\n[bold]{len(results)} total results[/bold]\n")
    print_table(results)

    if args.export:
        export_csv(results, args.export)


if __name__ == "__main__":
    main()

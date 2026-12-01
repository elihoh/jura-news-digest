"""Scraper for the Oberverwaltungsgericht Hamburg (OVG).

No RSS feed. The justiz.hamburg.de press page mixes OVG and VG (Verwaltungsgericht)
Hamburg releases; items are told apart only by a "Oberverwaltungsgericht Hamburg: "
prefix on the headline, which is stripped off for the display title.
"""

from .common import NewsItem, fetch_html, parse_hamburg_justiz_teasers

LISTING_URL = "https://justiz.hamburg.de/gerichte/oberverwaltungsgericht/presse/aktuellepresseerklaerungen"
BASE_URL = "https://justiz.hamburg.de"
SOURCE = "OVG Hamburg"
SOURCE_URL = LISTING_URL
PREFIX = "Oberverwaltungsgericht Hamburg:"


def _matches(headline: str, topline: str) -> str | None:
    if headline.startswith(PREFIX):
        return headline[len(PREFIX):].strip()
    return None


def fetch() -> list[NewsItem]:
    html = fetch_html(LISTING_URL)  # raises FetchError on network failure
    return parse_hamburg_justiz_teasers(html, BASE_URL, SOURCE, _matches)

"""Scraper for the Hanseatisches Oberlandesgericht (OLG Hamburg).

No RSS feed. The justiz.hamburg.de "Gerichtspressestelle" page mixes releases
from several Hamburg courts; items are told apart by their topline label.
Dates aren't a separate field, only sometimes mentioned inside the teaser
text, so this keeps whatever `parse_german_date` can find there (often None).
"""

from .common import NewsItem, fetch_html, parse_hamburg_justiz_teasers

LISTING_URL = "https://justiz.hamburg.de/gerichte/oberlandesgericht/gerichtspressestelle/alle-pressemitteilungen"
BASE_URL = "https://justiz.hamburg.de"
SOURCE = "OLG Hamburg"
SOURCE_URL = LISTING_URL
TOPLINE = "Hanseatisches Oberlandesgericht"


def _matches(headline: str, topline: str) -> str | None:
    return headline if topline == TOPLINE else None


def fetch() -> list[NewsItem]:
    html = fetch_html(LISTING_URL)  # raises FetchError on network failure
    return parse_hamburg_justiz_teasers(html, BASE_URL, SOURCE, _matches)

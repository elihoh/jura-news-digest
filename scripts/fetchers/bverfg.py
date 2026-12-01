"""Scraper for Bundesverfassungsgericht press releases.

There is no RSS feed. The search-results page needs a session-bound
`callerId.HASH` query parameter, so we first load the static Presse overview
page and pick up its current link to the search form rather than hardcoding
a hash that will eventually expire.
"""

import re

from bs4 import BeautifulSoup

from .common import FetchError, NewsItem, fetch_html, parse_german_date

OVERVIEW_URL = "https://www.bundesverfassungsgericht.de/DE/Presse/presse_node.html"
SOURCE = "BVerfG"
SOURCE_URL = OVERVIEW_URL


def fetch() -> list[NewsItem]:
    overview_html = fetch_html(OVERVIEW_URL)  # raises FetchError on network failure

    match = re.search(
        r'href="(https://www\.bundesverfassungsgericht\.de/SiteGlobals/Forms/Suche/'
        r'Pressemitteilungssuche/Pressemitteilungssuche_Formular\.html\?[^"]*)"',
        overview_html,
    )
    if not match:
        raise FetchError("Link zur Pressemitteilungssuche nicht auf der Presse-Seite gefunden")

    listing_url = match.group(1).replace("&amp;", "&")
    listing_html = fetch_html(listing_url)  # raises FetchError on network failure

    soup = BeautifulSoup(listing_html, "html.parser")
    items = []
    for entry in soup.select("li.l-search-wrapper__result-item"):
        link = entry.select_one("a.c-teaser-search-result__link")
        time_el = entry.select_one("time.c-topline__element")
        if not link or not link.get("href"):
            continue

        title = link.get_text(strip=True)
        published_at = parse_german_date(time_el.get_text()) if time_el else None
        if not published_at:
            continue

        items.append(
            NewsItem(title=title, url=link["href"], source=SOURCE, published_at=published_at)
        )
    return items

"""Scraper for OLG Hamm press releases.

No RSS feed. The listing page gives title + link but no date, so each
release's own page has to be fetched too. The date sits as the first
paragraph inside `div.bodyAttrib` (e.g. '23.11.2026'); the `div.subTitle`
text sometimes repeats it as 'Pressemitteilung vom DD.MM.YYYY' but other
times holds an unrelated case caption, so bodyAttrib is the reliable one.
The list is short (recent releases only), so this stays a handful of extra
requests per run.
"""

from urllib.parse import urljoin

from bs4 import BeautifulSoup

from .common import FetchError, NewsItem, fetch_html, parse_german_date

LISTING_URL = "https://www.olg-hamm.nrw.de/behoerde/presse/Pressemitteilungen/index.php"
SOURCE = "OLG Hamm"
SOURCE_URL = LISTING_URL


def fetch() -> list[NewsItem]:
    listing_html = fetch_html(LISTING_URL)  # raises FetchError on network failure

    soup = BeautifulSoup(listing_html, "html.parser")
    items = []
    for li in soup.select("li.docBaum"):
        link = li.find("a")
        if not link or not link.get("href"):
            continue

        title = link.get_text(strip=True)
        detail_url = urljoin(LISTING_URL, link["href"])

        try:
            detail_html = fetch_html(detail_url)
        except FetchError:
            continue  # one unreachable detail page shouldn't drop the whole source

        detail_soup = BeautifulSoup(detail_html, "html.parser")
        date_el = detail_soup.select_one("div.bodyAttrib p") or detail_soup.select_one("div.subTitle p")
        published_at = parse_german_date(date_el.get_text()) if date_el else None
        if not published_at:
            continue

        items.append(
            NewsItem(title=title, url=detail_url, source=SOURCE, published_at=published_at)
        )
    return items

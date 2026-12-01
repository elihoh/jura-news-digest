"""FAZ.NET legal-news feeds.

No single "Recht" rubric feed exists, but two real, verified feeds cover it
jointly: "Recht & Steuern" (under Wirtschaft) and "Staat und Recht" (under
Politik). Both returned distinct, valid RSS content when checked directly
with requests (an earlier check through a different fetch path was blocked,
but plain HTTP requests work fine).
"""

from .common import FetchError, NewsItem, fetch_rss

FEED_URLS = [
    "https://www.faz.net/rss/aktuell/wirtschaft/recht-steuern/",
    "https://www.faz.net/rss/aktuell/politik/staat-und-recht/",
]
SOURCE = "FAZ Recht"
SOURCE_URL = "https://www.faz.net/aktuell/wirtschaft/recht-steuern/"


def fetch() -> list[NewsItem]:
    seen_urls = set()
    items = []
    errors = []
    for feed_url in FEED_URLS:
        try:
            feed_items = fetch_rss(feed_url, SOURCE)
        except FetchError as exc:
            errors.append(str(exc))
            continue
        for item in feed_items:
            if item.url in seen_urls:
                continue
            seen_urls.add(item.url)
            items.append(item)

    if errors and len(errors) == len(FEED_URLS):
        raise FetchError("; ".join(errors))
    return items

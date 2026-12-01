"""FAZ.NET legal-news feeds.

No single "Recht" rubric feed exists, but two real, verified feeds cover it
jointly: "Recht & Steuern" (under Wirtschaft) and "Staat und Recht" (under
Politik). Both returned distinct, valid RSS content when checked directly
with requests (an earlier check through a different fetch path was blocked,
but plain HTTP requests work fine).
"""

from .common import NewsItem, fetch_rss

FEED_URLS = [
    "https://www.faz.net/rss/aktuell/wirtschaft/recht-steuern/",
    "https://www.faz.net/rss/aktuell/politik/staat-und-recht/",
]
SOURCE = "FAZ Recht"


def fetch() -> list[NewsItem]:
    seen_urls = set()
    items = []
    for feed_url in FEED_URLS:
        for item in fetch_rss(feed_url, SOURCE):
            if item.url in seen_urls:
                continue
            seen_urls.add(item.url)
            items.append(item)
    return items

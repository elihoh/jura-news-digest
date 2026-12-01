"""LTO (Legal Tribune Online).

include_summary=True because LTO's <description> is a clean teaser
paragraph, not boilerplate.
"""

from .common import NewsItem, fetch_rss

FEED_URL = "https://www.lto.de/rss/feed.xml"
SOURCE = "LTO"
SOURCE_URL = "https://www.lto.de/recht/"


def fetch() -> list[NewsItem]:
    return fetch_rss(FEED_URL, SOURCE, include_summary=True)

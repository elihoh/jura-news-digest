from .common import NewsItem, fetch_rss

FEED_URL = "https://www.bverwg.de/rss/pressemitteilungen.rss"
SOURCE = "BVerwG"
SOURCE_URL = "https://www.bverwg.de/"


def fetch() -> list[NewsItem]:
    return fetch_rss(FEED_URL, SOURCE)

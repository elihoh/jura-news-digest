from .common import NewsItem, fetch_rss

FEED_URL = "https://www.beck-aktuell.de/rss.xml"
SOURCE = "beck-aktuell"
SOURCE_URL = "https://www.beck-aktuell.de/"


def fetch() -> list[NewsItem]:
    return fetch_rss(FEED_URL, SOURCE)

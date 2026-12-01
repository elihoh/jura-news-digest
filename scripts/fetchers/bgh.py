from .common import NewsItem, fetch_rss

FEED_URL = "https://www.bundesgerichtshof.de/DE/Service/RSSFeed/Function/RSS_PM.xml?nn=373238"
SOURCE = "BGH"


def fetch() -> list[NewsItem]:
    return fetch_rss(FEED_URL, SOURCE)

"""FAZ.NET legal news via the "Einspruch" column.

The two rubric feeds originally used here ("Recht & Steuern", "Staat und
Recht") turned out to be abandoned -- their newest items were from 2023 and
2017 respectively, even though the feed URLs themselves still return 200.
"Einspruch" (FAZ's actual legal-affairs column) is live and updated on most
weekdays: https://www.faz.net/rss/premium/einspruch/. Some Einspruch pieces
are paywalled (FAZ+), but we only ever link out to the title, never show
full text, so that's not a problem here.
"""

from .common import NewsItem, fetch_rss

FEED_URL = "https://www.faz.net/rss/premium/einspruch/"
SOURCE = "FAZ Recht"
SOURCE_URL = "https://www.faz.net/einspruch/"


def fetch() -> list[NewsItem]:
    return fetch_rss(FEED_URL, SOURCE)

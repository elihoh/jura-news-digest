"""juris Nachrichten.

The "News & Abstracts" overview (juris.de/jportal/nav/news-abstracts/index.jsp)
loads its list client-side via JavaScript, and the individual abstracts sit
behind juris's paid login for anything beyond the teaser. There is no public
feed and nothing reliably scrapable without a subscription, so this is kept
as a static link rather than attempting a login or a brittle JS-rendering
scrape.
"""

from .common import NewsItem, utc
from datetime import datetime

URL = "https://www.juris.de/jportal/nav/news-abstracts/index.jsp"
SOURCE = "juris Nachrichten"


def fetch() -> list[NewsItem]:
    return [
        NewsItem(
            title="juris Nachrichten – aktuelle Meldungen ansehen (Login für Volltexte nötig)",
            url=URL,
            source=SOURCE,
            published_at=utc(datetime.now()),
        )
    ]

"""juris Nachrichten.

The "News & Abstracts" overview (juris.de/jportal/nav/news-abstracts/index.jsp)
loads its list client-side via JavaScript, and the individual abstracts sit
behind juris's paid login for anything beyond the teaser. There is no public
feed and nothing reliably scrapable without a subscription, so this never
has automated entries -- it always falls through to build.py's "keine
aktuellen Nachrichten" fallback, with NOTE explaining why, and a link to
visit the page directly.
"""

from .common import NewsItem

SOURCE = "juris Nachrichten"
SOURCE_URL = "https://www.juris.de/jportal/nav/news-abstracts/index.jsp"
NOTE = "juris Nachrichten lässt sich nicht automatisiert abrufen (Liste wird per JavaScript geladen, Volltexte erfordern ein Abo)."


def fetch() -> list[NewsItem]:
    return []

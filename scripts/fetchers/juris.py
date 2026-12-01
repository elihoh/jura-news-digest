"""juris Nachrichten / News & Abstracts.

There's a public, unauthenticated API behind the overview page's JS-rendered
list, but it's an internal, undocumented interface -- not something juris
(a commercial legal-database provider) officially offers for third-party
use, and their terms of use for the platform likely restrict automated
access even to free teaser content. To stay clearly on the safe side, this
stays a static link rather than calling that API.
"""

from .common import NewsItem

SOURCE = "juris Nachrichten"
SOURCE_URL = "https://www.juris.de/jportal/nav/news-abstracts/index.jsp"
NOTE = "juris bietet keine offizielle Schnittstelle für diese Liste an, daher kein automatischer Abruf -- bitte direkt auf der Seite nachsehen."


def fetch() -> list[NewsItem]:
    return []

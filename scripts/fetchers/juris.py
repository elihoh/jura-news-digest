"""juris Nachrichten / News & Abstracts.

The overview page (news-abstracts/index.jsp) loads its list client-side,
but the underlying call is a public, unauthenticated Solr-style API that
returns exactly the same title/teaser/date data the page shows -- no login
needed. We only take title + link + date (never the teaser text), since
the linked abstract itself may require a juris subscription to read in
full; the title alone is enough to see what's new and decide whether to
look it up.
"""

from datetime import datetime, timezone

from .common import NewsItem, fetch_json, utc

API_URL = (
    "https://www.juris.de/delivery-service/select/de"
    "?fq=contentType_s:(abstract%20OR%20jmabstract%20OR%20praxisreport)"
    "&fq=searchable_b:true"
    "&q.op=AND"
    "&fl=titel_s,IN_LINK,liveDateDate_dt"
    "&start=0&rows=25&q=*%3A*&sort=liveDateDate_dt%20desc"
)
BASE_URL = "https://www.juris.de"
SOURCE = "juris Nachrichten"
SOURCE_URL = "https://www.juris.de/jportal/nav/news-abstracts/index.jsp"
NOTE = "Titel aus der juris News-&-Abstracts-Übersicht; Volltexte erfordern teils ein Abo."


def fetch() -> list[NewsItem]:
    data = fetch_json(API_URL)
    items = []
    for doc in data.get("response", {}).get("docs", []):
        title = doc.get("titel_s")
        link = doc.get("IN_LINK")
        if not title or not link:
            continue

        raw_date = doc.get("liveDateDate_dt")
        if raw_date:
            published_at = utc(datetime.strptime(raw_date, "%Y-%m-%dT%H:%M:%SZ"))
        else:
            published_at = utc(datetime.now(timezone.utc))

        items.append(
            NewsItem(title=title, url=BASE_URL + link, source=SOURCE, published_at=published_at)
        )
    return items

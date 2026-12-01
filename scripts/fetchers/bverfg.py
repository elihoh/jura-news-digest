"""Bundesverfassungsgericht press releases.

No RSS feed, and the HTML listing only exists under
/SiteGlobals/Forms/Suche/Pressemitteilungssuche/..., a path the court's own
robots.txt disallows (only /SiteGlobals/Modules/, /StyleBundles/ and
/Frontend/ are allowed). So this stays a static link rather than scraping a
path the site has explicitly said not to crawl -- which also likely explains
the 403s seen from cloud IPs.
"""

from .common import NewsItem

SOURCE = "BVerfG"
SOURCE_URL = "https://www.bundesverfassungsgericht.de/DE/Presse/presse_node.html"
NOTE = "Die Pressemitteilungsliste liegt unter einem laut robots.txt nicht crawlbaren Pfad, daher kein automatischer Abruf."


def fetch() -> list[NewsItem]:
    return []

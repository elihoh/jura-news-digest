"""Oberverwaltungsgericht Hamburg (OVG).

No RSS feed. The listing lives on a shared justiz.hamburg.de page mixed in
with VG (Verwaltungsgericht) Hamburg releases, told apart only by a text
prefix on the headline -- no stable date field, no per-court filter. Rather
than keep relying on that fragile text-matching, this stays a static link,
consistent with how BVerfG and juris are handled.
"""

from .common import NewsItem

SOURCE = "OVG Hamburg"
SOURCE_URL = "https://justiz.hamburg.de/gerichte/oberverwaltungsgericht/presse/aktuellepresseerklaerungen"
NOTE = "Diese Quelle lässt sich nicht zuverlässig automatisiert abrufen."


def fetch() -> list[NewsItem]:
    return []

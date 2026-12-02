"""FAZ.NET legal news ("Einspruch" column).

The RSS feed itself is live and clean (unlike the two abandoned rubric
feeds originally tried here), but faz.net's robots.txt carries a blanket
legal notice: "The use of robots or other automated means to access
faz.net or collect or mine data without the express permission of faz.net
is strictly prohibited." That's broader than a normal robots.txt Disallow
rule and isn't limited to the RSS path, so -- same as BVerfG/juris/OVG
Hamburg -- this stays a static link instead of an automated fetch.
"""

from .common import NewsItem

SOURCE = "FAZ Recht"
SOURCE_URL = "https://www.faz.net/einspruch/"
NOTE = "faz.net untersagt in der robots.txt automatisierten Zugriff ohne ausdrückliche Erlaubnis, daher kein automatischer Abruf."


def fetch() -> list[NewsItem]:
    return []

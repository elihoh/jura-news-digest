"""Shared helpers for all fetchers: a normalized item type, HTTP defaults,
and German date parsing used by the HTML scrapers."""

from dataclasses import dataclass
from datetime import datetime, timezone
import re
import time
from time import mktime

import feedparser
import requests

REQUEST_TIMEOUT = 15
RETRY_ATTEMPTS = 3
RETRY_BACKOFF_SECONDS = 4  # multiplied by attempt number: 4s, 8s
HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; juris-news-digest/1.0; personal use)"
}


def _get_with_retries(url: str) -> requests.Response:
    """GET with a few retries for transient failures (connection reset, timeout).
    Some .de government sites intermittently reset connections from cloud/CI
    IP ranges; a short retry sometimes gets through even when a single
    attempt doesn't. If every attempt fails, raises FetchError."""
    last_exc = None
    for attempt in range(1, RETRY_ATTEMPTS + 1):
        try:
            resp = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
            resp.raise_for_status()
            return resp
        except requests.RequestException as exc:
            last_exc = exc
            if attempt < RETRY_ATTEMPTS:
                time.sleep(RETRY_BACKOFF_SECONDS * attempt)
    raise FetchError(f"{url} nicht erreichbar nach {RETRY_ATTEMPTS} Versuchen ({last_exc})") from last_exc

GERMAN_MONTHS = {
    "januar": 1, "februar": 2, "märz": 3, "maerz": 3, "april": 4, "mai": 5,
    "juni": 6, "juli": 7, "august": 8, "september": 9, "oktober": 10,
    "november": 11, "dezember": 12,
}


class FetchError(Exception):
    """Raised when a source's listing genuinely couldn't be retrieved (network
    failure, non-2xx response, or the page structure no longer matches what
    we expect). build.py shows this as an error instead of "no recent news"."""


@dataclass
class NewsItem:
    title: str
    url: str
    source: str
    published_at: datetime | None  # timezone-aware (UTC) when known; None if undetermined
    summary: str | None = None  # short one-line teaser, only set where cleanly available


def utc(dt: datetime) -> datetime:
    """Treat naive datetimes as Europe/Berlin-ish local time and normalize to UTC-aware.

    We don't need minute-level precision here (only used for same-day sorting
    and a ~2 day cutoff), so a naive UTC stamp is good enough.
    """
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def parse_german_date(text: str) -> datetime | None:
    """Parse dates like '24.11.2026' or '24. November 2026' (also '16. Juli 2025')."""
    text = text.strip().replace("\\", "")

    m = re.search(r"(\d{1,2})\.(\d{1,2})\.(\d{4})", text)
    if m:
        day, month, year = (int(g) for g in m.groups())
        try:
            return utc(datetime(year, month, day))
        except ValueError:
            return None

    m = re.search(r"(\d{1,2})\.\s*([A-Za-zäöüÄÖÜ]+)\s*(\d{4})", text)
    if m:
        day = int(m.group(1))
        month = GERMAN_MONTHS.get(m.group(2).lower())
        year = int(m.group(3))
        if month:
            try:
                return utc(datetime(year, month, day))
            except ValueError:
                return None

    return None


def fetch_html(url: str) -> str:
    """GET a page's HTML. Raises FetchError if every retry fails."""
    return _get_with_retries(url).text


def fetch_json(url: str) -> dict:
    """GET a JSON API response. Raises FetchError if every retry fails."""
    return _get_with_retries(url).json()


def _fetch_hamburg_justiz_detail_date(url: str) -> datetime | None:
    """Each justiz.hamburg.de article page has its own authoritative
    'Stand: DD.MM.YYYY' line. Returns None if it can't be fetched or found,
    so the caller can skip the item rather than guess its age."""
    from bs4 import BeautifulSoup

    try:
        html = fetch_html(url)
    except FetchError:
        return None

    soup = BeautifulSoup(html, "html.parser")
    for span in soup.select("span.skhh-topline"):
        text = span.get_text(strip=True)
        if text.startswith("Stand:"):
            return parse_german_date(text)
    return None


def parse_hamburg_justiz_teasers(html: str, base_url: str, source: str, matches_entry) -> list[NewsItem]:
    """Shared parser for justiz.hamburg.de's teaser-list pages (used by the
    OLG Hamburg fetcher; OVG Hamburg shares the same CMS/markup but is
    currently a static link, see ovg_hamburg.py).

    `matches_entry(headline_text, topline_text)` decides whether a teaser
    belongs to the court this fetcher cares about, and returns the title to
    use (so callers can strip a shared "Gericht: " prefix).

    The listing's own teaser text does NOT reliably contain a date -- some
    teasers (e.g. general fraud-warning notices) never mention one at all,
    which used to make those items show up as "undated" and therefore
    always-displayed regardless of true age (a 2025 article was showing up
    as if current). So each matched item's own detail page is fetched for
    its authoritative 'Stand: DD.MM.YYYY' date instead; items whose date
    can't be determined are skipped rather than shown with a guessed date.
    """
    from bs4 import BeautifulSoup
    from urllib.parse import urljoin

    soup = BeautifulSoup(html, "html.parser")
    items = []
    for teaser in soup.select("div.skhh-teaser"):
        heading = teaser.select_one("h3.skhh-teaser-text__headline")
        topline = teaser.select_one("span.skhh-teaser-text__topline")
        link = teaser.select_one("a.skhh-teaser-text__link")
        if not heading or not link or not link.get("href"):
            continue

        title = matches_entry(heading.get_text(strip=True), topline.get_text(strip=True) if topline else "")
        if not title:
            continue

        url = urljoin(base_url, link["href"])
        published_at = _fetch_hamburg_justiz_detail_date(url)
        if published_at is None:
            continue

        items.append(
            NewsItem(title=title, url=url, source=source, published_at=published_at)
        )
    return items


SUMMARY_MAX_LENGTH = 200


def _clean_summary(raw: str) -> str | None:
    """Strip HTML tags/entities from an RSS <description> and trim it to a
    short teaser. Only call this on feeds known to carry a clean teaser
    sentence there -- some feeds stuff boilerplate (title, image name,
    timestamp) into description instead, which this won't untangle."""
    import html as html_module

    text = re.sub(r"<[^>]+>", " ", raw)
    text = html_module.unescape(text)
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return None
    if len(text) > SUMMARY_MAX_LENGTH:
        text = text[:SUMMARY_MAX_LENGTH].rsplit(" ", 1)[0] + "…"
    return text


def fetch_rss(url: str, source: str, include_summary: bool = False) -> list[NewsItem]:
    """Parse an RSS/Atom feed into NewsItems. Raises FetchError if every retry
    fails; a feed that fetches fine but has no entries just yields [].

    `include_summary=True` pulls a cleaned one-line teaser from the feed's
    <description>/<summary> -- only turn this on for feeds confirmed to put
    a plain teaser sentence there (see fetcher docstrings), not as a default,
    since many feeds put boilerplate there instead of a real summary."""
    resp = _get_with_retries(url)
    parsed = feedparser.parse(resp.content)
    items = []
    for entry in parsed.entries:
        title = getattr(entry, "title", None)
        link = getattr(entry, "link", None)
        if not title or not link:
            continue

        published_struct = getattr(entry, "published_parsed", None) or getattr(
            entry, "updated_parsed", None
        )
        if published_struct:
            published_at = utc(datetime.fromtimestamp(mktime(published_struct)))
        else:
            published_at = utc(datetime.now())

        summary = None
        if include_summary:
            raw_summary = getattr(entry, "summary", None)
            if raw_summary:
                summary = _clean_summary(raw_summary)

        items.append(
            NewsItem(
                title=title.strip(),
                url=link,
                source=source,
                published_at=published_at,
                summary=summary,
            )
        )
    return items

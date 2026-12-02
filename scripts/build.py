#!/usr/bin/env python3
"""Builds docs/index.html: the daily legal-news overview page.

Calls every fetcher, merges their items, drops anything from before
"today and the previous EXTRA_DAYS German calendar days", groups by
source, and renders the Jinja2 template. Groups
are sorted into three tiers: sources with current news first, then sources
that work but have nothing new, then sources that can't be fetched right
now (static link-only sources and real fetch failures). A single broken
fetcher never aborts the whole build -- it's just logged and skipped.
"""

from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
import sys

from jinja2 import Environment, FileSystemLoader

from fetchers.common import FetchError
from fetchers import (
    beck_aktuell,
    bgh,
    bverfg,
    bverwg,
    faz_recht,
    juris,
    lto,
    olg_hamburg,
    olg_hamm,
    ovg_hamburg,
)

EXTRA_DAYS = 2  # keep today plus this many previous calendar days (German dates)
BERLIN_TZ = ZoneInfo("Europe/Berlin")  # handles CET/CEST automatically

# (module, display name) in the order sources should appear on the page.
SOURCES = [
    (lto, "LTO"),
    (faz_recht, "FAZ Recht"),
    (beck_aktuell, "beck-aktuell"),
    (bgh, "BGH"),
    (bverwg, "BVerwG"),
    (bverfg, "BVerfG"),
    (olg_hamm, "OLG Hamm"),
    (olg_hamburg, "OLG Hamburg"),
    (ovg_hamburg, "OVG Hamburg"),
    (juris, "juris Nachrichten"),
]

ROOT = Path(__file__).resolve().parent.parent


def fetch_all():
    # Calendar-date cutoff in German time, not a rolling 48h window: "today and
    # the EXTRA_DAYS previous German calendar days", so the window's edges line
    # up with actual dates (e.g. today=02.12. -> cutoff=00:00 on 30.11.) rather
    # than an arbitrary time-of-day boundary that's harder to reason about.
    cutoff_date = datetime.now(BERLIN_TZ).date() - timedelta(days=EXTRA_DAYS)
    cutoff = datetime(cutoff_date.year, cutoff_date.month, cutoff_date.day, tzinfo=BERLIN_TZ)

    groups = []
    for module, display_name in SOURCES:
        error = None
        kept = []
        try:
            items = module.fetch()
        except FetchError as exc:
            error = str(exc)
            print(f"[warn] {display_name} nicht abrufbar: {exc}", file=sys.stderr)
        except Exception as exc:  # unexpected bug: still report as "nicht abrufbar", never crash the build
            error = f"unerwarteter Fehler: {exc}"
            print(f"[warn] {display_name} fetcher crashed: {exc}", file=sys.stderr)
        else:
            kept = [i for i in items if i.published_at is None or i.published_at >= cutoff]
            kept.sort(key=lambda i: i.published_at or datetime.min.replace(tzinfo=timezone.utc), reverse=True)

        note = getattr(module, "NOTE", None)
        # 0 = has current news, 1 = works fine but nothing current, 2 = can't be
        # fetched at all right now (either a permanent static-link source, which
        # always carries a NOTE, or a real fetch failure this run).
        if kept:
            tier = 0
        elif error or note:
            tier = 2
        else:
            tier = 1

        groups.append(
            {
                "name": display_name,
                "entries": kept,
                "error": error,
                "source_url": getattr(module, "SOURCE_URL", None),
                "note": note,
                "tier": tier,
            }
        )

    groups.sort(key=lambda g: g["tier"])
    return groups


def render(groups) -> str:
    env = Environment(loader=FileSystemLoader(ROOT / "templates"), autoescape=True)
    template = env.get_template("index.html.j2")
    return template.render(
        groups=groups,
        generated_at=datetime.now(BERLIN_TZ).strftime("%d.%m.%Y %H:%M Uhr"),
        berlin_tz=BERLIN_TZ,
    )


def main():
    groups = fetch_all()
    html = render(groups)

    output_path = ROOT / "docs" / "index.html"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(html, encoding="utf-8")

    total_items = sum(len(g["entries"]) for g in groups)
    print(f"Wrote {output_path} with {total_items} items across {len(groups)} sources.")


if __name__ == "__main__":
    main()

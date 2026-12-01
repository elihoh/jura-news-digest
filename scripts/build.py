#!/usr/bin/env python3
"""Builds docs/index.html: the daily legal-news overview page.

Calls every fetcher, merges their items, drops anything older than the
cutoff window (items with no known date are always kept), groups by source
in a fixed display order, and renders the Jinja2 template. A single broken
fetcher never aborts the whole build -- it's just logged and skipped.
"""

from datetime import datetime, timedelta, timezone
from pathlib import Path
import sys

from jinja2 import Environment, FileSystemLoader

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

MAX_AGE = timedelta(days=2)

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
    cutoff = datetime.now(timezone.utc) - MAX_AGE
    groups = []
    for module, display_name in SOURCES:
        try:
            items = module.fetch()
        except Exception as exc:  # a broken source must never break the whole page
            print(f"[warn] {display_name} fetcher failed: {exc}", file=sys.stderr)
            items = []

        kept = [i for i in items if i.published_at is None or i.published_at >= cutoff]
        kept.sort(key=lambda i: i.published_at or datetime.min.replace(tzinfo=timezone.utc), reverse=True)

        groups.append({"name": display_name, "entries": kept})
    return groups


def render(groups) -> str:
    env = Environment(loader=FileSystemLoader(ROOT / "templates"), autoescape=True)
    template = env.get_template("index.html.j2")
    return template.render(
        groups=groups,
        generated_at=datetime.now(timezone.utc).strftime("%d.%m.%Y %H:%M UTC"),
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

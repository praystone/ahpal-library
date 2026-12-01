# -*- coding: utf-8 -*-
# scripts/gen-sitemap.py - 產生 ahpal-library 的 sitemap.xml
import sys
import json
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape

AHPAL_LIBRARY = r"C:\Users\User\ahpal-library"
if str(Path(AHPAL_LIBRARY) / "src") not in sys.path:
    sys.path.insert(0, str(Path(AHPAL_LIBRARY) / "src"))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from build_library import is_valid_existing

PROJECT_ROOT = Path(AHPAL_LIBRARY)
TOPICS_FILE = PROJECT_ROOT / "data" / "topics_library.json"
OUT_FILE = PROJECT_ROOT / "sitemap.xml"
BASE_URL = "https://library.ahpal.com"


def load_topics() -> dict:
    with open(TOPICS_FILE, "r", encoding="utf-8-sig") as f:
        return json.load(f)


def fmt_lastmod(path: Path) -> str:
    dt = datetime.fromtimestamp(path.stat().st_mtime, tz=timezone.utc)
    return dt.strftime("%Y-%m-%d")


def make_url_node(loc: str, lastmod: str, changefreq: str, priority: str) -> str:
    return (
        "  <url>\n"
        f"    <loc>{escape(loc)}</loc>\n"
        f"    <lastmod>{lastmod}</lastmod>\n"
        f"    <changefreq>{changefreq}</changefreq>\n"
        f"    <priority>{priority}</priority>\n"
        "  </url>"
    )


def main():
    data = load_topics()
    nodes = []

    root_index = PROJECT_ROOT / "index.html"
    if root_index.exists():
        nodes.append(make_url_node(f"{BASE_URL}/", fmt_lastmod(root_index), "daily", "1.0"))

    for series_key, series in data.get("series", {}).items():
        series_dir = PROJECT_ROOT / series_key
        series_index = series_dir / "index.html"
        if series_index.exists():
            nodes.append(
                make_url_node(f"{BASE_URL}/{series_key}/", fmt_lastmod(series_index), "daily", "0.8")
            )

        for topic in series.get("topics", []):
            slug = topic.get("slug", "")
            lesson_file = series_dir / f"{slug}.html"
            if is_valid_existing(lesson_file):
                nodes.append(
                    make_url_node(
                        f"{BASE_URL}/{series_key}/{slug}.html",
                        fmt_lastmod(lesson_file),
                        "weekly",
                        "0.7",
                    )
                )

    xml_content = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(nodes)
        + "\n</urlset>\n"
    )

    OUT_FILE.write_text(xml_content, encoding="utf-8")
    print(f"✅ 已產生 {OUT_FILE}（共 {len(nodes)} 筆 URL）")


if __name__ == "__main__":
    main()
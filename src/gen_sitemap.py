# -*- coding: utf-8 -*-
# src/gen_sitemap.py - 產生 ahpal-library 完整 sitemap.xml
import sys
import json
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape

AHPAL_LIBRARY = r"C:\Users\User\ahpal-library"
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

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


def _append_shopping_urls(xml_text: str) -> str:
    from pathlib import Path
    root_dir = Path(__file__).resolve().parent.parent
    shop_dir = root_dir / "shopping"
    if not shop_dir.exists():
        return xml_text
    entries = []
    for hp in sorted(shop_dir.glob("*.html")):
        if hp.name == "index.html":
            loc = "https://library.ahpal.com/shopping/"
        else:
            loc = f"https://library.ahpal.com/shopping/{hp.name}"
        if f"<loc>{loc}</loc>" not in xml_text:
            entries.append(f"  <url>\n    <loc>{loc}</loc>\n  </url>")
    if not entries:
        return xml_text
    add_block = "\n".join(entries) + "\n"
    if "</urlset>" in xml_text:
        return xml_text.replace("</urlset>", add_block + "</urlset>", 1)
    return xml_text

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
            if not slug:
                continue
            lesson_file = series_dir / f"{slug}.html"
            if lesson_file.exists() and lesson_file.stat().st_size > 0:
                nodes.append(
                    make_url_node(
                        f"{BASE_URL}/{series_key}/{slug}.html",
                        fmt_lastmod(lesson_file),
                        "weekly",
                        "0.7",
                    )
                )

    # === CLASSICAL_SITEMAP_HOOK ===
    classical_dir = PROJECT_ROOT / "classical"
    classical_index = classical_dir / "index.html"
    if classical_index.exists() and classical_index.stat().st_size > 0:
        nodes.append(
            make_url_node(f"{BASE_URL}/classical/index.html", fmt_lastmod(classical_index), "daily", "0.8")
        )

    classical_data_dir = PROJECT_ROOT / "data" / "classical"
    if classical_data_dir.exists():
        for json_file in sorted(classical_data_dir.glob("*.json")):
            book = json.loads(json_file.read_text(encoding="utf-8-sig"))
            book_slug = book.get("book_slug", json_file.stem)
            book_dir = classical_dir / book_slug
            book_index = book_dir / "index.html"
            if book_index.exists() and book_index.stat().st_size > 0:
                nodes.append(
                    make_url_node(
                        f"{BASE_URL}/classical/{book_slug}/index.html",
                        fmt_lastmod(book_index),
                        "daily",
                        "0.8",
                    )
                )
            for chap in book.get("chapters", []):
                c_slug = chap.get("slug", "")
                if not c_slug:
                    continue
                chap_file = book_dir / f"{c_slug}.html"
                if chap_file.exists() and chap_file.stat().st_size > 0:
                    loc = chap.get("canonical_path") or f"{BASE_URL}/classical/{book_slug}/{c_slug}.html"
                    nodes.append(
                        make_url_node(
                            loc,
                            fmt_lastmod(chap_file),
                            "weekly",
                            "0.7",
                        )
                    )


    recipes_file = PROJECT_ROOT / "data" / "recipes" / "home_cooking.json"
    recipes_dir = PROJECT_ROOT / "recipes"
    recipes_index = recipes_dir / "index.html"
    if recipes_index.exists() and recipes_index.stat().st_size > 0:
        nodes.append(
            make_url_node(f"{BASE_URL}/recipes/index.html", fmt_lastmod(recipes_index), "daily", "0.8")
        )
    if recipes_file.exists():
        rdata = json.loads(recipes_file.read_text(encoding="utf-8-sig"))
        for rec in rdata.get("recipes", []):
            slug = rec.get("slug", "")
            if not slug:
                continue
            r_html = recipes_dir / f"{slug}.html"
            if r_html.exists() and r_html.stat().st_size > 0:
                loc = rec.get("canonical_path") or f"{BASE_URL}/recipes/{slug}.html"
                nodes.append(
                    make_url_node(loc, fmt_lastmod(r_html), "weekly", "0.7")
                )

    food_dir = PROJECT_ROOT / "food"
    if food_dir.exists():
        for f_html in sorted(food_dir.glob("*.html")):
            if f_html.stat().st_size > 0:
                rel_name = "index.html" if f_html.name == "index.html" else f_html.name
                loc = f"{BASE_URL}/food/" if f_html.name == "index.html" else f"{BASE_URL}/food/{f_html.name}"
                nodes.append(
                    make_url_node(loc, fmt_lastmod(f_html), "weekly", "0.7")
                )

    xml_content = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(nodes)
        + "\n</urlset>\n"
    )

    xml_content = _append_shopping_urls(xml_content)
    OUT_FILE.write_text(xml_content, encoding="utf-8")
    print(f"✅ 已產生完整 {OUT_FILE}（共 {xml_content.count('<loc>')} 筆 URL）")


if __name__ == "__main__":
    main()

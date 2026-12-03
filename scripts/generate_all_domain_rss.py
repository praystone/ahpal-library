# -*- coding: utf-8 -*-
"""
雅寶全網域知識探索與 RSS 燈塔計畫：標準 RSS 2.0 訊號產生器
掃描已生成的古典文學、技術教學與策略頁面，輸出驗證通過的 XML Feed 至 feeds/。
"""
from datetime import datetime, timezone
from email.utils import format_datetime
import html
from pathlib import Path
import re
import xml.etree.ElementTree as ET


SITE_BASE = "https://library.ahpal.com"


def _extract_meta(html_text: str, rel_path: str) -> dict:
    title_m = re.search(r"<title>(.*?)</title>", html_text, re.I | re.S)
    desc_m = re.search(r'<meta\s+name=["\']description["\']\s+content=["\'](.*?)["\']', html_text, re.I | re.S)
    canon_m = re.search(r'<link\s+rel=["\']canonical["\']\s+href=["\'](.*?)["\']', html_text, re.I | re.S)

    raw_title = html.unescape(title_m.group(1)).strip() if title_m else rel_path
    raw_desc = html.unescape(desc_m.group(1)).strip() if desc_m else raw_title
    canonical = canon_m.group(1).strip() if canon_m else f"{SITE_BASE}/{rel_path.lstrip('/')}"
    return {
        "title": re.sub(r"\s+", " ", raw_title),
        "description": re.sub(r"\s+", " ", raw_desc),
        "link": canonical,
    }


def _collect_items(lib_root: Path) -> list[dict]:
    items = []
    scan_rules = [
        ("classical", "library-classical", "古典文學・公版典籍"),
        ("powershell", "library-tutorials", "PowerShell 深度教學"),
        ("git", "library-tutorials", "Git 深度教學"),
        ("strategy", "strategy-lighthouse", "站長策略與燈塔藍圖"),
        ("recipes", "tutorials", "家常食譜"),
    ]

    for folder, feed_group, category_label in scan_rules:
        target_dir = lib_root / folder
        if not target_dir.exists():
            continue
        for html_file in sorted(target_dir.rglob("*.html")):
            rel = html_file.relative_to(lib_root).as_posix()
            raw = html_file.read_text(encoding="utf-8")
            if "</html>" not in raw.lower():
                continue
            meta = _extract_meta(raw, rel)
            mtime = datetime.fromtimestamp(html_file.stat().st_mtime, tz=timezone.utc)
            items.append({
                "title": meta["title"],
                "link": meta["link"],
                "guid": meta["link"],
                "description": meta["description"],
                "category": category_label,
                "feed_group": feed_group,
                "pubDate": format_datetime(mtime),
                "ts": mtime.timestamp(),
            })

    items.sort(key=lambda x: (x["ts"], x["link"]), reverse=True)
    return items


def _build_rss_xml(channel_title: str, channel_link: str, channel_desc: str, items: list[dict]) -> str:
    now_rfc822 = format_datetime(datetime.now(timezone.utc))
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">',
        "<channel>",
        f"  <title>{html.escape(channel_title)}</title>",
        f"  <link>{html.escape(channel_link)}</link>",
        f"  <description>{html.escape(channel_desc)}</description>",
        "  <language>zh-Hant</language>",
        f"  <lastBuildDate>{now_rfc822}</lastBuildDate>",
        f'  <atom:link href="{html.escape(channel_link)}" rel="self" type="application/rss+xml" />',
    ]

    for it in items:
        lines.extend([
            "  <item>",
            f"    <title>{html.escape(it['title'])}</title>",
            f"    <link>{html.escape(it['link'])}</link>",
            f"    <guid isPermaLink=\"true\">{html.escape(it['guid'])}</guid>",
            f"    <category>{html.escape(it['category'])}</category>",
            f"    <pubDate>{it['pubDate']}</pubDate>",
            f"    <description>{html.escape(it['description'])}</description>",
            "  </item>",
        ])

    lines.extend(["</channel>", "</rss>"])
    xml_str = "\n".join(lines) + "\n"
    ET.fromstring(xml_str)
    return xml_str


def main() -> None:
    lib_root = Path(__file__).resolve().parent.parent
    feeds_dir = lib_root / "feeds"
    feeds_dir.mkdir(parents=True, exist_ok=True)

    all_items = _collect_items(lib_root)
    classical_items = [x for x in all_items if x["feed_group"] == "library-classical"]
    tutorial_items = [x for x in all_items if x["feed_group"] == "library-tutorials"]

    outputs = [
        (
            feeds_dir / "all-domains.xml",
            "雅寶圖書館全館知識探索訊號源（All-Domains Lighthouse Feed）",
            f"{SITE_BASE}/feeds/all-domains.xml",
            "彙整雅寶圖書館古典文學公版典籍、技術深度教學與站長策略已凍結頁面。",
            all_items,
        ),
        (
            feeds_dir / "library-classical.xml",
            "雅寶圖書館・古典文學與公版典籍（Classical Feed）",
            f"{SITE_BASE}/feeds/library-classical.xml",
            "《論語》、《唐詩三百首・精選》、《史記・本紀精選》等古典館藏標準訊號。",
            classical_items,
        ),
        (
            feeds_dir / "library-tutorials.xml",
            "雅寶圖書館・系統與開發深度教學（Tutorials Feed）",
            f"{SITE_BASE}/feeds/library-tutorials.xml",
            "PowerShell 7.7 與 Git 靜態站產線深度教學更新訊號。",
            tutorial_items,
        ),
    ]

    for out_path, c_title, c_link, c_desc, subset in outputs:
        xml_content = _build_rss_xml(c_title, c_link, c_desc, subset)
        out_path.write_text(xml_content, encoding="utf-8")
        print(f"[RSS OK] {out_path} ({out_path.stat().st_size} bytes, {len(subset)} items)")


if __name__ == "__main__":
    main()
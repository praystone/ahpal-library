# -*- coding: utf-8 -*-
import shutil
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(r"C:\Users\User\ahpal-library")
SITEMAP_PATH = ROOT / "sitemap.xml"
BASE_URL = "https://library.ahpal.com"


def fmt_lastmod(p: Path) -> str:
    return datetime.fromtimestamp(p.stat().st_mtime, tz=timezone.utc).strftime("%Y-%m-%d")


def make_node(loc: str, lastmod: str, changefreq: str = "weekly", priority: str = "0.6") -> str:
    return (
        "  <url>\n"
        f"    <loc>{escape(loc)}</loc>\n"
        f"    <lastmod>{lastmod}</lastmod>\n"
        f"    <changefreq>{changefreq}</changefreq>\n"
        f"    <priority>{priority}</priority>\n"
        "  </url>"
    )


def main():
    if not SITEMAP_PATH.exists():
        raise FileNotFoundError(f"找不到 {SITEMAP_PATH}")

    xml_text = SITEMAP_PATH.read_text(encoding="utf-8")
    if "</urlset>" not in xml_text:
        raise RuntimeError("sitemap.xml 缺少 </urlset> 結尾標籤")

    candidates = []

    recipes_dir = ROOT / "recipes"
    if recipes_dir.exists():
        for hp in sorted(recipes_dir.glob("*.html")):
            if hp.name == "index.html":
                loc = f"{BASE_URL}/recipes/"
            else:
                loc = f"{BASE_URL}/recipes/{hp.name}"
            candidates.append((loc, fmt_lastmod(hp), "weekly", "0.7"))

    strategy_dir = ROOT / "strategy"
    if strategy_dir.exists():
        for hp in sorted(strategy_dir.glob("*.html")):
            if hp.name == "index.html":
                loc = f"{BASE_URL}/strategy/"
            else:
                loc = f"{BASE_URL}/strategy/{hp.name}"
            candidates.append((loc, fmt_lastmod(hp), "weekly", "0.6"))

    to_add = []
    seen = set()
    for loc, lastmod, freq, prio in candidates:
        if loc in seen:
            continue
        seen.add(loc)
        if f"<loc>{loc}</loc>" not in xml_text:
            to_add.append(make_node(loc, lastmod, freq, prio))

    if not to_add:
        print("[OK] 沒有漏掉的 recipes 或 strategy HTML，目前筆數已完整。")
        return

    bak_path = ROOT / "sitemap.xml.bak-extra"
    shutil.copy2(SITEMAP_PATH, bak_path)

    block = "\n".join(to_add) + "\n"
    updated = xml_text.replace("</urlset>", block + "</urlset>", 1)
    SITEMAP_PATH.write_text(updated, encoding="utf-8")
    print(f"[OK] 已補入 {len(to_add)} 筆 URL 至 sitemap.xml（備份：{bak_path.name}）")


if __name__ == "__main__":
    main()
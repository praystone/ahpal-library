# -*- coding: utf-8 -*-
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(r"C:\Users\User\ahpal-library")
GEN_SITEMAP = ROOT / "src" / "gen_sitemap.py"
SITEMAP_PATH = ROOT / "sitemap.xml"
BASE_URL = "https://library.ahpal.com"

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def fmt_lastmod(path: Path) -> str:
    dt = datetime.fromtimestamp(path.stat().st_mtime, tz=timezone.utc)
    return dt.strftime("%Y-%m-%d")


def make_url_node(loc: str, lastmod: str, changefreq: str = "weekly", priority: str = "0.6") -> str:
    return (
        "  <url>\n"
        f"    <loc>{escape(loc)}</loc>\n"
        f"    <lastmod>{lastmod}</lastmod>\n"
        f"    <changefreq>{changefreq}</changefreq>\n"
        f"    <priority>{priority}</priority>\n"
        "  </url>"
    )


def run_base_sitemap() -> None:
    if not GEN_SITEMAP.exists():
        raise FileNotFoundError(f"找不到基底產生器：{GEN_SITEMAP}")
    proc = subprocess.run(
        [sys.executable, "-X", "utf8", str(GEN_SITEMAP)],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if proc.stdout:
        print(proc.stdout.strip())
    if proc.returncode != 0:
        if proc.stderr:
            print(proc.stderr.strip(), file=sys.stderr)
        raise RuntimeError(f"執行 {GEN_SITEMAP} 失敗（exit code: {proc.returncode}）")


def collect_extra_candidates() -> list[tuple[str, str, str, str]]:
    candidates: list[tuple[str, str, str, str]] = []

    recipes_dir = ROOT / "recipes"
    if recipes_dir.exists():
        for hp in sorted(recipes_dir.glob("*.html")):
            if not hp.is_file() or hp.stat().st_size == 0:
                continue
            loc = f"{BASE_URL}/recipes/" if hp.name == "index.html" else f"{BASE_URL}/recipes/{hp.name}"
            candidates.append((loc, fmt_lastmod(hp), "weekly", "0.7"))

    strategy_dir = ROOT / "strategy"
    if strategy_dir.exists():
        for hp in sorted(strategy_dir.glob("*.html")):
            if not hp.is_file() or hp.stat().st_size == 0:
                continue
            loc = f"{BASE_URL}/strategy/" if hp.name == "index.html" else f"{BASE_URL}/strategy/{hp.name}"
            candidates.append((loc, fmt_lastmod(hp), "weekly", "0.6"))

    return candidates


def append_extra_urls() -> tuple[int, int]:
    if not SITEMAP_PATH.exists():
        raise FileNotFoundError(f"找不到產出後的 {SITEMAP_PATH}")

    xml_text = SITEMAP_PATH.read_text(encoding="utf-8")
    if "</urlset>" not in xml_text:
        raise RuntimeError("sitemap.xml 缺少 </urlset> 結尾標籤")

    bak_path = ROOT / "sitemap.xml.bak-all"
    shutil.copy2(SITEMAP_PATH, bak_path)

    seen = set()
    new_nodes = []
    for loc, lastmod, freq, prio in collect_extra_candidates():
        if loc in seen:
            continue
        seen.add(loc)
        if f"<loc>{loc}</loc>" not in xml_text:
            new_nodes.append(make_url_node(loc, lastmod, freq, prio))

    if new_nodes:
        add_block = "\n".join(new_nodes) + "\n"
        xml_text = xml_text.replace("</urlset>", add_block + "</urlset>", 1)
        SITEMAP_PATH.write_text(xml_text, encoding="utf-8")

    total_loc = xml_text.count("<loc>")
    return len(new_nodes), total_loc


def main() -> None:
    run_base_sitemap()
    added_count, total_loc = append_extra_urls()
    print(f"[DONE] 額外補齊 {added_count} 筆 URL，目前 sitemap.xml 共 {total_loc} 筆 URL。")


if __name__ == "__main__":
    main()
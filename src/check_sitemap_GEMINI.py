# -*- coding: utf-8 -*-
r"""
check_sitemap_GEMINI.py — Gemini 版 v1.3
- 維護歸屬：Gemini 陣營（與 check_sitemap_meta.py 各自獨立）
- 功能：多站 Sitemap 抓取、Index 遞迴展開、隨機抽查與狀態檢查，輸出報告與統計資料
"""
import gzip
import random
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime
from urllib.parse import quote, urlparse, urlsplit, urlunsplit

SITEMAP_URLS = [
    "https://www.ahpal.com/sitemap.xml",
    "https://library.ahpal.com/sitemap.xml",
    "https://wiki.ahpal.com/sitemap.xml",
    "https://tools.ahpal.com/sitemap.xml",
    "https://novels.ahpal.com/sitemap.xml",
    "https://memories.ahpal.com/sitemap.xml",
    "https://bbs2.ahpal.com/sitemap.xml",
    "https://farm.ahpal.com/sitemap.xml",
    "https://pet.ahpal.com/sitemap.xml",
]

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"


def clean_url(url):
    return str(url).strip().strip("[]()")


def safe_url(url):
    cleaned = clean_url(url)
    p = urlsplit(cleaned)
    path = quote(p.path, safe="/%:@-_.~!$&'()*+,;=")
    query = quote(p.query, safe="=&%:@-_.~!$'()*+,;")
    return urlunsplit((p.scheme, p.netloc, path, query, p.fragment))


def fetch_bytes(url, timeout=15, method="GET"):
    target = safe_url(url)
    req = urllib.request.Request(
        target,
        headers={"User-Agent": USER_AGENT, "Accept-Encoding": "identity"},
        method=method,
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = resp.read()
            if data[:2] == b"\x1f\x8b":
                try:
                    data = gzip.decompress(data)
                except Exception:
                    pass
            return resp.status, data
    except urllib.error.HTTPError as e:
        try:
            body = e.read()
        except Exception:
            body = b""
        return e.code, body
    except Exception as e:
        return None, str(e).encode("utf-8", "ignore")


def parse_locs(xml_data):
    urls = []
    try:
        root = ET.fromstring(xml_data)
    except Exception as e:
        print(f"解析 XML 失敗: {e}")
        return urls
    ns = {"ns": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    locs = root.findall(".//ns:loc", ns) or root.findall(".//loc")
    for loc in locs:
        if loc.text:
            urls.append(clean_url(loc.text))
    return urls


def expand_sitemap(url, seen=None, depth=0):
    if seen is None:
        seen = set()
    target = clean_url(url)
    if target in seen or depth > 3:
        return [], 0
    seen.add(target)

    status, data = fetch_bytes(target, timeout=15, method="GET")
    if status != 200 or not data:
        print(f"無法讀取 Sitemap {target} (HTTP {status})")
        return [], 0

    cands = parse_locs(data)
    is_index = any(
        c.lower().endswith((".xml", ".xml.gz")) or "/sitemap" in c.lower()
        for c in cands
    )
    if not is_index:
        return cands, 0

    pages, sub_count = [], 0
    for c in cands:
        if c.lower().endswith((".xml", ".xml.gz")) or "/sitemap" in c.lower():
            sub_count += 1
            sub_pages, sub_nested = expand_sitemap(c, seen, depth + 1)
            pages.extend(sub_pages)
            sub_count += sub_nested
        else:
            pages.append(c)
    return pages, sub_count


def check_url(url):
    status, _ = fetch_bytes(url, timeout=8, method="HEAD")
    if status in (405, 403, None):
        status, _ = fetch_bytes(url, timeout=10, method="GET")
    if status == 200:
        return True
    if status is None:
        return "連線失敗"
    return f"HTTP {status}"


def generate_report_with_stats(sample_size=10, seed=20261202, sitemap_urls=None):
    rng = random.Random(seed)
    seeds = [clean_url(u) for u in (sitemap_urls or SITEMAP_URLS)]

    all_pages = []
    site_summaries = []

    for sm in seeds:
        host = urlparse(sm).netloc
        pages, sub_count = expand_sitemap(sm)
        uniq = sorted(set(pages))
        all_pages.extend(uniq)
        sample = rng.sample(uniq, min(sample_size, len(uniq))) if uniq else []

        ok_cnt = 0
        bad_cnt = 0
        site_lines = [
            f"--- {host} ---",
            f"Sitemap: {sm} | 子 Sitemap: {sub_count} | 收錄: {len(uniq)} | 抽查: {len(sample)}",
        ]
        for idx, u in enumerate(sample, 1):
            st = check_url(u)
            if st is True:
                ok_cnt += 1
                badge = "200 OK"
            else:
                bad_cnt += 1
                badge = str(st)
            site_lines.append(f"  {idx}. [{badge}] {u}")
        site_lines.append(f"  小結: 抽查 {len(sample)}，正常 {ok_cnt}，異常 {bad_cnt}")
        site_summaries.append((host, len(uniq), len(sample), ok_cnt, bad_cnt, site_lines))

    total_unique = len(set(all_pages))
    total_sampled = sum(x[2] for x in site_summaries)
    total_ok = sum(x[3] for x in site_summaries)
    total_bad = sum(x[4] for x in site_summaries)

    report_lines = [
        "=== 每週網站抽查與 Sitemap 健檢報告（Gemini 版 v1.3）===",
        f"產生時間: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"總收錄網址數（各站去重加總）: {sum(x[1] for x in site_summaries)}（跨站去重: {total_unique}）",
        f"本次抽查樣本數: {total_sampled}（正常 {total_ok} / 異常 {total_bad}）",
    ]
    for _, _, _, _, _, s_lines in site_summaries:
        report_lines.append("")
        report_lines.extend(s_lines)

    report_lines.extend([
        "",
        "=" * 50,
        "分析建議：請確認抽查網址狀態碼是否皆為 200 OK；若某站收錄為 0，請檢查其 Sitemap 結構或子檔路徑。",
    ])

    return "\n".join(report_lines), {
        "total_urls": sum(x[1] for x in site_summaries),
        "unique_urls": total_unique,
        "sampled": total_sampled,
        "ok": total_ok,
        "bad": total_bad,
        "sites": [x[0] for x in site_summaries],
    }


def generate_report(sample_size=10):
    text, _ = generate_report_with_stats(sample_size=sample_size)
    return text


if __name__ == "__main__":
    final_report, _ = generate_report_with_stats(sample_size=10, seed=20261202)
    print("\n" + final_report)
    with open("weekly_check_report.txt", "w", encoding="utf-8") as f:
        f.write(final_report)
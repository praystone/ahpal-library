# -*- coding: utf-8 -*-
"""
check_sitemap.py — Meta 版 v2.1（我的版本，不合併）
改動只針對我 v2 實跑 27,933 頁暴露的問題：
1. www 0 頁：子 sitemap 抓失敗時靜默歸 0，改成逐個印出子 sitemap 狀態 + 支援 .xml.gz
2. wiki 中文網址連線失敗：urllib 不自動 encode 中文/分號，改 quote(path, safe="/%...") 再請求
3. 誤報 placeholder / nan / undefined：舊版掃整份 raw HTML，連 JS/CSS 裡的變數名都算。
   新版只掃「去 script/style 後的可見文字」，JS 裡的 placeholder 不算異常。
4. memories 誤報空頁：members / bbs/recipe 是短頁天生 130 字，改成分站門檻：
   memories=100, bbs2=200, farm/pet=200, 其餘=200。低於門檻才報。
5. farm/pet「載入中...」：那是 JS 骨架頁，不是內容殘留，改成 [警告/JS渲染] 不計入異常數，
   讓你人工看一次就好，不會污染異常統計。
用法：python check_sitemap_v2.py / python check_sitemap_v2.py --site wiki --sample 20
"""
import argparse, random, re, sys, urllib.error, urllib.request, xml.etree.ElementTree as ET
from urllib.parse import urlparse, quote, urlsplit, urlunsplit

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
MIN_CHARS = {"memories.ahpal.com": 100, "bbs2.ahpal.com": 200, "farm.ahpal.com": 200, "pet.ahpal.com": 200}
# 只掃可見文字：思考獨白 / AI 殘留才算；JS 變數名 undefined/nan/placeholder 不算
BAD_PATTERNS = [
    r"思考獨白", r"思考過程", r"讓我思考", r"作為一個AI", r"作為AI",
    r"Lorem ipsum", r"TODO", r"FIXME", r"【entity-", r"\[object Object\]",
    r"內容尚未完成", r"以下是我.*的內容",
]
BAD_RE = re.compile("|".join(BAD_PATTERNS), re.IGNORECASE)
# JS 骨架關鍵字：只報警告，不計異常
SKELETON_RE = re.compile(r"載入中|正在載入|placeholder", re.IGNORECASE)

def safe_url(url):
    """中文 / ； / 空格網址先 quote，否則 urllib 會連線失敗（wiki 7 個誤報就是這個）。"""
    p = urlsplit(url)
    path = quote(p.path, safe="/%:@-_.~!$&'()*+,;=")
    query = quote(p.query, safe="=&%:@-_.~!$'()*+,;")
    return urlunsplit((p.scheme, p.netloc, path, query, p.fragment))

def fetch_bytes(url, timeout=20):
    url2 = safe_url(url)
    req = urllib.request.Request(url2, headers={"User-Agent": USER_AGENT, "Accept-Encoding": "identity"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read()
    except urllib.error.HTTPError as e:
        try: return e.code, e.read()
        except Exception: return e.code, b""
    except Exception as e:
        return None, str(e).encode("utf-8", "ignore")

def parse_urls(xml_data):
    try: root = ET.fromstring(xml_data)
    except Exception as e:
        print(f"  解析 XML 失敗: {e}"); return []
    ns = {"ns": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    locs = root.findall(".//ns:loc", ns) or root.findall(".//loc")
    return [l.text.strip() for l in locs if l.text]

def expand_sitemap(url, seen=None, depth=0, verbose=False):
    if seen is None: seen = set()
    if url in seen or depth > 3: return [], 0
    seen.add(url)
    status, data = fetch_bytes(url)
    if status != 200 or not data:
        if verbose: print(f"  [子 Sitemap 失敗] {url} -> HTTP {status}")
        return [], 0
    # .gz sitemap
    if data[:2] == b"\x1f\x8b":
        import gzip
        try: data = gzip.decompress(data)
        except Exception: pass
    cands = parse_urls(data)
    is_index = any(c.lower().endswith((".xml", ".xml.gz")) or "/sitemap" in c.lower() for c in cands)
    if not is_index: return cands, 0
    pages, sub = [], 0
    for c in cands:
        if c.lower().endswith((".xml", ".xml.gz")) or "/sitemap" in c.lower() or c in SITEMAP_URLS:
            sub += 1
            p, s2 = expand_sitemap(c, seen, depth+1, verbose)
            if verbose and not p: print(f"  [子 Sitemap 空] {c}")
            pages.extend(p); sub += s2
        else:
            pages.append(c)
    return pages, sub

def strip_html(html):
    html = re.sub(r"(?is)<script.*?</script>", " ", html)
    html = re.sub(r"(?is)<style.*?</style>", " ", html)
    html = re.sub(r"(?is)<[^>]+>", " ", html)
    html = re.sub(r"&nbsp;|&#160;", " ", html)
    return re.sub(r"\s+", " ", html).strip()

def check_page(url):
    host = urlparse(url).netloc
    min_chars = MIN_CHARS.get(host, 200)
    status, data = fetch_bytes(url, timeout=15)
    if status is None:
        return {"url": url, "ok": False, "status": "連線失敗", "title": "", "chars": 0, "issues": ["連線失敗"], "warn": []}
    if status != 200:
        return {"url": url, "ok": False, "status": f"HTTP {status}", "title": "", "chars": 0, "issues": [f"HTTP {status}"], "warn": []}
    text = data.decode("utf-8", "ignore")
    m = re.search(r"(?is)<title>(.*?)</title>", text)
    title = re.sub(r"\s+", " ", (m.group(1).strip() if m else "")).strip()
    visible = strip_html(text)  # 關鍵：只掃可見文字，不掃 JS/CSS
    chars = len(visible)
    issues, warn = [], []
    if not title: issues.append("缺 <title>")
    elif len(title) < 4: issues.append(f"標題太短: {title}")
    elif len(title) > 80: issues.append(f"標題太長({len(title)}字)")
    if chars < min_chars: issues.append(f"內容太少({chars}字 < 門檻 {min_chars})")
    bad = sorted(set(BAD_RE.findall(visible)))
    if bad: issues.append("殘留關鍵字: " + "、".join(bad[:5]))
    # JS 骨架：只警告，不計異常（farm/pet 就是這種）
    if SKELETON_RE.search(visible) and "<script" in text.lower():
        warn.append("JS 骨架頁（載入中/placeholder 在 JS 裡），人工確認渲染後是否正常")
    return {"url": url, "ok": not issues, "status": 200, "title": title, "chars": chars, "issues": issues, "warn": warn}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sample", type=int, default=10)
    ap.add_argument("--site", default="")
    ap.add_argument("--seed", type=int, default=20261202)
    ap.add_argument("--verbose", action="store_true", help="印出 www 子 sitemap 逐個狀態")
    args = ap.parse_args()
    random.seed(args.seed)
    targets = [u for u in SITEMAP_URLS if args.site in u] if args.site else SITEMAP_URLS
    print("正在收集各站 Sitemap...")
    lines = ["=== 每週網站抽查與 Sitemap 健檢報告（Meta 版 v2.1）==="]
    total_pages = total_checked = total_bad = 0
    for sm in targets:
        host = urlparse(sm).netloc
        print(f"\n[{host}] {sm}")
        pages, sub = expand_sitemap(sm, verbose=args.verbose)
        uniq = sorted(set(pages))
        print(f"  子 Sitemap: {sub} 個，去重後頁面: {len(uniq)} 個")
        total_pages += len(uniq)
        sample = uniq if args.sample == 0 else random.sample(uniq, min(args.sample, len(uniq)))
        bad = 0
        lines += ["", f"--- {host} ---", f"Sitemap: {sm} | 子 Sitemap: {sub} | 收錄: {len(uniq)} | 抽查: {len(sample)}"]
        for i, u in enumerate(sample, 1):
            r = check_page(u); total_checked += 1
            flag = "OK" if r["ok"] else "異常"
            if not r["ok"]: bad += 1; total_bad += 1
            it = "" if r["ok"] else " | " + "；".join(r["issues"])
            wn = "" if not r["warn"] else " | 警告: " + "；".join(r["warn"])
            line = f"{i}. [{r['status']}/{flag}] {u} | 標題: {r['title'][:60] or '(無)'} | 正文約 {r['chars']} 字{it}{wn}"
            print("  " + line); lines.append(line)
        lines.append(f"  小結: 抽查 {len(sample)}，異常 {bad}")
    lines += ["", "="*50, f"總收錄: {total_pages}（{len(targets)} 站）", f"抽查: {total_checked} / 異常: {total_bad}"]
    report = "\n".join(lines)
    print("\n" + report)
    open("weekly_check_report.txt", "w", encoding="utf-8").write(report)
    print("\n已寫入 weekly_check_report.txt")

if __name__ == "__main__":
    main()

import concurrent.futures
import datetime as dt
import json
import os
import re
import tempfile
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

SITEMAP_URLS = [
    "https://wiki.ahpal.com/sitemap.xml",
    "https://tools.ahpal.com/sitemap.xml",
    "https://library.ahpal.com/sitemap.xml",
    "https://www.ahpal.com/sitemap.xml",
    "https://memories.ahpal.com/sitemap.xml",
    "https://bbs2.ahpal.com/sitemap.xml",
    "https://novels.ahpal.com/sitemap.xml",
    "https://farm.ahpal.com/sitemap.xml",
    "https://pet.ahpal.com/sitemap.xml",
]

REPORT_DIR = Path(r"C:\Users\User\ahpal-library\站長專用\sitemap_reports")
USER_AGENT = "Mozilla/5.0 (compatible; AhpalSitemapChecker/1.0; +https://www.ahpal.com)"
SAMPLE_PER_SITEMAP = 5
TIMEOUT_SEC = 15


def atomic_write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        "w", encoding="utf-8", dir=str(path.parent), delete=False
    ) as tf:
        tmp = Path(tf.name)
        tf.write(text)
        tf.flush()
        os.fsync(tf.fileno())
    os.replace(str(tmp), str(path))


def encode_iri_url(url: str) -> str:
    return urllib.parse.quote(url, safe=":/?#[]@!$&'()*+,;=%")


def fetch_url(url: str) -> tuple[int, dict[str, str], bytes, str]:
    safe_url = encode_iri_url(url)
    req = urllib.request.Request(
        safe_url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/xml,text/xml,text/html,*/*;q=0.8",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT_SEC) as resp:
            status = getattr(resp, "status", 200)
            headers = {k.lower(): v for k, v in resp.headers.items()}
            body = resp.read()
            return status, headers, body, ""
    except urllib.error.HTTPError as e:
        headers = {k.lower(): v for k, v in e.headers.items()} if e.headers else {}
        body = e.read() if e.fp else b""
        return e.code, headers, body, f"HTTPError {e.code}: {e.reason}"
    except Exception as e:
        return 0, {}, b"", f"{type(e).__name__}: {e}"


def local_name(tag: str) -> str:
    return tag.split("}", 1)[-1].lower() if "}" in tag else tag.lower()


def parse_sitemap_xml(raw_bytes: bytes) -> dict:
    info = {
        "xml_valid": False,
        "xml_error": "",
        "kind": "unknown",
        "child_sitemaps": [],
        "url_count": 0,
        "sample_urls": [],
        "latest_lastmod": "",
        "issues": [],
    }
    if not raw_bytes:
        info["xml_error"] = "empty body"
        info["issues"].append("內容為空")
        return info

    text = raw_bytes.decode("utf-8-sig", errors="replace").strip()
    try:
        root = ET.fromstring(text)
        info["xml_valid"] = True
    except ET.ParseError as e:
        info["xml_error"] = str(e)
        info["issues"].append(f"XML 解析失敗：{e}")
        return info

    root_tag = local_name(root.tag)
    if root_tag == "sitemapindex":
        info["kind"] = "sitemapindex"
        for sm_el in root:
            if local_name(sm_el.tag) != "sitemap":
                continue
            loc_val = ""
            lastmod_val = ""
            for ch in sm_el:
                cn = local_name(ch.tag)
                if cn == "loc" and ch.text:
                    loc_val = ch.text.strip()
                elif cn == "lastmod" and ch.text:
                    lastmod_val = ch.text.strip()
            if loc_val:
                info["child_sitemaps"].append({"loc": loc_val, "lastmod": lastmod_val})
            if lastmod_val and lastmod_val > info["latest_lastmod"]:
                info["latest_lastmod"] = lastmod_val
        info["url_count"] = len(info["child_sitemaps"])
        info["sample_urls"] = [x["loc"] for x in info["child_sitemaps"][:SAMPLE_PER_SITEMAP]]
        if info["url_count"] == 0:
            info["issues"].append("Sitemap Index 內沒有子 sitemap")
    elif root_tag == "urlset":
        info["kind"] = "urlset"
        urls = []
        for u_el in root:
            if local_name(u_el.tag) != "url":
                continue
            loc_val = ""
            lastmod_val = ""
            for ch in u_el:
                cn = local_name(ch.tag)
                if cn == "loc" and ch.text:
                    loc_val = ch.text.strip()
                elif cn == "lastmod" and ch.text:
                    lastmod_val = ch.text.strip()
            if loc_val:
                urls.append(loc_val)
            if lastmod_val and lastmod_val > info["latest_lastmod"]:
                info["latest_lastmod"] = lastmod_val
        info["url_count"] = len(urls)
        info["sample_urls"] = urls[:SAMPLE_PER_SITEMAP]
        if info["url_count"] == 0:
            info["issues"].append("URLset 內沒有任何 <url><loc>")
    else:
        info["kind"] = root_tag
        info["issues"].append(f"非標準 Sitemap 根節點：<{root_tag}>")

    return info


def inspect_sample_page(url: str) -> dict:
    status, headers, body, err = fetch_url(url)
    res = {
        "url": url,
        "status": status,
        "error": err,
        "noindex": False,
        "canonical": "",
        "ok": False,
    }
    if status != 200 or err:
        return res
    ctype = headers.get("content-type", "").lower()
    if "html" not in ctype and "text" not in ctype:
        res["ok"] = True
        return res

    html_txt = body.decode("utf-8", errors="replace")
    x_robots = headers.get("x-robots-tag", "").lower()
    meta_robots = " ".join(
        re.findall(
            r'<meta[^>]+name=["\']?robots["\']?[^>]+content=["\']?([^"\'>]+)',
            html_txt,
            flags=re.I,
        )
    ).lower()
    if "noindex" in x_robots or "noindex" in meta_robots:
        res["noindex"] = True

    canon_m = re.search(
        r'<link[^>]+rel=["\']?canonical["\']?[^>]+href=["\']?([^"\'>\s]+)',
        html_txt,
        flags=re.I,
    )
    if canon_m:
        res["canonical"] = canon_m.group(1).strip()

    res["ok"] = not res["noindex"]
    return res


def check_one_sitemap(sm_url: str) -> dict:
    status, headers, body, err = fetch_url(sm_url)
    parsed = parse_sitemap_xml(body) if (status == 200 and not err) else {
        "xml_valid": False,
        "xml_error": err or f"HTTP {status}",
        "kind": "error",
        "child_sitemaps": [],
        "url_count": 0,
        "sample_urls": [],
        "latest_lastmod": "",
        "issues": [err or f"HTTP {status}"],
    }

    ctype = headers.get("content-type", "")
    if status != 200:
        if f"HTTP {status}" not in parsed["issues"]:
            parsed["issues"].insert(0, f"HTTP 狀態碼異常：{status}")
    elif ctype and ("xml" not in ctype.lower()) and ("text" not in ctype.lower()):
        parsed["issues"].append(f"Content-Type 疑似非 XML：{ctype}")

    sample_checks = []
    if parsed["sample_urls"]:
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:
            sample_checks = list(ex.map(inspect_sample_page, parsed["sample_urls"]))
        for sc in sample_checks:
            if sc["status"] != 200:
                parsed["issues"].append(f"抽樣網址非 200（{sc['status']}）：{sc['url']}")
            if sc["noindex"]:
                parsed["issues"].append(f"抽樣網址含 noindex：{sc['url']}")

    return {
        "sitemap_url": sm_url,
        "checked_at": dt.datetime.now().isoformat(timespec="seconds"),
        "http_status": status,
        "content_type": ctype,
        "bytes": len(body),
        "error": err,
        "xml_valid": parsed["xml_valid"],
        "kind": parsed["kind"],
        "url_count": parsed["url_count"],
        "latest_lastmod": parsed["latest_lastmod"],
        "issues": parsed["issues"],
        "sample_checks": sample_checks,
        "child_sitemaps": parsed["child_sitemaps"],
    }


def main() -> None:
    now_str = dt.datetime.now().strftime("%Y-%m-%d_%H%M%S")
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        results = list(ex.map(check_one_sitemap, SITEMAP_URLS))

    problem_count = sum(1 for r in results if r["issues"])
    total_entries = sum(r["url_count"] for r in results)

    print(f"=== Sitemap 全站巡檢結果（{now_str}）===")
    print(f"檢查站點數：{len(results)}｜有異常項目：{problem_count}｜XML 條目合計：{total_entries}\n")

    for r in results:
        flag = "[WARN]" if r["issues"] else "[OK]  "
        print(
            f"{flag} {r['sitemap_url']} | HTTP {r['http_status']} | "
            f"type={r['kind']} | entries={r['url_count']} | lastmod={r['latest_lastmod'] or '-'}"
        )
        for iss in r["issues"]:
            print(f"       ! {iss}")

    json_path = REPORT_DIR / f"sitemap_check_{now_str}.json"
    latest_json_path = REPORT_DIR / "latest.json"
    md_path = REPORT_DIR / f"sitemap_check_{now_str}.md"

    payload = {
        "checked_at": dt.datetime.now().isoformat(timespec="seconds"),
        "summary": {
            "total_sitemaps": len(results),
            "problem_sitemaps": problem_count,
            "total_entries": total_entries,
        },
        "results": results,
    }
    json_text = json.dumps(payload, ensure_ascii=False, indent=2)
    atomic_write_text(json_path, json_text)
    atomic_write_text(latest_json_path, json_text)

    md_lines = [
        f"# 全站 Sitemap 巡檢報告（{now_str}）",
        "",
        f"- 巡檢站點數：{len(results)}",
        f"- 發現異常站點：{problem_count}",
        f"- XML 條目合計：{total_entries}",
        "",
        "| Sitemap 網址 | HTTP | 型別 | 條目數 | 最新 lastmod | 狀態 |",
        "| :--- | :---: | :--- | :---: | :--- | :--- |",
    ]
    for r in results:
        st_txt = "正常" if not r["issues"] else " / ".join(r["issues"])
        md_lines.append(
            f"| {r['sitemap_url']} | {r['http_status']} | {r['kind']} | "
            f"{r['url_count']} | {r['latest_lastmod'] or '-'} | {st_txt} |"
        )
    atomic_write_text(md_path, "\n".join(md_lines) + "\n")

    print(f"\n報告已儲存：\n  - {json_path}\n  - {latest_json_path}\n  - {md_path}")


if __name__ == "__main__":
    main()
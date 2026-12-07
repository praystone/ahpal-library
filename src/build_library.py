# -*- coding: utf-8 -*-
# src/build_library.py - ahpal-library 深度教學自動化產線（參謀長防截斷定版（已修 markdown 連結 + 截斷檢查））
import os
import sys
import json
import re
import time
import argparse
from pathlib import Path

# ==== HARD STRUCTURE CHECK (added by gate_hardening_patch.py) ====
import re as _re

_THINKING_BLACKLIST = (
    "内容需要", "需要构思", "只输出", "要繁体", "开头的段落", "现在来写表格",
    "然后补充", "行数：", "嗯，行", "第 1 节的拆解", "然后：", "可能会用多个",
    "好。现在来写", "然后做", "先把「按了 push",
)

def assert_structurally_complete(html: str, keyword: str = "") -> None:
    """硬性結構檢查：任一項不過就 raise，拒絕寫入/放行。"""
    reasons = []
    # 1. 必須以 </html> 結尾（擋截斷）
    if not html.rstrip().lower().endswith("</html>"):
        reasons.append("檔案未以 </html> 結尾（疑似截斷）")
    # 2. 模板必備錨點
    for anchor in ("<footer", "nav-next", "參考來源", "<h1"):
        if anchor not in html:
            reasons.append(f"缺少模板錨點：{anchor}")
    # 3. h2 清單非空且 >= 5
    h2s = _re.findall(r"<h2[^>]*>(.*?)</h2>", html, _re.S)
    h2_titles = [_re.sub(r"<[^>]+>", "", t).strip() for t in h2s]
    if len(h2s) < 5:
        reasons.append(f"h2 只有 {len(h2s)} 個（<5）")
    if not any(h2_titles):
        reasons.append("h2 清單為空（解析失效或內容損壞）")
    # 4. 開頭 300 字不得殘留思考獨白
    head_plain = _re.sub(r"<[^>]+>", "", html[:400]).strip()
    for bad in _THINKING_BLACKLIST:
        if head_plain.startswith(bad) or bad in head_plain[:120]:
            reasons.append(f"開頭殘留思考獨白：{bad}")
            break
    # 5. 全文不得有裸文字規劃語（出現在標籤外的黑名單句）
    for bad in _THINKING_BLACKLIST:
        if bad in html and f">{bad}<" not in html:
            # 放寬：只擋「出現在 <p> 或標籤外、且不在 code/pre 裡」的粗略情況
            if bad in html:
                reasons.append(f"正文殘留規劃語：{bad}")
                break
    # 6. pre/code 必須成對
    if html.count("<pre") != html.count("</pre>"):
        reasons.append(f"pre 開閉不平衡：{html.count('<pre')} vs {html.count('</pre>')}")
    if html.count("<code") != html.count("</code>"):
        reasons.append(f"code 開閉不平衡：{html.count('<code')} vs {html.count('</code>')}")
    if reasons:
        raise ValueError(f"[結構硬檢查失敗] {keyword}：" + "；".join(reasons))
# ==== END HARD STRUCTURE CHECK ====

AHPAL_STATIC = r"C:\Users\User\ahpal-static"
AHPAL_LIBRARY = r"C:\Users\User\ahpal-library"

for _p in [AHPAL_STATIC, os.path.join(AHPAL_STATIC, "src"), os.path.join(AHPAL_LIBRARY, "src")]:
    if _p not in sys.path:
        sys.path.insert(0, _p)

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from src.api_client import APIClient
from src.logger import get_logger

logger = get_logger("library_build")
PROJECT_ROOT = Path(AHPAL_LIBRARY)
TOPICS_FILE = PROJECT_ROOT / "data" / "topics_library.json"
MIN_BYTES = 12000
MIN_PLAIN_CHARS = 2200

DRAFT_MARKERS = [
    "用户想要", "用戶想要", "用户希望", "用戶希望", "用户给了", "用戶給了",
    "我需要先", "讓我先", "让我先", "好的，這就", "好的，这就", "我应该", "我應該",
    "Let's draft", "We need to", "The user wants", "First, I will", "首先，我需要",
    "不要第", "不要思考", "内容细节", "內容細節", "不要参考", "不要參考",
    "不要代码围栏", "不要程式碼圍欄", "HTML 必须是", "HTML 必須是",
    "不要第 4 节", "不要第 4 節", "不要第 5 节", "不要第 5 節",
    "开始", "不能写", "不能寫", "内容要", "內容要", "成对闭合", "成對閉合", "所有 pre",
]


def load_topics() -> dict:
    with open(TOPICS_FILE, "r", encoding="utf-8-sig") as f:
        return json.load(f)


def has_balanced_code_tags(text: str, require_pre: bool = True) -> bool:
    pre_open = len(re.findall(r"<pre\b[^>]*>", text, flags=re.I))
    pre_close = len(re.findall(r"</pre\s*>", text, flags=re.I))
    code_open = len(re.findall(r"<code\b[^>]*>", text, flags=re.I))
    code_close = len(re.findall(r"</code\s*>", text, flags=re.I))
    ok = (pre_open == pre_close) and (code_open == code_close)
    if require_pre:
        ok = ok and (pre_open >= 1)
    return ok


def is_valid_existing(path: Path) -> bool:
    """Index 用：寬鬆，只擋真的壞掉的檔案，不追溯已上線的 lesson-1 舊結構。"""
    if not path.exists() or path.stat().st_size < MIN_BYTES:
        return False
    raw = path.read_text(encoding="utf-8", errors="ignore")
    if "```" in raw:
        return False
    if any(m in raw for m in DRAFT_MARKERS):
        return False
    if re.search(r"<[a-zA-Z0-9_-]+(?:\s+[^>]*)?$", raw.strip()):
        return False
    if raw.count("<code") != raw.count("</code>"):
        return False
    if raw.count("<pre") != raw.count("</pre>"):
        return False
    if len(re.findall(r"<h2\b", raw, flags=re.I)) < 4:
        return False
    return True


def is_complete_article(article_html: str) -> tuple[bool, str]:
    """新生成用：嚴格，必須有精確的第 4、5 節標題 + 平衡標籤。"""
    reasons = []
    h2_cnt = len(re.findall(r"<h2\b", article_html, flags=re.I))
    if h2_cnt < 6:
        reasons.append(f"h2={h2_cnt}<6")
    if not has_balanced_code_tags(article_html):
        reasons.append("pre/code 未閉合")
    if "4. 常見踩雷與排查清單" not in article_html:
        reasons.append("缺精確第4節標題")
    if "5. 適用與不適用邊界" not in article_html:
        reasons.append("缺精確第5節標題")
    if "坑 1" not in article_html or "坑 2" not in article_html or "坑 3" not in article_html:
        reasons.append("缺坑1/2/3")
    _titles = [re.sub(r"<[^>]+>", "", t).strip()[:40] for t in re.findall(r"<h2[^>]*>(.*?)</h2>", article_html, flags=re.I | re.S)]
    if reasons:
        reasons.append(f"實際h2={_titles}")
    return (len(reasons) == 0, "; ".join(reasons))


def strip_thinking(raw: str) -> str:
    raw = re.sub(r"<think>.*?</think>", "", raw, flags=re.S | re.I)
    raw = re.sub(r"```[a-zA-Z0-9_-]*\s*", "", raw)
    raw = raw.replace("```", "")

    # 移除非標籤行的思考/規劃句
    cleaned_lines = []
    for ln in raw.splitlines():
        s = ln.strip()
        if not s:
            cleaned_lines.append("")
            continue
        if s.startswith("<"):
            cleaned_lines.append(ln)
            continue
        if any(m in s for m in DRAFT_MARKERS):
            continue
        if re.match(r"^(结构|結構|总计|總計|第一段|第二段|第三段|核心观念一|核心觀念一|核心观念二|核心觀念二)\s*[:：]", s):
            continue
        cleaned_lines.append(ln)

    return "\n".join(cleaned_lines).strip()


def _md_headings_to_html(raw: str) -> str:
    def _rep(m):
        lvl = len(m.group(1)); txt = re.sub(r"\*\*(.+?)\*\*", r"\1", m.group(2).strip())
        return f"<h{lvl}>{txt}</h{lvl}>"
    raw = re.sub(r"(?m)^\s*(#{1,6})\s+(.+?)\s*$", _rep, raw)
    raw = re.sub(r"(?m)^\s*\*\*\s*(\d+\.\s*.+?)\s*\*\*\s*$", r"<h2>\1</h2>", raw)
    return raw


def clean_article_html(raw: str) -> str:
    raw = _md_headings_to_html(raw)
    raw = re.sub(r"<!DOCTYPE[^>]*>", "", raw, flags=re.I)
    raw = re.sub(r"<head[^>]*>.*?</head>", "", raw, flags=re.I | re.S)
    raw = re.sub(r"<script[^>]*>.*?</script>", "", raw, flags=re.I | re.S)
    raw = re.sub(r"<style[^>]*>.*?</style>", "", raw, flags=re.I | re.S)
    raw = re.sub(r"</?html[^>]*>", "", raw, flags=re.I)
    raw = re.sub(r"</?body[^>]*>", "", raw, flags=re.I)
    raw = re.sub(r"</?h1[^>]*>", "", raw, flags=re.I)
    raw = re.sub(r"```[a-zA-Z0-9_-]*\s*", "", raw)
    raw = raw.replace("```", "")

    # 刪除把指令寫進標題的壞 <h2>（例如：开始。不能写第4、5节...），strip_thinking 只刪非標籤行，刪不到這種
    def _h2_is_draft(m):
        inner = re.sub(r"<[^>]+>", "", m.group(0))
        return any(mk in inner for mk in DRAFT_MARKERS) or "。" in inner and ("不能" in inner or "开始" in inner or "內容要" in inner or "内容要" in inner)
    raw = re.sub(r"<h2[^>]*>.*?</h2>", lambda m: "" if _h2_is_draft(m) else m.group(0), raw, flags=re.I | re.S)

    # 只要有 <h2>，一律從第一個 <h2> 開始裁：前言、提綱、內容細節清單全部丟掉
    # （上一輪 p1 第二次就是前面塞了一大段簡體規劃文，後面才有 HTML）
    first_h2 = raw.find("<h2")
    if first_h2 > 0:
        raw = raw[first_h2:]

    # 移除尾端被截斷的不完整起始標籤（例如結尾剩 "<code"）
    raw = re.sub(r"<[a-zA-Z0-9_-]+(?:\s+[^>]*)?$", "", raw.strip()).strip()

    # 修正 <p><li> 巢狀與重複 <p><p>
    raw = re.sub(r"<p>\s*(<li>.*?</li>)\s*</p>", r"<ul>\1</ul>", raw, flags=re.S)
    for _ in range(3):
        raw = re.sub(r"<p>\s*<p>(.*?)</p>\s*</p>", r"<p>\1</p>", raw, flags=re.S)

    return raw.strip()


def plain_text_len(html_frag: str) -> int:
    txt = re.sub(r"<[^>]+>", " ", html_frag)
    txt = re.sub(r"\s+", "", txt)
    return len(txt)


def build_prompt(series_key: str, series: dict, topic: dict) -> str:
    must = "\n".join(f"- {m}" for m in topic["must_cover"])
    refs = "\n".join(f"- {r}" for r in topic["refs"])
    return f"""你是雅寶圖書館的資深技術編輯。請直接產出繁體中文深度教學 HTML 內文，對象是有基礎但常踩坑的工程師與站長。

【系列】{series['name']}
【主題】{topic['title']}
【讀者的真實痛點】{topic.get('pain', '')}
【這篇必須講透的重點】
{must}
【參考官方文件（只做技術事實與定義核對，嚴禁抄襲原句）】
{refs}

【輸出格式：直接從 <h2> 開始輸出 HTML 片段，禁止 <!DOCTYPE>、<html>、<head>、<body>、<h1>，禁止 Markdown 的 ```】
<h2>開頭痛點：為什麼照直覺做會出事</h2>
<p>...</p>

<h2>核心觀念對照表</h2>
<table>
<tr><th>比較維度</th><th>常見誤區做法</th><th>正確產線做法</th><th>關鍵結論</th></tr>
<tr><td>...</td><td>...</td><td>...</td><td>...</td></tr>
</table>

<h2>1. 核心原理與機制拆解</h2>
<p>...</p>

<h2>2. 實務細節與常見誤區</h2>
<p>...</p>

<h2>3. 完整可複製執行的實戰腳本</h2>
<p>說明這段腳本解決什麼問題、執行環境要求：</p>
<pre><code>...</code></pre>
<div class="ok"><strong>驗證方式：</strong>說明執行後看到什麼輸出代表成功、如何驗證結果正確。</div>

<h2>4. 常見踩雷與排查清單</h2>
<h3>坑 1：...</h3>
<p>...</p>
<h3>坑 2：...</h3>
<p>...</p>
<h3>坑 3：...</h3>
<p>...</p>

<h2>5. 適用與不適用邊界</h2>
<div class="callout"><strong>決策邊界：</strong>說明什麼情況該用、什麼情況不該用。</div>

【嚴格禁止事項】
1. 絕對不要輸出任何思考過程、規劃草稿、字數說明或「用戶想要…」「我需要先…」等自言自語。
2. 全文必須使用台灣繁體中文與台灣常用技術用語（檔案、資料夾、執行、預設、雜湊、排程）。
3. 嚴禁出現「值得關注」「引發熱議」「總而言之」「綜上所述」「作為一個 AI」等空泛套話。
4. 程式碼一律寫在 <pre><code>...</code></pre> 中，嚴禁出現 ``` 字元。
5. 第 4、5 節標題必須原樣照抄，不可改寫。
5. 實質教學內容要寫深寫透，有效內文約 2,500～4,200 字，必須完整寫到第 5 節。
"""


CSS = """body{font-family:system-ui,"Microsoft JhengHei","PingFang TC",sans-serif;margin:0;line-height:1.9;color:#1f2937;background:#fff}
header{background:#005A9C;padding:14px 20px}
header a{color:#fff;text-decoration:none;margin-right:18px;font-weight:600}
header a:hover{text-decoration:underline}
.crumb{max-width:880px;margin:0 auto;padding:16px 20px 0;font-size:14px}
.crumb a{color:#005A9C}
.wrap{max-width:880px;margin:0 auto;padding:10px 20px 40px}
h1{font-size:30px;line-height:1.35}
h2{margin-top:38px;border-left:5px solid #FF8A00;padding-left:12px}
h3{margin-top:26px}
pre{background:#0f172a;color:#e2e8f0;padding:14px;border-radius:10px;overflow:auto;font-size:14px;line-height:1.6}
code{font-family:Consolas,"Microsoft JhengHei",monospace}
p code,li code,td code{background:#f1f5f9;padding:2px 6px;border-radius:4px}
table{border-collapse:collapse;width:100%;margin:12px 0}
th,td{border:1px solid #e5e7eb;padding:9px;text-align:left;vertical-align:top}
th{background:#f8fafc}
.callout{background:#FFF7ED;border:1px solid #FDBA74;border-left:5px solid #FF8A00;padding:14px 18px;border-radius:10px;margin:16px 0}
.warn{background:#FEF2F2;border:1px solid #FECACA;border-left:5px solid #EF4444;padding:14px 18px;border-radius:10px;margin:16px 0}
.ok{background:#F0FDF4;border:1px solid #BBF7D0;border-left:5px solid #22C55E;padding:14px 18px;border-radius:10px;margin:16px 0}
.nav-next{display:flex;justify-content:space-between;gap:12px;margin-top:36px;padding-top:18px;border-top:1px solid #e5e7eb}
.nav-next a{color:#005A9C;font-weight:600}
.refs{font-size:15px}
.refs li{margin:8px 0}
footer{border-top:1px solid #e5e7eb;padding:18px 20px;text-align:center;font-size:14px;color:#64748b}
footer a{color:#005A9C;margin:0 8px}"""

NAV = """<header>
<a href="https://www.ahpal.com/">雅寶首頁</a><a href="https://tools.ahpal.com/">工具箱</a><a href="https://wiki.ahpal.com/">百科</a><a href="https://library.ahpal.com/">圖書館</a><a href="https://bbs2.ahpal.com/">論壇</a>
</header>"""

FOOTER = """<footer>
<a href="https://www.ahpal.com/">雅寶首頁</a><a href="https://tools.ahpal.com/">工具箱</a><a href="https://wiki.ahpal.com/">百科</a><a href="https://library.ahpal.com/">圖書館</a><a href="https://bbs2.ahpal.com/">論壇</a>
<p style="margin-top:10px;">雅寶圖書館 · library.ahpal.com · 深度原創教學</p>
</footer>"""


ADSENSE_SCRIPT = """<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-8637791667872348"
     crossorigin="anonymous"></script>"""


def _inject_adsense_head(html_str: str) -> str:
    if "ca-pub-8637791667872348" in html_str or "adsbygoogle.js" in html_str:
        return html_str
    if "</head>" in html_str:
        return html_str.replace("</head>", ADSENSE_SCRIPT + "\n</head>", 1)
    return html_str


def build_full_html(series_key: str, series: dict, topic: dict, article_html: str, prev_topic=None, next_topic=None) -> str:
    title = topic["title"]
    desc = f"{title}：{topic.get('pain', '')}。雅寶圖書館深度教學，附可複製執行的實戰範例與排查清單。"
    canonical = f"https://library.ahpal.com/{series_key}/{topic['slug']}.html"
    refs_html = "".join(f'<li><a href="{r}" target="_blank" rel="noopener">{r}</a></li>' for r in topic.get("refs", []))
    prev_link = f'<a href="./{prev_topic["slug"]}.html">← 上一課：{prev_topic["title"]}</a>' if prev_topic else '<a href="./">← 返回系列目錄</a>'
    next_link = f'<a href="./{next_topic["slug"]}.html">下一課：{next_topic["title"]} →</a>' if next_topic else '<a href="./">本系列已完結 · 返回目錄 →</a>'
    lesson_label = topic["slug"].replace("lesson-", "第 ") + " 課"

    return _inject_adsense_head(f"""<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} | 雅寶圖書館</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{canonical}">
<style>
{CSS}
</style>
</head>
<body>
{NAV}
<div class="crumb"><a href="../">圖書館首頁</a> &gt; <a href="./">{series['name']}</a> &gt; {lesson_label}</div>
<main class="wrap">
<h1>{title}</h1>
{article_html}
<h2>參考來源</h2>
<ul class="refs">{refs_html}</ul>
<p>以上來源僅做技術定義與規格核對，正文場景、對照表與產線腳本皆為原創重寫。</p>
<div class="nav-next"><span>{prev_link}</span><span>{next_link}</span></div>
</main>
{FOOTER}
</body>
</html>""")


def update_series_index(series_key: str, series: dict) -> int:
    series_dir = PROJECT_ROOT / series_key
    series_dir.mkdir(parents=True, exist_ok=True)
    cards = ""
    done = 0
    for t in series["topics"]:
        f = series_dir / f"{t['slug']}.html"
        if is_valid_existing(f):
            done += 1
            cards += f'''<div class="card done">
<h2><a href="./{t["slug"]}.html">{t["title"]}</a></h2>
<p>{t.get("pain", "")}。</p>
<p class="status-ok">✅ 已上線 · <a href="./{t["slug"]}.html">閱讀完整長文 →</a></p>
</div>\n'''
        else:
            cards += f'''<div class="card pending">
<h2>{t["title"]}</h2>
<p>{t.get("pain", "")}。</p>
<p class="status-wait">⏳ 排程建置中</p>
</div>\n'''

    html = _inject_adsense_head(f"""<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{series['name']} | 雅寶圖書館</title>
<meta name="description" content="{series['name']}：{series.get('desc', '')}">
<link rel="canonical" href="https://library.ahpal.com/{series_key}/">
<style>
body{{font-family:system-ui,"Microsoft JhengHei","PingFang TC",sans-serif;margin:0;line-height:1.8;color:#1f2937;background:#fff}}
header{{background:#005A9C;padding:14px 20px}}
header a{{color:#fff;text-decoration:none;margin-right:18px;font-weight:600}}
.crumb{{max-width:880px;margin:0 auto;padding:16px 20px 0;font-size:14px}}
.crumb a{{color:#005A9C}}
.wrap{{max-width:880px;margin:0 auto;padding:10px 20px 40px}}
h1{{font-size:30px}}
.card{{border:1px solid #e5e7eb;border-radius:12px;padding:18px 20px;margin:16px 0}}
.card.done{{border-left:5px solid #22C55E}}
.card.pending{{border-left:5px solid #94a3b8;background:#f8fafc}}
.card h2{{margin:0 0 8px;font-size:20px}}
.card h2 a{{color:#005A9C;text-decoration:none}}
.status-ok{{color:#15803d;font-weight:600;margin-bottom:0}}
.status-wait{{color:#64748b;margin-bottom:0}}
a{{color:#005A9C}}
footer{{border-top:1px solid #e5e7eb;padding:18px 20px;text-align:center;font-size:14px;color:#64748b}}
</style>
</head>
<body>
{NAV}
<div class="crumb"><a href="../">圖書館首頁</a> &gt; {series['name']}</div>
<main class="wrap">
<h1>{series['emoji']} {series['name']}</h1>
<p>{series.get('desc', '')}</p>
<p><strong>系列進度：</strong>已上線 {done} / {len(series['topics'])} 課。</p>
{cards}
</main>
{FOOTER}
</body>
</html>""")
    (series_dir / "index.html").write_text(html, encoding="utf-8")
    logger.info(f"✅ 更新 {series_key}/index.html（{done}/{len(series['topics'])} 已上線）")
    return done


def update_root_index(data: dict):
    total_done = 0
    total_all = 0
    cards = ""
    for series_key, series in data["series"].items():
        series_dir = PROJECT_ROOT / series_key
        all_cnt = len(series["topics"])
        done_cnt = sum(1 for t in series["topics"] if is_valid_existing(series_dir / f"{t['slug']}.html"))
        total_done += done_cnt
        total_all += all_cnt
        cards += f'''<section class="card">
<h2>{series['emoji']} {series['name']}（已上線 {done_cnt} / {all_cnt} 課）</h2>
<p>{series.get('desc', '')}</p>
<p><a href="./{series_key}/">進入 {series['name']} 目錄 →</a></p>
</section>\n'''

    html = _inject_adsense_head(f"""<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>雅寶圖書館 · 深度教學 | ahpal.com</title>
<meta name="description" content="雅寶圖書館（library.ahpal.com）：一個主題一本書的長篇技術與站長實戰深度教學。">
<link rel="canonical" href="https://library.ahpal.com/">
<style>
body{{font-family:system-ui,"Microsoft JhengHei","PingFang TC",sans-serif;margin:0;line-height:1.9;color:#1f2937;background:#fff}}
header{{background:#005A9C;padding:14px 20px}}
header a{{color:#fff;text-decoration:none;margin-right:18px;font-weight:600}}
.wrap{{max-width:880px;margin:0 auto;padding:28px 20px 44px}}
h1{{font-size:32px;margin-bottom:8px}}
.badge{{display:inline-block;background:#EFF6FF;color:#005A9C;border:1px solid #BFDBFE;padding:4px 12px;border-radius:999px;font-size:14px;font-weight:600;margin-bottom:16px}}
.card{{border:1px solid #e5e7eb;border-left:5px solid #FF8A00;border-radius:12px;padding:18px 22px;margin:18px 0}}
.card h2{{margin:0 0 8px;font-size:21px}}
.card a{{color:#005A9C;font-weight:600}}
.rules{{background:#f8fafc;border:1px solid #e5e7eb;border-radius:12px;padding:18px 22px;margin-top:28px}}
footer{{border-top:1px solid #e5e7eb;padding:18px 20px;text-align:center;font-size:14px;color:#64748b}}
</style>
</head>
<body>
{NAV}
<main class="wrap">
<h1>雅寶圖書館</h1>
<p>深度教學，一個主題一本書。不是詞條，不是快訊，是寫深、能照著做的長篇教學。</p>
<div class="badge">容量獨立 · library.ahpal.com 獨立 Pages 專案 · 已上線 {total_done} / {total_all} 課</div>
{cards}
<section class="rules">
<h2>檔案與容量規則（鐵律）</h2>
<ul>
<li>一個主題 = 一個 HTML 檔，不拆 10 個小檔。系列用一頁目錄 + 數頁長文，不要碎檔。</li>
<li>每個 Pages 專案上限 20,000 檔。library 單獨計算，不吃主站與 wiki 額度。</li>
<li>圖片能不用就不用，優先用語意化表格與程式碼區塊，保持極速載入。</li>
<li>頂部導覽必須是靜態 HTML/CSS，在最上面，不用 JS 插入（SEO / GSC）。</li>
<li>原創內容，不抄襲。官方文件只做定義核對，例子與排查皆為產線實戰重寫。</li>
</ul>
</section>
</main>
{FOOTER}
</body>
</html>""")
    (PROJECT_ROOT / "index.html").write_text(html, encoding="utf-8")
    logger.info(f"✅ 更新根目錄 index.html（全館進度 {total_done}/{total_all} 課）")


def fix_unclosed_code(txt: str) -> str:
    """模型常在長腳本尾端少寫 </code> / </pre>，只在尾端補齊，不動中間內容。"""
    c_open = len(re.findall(r"<code\b[^>]*>", txt, flags=re.I))
    c_close = len(re.findall(r"</code\s*>", txt, flags=re.I))
    if c_open > c_close:
        txt = txt.rstrip() + "</code>" * (c_open - c_close)
    p_open = len(re.findall(r"<pre\b[^>]*>", txt, flags=re.I))
    p_close = len(re.findall(r"</pre\s*>", txt, flags=re.I))
    if p_open > p_close:
        txt = txt.rstrip() + "</pre>" * (p_open - p_close)
    return txt


def _call_part(client, prompt: str, keyword: str, category: str, max_tok: int = 8192, require_pre: bool = True, min_h2: int = 0) -> str:
    for attempt in range(2):
        try:
            raw = client.generate_with_responses_api(
                prompt=prompt,
                instructions="你是雅寶圖書館的資深技術編輯。只輸出指定的繁體中文 HTML 片段，禁止任何思考獨白、規劃字數說明與 ``` 圍欄，所有 <pre> 與 <code> 必須成對閉合。",
                enable_reasoning=False,
                max_tokens=max_tok,
                keyword=keyword,
                category=category,
            )
        except Exception as e:
            logger.error(f"❌ API 失敗（{keyword} 嘗試 {attempt + 1}/2）：{e}")
            if attempt == 0:
                time.sleep(5)
                continue
            return ""
        cleaned = fix_unclosed_code(clean_article_html(strip_thinking(raw)))
        _h2 = len(re.findall(r"<h2\b", cleaned, flags=re.I))
        _h2_titles = [re.sub(r"<[^>]+>", "", t).strip()[:40] for t in re.findall(r"<h2[^>]*>(.*?)</h2>", cleaned, flags=re.I | re.S)]
        _pre_cnt = (len(re.findall(r"<pre\b", cleaned, flags=re.I)), len(re.findall(r"</pre", cleaned, flags=re.I)))
        _code_cnt = (len(re.findall(r"<code\b", cleaned, flags=re.I)), len(re.findall(r"</code", cleaned, flags=re.I)))
        _h3_titles = [re.sub(r"<[^>]+>", "", t).strip()[:40] for t in re.findall(r"<h3[^>]*>(.*?)</h3>", cleaned, flags=re.I | re.S)]
        _why = []
        if not has_balanced_code_tags(cleaned, require_pre=require_pre):
            _why.append("pre/code未閉合")
        if plain_text_len(cleaned) < 600:
            _why.append(f"純文字={plain_text_len(cleaned)}<600")
        if _h2 < min_h2:
            _why.append(f"h2={_h2}<{min_h2}，h2清單={_h2_titles}，h3清單={_h3_titles}")
        _bad_h2 = [x for x in _h2_titles if any(mk in x for mk in DRAFT_MARKERS)]
        if _bad_h2:
            _why.append(f"h2含思考文={_bad_h2}")
        if "```" in cleaned:
            _why.append("殘留```圍欄")
        if _why:
            logger.warning(f"⚠ {keyword} 第 {attempt + 1} 次未達標：{'; '.join(_why)}；h2={_h2}；h2清單={_h2_titles}；h3清單={_h3_titles}；pre開閉={_pre_cnt}；code開閉={_code_cnt}；開頭200字={cleaned[:200]!r}")
        if has_balanced_code_tags(cleaned, require_pre=require_pre) and plain_text_len(cleaned) >= 600 and "```" not in cleaned and _h2 >= min_h2 and not _bad_h2:
            return cleaned
        logger.warning(f"⚠ {keyword} 第 {attempt + 1} 次未達標（平衡={has_balanced_code_tags(cleaned)}、純文字={plain_text_len(cleaned)}、有圍欄={chr(96)*3 in cleaned}），已自動補齊尾端 code/pre 再重驗")
        logger.warning(f"⚠ {keyword} 第 {attempt + 1} 次未達標（平衡={has_balanced_code_tags(cleaned)}、純文字={plain_text_len(cleaned)}），重試" if attempt == 0 else f"⚠ {keyword} 兩次都未達標，放棄")
        if attempt == 0:
            time.sleep(2)
    return ""


def build_one(client, series_key: str, series: dict, topic: dict, force: bool, prev_topic=None, next_topic=None) -> bool:
    slug = topic["slug"]
    out_path = PROJECT_ROOT / series_key / f"{slug}.html"
    if not force and is_valid_existing(out_path):
        logger.info(f"⏭ 跳過 {series_key}/{slug}（已存在 {out_path.stat().st_size} bytes）")
        return True

    logger.info(f"🚀 生成 {series_key}/{slug}：{topic['title']}（兩段式）")
    must = "\n".join(f"- {m}" for m in topic["must_cover"])
    refs = "\n".join(f"- {r}" for r in topic["refs"])

    p1_prompt = f"""請針對主題「{topic['title']}」（痛點：{topic.get('pain', '')}）產出前半段 HTML 教學內容。
必講重點：
{must}
參考規格（僅核對事實）：
{refs}

請直接輸出以下段落（不要寫第 4 節與第 5 節，不要寫參考來源）：
【格式鐵律】第一個字元必須是 <h2>，禁止任何前言、提綱、內容細節清單、規劃說明。全文一律繁體中文，禁止簡體字。
<h2>開頭痛點：為什麼照直覺做會出事</h2>
<p>...</p>
<h2>核心觀念對照表</h2>
<table><tr><th>比較維度</th><th>常見誤區做法</th><th>正確產線做法</th><th>關鍵結論</th></tr><tr><td>...</td><td>...</td><td>...</td><td>...</td></tr></table>
<h2>1. 核心原理與機制拆解</h2>
<p>...</p>
<h2>2. 實務細節與常見誤區</h2>
<p>...</p>
<h2>3. 完整可複製執行的實戰腳本</h2>
<p>說明這段腳本解決什麼問題、執行環境要求：</p>
<pre><code>...</code></pre>
<div class="ok"><strong>驗證方式：</strong>說明執行後看到什麼輸出代表成功、如何驗證結果正確。</div>"""

    p2_prompt = f"""請針對主題「{topic['title']}」（痛點：{topic.get('pain', '')}）產出後半段 HTML 教學內容。
必講重點：
{must}

請直接輸出以下段落（不要重複前半段，不要寫參考來源，不可省略第 5 節）：
<h2>4. 常見踩雷與排查清單</h2>
<h3>坑 1：...</h3>
<p>...</p>
<h3>坑 2：...</h3>
<p>...</p>
<h3>坑 3：...</h3>
<p>...</p>
<h2>5. 適用與不適用邊界</h2>
<div class="callout"><strong>決策邊界：</strong>說明什麼情況該用、什麼情況不該用。</div>"""

    part1 = _call_part(client, p1_prompt, f"library_{series_key}_{slug}_p1", series["name"], 8192, require_pre=False, min_h2=5)  # p1 至少要有 3 個 h2，否則直接重試，不要浪費一次 p2 再合併才發現
    if not part1:
        logger.warning(f"⚠ {slug} 前半段未達標，放棄")
        return False
    time.sleep(1.5)
    part2 = _call_part(client, p2_prompt, f"library_{series_key}_{slug}_p2", series["name"], 6000, min_h2=2)
    if not part2:
        logger.warning(f"⚠ {slug} 後半段未達標，放棄")
        return False

    article_html = f"{part1}\n\n{part2}".strip()
    p_len = plain_text_len(article_html)
    complete, why = is_complete_article(article_html)
    if p_len < MIN_PLAIN_CHARS or not complete or "```" in article_html:
        logger.warning(f"⚠ {slug} 合併後未達標（純文字 {p_len} 字、{why}）")
        return False

    full_html = build_full_html(series_key, series, topic, article_html, prev_topic, next_topic)
    byte_len = len(full_html.encode("utf-8"))
    if byte_len < MIN_BYTES:
        logger.warning(f"⚠ HTML 太小（{byte_len} bytes），放棄 {slug}")
        return False

    out_path.parent.mkdir(parents=True, exist_ok=True)
    assert_structurally_complete(full_html, slug)
    out_path.write_text(full_html, encoding="utf-8")
    logger.info(f"✅ 已寫入 {out_path}（{byte_len} bytes，純文字 {p_len} 字）")
    return True


# === CLASSICAL_LIGHTHOUSE_START ===
import html as _html
import json as _json
import sys as _sys

_CLASSICAL_FORBIDDEN_RE = [
    re.compile(r"\bPara\d+\s*:", re.I),
    re.compile(r"\bNeed\s+(?:maybe|about|to)\b", re.I),
    re.compile(r"\bLet's\b", re.I),
    re.compile(r"(?:思考過程|草稿|大綱|字數規劃)\s*[:：]"),
]

_CLASSICAL_STYLE = (
    "<style>\n"
    "body{margin:0;background:#f7f5ef;color:#1f2937;font-family:\"Noto Serif TC\",Georgia,\"Microsoft JhengHei\",serif;line-height:1.9}\n"
    "header{background:#0f3d5e;padding:12px 20px;display:flex;flex-wrap:wrap;gap:16px;align-items:center}\n"
    "header a{color:#f8fafc;text-decoration:none;font-size:0.95rem;font-weight:600;padding:2px 6px;border-radius:4px}\n"
    "header a:hover{background:rgba(255,255,255,0.14)}\n"
    ".lib-main{max-width:860px;margin:24px auto 48px;padding:0 20px}\n"
    ".lib-breadcrumb{background:#eef2f6;border:1px solid #d8e1ea;border-radius:8px;padding:8px 14px;font-size:0.9rem;color:#334155;margin-bottom:18px}\n"
    ".lib-breadcrumb a{color:#0f3d5e;text-decoration:none;font-weight:600}\n"
    ".lib-breadcrumb a:hover{text-decoration:underline}\n"
    "h1{margin:0 0 8px;font-size:1.85rem;line-height:1.35;color:#0f3d5e}\n"
    ".lib-meta{margin:0 0 14px;color:#475569;font-size:0.94rem}\n"
    ".lib-excerpt-note{background:#fffbeb;border-left:4px solid #d97706;border-radius:6px;padding:10px 14px;color:#78350f;font-size:0.94rem;margin:12px 0 20px}\n"
    "section{background:#ffffff;border:1px solid #e5e7eb;border-left:4px solid #0f3d5e;border-radius:10px;padding:18px 22px;margin:18px 0;box-shadow:0 1px 3px rgba(15,23,42,0.04)}\n"
    "section h2{margin:0 0 12px;font-size:1.25rem;color:#0f3d5e;border-bottom:1px solid #f1f5f9;padding-bottom:6px}\n"
    ".classical-orig{background:#faf8f2;border-left:3px solid #b45309;padding:10px 14px;margin:10px 0;border-radius:0 6px 6px 0;font-size:1.12rem;font-weight:600;color:#111827}\n"
    "#sec-glossary ul,#sec-related ul,#sec-chapters ul,#sec-books ul,#sec-back-nav ul,#sec-coll-back ul{margin:8px 0 0;padding-left:20px}\n"
    "#sec-glossary li,#sec-related li,#sec-chapters li,#sec-books li{margin:6px 0}\n"
    ".nav-next{display:flex;justify-content:space-between;flex-wrap:wrap;gap:12px;margin:10px 0 14px;padding:10px 12px;background:#f8fafc;border-radius:8px;border:1px solid #e2e8f0}\n"
    ".nav-next a{color:#0f3d5e;font-weight:600;text-decoration:none}\n"
    ".nav-next a:hover{text-decoration:underline}\n"
    "footer{background:#f1f5f9;border-top:1px solid #cbd5e1;padding:20px;text-align:center;color:#475569;font-size:0.9rem}\n"
    "footer a{color:#0f3d5e;text-decoration:none;margin:0 10px;font-weight:600}\n"
    "footer a:hover{text-decoration:underline}\n"
    "</style>"
)


def _validate_classical_page(page_html: str, original_html: str) -> None:
    if "</html>" not in page_html.lower():
        raise ValueError("classical 頁面缺少 </html> 結尾")
    if page_html.count('rel="canonical"') != 1:
        raise ValueError("classical 頁面 canonical 數量必須為 1")
    if ("ca-pub-8637791667872348" not in page_html) or ("adsbygoogle.js" not in page_html):
        raise ValueError("classical 頁面缺少完整 AdSense 腳本設定")
    plain_orig = re.sub(r"<[^>]+>", " ", original_html)
    for pat in _CLASSICAL_FORBIDDEN_RE:
        if pat.search(plain_orig):
            raise ValueError(f"classical 原文區偵測到疑似規劃／獨白字樣: {pat.pattern}")


def _render_classical_chapter_html(book: dict, chap: dict) -> str:
    title_esc = _html.escape(book.get("title", "論語"))
    chap_title_esc = _html.escape(chap.get("chapter_title", ""))
    author_esc = _html.escape(book.get("author_dynasty", ""))
    source_esc = _html.escape(book.get("source", ""))
    summary_esc = _html.escape(book.get("summary", ""))
    version_esc = _html.escape(book.get("version_note", ""))
    book_slug = book.get("book_slug", "lunyu")
    chap_slug = chap.get("slug", "chapter-01")
    canonical_url = _html.escape(chap.get("canonical_path") or f"https://library.ahpal.com/classical/{book_slug}/{chap_slug}.html")

    excerpt_banner = ""
    if chap.get("is_excerpt") and chap.get("excerpt_note"):
        excerpt_banner = f'<p class="lib-excerpt-note"><strong>收錄說明：</strong>{_html.escape(chap["excerpt_note"])}</p>'

    orig_lines = "\n".join(
        f'  <p class="classical-orig">{_html.escape(line)}</p>'
        for line in chap.get("original_text", [])
    )
    orig_section = (
        '<section id="sec-original">\n'
        '  <h2>一、原文</h2>\n'
        f'{orig_lines}\n'
        '</section>'
    )

    guide_lines = "\n".join(
        f'  <p>{_html.escape(p)}</p>'
        for p in chap.get("guide_paragraphs", [])
    )
    guide_section = (
        '<section id="sec-guide">\n'
        '  <h2>二、導讀</h2>\n'
        f'{guide_lines}\n'
        '</section>'
    )

    glossary_items = "\n".join(
        f'    <li><strong>{_html.escape(item.get("term", ""))}</strong>：{_html.escape(item.get("meaning", ""))}</li>'
        for item in chap.get("glossary", [])
    )
    glossary_section = (
        '<section id="sec-glossary">\n'
        '  <h2>三、詞解與背景</h2>\n'
        '  <ul>\n'
        f'{glossary_items}\n'
        '  </ul>\n'
        '</section>'
    )

    pager_links = []
    prev_ch = chap.get("prev_chapter")
    next_ch = chap.get("next_chapter")
    if prev_ch and prev_ch.get("url"):
        pager_links.append(f'<a href="{_html.escape(prev_ch["url"])}">← 上一章：{_html.escape(prev_ch.get("title", ""))}</a>')
    if next_ch and next_ch.get("url"):
        pager_links.append(f'<a href="{_html.escape(next_ch["url"])}">下一章：{_html.escape(next_ch.get("title", ""))} →</a>')

    rel_items = "\n".join(
        f'    <li><a href="{_html.escape(r.get("url", ""))}">{_html.escape(r.get("title", ""))}</a></li>'
        for r in chap.get("related_links", [])
    )
    ext_section = (
        '<section id="sec-related">\n'
        '  <h2>四、延伸與導覽</h2>\n'
        f'  <div class="nav-next">{" ｜ ".join(pager_links)}</div>\n'
        '  <ul>\n'
        f'{rel_items}\n'
        '  </ul>\n'
        '</section>'
    )

    edition_section = (
        '<section id="sec-edition">\n'
        '  <h2>書目與底本說明</h2>\n'
        f'  <p><strong>書名：</strong>《{title_esc}》｜<strong>作者與朝代：</strong>{author_esc}｜<strong>出處底本：</strong>{source_esc}</p>\n'
        f'  <p>{summary_esc}</p>\n'
        f'  <p>{version_esc}</p>\n'
        '</section>'
    )

    breadcrumb = (
        '<nav class="lib-breadcrumb" aria-label="導覽路徑">'
        '<a href="https://library.ahpal.com/index.html">總館首頁</a> / '
        '<a href="https://library.ahpal.com/classical/index.html">古典文學館藏</a> / '
        f'<a href="https://library.ahpal.com/classical/{_html.escape(book_slug)}/index.html">《{title_esc}》</a> / '
        f'<span>{chap_title_esc}</span>'
        '</nav>'
    )

    body_inner = "\n".join([
        f'<main class="lib-main">\n  {breadcrumb}\n  <h1>《{title_esc}》・{chap_title_esc}</h1>\n  <p class="lib-meta">{author_esc}｜底本：{source_esc}</p>\n  {excerpt_banner}',
        orig_section,
        guide_section,
        glossary_section,
        ext_section,
        edition_section,
        "</main>",
    ])

    nav_block = NAV if "NAV" in globals() else '<header><a href="https://library.ahpal.com/">圖書館首頁</a></header>'
    footer_block = FOOTER if "FOOTER" in globals() else '<footer>© 2026 雅寶社區 · 頂客論壇</footer>'

    page_html = (
        '<!doctype html>\n<html lang="zh-Hant">\n<head>\n'
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width,initial-scale=1">\n'
        f'<title>《{title_esc}》・{chap_title_esc} | 雅寶圖書館</title>\n'
        f'<meta name="description" content="{summary_esc}">\n'
        f'<link rel="canonical" href="{canonical_url}">\n'
        f'{_CLASSICAL_STYLE}\n'
        '</head>\n<body>\n'
        f'{nav_block}\n{body_inner}\n{footer_block}\n</body>\n</html>\n'
    )

    if "_inject_adsense_head" in globals():
        page_html = _inject_adsense_head(page_html)

    _validate_classical_page(page_html, orig_section)
    return page_html


def _render_classical_book_index_html(book: dict) -> str:
    title_esc = _html.escape(book.get("title", "論語"))
    author_esc = _html.escape(book.get("author_dynasty", ""))
    source_esc = _html.escape(book.get("source", ""))
    summary_esc = _html.escape(book.get("summary", ""))
    version_esc = _html.escape(book.get("version_note", ""))
    book_slug = book.get("book_slug", "lunyu")
    canonical_url = _html.escape(f"https://library.ahpal.com/classical/{book_slug}/index.html")

    chap_items = []
    for chap in book.get("chapters", []):
        c_slug = _html.escape(chap.get("slug", ""))
        c_title = _html.escape(chap.get("chapter_title", ""))
        c_note = _html.escape(chap.get("excerpt_note", ""))
        note_part = f" — <span>{c_note}</span>" if c_note else ""
        chap_items.append(f'    <li><a href="https://library.ahpal.com/classical/{_html.escape(book_slug)}/{c_slug}.html">{c_title}</a>{note_part}</li>')

    chap_list_html = "\n".join(chap_items) if chap_items else "    <li>尚無已生成章節</li>"

    breadcrumb = (
        '<nav class="lib-breadcrumb" aria-label="導覽路徑">'
        '<a href="https://library.ahpal.com/index.html">總館首頁</a> / '
        '<a href="https://library.ahpal.com/classical/index.html">古典文學館藏</a> / '
        f'<span>《{title_esc}》</span>'
        '</nav>'
    )

    body_inner = "\n".join([
        f'<main class="lib-main">\n  {breadcrumb}\n  <h1>《{title_esc}》書目與章節目錄</h1>\n  <p class="lib-meta">{author_esc}｜底本：{source_esc}</p>',
        f'  <section id="sec-book-intro">\n    <h2>典籍簡介與底本說明</h2>\n    <p>{summary_esc}</p>\n    <p>{version_esc}</p>\n  </section>',
        f'  <section id="sec-chapters">\n    <h2>目前已收錄章節</h2>\n    <ul>\n{chap_list_html}\n    </ul>\n  </section>',
        '  <section id="sec-back-nav">\n    <h2>館藏導覽</h2>\n    <ul>\n      <li><a href="https://library.ahpal.com/classical/index.html">返回古典文學館藏首頁</a></li>\n      <li><a href="https://library.ahpal.com/index.html">返回圖書館總館首頁</a></li>\n    </ul>\n  </section>',
        '</main>',
    ])

    nav_block = NAV if "NAV" in globals() else '<header><a href="https://library.ahpal.com/">圖書館首頁</a></header>'
    footer_block = FOOTER if "FOOTER" in globals() else '<footer>© 2026 雅寶社區 · 頂客論壇</footer>'

    page_html = (
        '<!doctype html>\n<html lang="zh-Hant">\n<head>\n'
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width,initial-scale=1">\n'
        f'<title>《{title_esc}》書首頁 | 雅寶圖書館</title>\n'
        f'<meta name="description" content="{summary_esc}">\n'
        f'<link rel="canonical" href="{canonical_url}">\n'
        f'{_CLASSICAL_STYLE}\n'
        '</head>\n<body>\n'
        f'{nav_block}\n{body_inner}\n{footer_block}\n</body>\n</html>\n'
    )

    if "_inject_adsense_head" in globals():
        page_html = _inject_adsense_head(page_html)

    _validate_classical_page(page_html, summary_esc)
    return page_html


def _render_classical_collection_html(books: list[dict]) -> str:
    coll_title = "古典文學・公版典籍"
    summary_text = "雅寶圖書館第一階段以公版古典文學為錨，採四層目錄與單章四段結構呈現原文、導讀、詞解與導覽，先驗收再凍結。"
    canonical_url = "https://library.ahpal.com/classical/index.html"

    book_cards = []
    for b in books:
        b_slug = _html.escape(b.get("book_slug", "lunyu"))
        b_title = _html.escape(b.get("title", "論語"))
        b_author = _html.escape(b.get("author_dynasty", ""))
        b_sum = _html.escape(b.get("summary", ""))
        b_ver = _html.escape(b.get("version_note", ""))
        book_cards.append(
            f'    <li>'
            f'<a href="https://library.ahpal.com/classical/{b_slug}/index.html"><strong>《{b_title}》</strong></a>'
            f'（{b_author}）— {b_sum} <em>{b_ver}</em>'
            f'</li>'
        )

    books_html = "\n".join(book_cards) if book_cards else "    <li>尚無收錄書目</li>"

    breadcrumb = (
        '<nav class="lib-breadcrumb" aria-label="導覽路徑">'
        '<a href="https://library.ahpal.com/index.html">總館首頁</a> / '
        f'<span>{coll_title}</span>'
        '</nav>'
    )

    body_inner = "\n".join([
        f'<main class="lib-main">\n  {breadcrumb}\n  <h1>{coll_title}</h1>\n  <p class="lib-meta">公版典籍先行・四層目錄規範</p>',
        f'  <section id="sec-coll-intro">\n    <h2>館藏定位與閱讀規範</h2>\n    <p>{_html.escape(summary_text)}</p>\n  </section>',
        f'  <section id="sec-books">\n    <h2>已建置書目</h2>\n    <ul>\n{books_html}\n    </ul>\n  </section>',
        '  <section id="sec-coll-back">\n    <h2>總館導覽</h2>\n    <ul>\n      <li><a href="https://library.ahpal.com/index.html">返回圖書館總館首頁</a></li>\n    </ul>\n  </section>',
        '</main>',
    ])

    nav_block = NAV if "NAV" in globals() else '<header><a href="https://library.ahpal.com/">圖書館首頁</a></header>'
    footer_block = FOOTER if "FOOTER" in globals() else '<footer>© 2026 雅寶社區 · 頂客論壇</footer>'

    page_html = (
        '<!doctype html>\n<html lang="zh-Hant">\n<head>\n'
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width,initial-scale=1">\n'
        f'<title>{coll_title} | 雅寶圖書館</title>\n'
        f'<meta name="description" content="{_html.escape(summary_text)}">\n'
        f'<link rel="canonical" href="{canonical_url}">\n'
        f'{_CLASSICAL_STYLE}\n'
        '</head>\n<body>\n'
        f'{nav_block}\n{body_inner}\n{footer_block}\n</body>\n</html>\n'
    )

    if "_inject_adsense_head" in globals():
        page_html = _inject_adsense_head(page_html)

    _validate_classical_page(page_html, summary_text)
    return page_html


def _run_classical_series(slug_filter: str = "", limit: int = 0) -> int:
    data_dir = Path(__file__).resolve().parent.parent / "data" / "classical"
    json_files = sorted(data_dir.glob("*.json"))
    if not json_files:
        raise FileNotFoundError(f"找不到古典館藏資料檔於: {data_dir}")

    all_books = []
    for jf in json_files:
        all_books.append(_json.loads(jf.read_text(encoding="utf-8-sig")))

    written = 0
    for book in all_books:
        chapters = book.get("chapters", [])
        if slug_filter:
            chapters = [c for c in chapters if c.get("slug") == slug_filter]
        if limit and limit > 0:
            chapters = chapters[:limit]
        if not chapters:
            continue

        out_dir = Path(__file__).resolve().parent.parent / "classical" / book.get("book_slug", "lunyu")
        out_dir.mkdir(parents=True, exist_ok=True)
        for chap in chapters:
            out_file = out_dir / f"{chap['slug']}.html"
            html_out = _render_classical_chapter_html(book, chap)
            out_file.write_text(html_out, encoding="utf-8")
            print(f"[CLASSICAL OK] {out_file} ({out_file.stat().st_size} bytes)")
            written += 1

        book_idx_file = out_dir / "index.html"
        book_idx_file.write_text(_render_classical_book_index_html(book), encoding="utf-8")
        print(f"[CLASSICAL BOOK IDX OK] {book_idx_file} ({book_idx_file.stat().st_size} bytes)")

    if written == 0:
        raise ValueError("沒有符合條件的 classical 章節可生成")

    coll_dir = Path(__file__).resolve().parent.parent / "classical"
    coll_dir.mkdir(parents=True, exist_ok=True)
    coll_idx_file = coll_dir / "index.html"
    coll_idx_file.write_text(_render_classical_collection_html(all_books), encoding="utf-8")
    print(f"[CLASSICAL COLL IDX OK] {coll_idx_file} ({coll_idx_file.stat().st_size} bytes)")

    return written


def _maybe_handle_classical_cli() -> bool:
    argv = _sys.argv[1:]
    if "--series" not in argv:
        return False
    idx = argv.index("--series")
    if idx + 1 >= len(argv) or argv[idx + 1] != "classical":
        return False
    slug_val = ""
    limit_val = 0
    if "--slug" in argv:
        s_idx = argv.index("--slug")
        if s_idx + 1 < len(argv):
            slug_val = argv[s_idx + 1]
    if "--limit" in argv:
        l_idx = argv.index("--limit")
        if l_idx + 1 < len(argv):
            limit_val = int(argv[l_idx + 1])
    _run_classical_series(slug_filter=slug_val, limit=limit_val)
    return True

# === CLASSICAL_LIGHTHOUSE_END ===

def main():
    if _maybe_handle_classical_cli():
        return
    ap = argparse.ArgumentParser()
    ap.add_argument("--series", default=None)
    ap.add_argument("--slug", default=None)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    data = load_topics()
    client = APIClient()
    generated = 0
    ok = 0
    fail = 0

    for series_key, series in data["series"].items():
        if args.series and series_key != args.series:
            continue
        topics = series["topics"]
        for i, topic in enumerate(topics):
            if args.slug and topic["slug"] != args.slug:
                continue
            out_path = PROJECT_ROOT / series_key / f"{topic['slug']}.html"
            will_call = args.force or not is_valid_existing(out_path)
            if args.limit and will_call and generated >= args.limit:
                continue
            if will_call:
                generated += 1
            prev_t = topics[i - 1] if i > 0 else None
            next_t = topics[i + 1] if i + 1 < len(topics) else None
            if build_one(client, series_key, series, topic, args.force, prev_t, next_t):
                ok += 1
            else:
                fail += 1
            if will_call:
                time.sleep(2)
        update_series_index(series_key, series)

    update_root_index(data)
    logger.info(f"完成：通過 {ok}，失敗 {fail}，本次實際呼叫 API 生成 {generated} 篇")
    if fail > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()


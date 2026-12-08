# -*- coding: utf-8 -*-
import html
import re
import shutil
from pathlib import Path

ROOT = Path(r"C:\Users\User\ahpal-library")
STRATEGY_DIR = ROOT / "strategy"
INDEX_PATH = STRATEGY_DIR / "index.html"

META_MAP = {
    "ahpal-library-recipes-handover-ai-v1-20261208-214007.html": (
        "雅寶圖書館食譜體系 AI 交接手冊 v1",
        "聚焦家常快手與電鍋食譜資料層、單篇 HTML 結構、索引增量補入、12 秒短影音批次提示詞、影片 ID 回填與十條可驗收 AI 交接硬規則。",
        "handover",
    ),
    "lobster-chief-engineer-ai-handover-recipes-20261208-213252.html": (
        "龍蝦總工程師 AI 交接與新進工程師手冊（食譜實戰版）",
        "面向會員、新進工程師與接棒 AI 的雅寶圖書館食譜專篇交接手冊，整理目錄分工、工作流程與 SEO/GSC 檢核要點。",
        "handover",
    ),
    "lesson-1.html": (
        "第 1 課：靜態站架構選型——Cloudflare Pages、自架 VPS 與傳統主機的成本與極限",
        "網站越做越大，不知道該繼續留在免費託管還是搬回自架主機，怕選錯架構中途被迫大搬家。",
        "lesson",
    ),
    "lesson-2.html": (
        "第 2 課：GSC 收錄與 AdSense 體檢——為什麼文章發了卻不收錄、審核一直卡關",
        "每天產出大量頁面，但 Google Search Console 顯示「已檢索 - 目前未建立索引」，AdSense 審核也過不了。",
        "lesson",
    ),
    "lesson-3.html": (
        "第 3 課：內容護城河——從自動聚合到深度原創，怎麼做出讀者願意收藏的知識庫",
        "只靠單一來源改寫的文章同質性太高，讀者看一眼就關掉，搜尋排名也撐不久。",
        "lesson",
    ),
    "lesson-4.html": (
        "第 4 課：多子站矩陣分工——主站、工具箱、百科、圖書館與論壇的協同作戰",
        "所有功能與文章全塞在主站，導致目錄混亂、部署變慢、單一專案額度見底。",
        "lesson",
    ),
    "station-governance-full-stack-longform.html": (
        "從單頁到站群：獨立站長的治理全棧方法論——防呆、冷卻、排程、減法與長期信任",
        "防呆三層結構、額度冷卻、排程自洽、分類誠實、短影音導流閉環、多子站分工、減法紀律與 GSC/AdSense 長期資產觀。",
        "governance",
    ),
    "today-reflection-boundaries-discipline-100.html": (
        "從防呆快照、額度冷卻到減法紀律：今天實戰後的萬字站長感想",
        "記錄今天在靜態站防呆備份、短影音額度冷卻與排程修正、食譜與短影音導流，以及知識庫邊界、GSC 與 AdSense 治理的深度感想。",
        "governance",
    ),
    "ai-pipeline-discipline-gsc-adsense-100.html": (
        "AI 產線的放棄紀律：從 17 次減法看 GSC 與 AdSense 真正的 100 分",
        "從 17 次減法看 GSC 與 AdSense 真正的 100 分，說明為什麼「放棄」比「硬撐」更難。",
        "governance",
    ),
    "sovereign-knowledge-architecture-seo-adsense-100.html": (
        "主權知識架構：SEO 與 AdSense 的 100 分設計",
        "從知識架構、內容主權、SEO 與 AdSense 的整合設計，拆解長期資產的建構方法。",
        "governance",
    ),
    "youtube-channel-strategy-full-report-20261208-063015.html": (
        "Paul Kobe 頻道全量數據解讀與未來 90 天治理計劃",
        "以頻道完整數據與報告為基礎，拆解流量結構、續看率、縮圖點閱與播放清單缺口，提出未來 90 天治理計劃。",
        "youtube",
    ),
    "youtube-analytics-comprehensive-report-20261207-222308.html": (
        "YouTube 數據分析完整報告（2026-12-07）",
        "整合頻道近期觀看、互動、訂閱與觀眾輪廓，提供完整的數據解讀與優化建議。",
        "youtube",
    ),
    "shorts-library-adsense-seo-gsc-loop.html": (
        "Shorts、圖書館、AdSense、SEO 與 GSC 的閉環設計",
        "從 Shorts 導流到圖書館、從圖書館導流到 AdSense、從 AdSense 回饋到 SEO 與 GSC 的完整閉環。",
        "youtube",
    ),
    "GEMINI-shorts-library-adsense-seo-gsc-loop.html": (
        "Gemini 版：Shorts 與圖書館的 AdSense、SEO、GSC 閉環",
        "Gemini 觀點的 Shorts 導流閉環設計，與 Meta 版各自獨立、互不覆蓋。",
        "youtube",
    ),
    "Strategy-Meta-Shorts-Library-Adsense-Seo-Gsc.html": (
        "Meta 版：Shorts、圖書館、AdSense、SEO 與 GSC 策略",
        "Meta 觀點的 Shorts 導流與圖書館策略，與 Gemini 版各自獨立、互不覆蓋。",
        "youtube",
    ),
    "human-ai-resonance-and-member-sovereignty.html": (
        "人機共振與會員主權",
        "從人機協作、會員主權與內容治理的角度，拆解長期社群的經營方法。",
        "misc",
    ),
    "雅寶圖書館策略專文：食譜精選、YT 探針同步與新聞守門｜四方 100 分.html": (
        "雅寶圖書館策略專文：食譜精選、YT 探針同步與新聞守門｜四方 100 分",
        "從食譜精選、YouTube 探針同步到新聞守門，拆解四方 100 分的實戰策略。",
        "misc",
    ),
}


def extract_title_and_desc(html_path: Path):
    raw = html_path.read_text(encoding="utf-8", errors="replace")
    m_title = re.search(r"<title>(.*?)</title>", raw, re.IGNORECASE | re.DOTALL)
    title = html.unescape(m_title.group(1)).strip() if m_title else html_path.stem
    title = re.sub(r"\s*\|\s*雅寶圖書館.*$", "", title).strip()

    m_desc = re.search(
        r'<meta\s+name=["\']description["\']\s+content=["\'](.*?)["\']',
        raw,
        re.IGNORECASE | re.DOTALL,
    )
    desc = html.unescape(m_desc.group(1)).strip() if m_desc else f"雅寶圖書館策略專文：{title}"
    return title, desc


def classify_file(filename: str, title: str):
    if filename in META_MAP:
        _, _, cat = META_MAP[filename]
        return cat
    low_name = filename.lower()
    if "handover" in low_name or "交接" in title:
        return "handover"
    if low_name.startswith("lesson-"):
        return "lesson"
    if "youtube" in low_name or "shorts" in low_name:
        return "youtube"
    if any(k in low_name for k in ["governance", "reflection", "pipeline", "sovereign"]):
        return "governance"
    return "misc"


def render_handover_card(filename: str, title: str, desc: str):
    href = "./" + html.escape(filename, quote=True)
    return f"""<div class="card handover">
<div class="handover-badge">🤝 專屬交接卡片 · AI 與工程師必讀</div>
<h3><a href="{href}">{html.escape(title)}</a></h3>
<p>{html.escape(desc)}</p>
<p class="status-ok">📌 交接專檔（<code>{html.escape(filename)}</code>）· <a href="{href}">開啟交接手冊 →</a></p>
</div>"""


def render_normal_card(filename: str, title: str, desc: str):
    href = "./" + html.escape(filename, quote=True)
    return f"""<div class="card done">
<h3><a href="{href}">{html.escape(title)}</a></h3>
<p>{html.escape(desc)}</p>
<p class="status-ok">✅ 已上線 · <a href="{href}">閱讀完整長文 →</a></p>
</div>"""


def main():
    if not STRATEGY_DIR.exists():
        raise FileNotFoundError(f"找不到目錄：{STRATEGY_DIR}")

    html_files = sorted(
        [p for p in STRATEGY_DIR.iterdir() if p.is_file() and p.suffix.lower() == ".html" and p.name != "index.html"],
        key=lambda p: p.name.lower(),
    )

    groups = {"handover": [], "lesson": [], "governance": [], "youtube": [], "misc": []}
    for p in html_files:
        if p.name in META_MAP:
            title, desc, cat = META_MAP[p.name]
        else:
            title, desc = extract_title_and_desc(p)
            cat = classify_file(p.name, title)
        groups[cat].append((p.name, title, desc))

    # 交接卡片依檔名逆序排列，最新時間戳排最前面
    groups["handover"].sort(key=lambda x: x[0], reverse=True)
    # 課程依 lesson-1..4 順序
    groups["lesson"].sort(key=lambda x: x[0])

    handover_html = "\n".join(render_handover_card(n, t, d) for n, t, d in groups["handover"])
    lesson_html = "\n".join(render_normal_card(n, t, d) for n, t, d in groups["lesson"])
    governance_html = "\n".join(render_normal_card(n, t, d) for n, t, d in groups["governance"])
    youtube_html = "\n".join(render_normal_card(n, t, d) for n, t, d in groups["youtube"])
    misc_html = "\n".join(render_normal_card(n, t, d) for n, t, d in groups["misc"])

    total_count = sum(len(v) for v in groups.values())

    if INDEX_PATH.exists():
        bak_path = STRATEGY_DIR / "index.html.bak-all-sync"
        shutil.copy2(INDEX_PATH, bak_path)

    full_html = f"""<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>站長策略與 AI 交接中心 | 雅寶圖書館</title>
<meta name="description" content="雅寶圖書館站長策略與 AI 交接中心：完整收錄策略課程、站群治理方法論、YouTube 數據與短影音閉環、專文以及 AI 與工程師專屬交接手冊卡片。">
<link rel="canonical" href="https://library.ahpal.com/strategy/">
<style>
body{{font-family:system-ui,"Microsoft JhengHei","PingFang TC",sans-serif;margin:0;line-height:1.8;color:#1f2937;background:#fff}}
header{{background:#005A9C;padding:14px 20px}}
header a{{color:#fff;text-decoration:none;margin-right:18px;font-weight:600}}
.crumb{{max-width:880px;margin:0 auto;padding:16px 20px 0;font-size:14px}}
.crumb a{{color:#005A9C}}
.wrap{{max-width:880px;margin:0 auto;padding:10px 20px 40px}}
h1{{font-size:30px;margin-bottom:8px}}
h2.section-title{{font-size:22px;color:#0f3d5e;margin:32px 0 12px;padding-left:12px;border-left:5px solid #FF8A00}}
h2.section-title.handover-title{{color:#7c2d12;border-left-color:#d97706}}
.card{{border:1px solid #e5e7eb;border-radius:12px;padding:18px 20px;margin:16px 0}}
.card.done{{border-left:5px solid #22C55E}}
.card.handover{{border:2px solid #f59e0b;border-left:7px solid #d97706;background:linear-gradient(180deg,#fffbeb 0%,#ffffff 100%);box-shadow:0 2px 8px rgba(217,119,6,0.08)}}
.handover-badge{{display:inline-block;background:#fef3c7;color:#92400e;border:1px solid #f59e0b;padding:2px 10px;border-radius:999px;font-size:12px;font-weight:700;margin-bottom:8px}}
.card h3{{margin:0 0 8px;font-size:18px}}
.card h3 a{{color:#005A9C;text-decoration:none}}
.card.handover h3 a{{color:#9a3412}}
.card p{{margin:0 0 6px}}
.status-ok{{color:#15803d;font-weight:600;margin-bottom:0}}
.card.handover .status-ok{{color:#b45309}}
code{{background:#f1f5f9;padding:1px 6px;border-radius:4px;font-size:13px}}
a{{color:#005A9C}}
footer{{border-top:1px solid #e5e7eb;padding:18px 20px;text-align:center;font-size:14px;color:#64748b}}
</style>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-8637791667872348" crossorigin="anonymous"></script>
</head>
<body>
<header>
<a href="https://www.ahpal.com/">雅寶首頁</a><a href="https://tools.ahpal.com/">工具箱</a><a href="https://wiki.ahpal.com/">百科</a><a href="https://library.ahpal.com/">圖書館</a><a href="https://bbs2.ahpal.com/">論壇</a>
</header>
<div class="crumb"><a href="../">圖書館首頁</a> &gt; 站長策略</div>
<main class="wrap">
<h1>📙 站長策略與 AI 交接中心</h1>
<p>主站、工具箱、百科與圖書館怎麼分工，怎麼穩定通過 AdSense 與 GSC 收錄。本頁完整收錄 <code>strategy</code> 目錄全部 <strong>{total_count}</strong> 篇 HTML 文章與專屬交接手冊卡片。</p>

<h2 class="section-title handover-title" id="sec-handover-cards">🤝 專屬交接卡片區（AI 與新進工程師必讀）</h2>
{handover_html}

<h2 class="section-title">📘 站長策略課程</h2>
{lesson_html}

<h2 class="section-title">🏛 站群治理與方法論</h2>
{governance_html}

<h2 class="section-title">📺 YouTube 數據與短影音策略</h2>
{youtube_html}

<h2 class="section-title">📚 其他專文</h2>
{misc_html}

</main>
<footer>
<a href="https://www.ahpal.com/">雅寶首頁</a><a href="https://tools.ahpal.com/">工具箱</a><a href="https://wiki.ahpal.com/">百科</a><a href="https://library.ahpal.com/">圖書館</a><a href="https://bbs2.ahpal.com/">論壇</a>
<p style="margin-top:10px;">雅寶圖書館 · library.ahpal.com · 深度原創教學</p>
</footer>
</body>
</html>
"""

    INDEX_PATH.write_text(full_html, encoding="utf-8")
    print(f"[OK] strategy/index.html 已完整同步，共收錄 {total_count} 篇 HTML 文章（交接卡 {len(groups['handover'])} 張）。")


if __name__ == "__main__":
    main()
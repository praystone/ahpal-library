# -*- coding: utf-8 -*-
import html
import json
import re
from pathlib import Path

SITE_BASE = "https://library.ahpal.com"
ADSENSE_PUB = "ca-pub-8637791667872348"

COMMON_CSS = """body{margin:0;background:#f8fafc;color:#1f2937;font-family:"Microsoft JhengHei","Noto Sans TC",sans-serif;line-height:1.85}
header{background:#0f3d5e;padding:12px 20px;display:flex;flex-wrap:wrap;gap:16px;align-items:center}
header a{color:#f8fafc;text-decoration:none;font-size:0.95rem;font-weight:600;padding:2px 6px;border-radius:4px}
header a:hover{background:rgba(255,255,255,0.14)}
.lib-main{max-width:900px;margin:24px auto 48px;padding:0 20px}
.lib-breadcrumb{background:#eef2f6;border:1px solid #d8e1ea;border-radius:8px;padding:8px 14px;font-size:0.9rem;color:#334155;margin-bottom:18px}
.lib-breadcrumb a{color:#0f3d5e;text-decoration:none;font-weight:600}
.lib-breadcrumb a:hover{text-decoration:underline}
h1{margin:0 0 10px;font-size:1.85rem;line-height:1.35;color:#0f3d5e}
.lib-meta{margin:0 0 18px;color:#475569;font-size:0.94rem}
.badge-bar{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 16px}
.badge{background:#e0f2fe;color:#0369a1;border:1px solid #bae6fd;padding:3px 10px;border-radius:999px;font-size:0.86rem;font-weight:600}
section{background:#ffffff;border:1px solid #e2e8f0;border-left:4px solid #0f3d5e;border-radius:10px;padding:18px 22px;margin:18px 0;box-shadow:0 1px 3px rgba(15,23,42,0.04)}
section h2{margin:0 0 12px;font-size:1.25rem;color:#0f3d5e;border-bottom:1px solid #f1f5f9;padding-bottom:6px}
table{width:100%;border-collapse:collapse;margin:10px 0;font-size:0.95rem}
th,td{border:1px solid #cbd5e1;padding:10px 12px;text-align:left;vertical-align:top}
th{background:#f1f5f9;color:#0f3d5e}
ol.step-list{padding-left:22px;margin:8px 0}
ol.step-list li{margin:10px 0}
.video-box{position:relative;padding-bottom:56.25%;height:0;overflow:hidden;border-radius:8px;background:#0f172a;margin:10px 0}
.video-box iframe{position:absolute;top:0;left:0;width:100%;height:100%;border:0}
.callout{background:#fffbeb;border-left:4px solid #d97706;padding:12px 14px;border-radius:6px;color:#78350f;margin:12px 0}
.callout a{color:#92400e;font-weight:700}
.nav-next{display:flex;justify-content:space-between;flex-wrap:wrap;gap:12px;margin:16px 0;padding:12px 14px;background:#f1f5f9;border-radius:8px;border:1px solid #cbd5e1}
.nav-next a{color:#0f3d5e;font-weight:600;text-decoration:none}
footer{background:#f1f5f9;border-top:1px solid #cbd5e1;padding:20px;text-align:center;color:#475569;font-size:0.9rem}
footer a{color:#0f3d5e;text-decoration:none;margin:0 10px;font-weight:600}"""

TOP_NAV = '<a href="https://www.ahpal.com/">雅寶首頁</a><a href="https://tools.ahpal.com/">工具箱</a><a href="https://wiki.ahpal.com/">百科</a><a href="https://library.ahpal.com/">圖書館</a><a href="https://bbs2.ahpal.com/">論壇</a>'

def render_recipe_page(book: dict, rec: dict) -> str:
    dish = html.escape(rec["dish_name"])
    series_title = html.escape(book["series_title"])
    summary = html.escape(rec["summary"])
    canonical = html.escape(rec["canonical_path"])
    category = html.escape(rec["category"])
    appliance = html.escape(rec["appliance"])
    servings = html.escape(rec["servings"])
    prep_m = int(rec["prep_minutes"])
    cook_m = int(rec["cook_minutes"])

    yt_raw = rec.get("youtube_id")
    yt_id = str(yt_raw).strip() if yt_raw is not None else ""
    video_sec_html = ""
    video_ld_html = ""
    if yt_id:
        yt_esc = html.escape(yt_id)
        video_sec_html = (
            f'  <section id="sec-video">\n'
            f'    <h2>影音實作示範</h2>\n'
            f'    <div class="video-box">\n'
            f'      <iframe src="https://www.youtube-nocookie.com/embed/{yt_esc}" title="{dish} 影音示範" '
            f'allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe>\n'
            f'    </div>\n'
            f'    <p style="margin:8px 0 0;font-size:0.92rem;color:#475569;">'
            f'若播放器未顯示，可直接前往 <a href="https://www.youtube.com/watch?v={yt_esc}" target="_blank" rel="noopener">YouTube 觀看完整影片</a>。</p>\n'
            f'  </section>\n'
        )
        ld_obj = {
            "@context": "https://schema.org",
            "@type": "VideoObject",
            "name": f"{rec['dish_name']}｜{book['series_title']}",
            "description": rec["summary"],
            "embedUrl": f"https://www.youtube-nocookie.com/embed/{yt_id}",
            "contentUrl": f"https://www.youtube.com/watch?v={yt_id}",
            "url": rec["canonical_path"],
        }
        video_ld_html = (
            '<script type="application/ld+json">\n'
            + json.dumps(ld_obj, ensure_ascii=False, indent=2)
            + "\n</script>\n"
        )

    ing_rows = [
        f"        <tr><td><strong>{html.escape(x['item'])}</strong></td>"
        f"<td>{html.escape(x['amount'])}</td>"
        f"<td>{html.escape(x['note'])}</td></tr>"
        for x in rec["ingredients"]
    ]
    ing_tbody = "\n".join(ing_rows)
    step_items = "\n".join(f"      <li>{html.escape(s)}</li>" for s in rec["steps"])
    tip_items = "\n".join(f"      <li>{html.escape(t)}</li>" for t in rec["pro_tips"])

    cta = rec.get("tool_cta") or {}
    cta_html = (
        f'    <div class="callout">實用工具連動：'
        f'<a href="{html.escape(cta["url"])}">{html.escape(cta["label"])} →</a></div>'
        if cta.get("url") and cta.get("label") else ""
    )

    prev_r = rec.get("prev_recipe")
    next_r = rec.get("next_recipe")
    prev_link = (
        f'<a href="{html.escape(prev_r["url"])}">← 上一道：{html.escape(prev_r["title"])}</a>'
        if prev_r else f'<a href="{SITE_BASE}/recipes/index.html">← 返回食譜書目錄</a>'
    )
    next_link = (
        f'<a href="{html.escape(next_r["url"])}">下一道：{html.escape(next_r["title"])} →</a>'
        if next_r else f'<a href="{SITE_BASE}/recipes/index.html">返回食譜書目錄 →</a>'
    )

    return f"""<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{dish}｜{series_title} | 雅寶圖書館</title>
<meta name="description" content="{summary}">
<link rel="canonical" href="{canonical}">
<style>
{COMMON_CSS}
</style>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={ADSENSE_PUB}"
     crossorigin="anonymous"></script>
{video_ld_html}</head>
<body>
<header>
{TOP_NAV}
</header>
<main class="lib-main">
  <nav class="lib-breadcrumb" aria-label="導覽路徑"><a href="{SITE_BASE}/index.html">總館首頁</a> / <a href="{SITE_BASE}/recipes/index.html">{series_title}</a> / <span>{dish}</span></nav>
  <h1>{dish}</h1>
  <p class="lib-meta">{series_title}・{category}｜適用器具：{appliance}</p>
  <div class="badge-bar">
    <span class="badge">基準份量：{servings}</span>
    <span class="badge">備料時間：約 {prep_m} 分鐘</span>
    <span class="badge">烹調時間：約 {cook_m} 分鐘</span>
    <span class="badge">器具：{appliance}</span>
  </div>

  <section id="sec-intro">
    <h2>料理特色與風味重點</h2>
    <p>{summary}</p>
  </section>

{video_sec_html}  <section id="sec-ingredients">
    <h2>精準食材與調味比例表（{servings}）</h2>
    <table>
      <thead>
        <tr>
          <th>食材／調味料</th>
          <th>基準用量</th>
          <th>備料與採買重點</th>
        </tr>
      </thead>
      <tbody>
{ing_tbody}
      </tbody>
    </table>
{cta_html}
  </section>

  <section id="sec-steps">
    <h2>分步烹調與火候時間軸</h2>
    <ol class="step-list">
{step_items}
    </ol>
  </section>

  <section id="sec-tips">
    <h2>關鍵秘訣與失敗救援</h2>
    <ul>
{tip_items}
    </ul>
  </section>

  <section id="sec-nav">
    <h2>延伸閱讀與食譜導覽</h2>
    <ul>
      <li><a href="{SITE_BASE}/recipes/index.html">《{series_title}》完整目錄</a></li>
      <li><a href="https://tools.ahpal.com/">雅寶工具箱・廚房份量與單位換算工具</a></li>
      <li><a href="{SITE_BASE}/index.html">雅寶圖書館總館首頁</a></li>
    </ul>
    <div class="nav-next">
      {prev_link}
      {next_link}
    </div>
  </section>
</main>
<footer>
{TOP_NAV}
<p style="margin-top:10px;">雅寶圖書館 · library.ahpal.com · 深度原創教學與實用生活知識庫</p>
</footer>
</body>
</html>
"""

def render_index_page(book: dict) -> str:
    series_title = html.escape(book["series_title"])
    subtitle = html.escape(book["subtitle"])
    description = html.escape(book["description"])
    recipes = book["recipes"]
    rows = [
        f"        <tr><td><a href=\"{html.escape(r['canonical_path'])}\"><strong>{html.escape(r['dish_name'])}</strong></a></td>"
        f"<td>{html.escape(r['category'])}</td>"
        f"<td>{html.escape(r['appliance'])}</td>"
        f"<td>備料 {int(r['prep_minutes'])} 分＋烹調 {int(r['cook_minutes'])} 分</td></tr>"
        for r in recipes
    ]
    tbody = "\n".join(rows)
    return f"""<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{series_title}｜零油煙電鍋與十分鐘家常快炒 | 雅寶圖書館</title>
<meta name="description" content="{description}">
<link rel="canonical" href="{SITE_BASE}/recipes/index.html">
<style>
{COMMON_CSS}
</style>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={ADSENSE_PUB}"
     crossorigin="anonymous"></script>
</head>
<body>
<header>
{TOP_NAV}
</header>
<main class="lib-main">
  <nav class="lib-breadcrumb" aria-label="導覽路徑"><a href="{SITE_BASE}/index.html">總館首頁</a> / <span>{series_title}</span></nav>
  <h1>{series_title}</h1>
  <p class="lib-meta">{subtitle}</p>
  <section>
    <h2>編排原則與使用方式</h2>
    <p>{description}</p>
    <p>本系列每道料理皆統一標明基準份量、備料與烹調分鐘數、精準調味比例以及常見失敗救援方案，並可直接搭配<a href="https://tools.ahpal.com/">雅寶工具箱</a>進行人數份量等比例換算。</p>
  </section>
  <section>
    <h2>目前已收錄食譜目錄（共 {len(recipes)} 道）</h2>
    <table>
      <thead>
        <tr>
          <th>料理名稱</th>
          <th>分類</th>
          <th>主要器具</th>
          <th>預估耗時</th>
        </tr>
      </thead>
      <tbody>
{tbody}
      </tbody>
    </table>
  </section>
  <section>
    <h2>全館導覽</h2>
    <ul>
      <li><a href="{SITE_BASE}/index.html">返回雅寶圖書館總館首頁</a></li>
      <li><a href="{SITE_BASE}/classical/index.html">前往古典文學・公版典籍館藏</a></li>
      <li><a href="{SITE_BASE}/strategy/index.html">前往站長策略・靜態站維運實務</a></li>
    </ul>
  </section>
</main>
<footer>
{TOP_NAV}
<p style="margin-top:10px;">雅寶圖書館 · library.ahpal.com · 深度原創教學與實用生活知識庫</p>
</footer>
</body>
</html>
"""

def build_recipes(lib_root: Path = Path(r"C:\Users\User\ahpal-library")) -> None:
    json_path = lib_root / "data" / "recipes" / "home_cooking.json"
    out_dir = lib_root / "recipes"
    out_dir.mkdir(parents=True, exist_ok=True)
    root_idx_path = lib_root / "index.html"
    book = json.loads(json_path.read_text(encoding="utf-8"))
    recipes = book.get("recipes", [])

    for rec in recipes:
        out_file = out_dir / f"{rec['slug']}.html"
        content = render_recipe_page(book, rec).strip() + "\n"
        out_file.write_text(content, encoding="utf-8")
        print(f"[RECIPE OK] {out_file.name} ({out_file.stat().st_size} bytes)")

    idx_file = out_dir / "index.html"
    idx_file.write_text(render_index_page(book).strip() + "\n", encoding="utf-8")
    print(f"[RECIPE IDX OK] index.html ({idx_file.stat().st_size} bytes)")

    if root_idx_path.exists():
        root_html = root_idx_path.read_text(encoding="utf-8")
        root_html = re.sub(
            r"家常食譜 · 電鍋與快手料理（已上線\s*\d+\s*道）",
            f"家常食譜 · 電鍋與快手料理（已上線 {len(recipes)} 道）",
            root_html,
        )
        root_idx_path.write_text(root_html, encoding="utf-8")
        print(f"[INDEX] 總館首頁計數同步為 {len(recipes)} 道")

if __name__ == "__main__":
    build_recipes()
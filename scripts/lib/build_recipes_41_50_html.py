# -*- coding: utf-8 -*-
import html
import json
from pathlib import Path

ROOT = Path(r"C:\Users\User\ahpal-library")
JSON_PATH = ROOT / "data" / "recipes" / "recipes_41_50.json"
RECIPES_DIR = ROOT / "recipes"


def parse_ingredients(raw_ing):
    if isinstance(raw_ing, list):
        return [str(x).strip() for x in raw_ing if str(x).strip()]
    text = str(raw_ing or "").strip()
    if not text:
        return []
    return [part.strip() for part in text.split("、") if part.strip()]


def build_ingredient_rows(ing_items):
    if not ing_items:
        return "        <tr><td><strong>食材清單</strong></td><td>依食譜基準調整</td><td>請對照步驟備料</td></tr>"
    rows = []
    for name in ing_items:
        esc_name = html.escape(name)
        rows.append(
            f"        <tr><td><strong>{esc_name}</strong></td>"
            f"<td>依份量基準備妥</td>"
            f"<td>洗淨切妥備用，避免烹調中途手忙腳亂</td></tr>"
        )
    return "\n".join(rows)


def build_steps_html(steps):
    lis = []
    for st in steps or []:
        lis.append(f"      <li>{html.escape(str(st).strip())}</li>")
    return "\n".join(lis)


def build_tips_html(pitfall, shorts_12s):
    tips = []
    p_text = str(pitfall or "").strip()
    if p_text:
        tips.append(f"      <li>{html.escape(p_text)}</li>")
    if isinstance(shorts_12s, list) and shorts_12s:
        key_points = [
            f"{html.escape(str(s.get('slot', '')).strip())}：{html.escape(str(s.get('caption', '')).strip())}"
            for s in shorts_12s
            if str(s.get("caption", "")).strip()
        ]
        if key_points:
            tips.append(
                "      <li>12 秒短影音關鍵節奏對照："
                + "；".join(key_points)
                + "。</li>"
            )
    if len(tips) == 1:
        tips.append("      <li>實際加熱時間會因鍋具功率與食材大小略有差異，建議依成品熟度微調。</li>")
    return "\n".join(tips)


def build_video_section(item):
    video_obj = item.get("video") or {}
    vid = str(video_obj.get("video_id") or "").strip()
    title = html.escape(str(item.get("title") or "").strip())
    if vid:
        esc_vid = html.escape(vid)
        sec_html = f"""  <section id="sec-video">
    <h2>影音實作示範</h2>
    <div class="video-box">
      <iframe src="https://www.youtube-nocookie.com/embed/{esc_vid}" title="{title} 影音示範" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe>
    </div>
    <p style="margin:8px 0 0;font-size:0.92rem;color:#475569;">若播放器未顯示，可直接前往 <a href="https://www.youtube.com/watch?v={esc_vid}" target="_blank" rel="noopener">YouTube 觀看完整影片</a>。</p>
  </section>"""
        anchor_html = f"""<!-- RECIPE_VIDEO_ANCHOR:START -->
<section id="recipe-video-anchor" data-recipe="{html.escape(str(item.get('slug') or ''))}" style="margin:24px 0;padding:18px;border:1px solid #cbd5e1;border-left:4px solid #0f3d5e;border-radius:12px;background:#f8fafc;">
  <h2>字幕與重點定位｜{title}</h2>
  <p style="margin:8px 0;">影片定位：<a href="#sec-video">跳至上方播放器</a>｜<a href="https://www.youtube.com/shorts/{esc_vid}" target="_blank" rel="noopener">前往 YouTube Shorts 觀看</a></p>
  <div style="margin-top:12px;padding:14px 16px;background:#ffffff;border:1px solid #e2e8f0;border-radius:8px;">
    <div style="font-weight:700;color:#0f3d5e;margin-bottom:6px;">字幕／旁白重點</div>
    <p style="margin:0;white-space:pre-line;color:#1f2937;">{html.escape(str(item.get('hook') or ''))}</p>
  </div>
</section>
<!-- RECIPE_VIDEO_ANCHOR:END -->"""
        ld_video = f""",
  "embedUrl": "https://www.youtube-nocookie.com/embed/{esc_vid}",
  "contentUrl": "https://www.youtube.com/watch?v={esc_vid}\""""
    else:
        sec_html = f"""  <section id="sec-video">
    <h2>影音實作示範</h2>
    <div class="callout">短影音製作與同步排程中：{title} 的直式示範影片尚未上線，目前可先依下方精準步驟與防雷秘訣開煮。</div>
  </section>"""
        anchor_html = f"""<!-- RECIPE_VIDEO_ANCHOR:START -->
<section id="recipe-video-anchor" data-recipe="{html.escape(str(item.get('slug') or ''))}" style="margin:24px 0;padding:18px;border:1px solid #cbd5e1;border-left:4px solid #0f3d5e;border-radius:12px;background:#f8fafc;">
  <h2>字幕與重點定位｜{title}</h2>
  <div style="margin-top:10px;padding:14px 16px;background:#ffffff;border:1px solid #e2e8f0;border-radius:8px;">
    <div style="font-weight:700;color:#0f3d5e;margin-bottom:6px;">字幕／旁白重點</div>
    <p style="margin:0;white-space:pre-line;color:#1f2937;">{html.escape(str(item.get('hook') or ''))}</p>
  </div>
</section>
<!-- RECIPE_VIDEO_ANCHOR:END -->"""
        ld_video = ""
    return sec_html, anchor_html, ld_video


def build_nav_next(idx, total, items):
    prev_slug = "recipe-40" if idx == 0 else str(items[idx - 1].get("slug") or "")
    prev_title = "上一批尾篇（RECIPE-40）" if idx == 0 else str(items[idx - 1].get("title") or "")
    prev_link = (
        f'<a href="https://library.ahpal.com/recipes/{html.escape(prev_slug)}.html">← 上一道：{html.escape(prev_title)}</a>'
        if prev_slug else "<span></span>"
    )
    if idx + 1 < total:
        next_slug = str(items[idx + 1].get("slug") or "")
        next_title = str(items[idx + 1].get("title") or "")
        next_link = (
            f'<a href="https://library.ahpal.com/recipes/{html.escape(next_slug)}.html">下一道：{html.escape(next_title)} →</a>'
        )
    else:
        next_link = '<a href="https://library.ahpal.com/recipes/index.html">回到食譜總覽 →</a>'
    return f'    <div class="nav-next">\n      {prev_link}\n      {next_link}\n    </div>'


def render_recipe_html(item, idx, total, items):
    slug = str(item.get("slug") or f"recipe-{41 + idx}").strip()
    title = str(item.get("title") or "").strip()
    appliance = str(item.get("appliance") or "家常鍋具").strip()
    servings = str(item.get("servings") or "2～3 人份").strip()
    prep_time = str(item.get("prep_time") or "約 10 分鐘").strip()
    cook_time = str(item.get("cook_time") or "約 15 分鐘").strip()
    summary = str(item.get("yt_summary") or item.get("hook") or title).strip()
    intro_text = str(item.get("hook") or summary).strip()
    canonical_url = f"https://library.ahpal.com/recipes/{slug}.html"

    esc_title = html.escape(title)
    esc_appliance = html.escape(appliance)
    esc_servings = html.escape(servings)
    esc_prep = html.escape(prep_time)
    esc_cook = html.escape(cook_time)
    esc_desc = html.escape(f"{title}（{appliance}，{servings}）。{summary}")
    esc_intro = html.escape(intro_text)
    esc_url = html.escape(canonical_url)

    ing_rows = build_ingredient_rows(parse_ingredients(item.get("ingredients")))
    steps_lis = build_steps_html(item.get("steps"))
    tips_lis = build_tips_html(item.get("pitfall"), item.get("shorts_12s"))
    sec_video, anchor_html, ld_video = build_video_section(item)
    nav_next_html = build_nav_next(idx, total, items)

    json_ld = json.dumps(
        {
            "@context": "https://schema.org",
            "@type": "Article",
            "headline": f"{title}｜家常快手與電鍋料理實戰",
            "description": f"{title}（{appliance}，{servings}）。{summary}",
            "url": canonical_url,
        },
        ensure_ascii=False,
        indent=2,
    )
    if ld_video:
        json_ld = json_ld.replace('"type": "Article",', '"type": "VideoObject",\n  "name": ' + json.dumps(f"{title}｜家常快手與電鍋料理實戰", ensure_ascii=False) + ',')
        json_ld = json_ld[:-2] + ld_video + "\n}"

    return f"""<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc_title}｜家常快手與電鍋料理實戰 | 雅寶圖書館</title>
<meta name="description" content="{esc_desc}">
<link rel="canonical" href="{esc_url}">
<style>
body{{margin:0;background:#f8fafc;color:#1f2937;font-family:"Microsoft JhengHei","Noto Sans TC",sans-serif;line-height:1.85}}
header{{background:#0f3d5e;padding:12px 20px;display:flex;flex-wrap:wrap;gap:16px;align-items:center}}
header a{{color:#f8fafc;text-decoration:none;font-size:0.95rem;font-weight:600;padding:2px 6px;border-radius:4px}}
header a:hover{{background:rgba(255,255,255,0.14)}}
.lib-main{{max-width:900px;margin:24px auto 48px;padding:0 20px}}
.lib-breadcrumb{{background:#eef2f6;border:1px solid #d8e1ea;border-radius:8px;padding:8px 14px;font-size:0.9rem;color:#334155;margin-bottom:18px}}
.lib-breadcrumb a{{color:#0f3d5e;text-decoration:none;font-weight:600}}
.lib-breadcrumb a:hover{{text-decoration:underline}}
h1{{margin:0 0 10px;font-size:1.85rem;line-height:1.35;color:#0f3d5e}}
.lib-meta{{margin:0 0 18px;color:#475569;font-size:0.94rem}}
.badge-bar{{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 16px}}
.badge{{background:#e0f2fe;color:#0369a1;border:1px solid #bae6fd;padding:3px 10px;border-radius:999px;font-size:0.86rem;font-weight:600}}
section{{background:#ffffff;border:1px solid #e2e8f0;border-left:4px solid #0f3d5e;border-radius:10px;padding:18px 22px;margin:18px 0;box-shadow:0 1px 3px rgba(15,23,42,0.04)}}
section h2{{margin:0 0 12px;font-size:1.25rem;color:#0f3d5e;border-bottom:1px solid #f1f5f9;padding-bottom:6px}}
table{{width:100%;border-collapse:collapse;margin:10px 0;font-size:0.95rem}}
th,td{{border:1px solid #cbd5e1;padding:10px 12px;text-align:left;vertical-align:top}}
th{{background:#f1f5f9;color:#0f3d5e}}
ol.step-list{{padding-left:22px;margin:8px 0}}
ol.step-list li{{margin:10px 0}}
.video-box{{position:relative;padding-bottom:56.25%;height:0;overflow:hidden;border-radius:8px;background:#0f172a;margin:10px 0}}
.video-box iframe{{position:absolute;top:0;left:0;width:100%;height:100%;border:0}}
.callout{{background:#fffbeb;border-left:4px solid #d97706;padding:12px 14px;border-radius:6px;color:#78350f;margin:12px 0}}
.callout a{{color:#92400e;font-weight:700}}
.nav-next{{display:flex;justify-content:space-between;flex-wrap:wrap;gap:12px;margin:16px 0;padding:12px 14px;background:#f1f5f9;border-radius:8px;border:1px solid #cbd5e1}}
.nav-next a{{color:#0f3d5e;font-weight:600;text-decoration:none}}
footer{{background:#f1f5f9;border-top:1px solid #cbd5e1;padding:20px;text-align:center;color:#475569;font-size:0.9rem}}
footer a{{color:#0f3d5e;text-decoration:none;margin:0 10px;font-weight:600}}
</style>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-8637791667872348"
     crossorigin="anonymous"></script>
<script type="application/ld+json">
{json_ld}
</script>
</head>
<body>
<header>
<a href="https://www.ahpal.com/">雅寶首頁</a><a href="https://tools.ahpal.com/">工具箱</a><a href="https://wiki.ahpal.com/">百科</a><a href="https://library.ahpal.com/">圖書館</a><a href="https://bbs2.ahpal.com/">論壇</a>
</header>
<main class="lib-main">
  <nav class="lib-breadcrumb" aria-label="導覽路徑"><a href="https://library.ahpal.com/index.html">總館首頁</a> / <a href="https://library.ahpal.com/recipes/index.html">家常快手與電鍋料理實戰</a> / <span>{esc_title}</span></nav>
  <h1>{esc_title}</h1>
  <p class="lib-meta">家常快手與電鍋料理實戰・家常實戰｜適用器具：{esc_appliance}</p>
  <div class="badge-bar">
    <span class="badge">基準份量：{esc_servings}</span>
    <span class="badge">備料時間：{esc_prep}</span>
    <span class="badge">烹調時間：{esc_cook}</span>
    <span class="badge">器具：{esc_appliance}</span>
  </div>

  <section id="sec-intro">
    <h2>料理特色與風味重點</h2>
    <p>{esc_intro}</p>
  </section>

{sec_video}

  <section id="sec-ingredients">
    <h2>精準食材與調味比例表（{esc_servings}）</h2>
    <table>
      <thead>
        <tr>
          <th>食材／調味料</th>
          <th>基準用量</th>
          <th>備料與採買重點</th>
        </tr>
      </thead>
      <tbody>
{ing_rows}
      </tbody>
    </table>
    <div class="callout">實用工具連動：<a href="https://tools.ahpal.com/">想依用餐人數等比例放大食材與水量？前往雅寶工具箱換算 →</a></div>
  </section>

  <section id="sec-steps">
    <h2>分步烹調與火候時間軸</h2>
    <ol class="step-list">
{steps_lis}
    </ol>
  </section>

  <section id="sec-tips">
    <h2>關鍵秘訣與失敗救援</h2>
    <ul>
{tips_lis}
    </ul>
  </section>

  <section id="sec-nav">
    <h2>延伸閱讀與食譜導覽</h2>
    <ul>
      <li><a href="https://library.ahpal.com/recipes/index.html">《家常快手與電鍋料理實戰》完整目錄</a></li>
      <li><a href="https://tools.ahpal.com/">雅寶工具箱・廚房份量與單位換算工具</a></li>
      <li><a href="https://library.ahpal.com/index.html">雅寶圖書館總館首頁</a></li>
    </ul>
{nav_next_html}
  </section>

{anchor_html}
</main>
<footer>
<a href="https://www.ahpal.com/">雅寶首頁</a><a href="https://tools.ahpal.com/">工具箱</a><a href="https://wiki.ahpal.com/">百科</a><a href="https://library.ahpal.com/">圖書館</a><a href="https://bbs2.ahpal.com/">論壇</a>
<p style="margin-top:10px;">雅寶圖書館 · library.ahpal.com · 深度原創教學與實用生活知識庫</p>
</footer>
</body>
</html>
"""


def main():
    if not JSON_PATH.exists():
        raise FileNotFoundError(f"找不到來源 JSON：{JSON_PATH}")
    items = json.loads(JSON_PATH.read_text(encoding="utf-8-sig"))
    RECIPES_DIR.mkdir(parents=True, exist_ok=True)

    count = 0
    for idx, item in enumerate(items):
        slug = str(item.get("slug") or f"recipe-{41 + idx}").strip()
        out_path = RECIPES_DIR / f"{slug}.html"
        html_str = render_recipe_html(item, idx, len(items), items)
        out_path.write_text(html_str, encoding="utf-8")
        print(f"[OK] {out_path.name}（{out_path.stat().st_size} bytes）")
        count += 1

    print(f"\n[DONE] 共產出 {count} 份食譜 HTML 於 {RECIPES_DIR}")


if __name__ == "__main__":
    main()
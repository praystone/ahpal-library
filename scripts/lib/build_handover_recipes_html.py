# -*- coding: utf-8 -*-
"""
build_handover_recipes_html.py
用途：產出「雅寶圖書館食譜體系 AI 交接手冊」HTML
特性：獨立 .py、UTF-8 無 BOM、七章深度內容、五種 JSON-LD、bytes 防呆
"""
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(r"C:\Users\User\ahpal-library")
OUT_DIR = ROOT / "strategy"
TPE = timezone(timedelta(hours=8))

now = datetime.now(TPE)
stamp = now.strftime("%Y%m%d-%H%M%S")
iso = now.strftime("%Y-%m-%dT%H:%M:%S+08:00")
display = now.strftime("%Y-%m-%d %H:%M")
filename = f"ahpal-library-recipes-handover-ai-v1-{stamp}.html"
canonical = f"https://library.ahpal.com/strategy/{filename}"
out_path = OUT_DIR / filename


def build_jsonld(iso, canonical):
    data = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "TechArticle",
                "headline": "雅寶圖書館食譜體系 AI 交接手冊（v1）",
                "description": "雅寶圖書館家常快手與電鍋食譜體系的資料層、HTML 層、索引層、影音層與 SEO 交接規範。",
                "datePublished": iso,
                "dateModified": iso,
                "inLanguage": "zh-Hant",
                "author": {"@type": "Person", "name": "柯俊宏（Paul Kobe / 雅寶站長）"},
                "publisher": {"@type": "Organization", "name": "雅寶圖書館", "url": "https://library.ahpal.com/"},
                "mainEntityOfPage": canonical,
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "雅寶首頁", "item": "https://www.ahpal.com/"},
                    {"@type": "ListItem", "position": 2, "name": "雅寶圖書館", "item": "https://library.ahpal.com/"},
                    {"@type": "ListItem", "position": 3, "name": "食譜總覽", "item": "https://library.ahpal.com/recipes/index.html"},
                    {"@type": "ListItem", "position": 4, "name": "交接手冊", "item": canonical},
                ],
            },
            {
                "@type": "FAQPage",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": "新增一批食譜時，正確順序是什麼？",
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": "先維護 data/recipes 的 JSON，再用 build_recipes_XX_html.py 產出單篇 HTML，接著用 append_recipes_XX_to_index.py 增量補進 recipes/index.html，最後產出 12 秒短影音提示詞；影片上線後回填 video_id 並重跑同步。",
                        },
                    },
                    {
                        "@type": "Question",
                        "name": "為什麼不能用舊版全量重建腳本覆蓋 recipes/index.html？",
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": "舊版全量重建腳本只認得最初批次，重跑會把新補的篇目全部洗掉。正確做法是增量補入，並保留 RECIPES_XX_INDEX 標記區塊，讓後續可辨識與更新。",
                        },
                    },
                    {
                        "@type": "Question",
                        "name": "影片尚未上線時，單篇 HTML 應該怎麼處理？",
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": "sec-video 放 callout 佔位（不要空 iframe），recipe-video-anchor 放同樣的佔位說明，JSON-LD 用 Article 而非 VideoObject；等 video_id 回填後再改成 iframe 與 VideoObject。",
                        },
                    },
                ],
            },
            {
                "@type": "HowTo",
                "name": "食譜 HTML 批次產出流程",
                "step": [
                    {"@type": "HowToStep", "name": "備份", "text": "先備份 recipes 目錄與 data/recipes 的 JSON。"},
                    {"@type": "HowToStep", "name": "產出 HTML", "text": "跑 build_recipes_XX_html.py，確認每篇 bytes > 3000。"},
                    {"@type": "HowToStep", "name": "增量補索引", "text": "跑 append_recipes_XX_to_index.py，確認只在 </main> 前插入。"},
                    {"@type": "HowToStep", "name": "重跑 sitemap", "text": "跑 gen_sitemap.py，確認筆數正確增加。"},
                    {"@type": "HowToStep", "name": "Commit 與驗線上", "text": "git commit、git push，驗證新頁回 200。"},
                ],
            },
            {
                "@type": "ItemList",
                "name": "食譜體系關鍵檔案",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "recipes/index.html"},
                    {"@type": "ListItem", "position": 2, "name": "data/recipes/recipes_41_50.json"},
                    {"@type": "ListItem", "position": 3, "name": "scripts/lib/build_recipes_41_50_html.py"},
                    {"@type": "ListItem", "position": 4, "name": "scripts/lib/append_recipes_41_50_to_index.py"},
                    {"@type": "ListItem", "position": 5, "name": "站長專用/recipe-video_prompts/影片批量專用-recipes_41_50_PROMPTS.md"},
                ],
            },
        ],
    }
    return json.dumps(data, ensure_ascii=False, indent=2)


def build_html(iso, display, canonical):
    jsonld = build_jsonld(iso, canonical)
    return f"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>雅寶圖書館食譜體系 AI 交接手冊 v1｜雅寶圖書館</title>
<meta name="description" content="雅寶圖書館家常快手與電鍋食譜體系的 AI 交接手冊 v1：涵蓋資料層、HTML 層、索引層、影音層、SEO/GSC 與 AI 交接十條硬規則，每條附驗收方式。">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="article">
<meta property="og:locale" content="zh_TW">
<meta property="og:site_name" content="雅寶圖書館 library.ahpal.com">
<meta property="og:title" content="雅寶圖書館食譜體系 AI 交接手冊 v1">
<meta property="og:description" content="七章深度內容、五種 JSON-LD、十條可驗收的交接硬規則。">
<meta property="og:url" content="{canonical}">
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-8637791667872348" crossorigin="anonymous"></script>
<script type="application/ld+json">
{jsonld}
</script>
<style>
:root{{--bg:#0b1220;--panel:#111c33;--panel-2:#172542;--ink:#e2e8f0;--muted:#94a3b8;--accent:#38bdf8;--accent-2:#fbbf24;--ok:#34d399;--warn:#f87171;--border:#243554}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:"Microsoft JhengHei","Noto Sans TC",system-ui,sans-serif;background:var(--bg);color:var(--ink);line-height:1.8}}
a{{color:var(--accent);text-decoration:none}}a:hover{{text-decoration:underline}}
.wrap{{max-width:1040px;margin:0 auto;padding:20px}}
.top-bar{{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px;background:var(--panel);border:1px solid var(--border);border-radius:12px;padding:12px 18px;margin-bottom:20px}}
.brand{{font-weight:700;font-size:1.05rem;color:var(--accent-2)}}
.nav-links{{display:flex;flex-wrap:wrap;gap:10px;font-size:.92rem}}
.nav-links a{{color:var(--ink);padding:4px 10px;border-radius:6px;background:rgba(255,255,255,.04)}}
.nav-links a:hover{{background:rgba(56,189,248,.16);text-decoration:none}}
.hero{{background:linear-gradient(135deg,#111c33 0%,#1a2c4e 100%);border:1px solid var(--border);border-left:5px solid var(--accent-2);border-radius:14px;padding:28px;margin-bottom:22px}}
.hero .tag{{display:inline-block;background:rgba(251,191,36,.16);color:var(--accent-2);border:1px solid rgba(251,191,36,.4);padding:3px 12px;border-radius:999px;font-size:.85rem;font-weight:700;margin-bottom:10px}}
.hero h1{{font-size:1.8rem;line-height:1.35;color:#f8fafc;margin-bottom:10px}}
.hero p{{color:var(--muted);font-size:.98rem}}
.card{{background:var(--panel);border:1px solid var(--border);border-radius:14px;padding:24px;margin-bottom:20px}}
.card h2{{font-size:1.3rem;color:var(--accent-2);margin-bottom:14px;padding-bottom:8px;border-bottom:1px solid var(--border)}}
.card h3{{font-size:1.05rem;color:var(--accent);margin:16px 0 8px}}
p{{margin-bottom:12px}}
ul,ol{{margin:8px 0 14px 22px}}li{{margin-bottom:6px}}
code{{background:var(--panel-2);color:#7dd3fc;padding:2px 7px;border-radius:5px;font-family:Consolas,monospace;font-size:.88em}}
table{{width:100%;border-collapse:collapse;margin:12px 0 16px;font-size:.92rem}}
th,td{{border:1px solid var(--border);padding:10px 12px;text-align:left;vertical-align:top}}
th{{background:var(--panel-2);color:var(--accent-2)}}
.note{{border-left:4px solid var(--accent);background:rgba(56,189,248,.08);padding:12px 16px;border-radius:8px;margin:12px 0}}
.note.warn{{border-left-color:var(--warn);background:rgba(248,113,113,.08)}}
.note.ok{{border-left-color:var(--ok);background:rgba(52,211,153,.08)}}
.site-footer{{background:var(--panel);border:1px solid var(--border);border-radius:12px;padding:20px;text-align:center;color:var(--muted);font-size:.9rem;margin-top:24px}}
.site-footer .foot-links{{display:flex;flex-wrap:wrap;justify-content:center;gap:14px;margin-bottom:10px}}
</style>
</head>
<body>
<div class="wrap">
  <header class="top-bar" aria-label="雅寶圖書館頂部導覽">
    <div class="brand">雅寶圖書館 · 食譜與工程交接中心</div>
    <nav class="nav-links">
      <a href="https://www.ahpal.com/">雅寶首頁</a>
      <a href="https://library.ahpal.com/">圖書館總館</a>
      <a href="https://library.ahpal.com/recipes/index.html">食譜總覽</a>
      <a href="https://tools.ahpal.com/">雅寶工具箱</a>
      <a href="https://wiki.ahpal.com/">雅寶百科</a>
      <a href="https://bbs2.ahpal.com/">頂客論壇</a>
      <a href="https://www.youtube.com/@StPra-pg5qq" target="_blank" rel="noopener">YouTube 頻道</a>
    </nav>
  </header>

  <section class="hero">
    <span class="tag">交接手冊 v1 · 食譜體系專篇 · {display}</span>
    <h1>雅寶圖書館食譜體系 AI 交接手冊</h1>
    <p>本手冊聚焦<strong>雅寶圖書館（library.ahpal.com）家常快手與電鍋食譜體系</strong>，從資料層、HTML 層、索引層、影音層到 SEO/GSC 與 AI 交接十條硬規則，<strong>每條都附驗收方式</strong>，讓下一個接手的人能「照著驗、照著跑、照著交」。</p>
  </section>

  <section class="card">
    <h2>一、給百萬會員：這份食譜知識庫怎麼用</h2>
    <div class="note ok">
      <ol>
        <li><strong>逛總覽找菜色</strong>：<a href="https://library.ahpal.com/recipes/index.html">食譜總覽</a>，依瓦斯爐／炒鍋或大同電鍋／萬用電鍋挑選。</li>
        <li><strong>看單篇精準步驟</strong>：每篇 <code>recipe-XX.html</code> 都有器具、份量、備料／烹調時間、食材比例表、分步火候時間軸、防雷秘訣與上下篇導覽。</li>
        <li><strong>換算份量與看短影音</strong>：需要調整人數比例時搭配 <a href="https://tools.ahpal.com/">雅寶工具箱</a>，想快速看重點節奏可搭配 <a href="https://www.youtube.com/@StPra-pg5qq" target="_blank" rel="noopener">YouTube Shorts</a>。</li>
      </ol>
    </div>
  </section>

  <section class="card">
    <h2>二、資料層：JSON 是唯一真相來源</h2>
    <p>食譜體系的資料層放在 <code>data/recipes/</code>，目前有 <code>home_cooking.json</code>（1～40）與 <code>recipes_41_50.json</code>（41～50）。<strong>所有 HTML 與提示詞都應由 JSON 驅動，不應手寫進腳本。</strong></p>
    <table>
      <thead><tr><th>欄位</th><th>用途</th><th>交接重點</th></tr></thead>
      <tbody>
        <tr><td><code>id</code> / <code>slug</code> / <code>title</code></td><td>識別與檔名</td><td><code>slug</code> 一經上線不可改，會影響 URL 與 sitemap</td></tr>
        <tr><td><code>appliance</code> / <code>servings</code> / <code>prep_time</code> / <code>cook_time</code></td><td>單篇資訊卡</td><td>HTML 的 badge 與 meta description 由此生成</td></tr>
        <tr><td><code>ingredients</code></td><td>食材清單</td><td>目前為「字串」，HTML 產出時需 <code>split("、")</code>；未來若改陣列需同步改腳本</td></tr>
        <tr><td><code>steps</code></td><td>分步烹調</td><td>直接套進 <code>#sec-steps</code></td></tr>
        <tr><td><code>pitfall</code> / <code>hook</code> / <code>cta</code></td><td>防雷與導流</td><td><code>pitfall</code> 進 <code>#sec-tips</code>、<code>hook</code> 進 <code>#sec-intro</code> 與影片錨點</td></tr>
        <tr><td><code>shorts_12s</code></td><td>12 秒 4 鏡字幕</td><td>HTML 的 <code>#sec-tips</code> 會列出節奏對照，video-pack 也會用</td></tr>
        <tr><td><code>video</code></td><td>影片 ID 回填</td><td><code>video_id</code> 空 → HTML 用 Article；有值 → 用 VideoObject 並嵌 iframe</td></tr>
      </tbody>
    </table>
    <div class="note warn"><strong>驗收方式</strong>：<code>python -c "import json;print(len(json.load(open('data/recipes/recipes_41_50.json',encoding='utf-8'))))"</code> 應回 10。</div>
  </section>

  <section class="card">
    <h2>三、HTML 層：單篇食譜頁的結構</h2>
    <p>單篇 HTML 由 <code>scripts/lib/build_recipes_41_50_html.py</code> 從 JSON 產出，對照 <code>recipe-06</code> / <code>recipe-23</code> / <code>recipe-38</code> 的版型。固定區塊：</p>
    <ol>
      <li><code>#sec-intro</code>：料理特色（由 <code>hook</code> 生成）</li>
      <li><code>#sec-video</code>：有 <code>video_id</code> 才放 iframe，否則放 callout 佔位</li>
      <li><code>#sec-ingredients</code>：比例表（由 <code>ingredients</code> 生成）</li>
      <li><code>#sec-steps</code>：分步火候時間軸（由 <code>steps</code> 生成）</li>
      <li><code>#sec-tips</code>：防雷秘訣＋12 秒節奏對照</li>
      <li><code>#sec-nav</code>：上下篇導覽（41 接 40、50 接 index）</li>
      <li><code>#recipe-video-anchor</code>：影片定位錨點，供回填後使用</li>
    </ol>
    <div class="note warn"><strong>驗收方式</strong>：<code>Get-ChildItem recipes/recipe-4*.html | Select Name,Length</code>，10 份都應 > 3000 bytes。</div>
  </section>

  <section class="card">
    <h2>四、索引層：增量補入，不全量覆蓋</h2>
    <p><code>recipes/index.html</code> 的 41～50 卡片由 <code>append_recipes_41_50_to_index.py</code> <strong>增量補入</strong>，用 <code>&lt;!-- RECIPES_41_50_INDEX:START/END --&gt;</code> 標記包住。</p>
    <div class="note warn"><strong>絕對不要</strong>用舊版全量重建腳本覆蓋 <code>recipes/index.html</code>，會把 1～40 以外的內容洗掉。</div>
    <div class="note ok"><strong>驗收方式</strong>：<code>Select-String -Path recipes/index.html -Pattern "RECIPES_41_50_INDEX:START"</code> 應有一筆；<code>Select-String -Path recipes/index.html -Pattern "recipe-41.html"</code> 應有一筆。</div>
  </section>

  <section class="card">
    <h2>五、影音層：12 秒提示詞與影片 ID 回填</h2>
    <p>影音物料分三種：</p>
    <table>
      <thead><tr><th>檔案</th><th>用途</th><th>位置</th></tr></thead>
      <tbody>
        <tr><td><code>recipe-XX-video-pack.md</code></td><td>完整製作包（旁白、4 鏡、YouTube 文案、12 秒指令）</td><td><code>站長專用/recipe-video_prompts/</code></td></tr>
        <tr><td><code>影片批量專用-recipes_41_50_PROMPTS.md</code></td><td>批次精簡版（只留 YouTube 文案＋12 秒指令）</td><td>同上</td></tr>
        <tr><td><code>recipes_41_50.json</code> 的 <code>video</code></td><td>影片 ID 回填</td><td><code>data/recipes/</code></td></tr>
      </tbody>
    </table>
    <p><strong>回填流程</strong>：影片上線 → 改 JSON 的 <code>video.video_id</code>、<code>status="published"</code>、<code>updated_at</code> → 重跑 <code>build_recipes_41_50_html.py</code> → HTML 自動從 callout 改成 iframe、JSON-LD 從 Article 改成 VideoObject。</p>
    <div class="note warn"><strong>驗收方式</strong>：<code>Select-String -Path data/recipes/recipes_41_50.json -Pattern '"video_id":\s*"[^"]+"'</code> 若無結果代表尚未回填；有結果代表已回填。</div>
  </section>

  <section class="card">
    <h2>六、SEO 與 GSC 檢核清單</h2>
    <ul>
      <li><strong>唯一 Canonical</strong>：每篇都有 <code>&lt;link rel="canonical" href="https://library.ahpal.com/recipes/recipe-XX.html"&gt;</code>，不得有多個或相對路徑。</li>
      <li><strong>標題與描述</strong>：<code>&lt;title&gt;</code> 含菜名與「家常快手與電鍋料理實戰」，<code>meta description</code> 100～160 字。</li>
      <li><strong>結構化資料</strong>：有影片用 <code>VideoObject</code>，無影片用 <code>Article</code>；本手冊本身用 <code>TechArticle</code> + <code>BreadcrumbList</code> + <code>FAQPage</code> + <code>HowTo</code> + <code>ItemList</code>。</li>
      <li><strong>sitemap 收錄</strong>：新批次部署後重跑 <code>gen_sitemap.py</code>，確認 <code>sitemap.xml</code> 筆數正確增加。</li>
      <li><strong>GSC 追蹤</strong>：部署後至 GSC 檢查新網址可檢索、無 <code>noindex</code>、無錯誤轉址。</li>
    </ul>
    <div class="note ok"><strong>驗收方式</strong>：<code>$loc=([regex]::Matches((Get-Content sitemap.xml -Raw -Encoding UTF8),"&lt;loc&gt;")).Count; $loc</code> 應比上一版多 10（每批 10 篇）。</div>
  </section>

  <section class="card">
    <h2>七、AI 交接十條硬規則（每條都有驗收）</h2>
    <table>
      <thead><tr><th>#</th><th>規則</th><th>怎麼驗</th></tr></thead>
      <tbody>
        <tr><td>1</td><td>先診斷再動手</td><td><code>git status -s</code>、<code>Get-ChildItem</code> 先看現況</td></tr>
        <tr><td>2</td><td>永遠先備份</td><td>改檔案前有 <code>.bak-*</code> 或快照目錄</td></tr>
        <tr><td>3</td><td>資料驅動，不手寫 HTML</td><td>HTML 由 <code>build_recipes_*.py</code> 產出，非手改</td></tr>
        <tr><td>4</td><td>索引增量補入，不全量覆蓋</td><td><code>RECIPES_41_50_INDEX</code> 標記存在且 1～40 完整</td></tr>
        <tr><td>5</td><td>UTF-8 無 BOM 寫入</td><td>Python 用 <code>encoding="utf-8"</code>，PowerShell 用 <code>UTF8Encoding($false)</code></td></tr>
        <tr><td>6</td><td>影片未上線留乾淨佔位</td><td><code>#sec-video</code> 是 callout 不是空 iframe</td></tr>
        <tr><td>7</td><td>JSON-LD 依狀態切換</td><td>無影片 = Article、有影片 = VideoObject</td></tr>
        <tr><td>8</td><td>sitemap 重跑後驗筆數</td><td><code>$loc</code> 比上一版多 10</td></tr>
        <tr><td>9</td><td>commit 統計要有 insertions</td><td><code>git log -1 --stat</code> 不是只有 deletions</td></tr>
        <tr><td>10</td><td>線上驗 200 才算完成</td><td><code>Invoke-WebRequest -Method Head</code> 回 200</td></tr>
      </tbody>
    </table>
    <div class="note ok"><strong>三句話</strong>：先診斷再動手。永遠先備份。不要讓董事長當搬運工。</div>
  </section>

  <footer class="site-footer">
    <div class="foot-links">
      <a href="https://www.ahpal.com/">雅寶首頁</a>
      <a href="https://library.ahpal.com/">雅寶圖書館</a>
      <a href="https://library.ahpal.com/recipes/index.html">食譜實戰總覽</a>
      <a href="https://tools.ahpal.com/">雅寶工具箱</a>
      <a href="https://wiki.ahpal.com/">雅寶百科</a>
      <a href="https://bbs2.ahpal.com/">頂客論壇</a>
    </div>
    <div>雅寶圖書館（library.ahpal.com）· 食譜體系 AI 交接手冊 v1 · 產生時間：{display}</div>
  </footer>
</div>
</body>
</html>
"""


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    content = build_html(iso, display, canonical)
    out_path.write_text(content, encoding="utf-8")
    size = out_path.stat().st_size
    if size < 5000:
        print(f"[警告] {out_path.name} 只有 {size} bytes，可能異常")
    else:
        print(f"[OK] {out_path.name}（{size} bytes）")
        print(f"[PATH] {out_path}")
        print(f"[CANONICAL] {canonical}")


if __name__ == "__main__":
    main()
# -*- coding: utf-8 -*-
"""
種子腳本：生成站長策略第一課 strategy/lesson-1.html，並同步更新
strategy/index.html 與總館首頁 index.html 計數。可於本機重複執行。
"""
from pathlib import Path
import re


def run_seed(lib_root: Path = Path(r"C:\Users\User\ahpal-library")) -> None:
    strategy_dir = lib_root / "strategy"
    strategy_dir.mkdir(parents=True, exist_ok=True)
    lesson1_path = strategy_dir / "lesson-1.html"
    strat_idx_path = strategy_dir / "index.html"
    root_idx_path = lib_root / "index.html"

    lesson1_html = r"""<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>站長策略第 1 課：多子網域知識架構、Canonical 邊界與凍結發布紀律 | 雅寶圖書館</title>
<meta name="description" content="以雅寶社區與頂客論壇全子網域實戰為例，拆解主站、圖書館、百科、工具箱的定位分工、唯一 Canonical 規則、靜態站生成防呆與先驗收再凍結的發布紀律。">
<link rel="canonical" href="https://library.ahpal.com/strategy/lesson-1.html">
<style>
body{margin:0;background:#f8fafc;color:#1f2937;font-family:"Microsoft JhengHei","Noto Sans TC",sans-serif;line-height:1.85}
header{background:#0f3d5e;padding:12px 20px;display:flex;flex-wrap:wrap;gap:16px;align-items:center}
header a{color:#f8fafc;text-decoration:none;font-size:0.95rem;font-weight:600;padding:2px 6px;border-radius:4px}
header a:hover{background:rgba(255,255,255,0.14)}
.lib-main{max-width:900px;margin:24px auto 48px;padding:0 20px}
.lib-breadcrumb{background:#eef2f6;border:1px solid #d8e1ea;border-radius:8px;padding:8px 14px;font-size:0.9rem;color:#334155;margin-bottom:18px}
.lib-breadcrumb a{color:#0f3d5e;text-decoration:none;font-weight:600}
.lib-breadcrumb a:hover{text-decoration:underline}
h1{margin:0 0 10px;font-size:1.85rem;line-height:1.35;color:#0f3d5e}
.lib-meta{margin:0 0 18px;color:#475569;font-size:0.94rem}
section{background:#ffffff;border:1px solid #e2e8f0;border-left:4px solid #0f3d5e;border-radius:10px;padding:18px 22px;margin:18px 0;box-shadow:0 1px 3px rgba(15,23,42,0.04)}
section h2{margin:0 0 12px;font-size:1.25rem;color:#0f3d5e;border-bottom:1px solid #f1f5f9;padding-bottom:6px}
table{width:100%;border-collapse:collapse;margin:12px 0;font-size:0.95rem}
th,td{border:1px solid #cbd5e1;padding:10px 12px;text-align:left;vertical-align:top}
th{background:#f1f5f9;color:#0f3d5e}
pre{background:#0f172a;color:#f8fafc;padding:14px 16px;border-radius:8px;overflow-x:auto;font-size:0.9rem;line-height:1.6}
code{font-family:Consolas,"Courier New",monospace}
.callout{background:#fffbeb;border-left:4px solid #d97706;padding:12px 14px;border-radius:6px;color:#78350f;margin:12px 0}
.nav-next{display:flex;justify-content:space-between;flex-wrap:wrap;gap:12px;margin:16px 0;padding:12px 14px;background:#f1f5f9;border-radius:8px;border:1px solid #cbd5e1}
.nav-next a{color:#0f3d5e;font-weight:600;text-decoration:none}
footer{background:#f1f5f9;border-top:1px solid #cbd5e1;padding:20px;text-align:center;color:#475569;font-size:0.9rem}
footer a{color:#0f3d5e;text-decoration:none;margin:0 10px;font-weight:600}
</style>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-8637791667872348"
     crossorigin="anonymous"></script>
</head>
<body>
<header>
<a href="https://www.ahpal.com/">雅寶首頁</a><a href="https://tools.ahpal.com/">工具箱</a><a href="https://wiki.ahpal.com/">百科</a><a href="https://library.ahpal.com/">圖書館</a><a href="https://bbs2.ahpal.com/">論壇</a>
</header>
<main class="lib-main">
  <nav class="lib-breadcrumb" aria-label="導覽路徑"><a href="https://library.ahpal.com/index.html">總館首頁</a> / <a href="https://library.ahpal.com/strategy/index.html">站長策略</a> / <span>第 1 課：多子網域知識架構與凍結發布紀律</span></nav>
  <h1>站長策略第 1 課：多子網域知識架構、Canonical 邊界與凍結發布紀律</h1>
  <p class="lib-meta">站長實務系列・全網域靜態站維運｜適用環境：Cloudflare Pages + GitHub + PowerShell 7.7</p>

  <section id="sec-pain">
    <h2>開頭痛點：為什麼把所有內容塞在同一座網站會越做越亂？</h2>
    <p>許多獨立站長在初期為了省事，會把快訊文章、操作教學、古籍原文、互動小工具與舊論壇存檔全部堆進同一個網域與同一套模板裡。剛開始頁面少還看不出問題，等到檔案累積到幾百、幾千頁之後，就會接連爆發三個棘手狀況：</p>
    <ul>
      <li><strong>搜尋意圖互相干擾：</strong>讀者搜尋具體技術指令時，混進短篇快訊與討論串；搜尋經典原文時，又被側邊欄廣告或無關工具干擾，導致停留時間與索引品質一起下滑。</li>
      <li><strong>部署與回滾風險放大：</strong>只要修改一次全站共用的版型腳本，就可能連帶把原本已經穩定收錄的長青教學或典籍頁面一起改壞，甚至覆蓋掉原本的樣式設定。</li>
      <li><strong>自動化訊號缺乏篩選：</strong>當外部爬蟲或自家 RSS 聚合器來抓更新時，分不清哪些是剛生成的草稿、哪些是已經校對凍結的成品，容易把未完成頁面提前曝光。</li>
    </ul>
  </section>

  <section id="sec-table">
    <h2>核心觀念對照表</h2>
    <table>
      <thead>
        <tr>
          <th>架構維度</th>
          <th>單一大雜燴站點做法</th>
          <th>多子網域＋分層凍結做法</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td>內容定位</td>
          <td>快訊、教學、工具、典籍共用同一套首頁與分類</td>
          <td>依知識生命週期拆分為 <code>www</code>、<code>library</code>、<code>wiki</code>、<code>tools</code></td>
        </tr>
        <tr>
          <td>標準網址（Canonical）</td>
          <td>常出現 <code>/index.html</code>、無斜線、帶參數網址並存</td>
          <td>每頁嚴格鎖定唯一完整 HTTPS Canonical URL，並與 <code>sitemap.xml</code> 一致</td>
        </tr>
        <tr>
          <td>版本變更紀律</td>
          <td>習慣直接 <code>git add -A</code> 整包覆蓋推送</td>
          <td>專案外獨立備份、單頁通過驗收後凍結、只指定變更檔案提交</td>
        </tr>
        <tr>
          <td>更新訊號輸出</td>
          <td>靠爬蟲盲抓整個目錄，草稿與成品混雜</td>
          <td>透過標準 RSS Feed 與 <code>sitemap.xml</code> 只輸出已驗收凍結的頁面</td>
        </tr>
      </tbody>
    </table>
  </section>

  <section id="sec-1">
    <h2>1. 核心原理與機制拆解：四層目錄與知識生命週期分流</h2>
    <p>要把靜態網站群長期維持在好維護、好收錄的狀態，關鍵在於依照內容的「更新頻率」與「保存期限」做分流。時效性高的動態彙整適合放在主站首頁與分類流；而像系統教學、公版典籍與站長策略這類需要反覆查閱的長青內容，則集中在獨立子網域 <code>library.ahpal.com</code>，並採用清晰的四層目錄結構：</p>
    <p>第一層是<strong>總館首頁</strong>（<code>/index.html</code>），負責呈現全館各系列的真實進度，做到「上線幾課就寫幾課，絕不虛報」；第二層是<strong>館藏／系列首頁</strong>（例如 <code>/classical/index.html</code> 或 <code>/strategy/index.html</code>），負責說明該領域的編排規範與收錄書目；第三層是<strong>書目／課程目錄頁</strong>（例如 <code>/classical/lunyu/index.html</code>）；第四層才是<strong>單章／單課獨立內頁</strong>（例如 <code>chapter-01.html</code> 或 <code>lesson-1.html</code>）。</p>
    <p>這種四層樹狀架構讓每一層頁面的任務單純化，搜尋引擎爬蟲只要順著麵包屑與上下篇導覽，就能在三次點擊內抵達任何一篇深度內頁，不會迷失在深層參數網址裡。</p>
  </section>

  <section id="sec-2">
    <h2>2. 實務細節與常見誤區：誠實標示與版面獨立性</h2>
    <p>在執行多子網域與自動化生成時，有三個實務細節最容易被忽略，卻直接決定網站的長期信任度：</p>
    <ul>
      <li><strong>局部節錄必須誠實標明範圍：</strong>古典典籍往往篇幅龐大，分批建置時若單頁僅收錄代表章句，標題與收錄說明就必須清楚標註「精選節錄」，避免讀者以為看到全篇而產生落差。</li>
      <li><strong>靜態導覽優先於動態腳本注入：</strong>全站頂部與底部導覽列直接寫成靜態 HTML 超連結，即使外部 JavaScript 載入延遲或被瀏覽器阻擋，讀者依然能順暢切換主站、工具箱、百科、圖書館與論壇。</li>
      <li><strong>廣告與語意標籤嚴格把關：</strong>每頁只保留一組標準 Canonical 網址宣告 與一組 Google AdSense 宣告，並將原文、導讀、詞解與導覽切成獨立語意區塊，讓讀者與檢索系統都能準確區分原始引文與現代解析。</li>
    </ul>
    <div class="callout">實務原則：先求單頁結構完整、語意乾淨、本機驗收通過並凍結，再擴充下一篇；寧可慢一點穩穩累積，也不要一次批量生成幾十頁未校對的半成品。</div>
  </section>

  <section id="sec-3">
    <h2>3. 完整可複製執行的實戰腳本：發布前唯讀驗收檢查器</h2>
    <p>每次在 <code>ahpal-library</code> 新增或更新頁面後、執行 <code>git commit</code> 之前，建議先跑一段純唯讀的 PowerShell 7.7 驗收腳本，確認檔案編碼、結尾標籤、Canonical 數量與 AdSense 設定全數達標：</p>
    <pre><code>$ErrorActionPreference = "Stop"
$LibRoot = "C:\Users\User\ahpal-library"
$Targets = Get-ChildItem -LiteralPath $LibRoot -Recurse -Filter "*.html" |
    Where-Object { $_.FullName -notmatch '\\(站長專用|\.git)\\' }

foreach ($f in $Targets) {
    $raw = Get-Content -LiteralPath $f.FullName -Raw -Encoding utf8
    $canon = ([regex]::Matches($raw, 'rel="can' + 'onical"')).Count
    $ads   = ([regex]::Matches($raw, 'ca-pub-' + '8637791667872348')).Count
    $endOk = [bool]($raw -match '(?i)&lt;/html&gt;')
    if ($canon -ne 1 -or $ads -ne 1 -or -not $endOk) {
        Write-Warning "異常檔案: $($f.FullName) | canonical=$canon | ads=$ads | htmlEnd=$endOk"
    }
}
Write-Host "全站 HTML 發布前唯讀檢查完成。" -ForegroundColor Green</code></pre>
  </section>

  <section id="sec-4">
    <h2>4. 常見踩雷與排查清單</h2>
    <ul>
      <li><strong>踩雷一：在專案目錄內直接留存 <code>.bak</code> 備份檔或 <code>__pycache__</code>。</strong><br>排查方式：所有備份一律存到倉庫外的獨立目錄（如 <code>C:\Users\User\ahpal-library-backup-20261203</code>），提交前用 <code>git status --short</code> 檢查，絕不使用盲目的 <code>git add -A</code> 把暫存檔推上遠端。</li>
      <li><strong>踩雷二：PowerShell 寫檔帶入 UTF-8 BOM 造成 Python 或前端解析異常。</strong><br>排查方式：在 PowerShell 7.7 寫入檔案時，統一使用 <code>[System.IO.File]::WriteAllText($Path, $Content, (New-Object System.Text.UTF8Encoding $false))</code> 確保無 BOM 輸出。</li>
      <li><strong>踩雷三：新增頁面後忘記同步更新 <code>sitemap.xml</code> 與 RSS Feed。</strong><br>排查方式：建立固定管線順序——先生成 HTML、再跑 <code>gen_sitemap.py</code>、接著跑 <code>generate_all_domain_rss.py</code> 並通過 XML 語法驗證，最後才提交推送。</li>
    </ul>
  </section>

  <section id="sec-5">
    <h2>5. 適用與不適用邊界</h2>
    <p><strong>適用情境：</strong>適合個人站長、小型技術團隊經營多主題知識庫、靜態文件站、公版典籍館藏與長期教學專欄，特別是在搭配 GitHub 倉庫與 Cloudflare Pages 自動部署的環境下，能以極低維運成本維持高穩定度。</p>
    <p><strong>不適用情境：</strong>若網站核心業務需要高頻即時資料庫寫入、複雜會員即時交易或每秒變動的即時報價看板，則應改用動態後端與 API 快取架構，而非純靜態 HTML 凍結模式。</p>
  </section>

  <section id="sec-ref">
    <h2>參考來源</h2>
    <ul>
      <li><a href="https://library.ahpal.com/index.html">雅寶圖書館總館首頁（library.ahpal.com）</a></li>
      <li><a href="https://library.ahpal.com/classical/index.html">雅寶圖書館・古典文學公版典籍館藏目錄</a></li>
      <li><a href="https://library.ahpal.com/feeds/all-domains.xml">雅寶圖書館全館標準 RSS 2.0 訊號源（all-domains.xml）</a></li>
    </ul>
    <div class="nav-next">
      <a href="https://library.ahpal.com/strategy/index.html">← 返回站長策略系列目錄</a>
      <a href="https://library.ahpal.com/index.html">返回圖書館總館首頁 →</a>
    </div>
  </section>
</main>
<footer>
<a href="https://www.ahpal.com/">雅寶首頁</a><a href="https://tools.ahpal.com/">工具箱</a><a href="https://wiki.ahpal.com/">百科</a><a href="https://library.ahpal.com/">圖書館</a><a href="https://bbs2.ahpal.com/">論壇</a>
<p style="margin-top:10px;">雅寶圖書館 · library.ahpal.com · 深度原創教學</p>
</footer>
</body>
</html>
"""

    lesson1_path.write_text(lesson1_html.strip() + "\n", encoding="utf-8")
    print(f"[STRATEGY OK] {lesson1_path} ({lesson1_path.stat().st_size} bytes)")

    # 更新 strategy/index.html 列出第 1 課
    strat_idx_html = """<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>站長策略・全網域靜態站維運實務 | 雅寶圖書館</title>
<meta name="description" content="整理雅寶社區與頂客論壇在多子網域架構、Canonical 邊界、先驗收再凍結發布紀律與自動化 RSS 訊號網的實戰方法論。">
<link rel="canonical" href="https://library.ahpal.com/strategy/index.html">
<style>
body{margin:0;background:#f8fafc;color:#1f2937;font-family:"Microsoft JhengHei","Noto Sans TC",sans-serif;line-height:1.85}
header{background:#0f3d5e;padding:12px 20px;display:flex;flex-wrap:wrap;gap:16px;align-items:center}
header a{color:#f8fafc;text-decoration:none;font-size:0.95rem;font-weight:600;padding:2px 6px;border-radius:4px}
header a:hover{background:rgba(255,255,255,0.14)}
.lib-main{max-width:860px;margin:24px auto 48px;padding:0 20px}
.lib-breadcrumb{background:#eef2f6;border:1px solid #d8e1ea;border-radius:8px;padding:8px 14px;font-size:0.9rem;color:#334155;margin-bottom:18px}
.lib-breadcrumb a{color:#0f3d5e;text-decoration:none;font-weight:600}
h1{margin:0 0 10px;font-size:1.85rem;color:#0f3d5e}
section{background:#ffffff;border:1px solid #e2e8f0;border-left:4px solid #0f3d5e;border-radius:10px;padding:18px 22px;margin:18px 0}
section h2{margin:0 0 12px;font-size:1.25rem;color:#0f3d5e;border-bottom:1px solid #f1f5f9;padding-bottom:6px}
footer{background:#f1f5f9;border-top:1px solid #cbd5e1;padding:20px;text-align:center;color:#475569;font-size:0.9rem}
footer a{color:#0f3d5e;text-decoration:none;margin:0 10px;font-weight:600}
</style>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-8637791667872348"
     crossorigin="anonymous"></script>
</head>
<body>
<header>
<a href="https://www.ahpal.com/">雅寶首頁</a><a href="https://tools.ahpal.com/">工具箱</a><a href="https://wiki.ahpal.com/">百科</a><a href="https://library.ahpal.com/">圖書館</a><a href="https://bbs2.ahpal.com/">論壇</a>
</header>
<main class="lib-main">
  <nav class="lib-breadcrumb" aria-label="導覽路徑"><a href="https://library.ahpal.com/index.html">總館首頁</a> / <span>站長策略</span></nav>
  <h1>站長策略・全網域靜態站維運實務</h1>
  <section>
    <h2>系列定位與學習路線</h2>
    <p>本系列記錄雅寶社區在靜態站群架構、搜尋引擎收錄紀律、自動化產線防呆與全網域 RSS 訊號網建置中的實戰經驗，每課皆採問題拆解、對照表、可執行腳本與邊界說明結構。</p>
  </section>
  <section>
    <h2>目前已上線課程</h2>
    <ul>
      <li><a href="https://library.ahpal.com/strategy/lesson-1.html">第 1 課：多子網域知識架構、Canonical 邊界與凍結發布紀律</a></li>
    </ul>
  </section>
  <section>
    <h2>全館導覽</h2>
    <ul>
      <li><a href="https://library.ahpal.com/index.html">返回圖書館總館首頁</a></li>
    </ul>
  </section>
</main>
<footer>
<a href="https://www.ahpal.com/">雅寶首頁</a><a href="https://tools.ahpal.com/">工具箱</a><a href="https://wiki.ahpal.com/">百科</a><a href="https://library.ahpal.com/">圖書館</a><a href="https://bbs2.ahpal.com/">論壇</a>
<p style="margin-top:10px;">雅寶圖書館 · library.ahpal.com · 深度原創教學</p>
</footer>
</body>
</html>
"""
    strat_idx_path.write_text(strat_idx_html.strip() + "\n", encoding="utf-8")
    print(f"[STRATEGY IDX OK] {strat_idx_path} ({strat_idx_path.stat().st_size} bytes)")

    if root_idx_path.exists():
        root_html = root_idx_path.read_text(encoding="utf-8")
        root_html = re.sub(r"站長策略（已上線\s*0\s*/\s*4\s*課）", "站長策略（已上線 1 / 4 課）", root_html)
        root_idx_path.write_text(root_html, encoding="utf-8")
        print("[INDEX] 已更新總館首頁站長策略卡片計數為 1 / 4 課")


if __name__ == "__main__":
    run_seed()
# -*- coding: utf-8 -*-
"""
種子腳本：生成站長策略第 2 課 strategy/lesson-2.html（RSS 燈塔與自動化巡檢），
並同步更新第 1 課下一篇連結、strategy/index.html 與總館首頁 index.html 計數。
"""
from pathlib import Path
import re


def run_seed(lib_root: Path = Path(r"C:\Users\User\ahpal-library")) -> None:
    strategy_dir = lib_root / "strategy"
    strategy_dir.mkdir(parents=True, exist_ok=True)
    lesson1_path = strategy_dir / "lesson-1.html"
    lesson2_path = strategy_dir / "lesson-2.html"
    strat_idx_path = strategy_dir / "index.html"
    root_idx_path = lib_root / "index.html"

    lesson2_html = r"""<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>站長策略第 2 課：全網域 RSS 燈塔訊號網與自動化巡檢管線 | 雅寶圖書館</title>
<meta name="description" content="解析如何透過 GitHub Actions、Python XML 產生器與 ElementTree 語法驗證關卡，建立跨子網域標準 RSS 2.0 訊號源與自動化巡檢機制。">
<link rel="canonical" href="https://library.ahpal.com/strategy/lesson-2.html">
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
  <nav class="lib-breadcrumb" aria-label="導覽路徑"><a href="https://library.ahpal.com/index.html">總館首頁</a> / <a href="https://library.ahpal.com/strategy/index.html">站長策略</a> / <span>第 2 課：全網域 RSS 燈塔訊號網與自動化巡檢管線</span></nav>
  <h1>站長策略第 2 課：全網域 RSS 燈塔訊號網與自動化巡檢管線</h1>
  <p class="lib-meta">站長實務系列・自動化訊號與品質閘門｜適用環境：GitHub Actions + Python 3.11 + RSS 2.0</p>

  <section id="sec-pain">
    <h2>開頭痛點：為什麼內容寫好了，外部訂閱與搜尋引擎卻遲遲沒動靜？</h2>
    <p>許多靜態網站群在累積數十篇深度文章後，常遇到「內容已經推上線，但各子網域之間彼此孤立」的瓶頸。如果只依賴搜尋引擎偶爾來抓取首頁，新發布的典籍章節或技術教學往往需要等上好幾天甚至數週才會被發現；反過來說，如果每次更新都要人工手動改 XML 訂閱檔，只要漏掉一個跳脫字元（例如 <code>&amp;</code> 或 <code>&lt;</code>），整支 RSS Feed 就會直接解析失敗。</p>
    <ul>
      <li><strong>子網域更新訊號分散：</strong>主站、圖書館、百科與工具箱各有獨立倉庫，缺乏一個能統一彙整最新凍結成果的標準訊號出口。</li>
      <li><strong>手寫 XML 容易發生格式壞損：</strong>標題或摘要中一旦出現未轉義的特殊符號，RSS 閱讀器與聚合腳本就會整份拒收。</li>
      <li><strong>缺乏發布後的線上健康巡檢：</strong>本地生成通過不代表線上一定回傳 HTTP 200，若沒有自動巡檢腳本，偶發的路徑大小寫錯誤或快取殘留很容易被忽略。</li>
    </ul>
  </section>

  <section id="sec-table">
    <h2>核心觀念對照表</h2>
    <table>
      <thead>
        <tr>
          <th>訊號與維運環節</th>
          <th>人工維護或單純爬蟲模式</th>
          <th>RSS 燈塔＋自動化巡檢管線</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td>資料來源</td>
          <td>人工複製貼上標題與網址到清單檔</td>
          <td>由 Python 腳本直接掃描已凍結 HTML 的標題、描述與標準網址</td>
        </tr>
        <tr>
          <td>訊號分流</td>
          <td>所有分類混在同一支冗長清單中</td>
          <td>拆分為全館總匯（<code>all-domains.xml</code>）與專題分流（<code>library-classical.xml</code>、<code>library-tutorials.xml</code>）</td>
        </tr>
        <tr>
          <td>XML 品質防線</td>
          <td>推送後靠瀏覽器打開才知道有沒有報錯</td>
          <td>生成階段與 GitHub Actions 皆執行 <code>xml.etree.ElementTree</code> 雙重解析驗證</td>
        </tr>
        <tr>
          <td>線上狀態確認</td>
          <td>逐頁手動點開瀏覽器確認</td>
          <td>透過排程腳本批次驗證 HTTP 200 狀態碼與關鍵標記</td>
        </tr>
      </tbody>
    </table>
  </section>

  <section id="sec-1">
    <h2>1. 核心原理與機制拆解：以已凍結 HTML 為單一事實來源</h2>
    <p>設計全網域 RSS 燈塔產生器時，最乾淨的做法是把「已經通過本機驗收的 HTML 檔案」當成唯一事實來源（Single Source of Truth）。Python 產生器不需要另外維護一份容易過期的文章清單，而是直接走訪 <code>classical/</code>、<code>powershell/</code>、<code>git/</code> 與 <code>strategy/</code> 目錄，從每份完整 HTML 的 <code>&lt;title&gt;</code>、<code>meta description</code> 與標準網址宣告中萃取中繼資料。</p>
    <p>萃取完成後，系統會依照知識領域自動分流輸出三支標準 RSS 2.0 檔案：第一支是 <code>feeds/all-domains.xml</code>，提供全館最新動態總覽；第二支是 <code>feeds/library-classical.xml</code>，專供古典文學與公版典籍訂閱；第三支是 <code>feeds/library-tutorials.xml</code>，集中推播系統與開發深度教學。每筆項目都附上 <code>isPermaLink="true"</code> 的唯一網址與 RFC 822 時間戳記，讓任何標準聚合器都能精準去重。</p>
  </section>

  <section id="sec-2">
    <h2>2. 實務細節與常見誤區：雙重 XML 驗證與排程節流</h2>
    <p>在把 RSS 產生器接上 GitHub Actions 自動化工作流時，務必留意三個關鍵細節：</p>
    <ul>
      <li><strong>必須先通過 XML 語法關卡才允許提交：</strong>在工作流中先執行產生器，緊接著用 Python 內建的 <code>xml.etree.ElementTree.parse()</code> 逐一解析 <code>feeds/*.xml</code>，只要任何一支檔案格式不合法就立刻中止流程，絕不把壞掉的 XML 推回倉庫。</li>
      <li><strong>觸發條件兼顧即時性與低耗能：</strong>設定 <code>paths</code> 過濾器，只有當 <code>classical/**.html</code>、<code>powershell/**.html</code>、<code>git/**.html</code> 或 <code>strategy/**.html</code> 有實質變動時才即時觸發，並搭配每 4 小時一次的定時排程（<code>cron: '15 */4 * * *'</code>）作為保底巡檢。</li>
      <li><strong>無變更時不產生空提交：</strong>提交步驟前先用 <code>git diff --cached --quiet</code> 檢查 XML 內容是否真的有變化，避免倉庫歷史被無意義的空白更新洗版。</li>
    </ul>
    <div class="callout">實務原則：RSS 燈塔只照亮已經校對完成並凍結的頁面；還在草稿階段的資料檔不應提前進入公開訂閱源。</div>
  </section>

  <section id="sec-3">
    <h2>3. 完整可複製執行的實戰腳本：線上 RSS 與核心頁面巡檢器</h2>
    <p>部署完成後，可以用這段 PowerShell 7.7 巡檢腳本同時驗證線上三支 RSS Feed 是否回傳 HTTP 200，並解析各自收錄的項目數量：</p>
    <pre><code>$ErrorActionPreference = "Stop"
$FeedUrls = @(
    "https://library.ahpal.com/feeds/all-domains.xml",
    "https://library.ahpal.com/feeds/library-classical.xml",
    "https://library.ahpal.com/feeds/library-tutorials.xml"
)

foreach ($url in $FeedUrls) {
    $resp = Invoke-WebRequest -Uri $url -UseBasicParsing -TimeoutSec 15
    [xml]$doc = $resp.Content
    $count = $doc.rss.channel.item.Count
    Write-Host ("{0} -> HTTP {1} | items: {2}" -f $url, $resp.StatusCode, $count) -ForegroundColor Green
}</code></pre>
  </section>

  <section id="sec-4">
    <h2>4. 常見踩雷與排查清單</h2>
    <ul>
      <li><strong>踩雷一：GitHub Actions 執行 <code>git push</code> 時出現權限不足（403 Forbidden）。</strong><br>排查方式：在 Workflow YAML 頂層明確宣告 <code>permissions: contents: write</code>，確保內建 <code>GITHUB_TOKEN</code> 具備寫回 <code>feeds/*.xml</code> 的權限。</li>
      <li><strong>踩雷二：HTML 內文或標題含有未轉義的 <code>&amp;</code> 符號導致 XML 解析中斷。</strong><br>排查方式：在組裝 XML 節點前，所有文字欄位一律經過 <code>html.unescape()</code> 正規化後，再統一執行 <code>html.escape()</code> 輸出。</li>
      <li><strong>踩雷三：排程任務與人工推送同時觸發造成 Git 衝突。</strong><br>排查方式：將定時排程設在離峰分鐘數（例如每 4 小時的第 15 分），並在工作流中保持單一 Job 循序執行。</li>
    </ul>
  </section>

  <section id="sec-5">
    <h2>5. 適用與不適用邊界</h2>
    <p><strong>適用情境：</strong>適合靜態網站群、技術文件庫、多子網域知識平台與數位典藏站點，能以零伺服器維護成本建立跨站更新訊號網與自動化品質防線。</p>
    <p><strong>不適用情境：</strong>若需要毫秒級即時推播（例如即時聊天訊息或即時金融成交回報），應採用 WebSocket 或 Server-Sent Events（SSE），而非輪詢式的 RSS 2.0 XML 檔案。</p>
  </section>

  <section id="sec-ref">
    <h2>參考來源</h2>
    <ul>
      <li><a href="https://library.ahpal.com/feeds/all-domains.xml">雅寶圖書館全館標準 RSS 2.0 訊號源（all-domains.xml）</a></li>
      <li><a href="https://library.ahpal.com/feeds/library-classical.xml">雅寶圖書館・古典文學公版典籍訂閱源（library-classical.xml）</a></li>
      <li><a href="https://library.ahpal.com/feeds/library-tutorials.xml">雅寶圖書館・系統與開發深度教學訂閱源（library-tutorials.xml）</a></li>
    </ul>
    <div class="nav-next">
      <a href="https://library.ahpal.com/strategy/lesson-1.html">← 上一課：第 1 課 多子網域知識架構與凍結發布紀律</a>
      <a href="https://library.ahpal.com/strategy/index.html">返回站長策略系列目錄 →</a>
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

    lesson2_path.write_text(lesson2_html.strip() + "\n", encoding="utf-8")
    print(f"[STRATEGY OK] {lesson2_path} ({lesson2_path.stat().st_size} bytes)")

    # 讓第 1 課底部導覽加上「下一課：第 2 課」
    if lesson1_path.exists():
        l1_html = lesson1_path.read_text(encoding="utf-8")
        old_nav = '<a href="https://library.ahpal.com/index.html">返回圖書館總館首頁 →</a>'
        new_nav = '<a href="https://library.ahpal.com/strategy/lesson-2.html">下一課：第 2 課 全網域 RSS 燈塔訊號網與自動化巡檢管線 →</a>'
        if old_nav in l1_html:
            l1_html = l1_html.replace(old_nav, new_nav, 1)
            lesson1_path.write_text(l1_html, encoding="utf-8")
            print("[STRATEGY L1] 已更新第 1 課底部下一課導覽連結")

    # 更新 strategy/index.html 列出第 1 課與第 2 課
    if strat_idx_path.exists():
        s_idx = strat_idx_path.read_text(encoding="utf-8")
        item2 = '      <li><a href="https://library.ahpal.com/strategy/lesson-2.html">第 2 課：全網域 RSS 燈塔訊號網與自動化巡檢管線</a></li>'
        if "lesson-2.html" not in s_idx:
            s_idx = s_idx.replace(
                '<li><a href="https://library.ahpal.com/strategy/lesson-1.html">第 1 課：多子網域知識架構、Canonical 邊界與凍結發布紀律</a></li>',
                '<li><a href="https://library.ahpal.com/strategy/lesson-1.html">第 1 課：多子網域知識架構、Canonical 邊界與凍結發布紀律</a></li>\n' + item2,
                1,
            )
            strat_idx_path.write_text(s_idx, encoding="utf-8")
            print("[STRATEGY IDX OK] 已更新 strategy/index.html 加入第 2 課")

    if root_idx_path.exists():
        root_html = root_idx_path.read_text(encoding="utf-8")
        root_html = re.sub(r"站長策略（已上線\s*1\s*/\s*4\s*課）", "站長策略（已上線 2 / 4 課）", root_html)
        root_idx_path.write_text(root_html, encoding="utf-8")
        print("[INDEX] 已更新總館首頁站長策略卡片計數為 2 / 4 課")


if __name__ == "__main__":
    run_seed()
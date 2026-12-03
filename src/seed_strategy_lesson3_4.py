# -*- coding: utf-8 -*-
"""
種子腳本：生成站長策略第 3 課與第 4 課（strategy/lesson-3.html、lesson-4.html），
湊足 4 / 4 課完整樣板，並同步更新第 2 課導覽、strategy/index.html 與總館首頁計數。
"""
from pathlib import Path
import re


def _render_lesson(
    lesson_no: int,
    slug: str,
    title: str,
    description: str,
    meta_line: str,
    pain_html: str,
    table_html: str,
    sec1_html: str,
    sec2_html: str,
    sec3_html: str,
    sec4_html: str,
    sec5_html: str,
    ref_html: str,
    prev_href: str,
    prev_text: str,
    next_href: str,
    next_text: str,
) -> str:
    canonical = f"https://library.ahpal.com/strategy/{slug}.html"
    return f"""<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} | 雅寶圖書館</title>
<meta name="description" content="{description}">
<link rel="canonical" href="{canonical}">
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
section{{background:#ffffff;border:1px solid #e2e8f0;border-left:4px solid #0f3d5e;border-radius:10px;padding:18px 22px;margin:18px 0;box-shadow:0 1px 3px rgba(15,23,42,0.04)}}
section h2{{margin:0 0 12px;font-size:1.25rem;color:#0f3d5e;border-bottom:1px solid #f1f5f9;padding-bottom:6px}}
table{{width:100%;border-collapse:collapse;margin:12px 0;font-size:0.95rem}}
th,td{{border:1px solid #cbd5e1;padding:10px 12px;text-align:left;vertical-align:top}}
th{{background:#f1f5f9;color:#0f3d5e}}
pre{{background:#0f172a;color:#f8fafc;padding:14px 16px;border-radius:8px;overflow-x:auto;font-size:0.9rem;line-height:1.6}}
code{{font-family:Consolas,"Courier New",monospace}}
.callout{{background:#fffbeb;border-left:4px solid #d97706;padding:12px 14px;border-radius:6px;color:#78350f;margin:12px 0}}
.nav-next{{display:flex;justify-content:space-between;flex-wrap:wrap;gap:12px;margin:16px 0;padding:12px 14px;background:#f1f5f9;border-radius:8px;border:1px solid #cbd5e1}}
.nav-next a{{color:#0f3d5e;font-weight:600;text-decoration:none}}
footer{{background:#f1f5f9;border-top:1px solid #cbd5e1;padding:20px;text-align:center;color:#475569;font-size:0.9rem}}
footer a{{color:#0f3d5e;text-decoration:none;margin:0 10px;font-weight:600}}
</style>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-8637791667872348"
     crossorigin="anonymous"></script>
</head>
<body>
<header>
<a href="https://www.ahpal.com/">雅寶首頁</a><a href="https://tools.ahpal.com/">工具箱</a><a href="https://wiki.ahpal.com/">百科</a><a href="https://library.ahpal.com/">圖書館</a><a href="https://bbs2.ahpal.com/">論壇</a>
</header>
<main class="lib-main">
  <nav class="lib-breadcrumb" aria-label="導覽路徑"><a href="https://library.ahpal.com/index.html">總館首頁</a> / <a href="https://library.ahpal.com/strategy/index.html">站長策略</a> / <span>第 {lesson_no} 課</span></nav>
  <h1>{title}</h1>
  <p class="lib-meta">{meta_line}</p>
  {pain_html}
  {table_html}
  {sec1_html}
  {sec2_html}
  {sec3_html}
  {sec4_html}
  {sec5_html}
  <section id="sec-ref">
    <h2>參考來源</h2>
    {ref_html}
    <div class="nav-next">
      <a href="{prev_href}">{prev_text}</a>
      <a href="{next_href}">{next_text}</a>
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


def run_seed(lib_root: Path = Path(r"C:\Users\User\ahpal-library")) -> None:
    strategy_dir = lib_root / "strategy"
    strategy_dir.mkdir(parents=True, exist_ok=True)
    l2_path = strategy_dir / "lesson-2.html"
    l3_path = strategy_dir / "lesson-3.html"
    l4_path = strategy_dir / "lesson-4.html"
    idx_path = strategy_dir / "index.html"
    root_idx_path = lib_root / "index.html"

    l3_html = _render_lesson(
        lesson_no=3,
        slug="lesson-3",
        title="站長策略第 3 課：Cloudflare Pages 靜態邊緣快取、404 邊界與索引收錄控制",
        description="拆解 Cloudflare Pages 靜態託管下的 Sitemap 精準提交、HTTP 狀態碼邊界、內部站務目錄隔離與防止重複網址分散權重的實務策略。",
        meta_line="站長實務系列・搜尋引擎收錄與邊緣快取｜適用環境：Cloudflare Pages + Google Search Console",
        pain_html=r"""<section id="sec-pain">
    <h2>開頭痛點：為什麼明明推上線了，搜尋引擎卻收錄了一堆不該出現的內部或重複頁面？</h2>
    <p>靜態網站部署到 Cloudflare Pages 後，預設會把倉庫內所有公開路徑直接暴露在邊緣節點上。如果站長在建立目錄時沒有切分「公開知識頁」與「內部工作區」，或者同時存在無副檔名網址與 <code>.html</code> 網址，就會快速累積三個收錄隱患：</p>
    <ul>
      <li><strong>內部備忘錄或測試頁意外曝光：</strong>放在專案根目錄下的站務筆記、資料 JSON 或輔助腳本若未在產生器過濾，很容易被外部爬蟲抓進索引。</li>
      <li><strong>軟 404（Soft 404）混淆判斷：</strong>部分單頁應用設定會把不存在的路徑全部導回首頁並回傳 HTTP 200，導致搜尋引擎把大量無效連結當成重複首頁處理。</li>
      <li><strong>Sitemap 與實際線上檔案脫鉤：</strong>手動增刪章節後若忘記重產 <code>sitemap.xml</code>，新頁面缺乏主動入口，舊頁面則持續回報失效警告。</li>
    </ul>
  </section>""",
        table_html=r"""<section id="sec-table">
    <h2>核心觀念對照表</h2>
    <table>
      <thead>
        <tr>
          <th>收錄控制項目</th>
          <th>放任預設部署模式</th>
          <th>邊界隔離＋精準索引模式</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td>目錄邊界</td>
          <td>站務文件、原始資料與公開頁面混在同層</td>
          <td><code>gen_sitemap.py</code> 明確排除內部資料夾與非 HTML 資產，只收錄已凍結成品</td>
        </tr>
        <tr>
          <td>網址形態統一</td>
          <td><code>/classical/lunyu/</code> 與 <code>/classical/lunyu/index.html</code> 混用</td>
          <td>全站連結、標準網址標籤與 <code>sitemap.xml</code> 一律統一為明確的 <code>.html</code> 路徑</td>
        </tr>
        <tr>
          <td>無效路徑處理</td>
          <td>全部靜默轉址回首頁（假 200）</td>
          <td>真實不存在的路徑回傳標準 404 狀態，不製造大量重複內容訊號</td>
        </tr>
        <tr>
          <td>版本快取更新</td>
          <td>依賴瀏覽器自然過期，修改後難以確認是否生效</td>
          <td>透過 Git Commit 觸發 Cloudflare Pages 原子化部署，並以腳本實測線上標頭</td>
        </tr>
      </tbody>
    </table>
  </section>""",
        sec1_html=r"""<section id="sec-1">
    <h2>1. 核心原理與機制拆解：原子化部署與 Sitemap 白名單過濾</h2>
    <p>Cloudflare Pages 的核心優勢在於「每次 Git Push 都是一次完整的原子化快照部署」。當新版本建置完成後，全球邊緣節點會瞬間切換到最新產出的靜態檔案集合，不會出現一半舊版、一半新版的過渡狀態。</p>
    <p>為了讓搜尋引擎把抓取配額（Crawl Budget）百分之百集中在高價值知識頁，<code>sitemap.xml</code> 必須採取嚴格的白名單產生機制：只掃描經過本機結構驗收的公開目錄（首頁、系統教學、古典館藏與站長策略），並為每筆網址填入該檔案真實的最後修改日期（<code>&lt;lastmod&gt;</code>），讓 Search Console 能精準辨識哪些頁面剛有實質更新。</p>
  </section>""",
        sec2_html=r"""<section id="sec-2">
    <h2>2. 實務細節與常見誤區：內鏈一致性與目錄索引頁角色</h2>
    <p>在維護多層級靜態知識庫時，三個細節最能拉開索引品質差距：</p>
    <ul>
      <li><strong>所有站內超連結都指向標準網址本尊：</strong>從麵包屑、上下篇按鈕到系列目錄頁，全部直接連結到帶有 <code>.html</code> 的完整路徑，不製造需要二次 301 轉址的中繼連結。</li>
      <li><strong>書目首頁與館藏首頁承擔集線器（Hub）任務：</strong>每一本典籍的 <code>index.html</code> 都要清楚列出所有已凍結章節的摘要與直達連結，確保新章節一旦上線，就立刻獲得來自上層目錄頁的穩定權重傳遞。</li>
      <li><strong>資料層 JSON 與表現層 HTML 職責分離：</strong>原始內容存放在 <code>data/</code> 目錄作為產線輸入，網頁則輸出為純靜態 HTML，讓任何搜尋引擎爬蟲無需執行複雜前端腳本即可讀取完整正文。</li>
    </ul>
    <div class="callout">實務原則：Sitemap 不是倉庫檔案總表，而是站長向搜尋引擎遞交的「精選推薦清單」，只放入結構完整、值得長期收錄的頁面。</div>
  </section>""",
        sec3_html=r"""<section id="sec-3">
    <h2>3. 完整可複製執行的實戰腳本：Sitemap 網址與線上狀態交叉比對器</h2>
    <p>每次推送新頁面後，可執行這段 PowerShell 7.7 腳本，直接讀取本機 <code>sitemap.xml</code> 內的每一筆 <code>&lt;loc&gt;</code> 網址，逐一驗證線上是否全數回傳 HTTP 200：</p>
    <pre><code>$ErrorActionPreference = "Stop"
[xml]$sm = Get-Content -LiteralPath "C:\Users\User\ahpal-library\sitemap.xml" -Raw -Encoding utf8
$urls = $sm.urlset.url.loc
Write-Host "準備檢查 Sitemap 內共 $($urls.Count) 筆網址..." -ForegroundColor Cyan

foreach ($u in $urls) {
    $r = Invoke-WebRequest -Uri $u -UseBasicParsing -TimeoutSec 15
    if ($r.StatusCode -ne 200) {
        Write-Warning "非 200 回應: $u -> $($r.StatusCode)"
    }
}
Write-Host "全部 $($urls.Count) 筆 Sitemap 網址線上 HTTP 200 驗證通過。" -ForegroundColor Green</code></pre>
  </section>""",
        sec4_html=r"""<section id="sec-4">
    <h2>4. 常見踩雷與排查清單</h2>
    <ul>
      <li><strong>踩雷一：在專案內建立含中文或空白的內部筆記資料夾並一起推上公開倉庫。</strong><br>排查方式：將站務內部文件列為版本控制排除對象，或在提交前明確指定公開目錄路徑，不讓未公開版本進入線上公開路徑。</li>
      <li><strong>踩雷二：頁面內的標準網址標籤與 <code>sitemap.xml</code> 裡的網址大小寫或結尾不一致。</strong><br>排查方式：由同一份設定常數 <code>SITE_BASE = "https://library.ahpal.com"</code> 統一組裝所有網址，杜絕手工拼字誤差。</li>
      <li><strong>踩雷三：剛推送完立刻檢查線上網址卻看到舊內容。</strong><br>排查方式：先確認 GitHub Actions 與 Cloudflare Pages 建置狀態燈號轉綠後，再執行巡檢腳本驗證。</li>
    </ul>
  </section>""",
        sec5_html=r"""<section id="sec-5">
    <h2>5. 適用與不適用邊界</h2>
    <p><strong>適用情境：</strong>適合部署於 Cloudflare Pages、GitHub Pages 或任何靜態 CDN 節點的知識型網站、教學文檔庫與數位典藏站，特別適合重視長期自然搜尋流量與低維護成本的站長。</p>
    <p><strong>不適用情境：</strong>若頁面內容屬於每位登入會員專屬的個人化後台（例如個人訂單或私密訊息），則不應放入公開 <code>sitemap.xml</code>，而應透過驗證機制與 <code>noindex</code> 標記隔離。</p>
  </section>""",
        ref_html=r"""<ul>
      <li><a href="https://library.ahpal.com/sitemap.xml">雅寶圖書館標準網站地圖（sitemap.xml）</a></li>
      <li><a href="https://library.ahpal.com/strategy/lesson-1.html">站長策略第 1 課：多子網域知識架構、Canonical 邊界與凍結發布紀律</a></li>
      <li><a href="https://library.ahpal.com/strategy/lesson-2.html">站長策略第 2 課：全網域 RSS 燈塔訊號網與自動化巡檢管線</a></li>
    </ul>""",
        prev_href="https://library.ahpal.com/strategy/lesson-2.html",
        prev_text="← 上一課：第 2 課 全網域 RSS 燈塔訊號網與自動化巡檢管線",
        next_href="https://library.ahpal.com/strategy/lesson-4.html",
        next_text="下一課：第 4 課 付費 API 批量內容產線的 JSON Schema 規範與品質閘門 →",
    )

    l4_html = _render_lesson(
        lesson_no=4,
        slug="lesson-4",
        title="站長策略第 4 課：付費 API 批量內容產線的 JSON Schema 規範與品質閘門",
        description="說明如何先以 3 至 5 篇人工黃金樣板定型結構，再透過嚴格的 JSON Schema 驗證、自動化退件規則與分批凍結機制，安全放大付費 API 內容產能。",
        meta_line="站長實務系列・AI 批量產線與品質控制｜適用環境：Python 3.11 + JSON Schema + 靜態站生成器",
        pain_html=r"""<section id="sec-pain">
    <h2>開頭痛點：為什麼直接叫語言模型「一次生成整本 HTML」最後一定會失控？</h2>
    <p>當站長準備從手工撰寫邁向付費 API 批量擴充（例如一次生成數十篇典籍導讀或技術單元）時，最常犯的錯誤就是直接讓模型輸出整份完整 HTML。只要生成數量超過十篇，各種結構漂移就會接踵而來：</p>
    <ul>
      <li><strong>版面樣式與導覽列走樣：</strong>模型偶爾會自行改寫 CSS 類別名稱、漏掉麵包屑導覽，甚至在頁尾重複塞入多餘的廣告或宣告標籤。</li>
      <li><strong>思考過程與口頭禪混入正文：</strong>若缺乏後處理過濾，模型有時會把「好的，以下為您生成……」或規劃提示詞直接寫進網頁段落裡。</li>
      <li><strong>局部節錄與全篇標示混淆：</strong>批量生成古籍章節時，模型容易在未收錄全篇的情況下誤寫成「全文完整解析」，破壞館藏公信力。</li>
    </ul>
  </section>""",
        table_html=r"""<section id="sec-table">
    <h2>核心觀念對照表</h2>
    <table>
      <thead>
        <tr>
          <th>批量生產環節</th>
          <th>直接讓模型輸出整頁 HTML</th>
          <th>黃金樣板＋JSON 資料驅動產線</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td>模型輸出格式</td>
          <td>自由發揮的整段 HTML 原始碼</td>
          <td>嚴格受限的純 JSON 結構（僅填寫原文、導讀、詞解等內容欄位）</td>
        </tr>
        <tr>
          <td>版型與導覽控制</td>
          <td>每頁由模型重新拼裝，容易漏標籤</td>
          <td>由經過驗證的 Python 渲染器統一套版，保證全站 100% 一致</td>
        </tr>
        <tr>
          <td>品質驗收方式</td>
          <td>人工逐頁打開瀏覽器肉眼檢查</td>
          <td>自動化品質閘門檢查字數下限、禁用詞、必填陣列長度與標籤數量</td>
        </tr>
        <tr>
          <td>上線節奏</td>
          <td>一次生成上百頁直接整包推上線</td>
          <td>先建 3～5 篇黃金樣板定型，再以每批 5～10 篇小批量驗收凍結</td>
        </tr>
      </tbody>
    </table>
  </section>""",
        sec1_html=r"""<section id="sec-1">
    <h2>1. 核心原理與機制拆解：先立 3～5 篇黃金樣板，再做資料與版型解耦</h2>
    <p>要讓付費 API 成為高效率且零失誤的內容引擎，第一步不是急著寫批量呼叫迴圈，而是先手工打磨出 <strong>3 到 5 篇黃金樣板（Golden Samples）</strong>。這些樣板一方面用來驗證最終 HTML 在桌機與手機上的閱讀體驗，另一方面也直接成為提供給模型的 Few-Shot 結構範例。</p>
    <p>在產線架構上，必須把「內容資料（JSON）」與「網頁版型（Python 渲染器）」徹底拆開。API 只需要專注產出符合規範的 JSON 物件（例如 <code>chapter_title</code>、<code>is_excerpt</code>、<code>original_text</code>、<code>guide_paragraphs</code> 與 <code>glossary</code>），所有 HTML 骨架、導覽列、標準網址與廣告宣告全部交由決定性的 Python 程式組裝，從根源杜絕版面走樣。</p>
  </section>""",
        sec2_html=r"""<section id="sec-2">
    <h2>2. 實務細節與常見誤區：自動化品質閘門（Quality Gate）的五道防線</h2>
    <p>當付費 API 回傳一批 JSON 資料準備寫入倉庫前，自動化腳本必須先執行五道程式化檢查，任何一項不通過就直接退件重算，絕不進入 HTML 渲染階段：</p>
    <ul>
      <li><strong>欄位完整性與型別檢查：</strong>確認標題、導讀段落陣列（至少 2 段）與詞解陣列（至少 3 條）皆非空值，且沒有多餘的未知鍵值。</li>
      <li><strong>字數與深度下限檢查：</strong>導讀總字數低於設定門檻（例如古典單章導讀低於 180 字、深度教學低於 1500 字）直接判定為內容過於單薄。</li>
      <li><strong>簡體字與對話殘留過濾：</strong>掃描是否夾雜模型對話口頭禪或常見簡體字形，確保全站維持純淨繁體中文語境。</li>
      <li><strong>局部節錄強制標記檢查：</strong>只要屬於精選節錄篇章，<code>is_excerpt</code> 必須為布林值 <code>true</code>，且 <code>excerpt_note</code> 必須清楚說明收錄範圍。</li>
      <li><strong>渲染後結構二次驗證：</strong>生成 HTML 後再次確認每頁只有一組標準網址宣告、一組廣告腳本與完整的結尾標籤。</li>
    </ul>
    <div class="callout">實務原則：付費 API 負責高效率填寫結構化知識，Python 渲染器負責百分之百穩定的版面秩序，兩者各司其職才能兼顧產能與品質。</div>
  </section>""",
        sec3_html=r"""<section id="sec-3">
    <h2>3. 完整可複製執行的實戰腳本：古典 JSON 批量資料品質閘門</h2>
    <p>這段 Python 驗證器可直接接在付費 API 批量產出之後，逐一檢查每本典籍 JSON 檔案內的所有章節是否符合黃金樣板規範：</p>
    <pre><code>import json
from pathlib import Path
import re

FORBIDDEN = re.compile(r"(以下為您|好的，|思考過程|字數規劃|顺着|从来|结构：)")

def validate_book_json(json_file: Path) -> None:
    data = json.loads(json_file.read_text(encoding="utf-8"))
    chapters = data.get("chapters", [])
    assert len(chapters) >= 1, f"{json_file.name}: 缺少 chapters"

    for ch in chapters:
        slug = ch.get("slug", "unknown")
        assert ch.get("original_text"), f"{slug}: original_text 不可為空"
        guides = ch.get("guide_paragraphs", [])
        glossary = ch.get("glossary", [])
        assert len(guides) >= 2, f"{slug}: 導讀至少需 2 段"
        assert len(glossary) >= 3, f"{slug}: 詞解至少需 3 條"
        joined = "".join(guides) + "".join(x.get("meaning", "") for x in glossary)
        assert len(joined) >= 150, f"{slug}: 導讀與詞解總字數過短"
        assert not FORBIDDEN.search(joined), f"{slug}: 偵測到禁用殘留字詞"

    print(f"[GATE PASS] {json_file.name} ({len(chapters)} chapters)")</code></pre>
  </section>""",
        sec4_html=r"""<section id="sec-4">
    <h2>4. 常見踩雷與排查清單</h2>
    <ul>
      <li><strong>踩雷一：API 回傳的 JSON 外層包了 Markdown 程式碼圍欄（<code>```json ... ```</code>）導致 <code>json.loads()</code> 報錯。</strong><br>排查方式：在解析前先用正則剝除首尾的程式碼圍欄標記，或直接啟用 API 的 Structured Outputs（JSON Schema 強制模式）。</li>
      <li><strong>踩雷二：批量新增章節後，上一章的 <code>next_chapter</code> 指標忘記指向新章節。</strong><br>排查方式：在寫入 JSON 後執行一段鏈結重算函式，自動依照陣列順序重寫每章的 <code>prev_chapter</code> 與 <code>next_chapter</code>，避免斷鏈。</li>
      <li><strong>踩雷三：單次批量生成數量過大，出現重複選題或段落高度雷同。</strong><br>排查方式：每次呼叫 API 時把既有章節標題清單一併傳入排除列表，並以每批 5 篇為單位進行增量凍結。</li>
    </ul>
  </section>""",
        sec5_html=r"""<section id="sec-5">
    <h2>5. 適用與不適用邊界</h2>
    <p><strong>適用情境：</strong>適合已有 3～5 篇黃金樣板、資料結構高度一致的系列化知識庫（例如古籍導讀、指令手冊、詞條百科與標準化實務指南），能安全地將產能放大數十倍。</p>
    <p><strong>不適用情境：</strong>若文章屬於高度客製化的調查報導、需要第一手現場採訪或每次版面視覺設計都完全不同的專題特輯，則不適合套用固定 JSON Schema 批量生成。</p>
  </section>""",
        ref_html=r"""<ul>
      <li><a href="https://library.ahpal.com/classical/index.html">雅寶圖書館・古典文學三書黃金樣板館藏</a></li>
      <li><a href="https://library.ahpal.com/strategy/lesson-1.html">站長策略第 1 課：多子網域知識架構、Canonical 邊界與凍結發布紀律</a></li>
      <li><a href="https://library.ahpal.com/strategy/lesson-3.html">站長策略第 3 課：Cloudflare Pages 靜態邊緣快取、404 邊界與索引收錄控制</a></li>
    </ul>""",
        prev_href="https://library.ahpal.com/strategy/lesson-3.html",
        prev_text="← 上一課：第 3 課 Cloudflare Pages 靜態邊緣快取與索引收錄控制",
        next_href="https://library.ahpal.com/strategy/index.html",
        next_text="返回站長策略系列目錄（4 / 4 課已完備） →",
    )

    l3_path.write_text(l3_html.strip() + "\n", encoding="utf-8")
    l4_path.write_text(l4_html.strip() + "\n", encoding="utf-8")
    print(f"[STRATEGY OK] {l3_path} ({l3_path.stat().st_size} bytes)")
    print(f"[STRATEGY OK] {l4_path} ({l4_path.stat().st_size} bytes)")

    if l2_path.exists():
        l2_raw = l2_path.read_text(encoding="utf-8")
        old_nav = '<a href="https://library.ahpal.com/strategy/index.html">返回站長策略系列目錄 →</a>'
        new_nav = '<a href="https://library.ahpal.com/strategy/lesson-3.html">下一課：第 3 課 Cloudflare Pages 靜態邊緣快取與索引收錄控制 →</a>'
        if old_nav in l2_raw:
            l2_raw = l2_raw.replace(old_nav, new_nav, 1)
            l2_path.write_text(l2_raw, encoding="utf-8")
            print("[STRATEGY L2] 已更新第 2 課底部下一課導覽連結")

    if idx_path.exists():
        s_idx = idx_path.read_text(encoding="utf-8")
        add_items = (
            '      <li><a href="https://library.ahpal.com/strategy/lesson-3.html">第 3 課：Cloudflare Pages 靜態邊緣快取、404 邊界與索引收錄控制</a></li>\n'
            '      <li><a href="https://library.ahpal.com/strategy/lesson-4.html">第 4 課：付費 API 批量內容產線的 JSON Schema 規範與品質閘門</a></li>'
        )
        if "lesson-3.html" not in s_idx:
            s_idx = s_idx.replace(
                '<li><a href="https://library.ahpal.com/strategy/lesson-2.html">第 2 課：全網域 RSS 燈塔訊號網與自動化巡檢管線</a></li>',
                '<li><a href="https://library.ahpal.com/strategy/lesson-2.html">第 2 課：全網域 RSS 燈塔訊號網與自動化巡檢管線</a></li>\n' + add_items,
                1,
            )
            idx_path.write_text(s_idx, encoding="utf-8")
            print("[STRATEGY IDX OK] 已更新 strategy/index.html 加入第 3、4 課")

    if root_idx_path.exists():
        root_html = root_idx_path.read_text(encoding="utf-8")
        root_html = re.sub(r"站長策略（已上線\s*2\s*/\s*4\s*課）", "站長策略（已上線 4 / 4 課）", root_html)
        root_idx_path.write_text(root_html, encoding="utf-8")
        print("[INDEX] 已更新總館首頁站長策略卡片計數為 4 / 4 課")


if __name__ == "__main__":
    run_seed()
Set-Location -LiteralPath "C:\Users\User\ahpal-library"
$utf8NoBom = [System.Text.UTF8Encoding]::new($false)

# 1. 先備份 strategy 目錄到專案外
$ts = Get-Date -Format "yyyyMMdd_HHmmss"
$backupDir = "C:\Users\User\ahpal-backups\strategy_$ts"
New-Item -ItemType Directory -Path $backupDir -Force | Out-Null
if (Test-Path -LiteralPath "strategy") {
    Copy-Item -LiteralPath "strategy" -Destination (Join-Path $backupDir "strategy") -Recurse -Force
}
$headCommit = (& git rev-parse --short HEAD 2>$null)
Write-Host "[OK] 快照：$backupDir（Git HEAD: $headCommit）" -ForegroundColor Green

# 2. 目標檔
$targetDir  = Join-Path $PWD "strategy"
$targetFile = Join-Path $targetDir "station-governance-full-stack-longform.html"
New-Item -ItemType Directory -Path $targetDir -Force | Out-Null

# 3. 寫入（內容見下方 $html here-string）
$html = @'
<!DOCTYPE html>
<html lang="zh-Hant">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1">
  <title>從單頁到站群：獨立站長的治理全棧方法論——防呆、冷卻、排程、減法與長期信任｜雅寶圖書館</title>
  <meta name="description" content="從單頁思維走向站群治理：防呆三層結構、額度冷卻、排程自洽、分類誠實、短影音導流閉環、多子站分工、減法紀律與 GSC/AdSense 長期資產觀，一篇可當 SOP 的萬字方法論。">
  <meta name="keywords" content="站群治理,防呆備份,快照回滾,額度冷卻,排程自洽,分類誠實,短影音導流,多子站矩陣,減法紀律,Google Search Console,Google AdSense,雅寶圖書館">
  <link rel="canonical" href="https://library.ahpal.com/strategy/station-governance-full-stack-longform.html">
  <script type="application/ld+json">
  {
    "@context": "https://schema.org",
    "@graph": [
      {
        "@type": "Article",
        "headline": "從單頁到站群：獨立站長的治理全棧方法論",
        "description": "防呆三層結構、額度冷卻、排程自洽、分類誠實、短影音導流閉環、多子站分工、減法紀律與 GSC/AdSense 長期資產觀。",
        "inLanguage": "zh-Hant",
        "author": { "@type": "Organization", "name": "雅寶圖書館 · 獨立架構觀點" },
        "publisher": { "@type": "Organization", "name": "雅寶圖書館", "url": "https://library.ahpal.com/" },
        "mainEntityOfPage": { "@type": "WebPage", "@id": "https://library.ahpal.com/strategy/station-governance-full-stack-longform.html" }
      },
      {
        "@type": "BreadcrumbList",
        "itemListElement": [
          { "@type": "ListItem", "position": 1, "name": "圖書館首頁", "item": "https://library.ahpal.com/index.html" },
          { "@type": "ListItem", "position": 2, "name": "站長策略", "item": "https://library.ahpal.com/strategy/index.html" },
          { "@type": "ListItem", "position": 3, "name": "站群治理全棧方法論", "item": "https://library.ahpal.com/strategy/station-governance-full-stack-longform.html" }
        ]
      }
    ]
  }
  </script>
  <style>
    :root{--bg-page:#f5f7fa;--bg-card:#fff;--bg-soft:#f0f4f8;--bg-callout:#f8fafc;--ink:#182230;--ink2:#475569;--muted:#64748b;--navy:#0f3d5e;--accent:#b45309;--teal:#0f766e;--border:#e2e8f0;--shadow:0 6px 24px rgba(15,23,42,.05)}
    *{box-sizing:border-box}html{scroll-behavior:smooth}
    body{margin:0;background:var(--bg-page);color:var(--ink);font-family:"Microsoft JhengHei","PingFang TC","Noto Sans TC",sans-serif;font-size:17px;line-height:1.9}
    .site-header{background:var(--navy);color:#fff;padding:14px 24px;position:sticky;top:0;z-index:100;box-shadow:0 2px 10px rgba(15,23,42,.14)}
    .header-inner{max-width:1120px;margin:0 auto;display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px}
    .brand-title{color:#fff;text-decoration:none;font-weight:700;font-size:1.05rem;letter-spacing:.02em}
    .header-nav{display:flex;flex-wrap:wrap;gap:10px 18px}
    .header-nav a{color:#e2e8f0;text-decoration:none;font-size:.94rem;font-weight:600;padding:4px 8px;border-radius:6px;transition:background .2s,color .2s}
    .header-nav a:hover{background:rgba(255,255,255,.14);color:#fff}
    .page-shell{max-width:960px;margin:28px auto 64px;padding:0 20px}
    .breadcrumb{background:var(--bg-card);border:1px solid var(--border);border-radius:10px;padding:10px 16px;font-size:.92rem;color:var(--ink2);margin-bottom:22px}
    .breadcrumb a{color:var(--navy);text-decoration:none;font-weight:600}
    .breadcrumb a:hover{text-decoration:underline}
    article.essay-card{background:var(--bg-card);border:1px solid var(--border);border-radius:16px;padding:36px 40px;box-shadow:var(--shadow)}
    .essay-eyebrow{display:inline-block;background:#fef3c7;color:#92400e;font-weight:700;font-size:.85rem;padding:4px 12px;border-radius:999px;margin-bottom:14px}
    h1.essay-title{margin:0 0 14px;font-size:2rem;line-height:1.35;color:var(--navy)}
    .essay-subtitle{margin:0 0 20px;font-size:1.08rem;color:var(--ink2);line-height:1.75}
    .essay-meta{display:flex;flex-wrap:wrap;gap:10px 20px;padding:14px 18px;background:var(--bg-callout);border:1px solid var(--border);border-radius:10px;font-size:.9rem;color:var(--ink2);margin-bottom:28px}
    .toc-box{background:var(--bg-soft);border:1px solid #cbd5e1;border-left:5px solid var(--navy);border-radius:12px;padding:20px 24px;margin-bottom:34px}
    .toc-title{margin:0 0 12px;font-size:1.1rem;color:var(--navy);font-weight:700}
    .toc-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:8px 18px;margin:0;padding-left:20px}
    .toc-grid a{color:var(--ink);text-decoration:none;font-size:.95rem;font-weight:600}
    .toc-grid a:hover{color:var(--navy);text-decoration:underline}
    section.chapter{margin-top:44px;padding-top:12px;border-top:1px solid var(--border)}
    section.chapter:first-of-type{margin-top:12px;border-top:none}
    h2.chapter-heading{font-size:1.55rem;line-height:1.38;color:var(--navy);margin:0 0 16px;padding-left:14px;border-left:5px solid var(--accent)}
    h3.sub-heading{font-size:1.22rem;line-height:1.45;color:var(--ink);margin:26px 0 10px}
    p{margin:0 0 16px;text-align:justify}
    ul,ol{margin:0 0 20px;padding-left:24px}li{margin-bottom:8px}
    .thesis-box{background:#f0f9ff;border:1px solid #bae6fd;border-left:5px solid #0369a1;border-radius:10px;padding:18px 22px;margin:22px 0}
    .thesis-label{display:block;font-weight:700;color:#0369a1;margin-bottom:6px;font-size:.96rem}
    .warning-box{background:#fffbeb;border:1px solid #fde68a;border-left:5px solid var(--accent);border-radius:10px;padding:18px 22px;margin:22px 0}
    .warning-label{display:block;font-weight:700;color:var(--accent);margin-bottom:6px;font-size:.96rem}
    .table-wrap{overflow-x:auto;margin:24px 0;border:1px solid var(--border);border-radius:10px}
    table{width:100%;border-collapse:collapse;font-size:.95rem;background:#fff}
    th,td{padding:12px 14px;border-bottom:1px solid var(--border);text-align:left;vertical-align:top}
    th{background:#f1f5f9;color:var(--navy);font-weight:700}
    tr:last-child td{border-bottom:none}
    .site-footer{margin-top:48px;padding:28px 20px;background:#e2e8f0;color:#334155;text-align:center;font-size:.92rem}
    .footer-links{display:flex;flex-wrap:wrap;justify-content:center;gap:10px 20px;margin-bottom:12px}
    .footer-links a{color:var(--navy);text-decoration:none;font-weight:600}
    .footer-links a:hover{text-decoration:underline}
    @media(max-width:768px){article.essay-card{padding:22px 18px;border-radius:12px}h1.essay-title{font-size:1.55rem}h2.chapter-heading{font-size:1.3rem}body{font-size:16px}}
  </style>
</head>
<body>
  <header class="site-header">
    <div class="header-inner">
      <a class="brand-title" href="https://library.ahpal.com/index.html">雅寶圖書館 · 站長策略專文</a>
      <nav class="header-nav" aria-label="主導覽">
        <a href="https://www.ahpal.com/">雅寶首頁</a>
        <a href="https://library.ahpal.com/index.html">圖書館總館</a>
        <a href="https://library.ahpal.com/strategy/index.html">站長策略</a>
        <a href="https://tools.ahpal.com/">工具箱</a>
        <a href="https://wiki.ahpal.com/">百科全書</a>
      </nav>
    </div>
  </header>

  <main class="page-shell">
    <nav class="breadcrumb" aria-label="麵包屑導覽">
      <a href="https://library.ahpal.com/index.html">圖書館總館</a> &gt;
      <a href="https://library.ahpal.com/strategy/index.html">站長策略</a> &gt;
      <span>站群治理全棧方法論</span>
    </nav>

    <article class="essay-card">
      <span class="essay-eyebrow">獨立架構觀點 · 站群治理萬字方法論</span>
      <h1 class="essay-title">從單頁到站群：獨立站長的治理全棧方法論——防呆、冷卻、排程、減法與長期信任</h1>
      <p class="essay-subtitle">
        當你只有一頁，問題是「怎麼寫好」；當你有了十頁、百頁、多個子站，問題就變成「怎麼讓它們一起活得久」。這篇不是感想，而是一套可被檢驗、可被交接、可被當成 SOP 的治理框架：從防呆三層、冷卻節奏、排程自洽、分類誠實，到短影音導流閉環、多子站分工、減法紀律與 GSC／AdSense 的長期資產觀。
      </p>

      <div class="essay-meta">
        <span><strong>定位：</strong>方法論總綱（與「今日實戰感想」互補）</span>
        <span><strong>核心主軸：</strong>防呆、冷卻、排程、誠實、減法、信任</span>
        <span><strong>適用對象：</strong>獨立站長、內容團隊、自動化管線維護者</span>
      </div>

      <aside class="toc-box" aria-label="文章目錄">
        <h2 class="toc-title">全文章節導覽</h2>
        <ol class="toc-grid">
          <li><a href="#sec-1">一、為什麼單頁思維會讓站群失控</a></li>
          <li><a href="#sec-2">二、防呆的三層結構：快照、檢查、回滾</a></li>
          <li><a href="#sec-3">三、冷卻規則：把「額度用光」變成節奏設計</a></li>
          <li><a href="#sec-4">四、排程自洽：時間軸、庫存與循環週期的一致性</a></li>
          <li><a href="#sec-5">五、分類誠實：邊界感決定站群的長期信任</a></li>
          <li><a href="#sec-6">六、短影音與圖文的閉環：導流不是口號，是動線設計</a></li>
          <li><a href="#sec-7">七、多子站矩陣：主站、圖書館、百科、工具箱的分工原則</a></li>
          <li><a href="#sec-8">八、減法紀律：砍掉重試、套話與雜訊的具體做法</a></li>
          <li><a href="#sec-9">九、GSC 與 AdSense 的長期資產觀</a></li>
          <li><a href="#sec-10">十、寫給下一個接手的人：站群治理的十條日常守則</a></li>
        </ol>
      </aside>

      <section class="chapter" id="sec-1">
        <h2 class="chapter-heading">一、為什麼單頁思維會讓站群失控</h2>
        <p>單頁思維的核心假設是「這一頁寫好就好」。在只有一頁、兩頁的時候，這個假設幾乎不會出錯；但當頁數從個位數長到十位數、百位數，甚至拆成多個子網域之後，單頁思維就會開始反噬。原因不是你不夠努力，而是單頁思維只處理「局部最優」，沒有處理「全域一致性」。</p>
        <p>局部最優的典型症狀有三個。第一，版面各自為政：A 頁有完整導航與麵包屑，B 頁只有一條細線，C 頁甚至沒有頁尾。第二，規則各自解讀：同樣是 canonical，有人寫絕對網址、有人寫相對路徑、有人前後不一致。第三，維護成本指數上升：每次改一個共用元素，就要手動改 N 個地方，漏改一個就出現「一頁新、一頁舊」的裂縫。</p>
        <p>站群治理的第一個轉念，是把「頁」當成「系統中的節點」而不是「獨立的作品」。節點有兩個特性：它必須遵守共同的介面規範，也必須能被系統自動巡檢。當你把每一頁都視為節點，你就會開始問：這頁的 canonical 是否唯一？這頁是否被 sitemap 收錄？這頁的導航是否與其他頁一致？這些問題一旦變成常態檢查，站群才不會在無聲中失控。</p>
        <div class="thesis-box"><span class="thesis-label">本章核心</span>單頁思維問「這頁好不好」，站群思維問「這頁放進系統後，會不會讓整個系統變差」。</div>
      </section>

      <section class="chapter" id="sec-2">
        <h2 class="chapter-heading">二、防呆的三層結構：快照、檢查、回滾</h2>
        <p>防呆不是一句口號，而是一套可操作的三層結構。第一層是快照：在任何會改動檔案的操作之前，先把目標目錄複製到專案外，並記下當下的 Git HEAD。第二層是檢查：在寫入前後各做一次驗證，例如內容長度是否合理、關鍵標記是否存在、檔案大小是否落在預期區間。第三層是回滾：一旦檢查失敗，能立刻從快照或 Git 還原，而不是靠記憶重打。</p>
        <p>這三層缺一不可。只有快照沒有檢查，你會拿到一份「備份了但不知道壞在哪」的存檔；只有檢查沒有快照，你會知道壞了卻救不回來；只有快照與檢查沒有回滾演練，真正出事時你還是會慌。三層齊備，才是真正的防呆。</p>
        <div class="table-wrap">
          <table>
            <thead><tr><th>層級</th><th>具體做法</th><th>失敗時的代價</th></tr></thead>
            <tbody>
              <tr><td>快照</td><td>改動前複製到專案外、記錄 Git HEAD</td><td>沒有快照 → 只能靠記憶重建</td></tr>
              <tr><td>檢查</td><td>寫入前後驗長度、關鍵標記、檔案大小</td><td>沒有檢查 → 壞檔無聲上線</td></tr>
              <tr><td>回滾</td><td>Git revert / checkout 或從快照還原</td><td>沒有回滾 → 小錯變成大災難</td></tr>
            </tbody>
          </table>
        </div>
        <div class="warning-box"><span class="warning-label">實戰提醒</span>曾經有一次，腳本因為外部模板不存在，把六篇正常文章寫成 0 bytes 並推上遠端。事後能在一分鐘內救回，靠的不是運氣，而是「快照＋Git 歷史」這兩層同時存在。</div>
      </section>

      <section class="chapter" id="sec-3">
        <h2 class="chapter-heading">三、冷卻規則：把「額度用光」變成節奏設計</h2>
        <p>生成工具的額度限制，對內容產線來說不是意外，而是常態。多數人遇到額度用光的第一反應是狂按重試，但重試通常只會讓限制更嚴、節奏更亂。真正有效的做法，是把「冷卻」視為產線設計的一部分，而不是突發事件。</p>
        <p>具體來說，可以把產線拆成「生成段」與「消化段」。生成段負責產出素材，消化段負責校對、排版、上架與導流。當生成段被冷卻時，消化段仍然可以運作：整理腳本、拆解分鏡、寫好字卡、補齊圖文、檢查內部連結。等待不再是空轉，而是把時間移到另一條有價值的軌道上。</p>
        <p>更進一步，可以把冷卻週期寫進排程表。例如：每週固定兩天為生成日，其餘為消化日；生成日衝量、消化日打磨。這樣一來，額度用光就不再是「今天不能做事」，而是「今天本來就該做另一件事」。</p>
        <div class="thesis-box"><span class="thesis-label">本章核心</span>冷卻不是中止，而是把節奏從「被工具決定」改成「由你決定」。</div>
      </section>

      <section class="chapter" id="sec-4">
        <h2 class="chapter-heading">四、排程自洽：時間軸、庫存與循環週期的一致性</h2>
        <p>排程最常見的錯誤，不是排得不夠滿，而是排得「看起來很滿、實際跑不動」。典型症狀包括：起跑日就排了尚未生成帳號的上傳時段、同一份表混用兩套循環週期、忽略多帳號環境與重複風險。這些問題的共同點，是時間軸與庫存邏輯沒有對齊。</p>
        <p>自洽的排程有三個原則。第一，先建庫存再排消化：前幾個批次要先墊出足夠存量，後面的上傳時段才有素材可用。第二，單一循環主軸：生成日與消化天數要用同一套邏輯，不要前後混用不同週期。第三，檔名與去重規則寫清楚：同一支影片不重複多帳亂發，避免稀釋頻道表現。</p>
        <div class="table-wrap">
          <table>
            <thead><tr><th>排程盲點</th><th>後果</th><th>修正作法</th></tr></thead>
            <tbody>
              <tr><td>起跑日就排未生成帳號的上傳</td><td>無庫存可上，時段空轉</td><td>先建初始庫存再排消化</td></tr>
              <tr><td>同一份表混用兩套循環週期</td><td>今天該生哪組、該上第幾批容易混淆</td><td>統一單一循環主軸</td></tr>
              <tr><td>忽略多帳號環境與重複風險</td><td>觸發限制、重複片影響表現</td><td>環境隔離＋檔名管理＋去重</td></tr>
            </tbody>
          </table>
        </div>
      </section>

      <section class="chapter" id="sec-5">
        <h2 class="chapter-heading">五、分類誠實：邊界感決定站群的長期信任</h2>
        <p>分類不是裝飾，而是對讀者的承諾。當讀者點進「生活採買與避坑」，他期待看到的是折抵門檻、單價比對、保存細節與申訴防呆；如果點進去卻混進旅遊攻略或程式教學，他對整個站點的信任就會開始鬆動。短期看，分類塞滿好像很熱鬧；長期看，主題信號被稀釋，搜尋引擎與廣告系統也會對整站品質打折扣。</p>
        <p>邊界感還體現在「寧缺勿濫」。少發一篇勉強湊數的稿子，不會讓網站少一塊天；但多發一篇文不對題或品質低落的頁面，卻可能拉低整區的可信度。守住邊界與誠實，才是對站點最好的保護。</p>
        <div class="warning-box"><span class="warning-label">分類誠實的代價與回報</span>代價是短期篇數成長變慢；回報是長期主題信號更集中、讀者回訪率更高、廣告與搜尋系統對整站評價更穩定。</div>
      </section>

      <section class="chapter" id="sec-6">
        <h2 class="chapter-heading">六、短影音與圖文的閉環：導流不是口號，是動線設計</h2>
        <p>短影音與圖文不是互相取代，而是互相成全。12 秒短影音負責在極短時間內抓住目光、建立記憶點與好奇心；圖文頁面負責承接真正想動手做、想查比例、想看細節的人。兩者之間如果沒有清楚的動線設計，導流就只是口號。</p>
        <p>閉環的關鍵有三個對齊。第一，名稱對齊：短影音標題與文章標題要指向同一個主題，不要一邊叫「超商點數折抵」、一邊叫「便利商店紅利使用」。第二，重點對齊：短影音強調的三個檢查點，應該就是文章裡的三個小節，觀眾點進來才不會有落差。第三，動線對齊：短影音說明欄、置頂留言、文章內的影片區塊，三者要互相指向對方，形成可雙向往返的路徑。</p>
        <div class="thesis-box"><span class="thesis-label">本章核心</span>短影音是鉤子，圖文是網子；鉤子要準，網子要密，兩者縫在同一條線上，導流才會真的發生。</div>
      </section>

      <section class="chapter" id="sec-7">
        <h2 class="chapter-heading">七、多子站矩陣：主站、圖書館、百科、工具箱的分工原則</h2>
        <p>多子站不是為了看起來壯觀，而是為了讓不同性質的內容各自擁有最適合的環境。主站負責門面與時效性內容，圖書館負責長青知識與深度教學，百科負責詞條與檢索型內容，工具箱負責互動型小工具。四者若混在一起，就會出現「首頁塞滿教學文、百科裡混進新聞」的混亂。</p>
        <p>分工的原則可以用三個問題判斷：這內容的保鮮期有多長？這內容的使用情境是「查」還是「讀」還是「用」？這內容未來最可能被誰引用？保鮮期短、使用情境是「讀」、被引用機率低的，放主站；保鮮期長、情境是「讀」、被引用機率高的，放圖書館；情境是「查」的放百科；情境是「用」的放工具箱。</p>
        <div class="table-wrap">
          <table>
            <thead><tr><th>子站</th><th>核心任務</th><th>適合內容</th><th>不適合內容</th></tr></thead>
            <tbody>
              <tr><td>主站</td><td>門面與時效</td><td>新聞、快訊、活動</td><td>長篇教學、古籍原文</td></tr>
              <tr><td>圖書館</td><td>長青知識</td><td>深度教學、策略、食譜</td><td>即時新聞、互動工具</td></tr>
              <tr><td>百科</td><td>詞條檢索</td><td>名詞解釋、概念索引</td><td>長篇評論、教學流程</td></tr>
              <tr><td>工具箱</td><td>互動工具</td><td>計算器、產生器、檢查器</td><td>純文字長文、新聞</td></tr>
            </tbody>
          </table>
        </div>
      </section>

      <section class="chapter" id="sec-8">
        <h2 class="chapter-heading">八、減法紀律：砍掉重試、套話與雜訊的具體做法</h2>
        <p>做系統與寫作久了，很容易陷入「什麼都想加一點」的慣性：多加一層重試、多塞幾句客套、多堆幾個形容詞。結果系統變得笨重難查，文章變得冗長卻沒有實質增量。減法紀律不是少做，而是把資源集中在真正會產生差異的地方。</p>
        <ol>
          <li><strong>砍掉盲目重試：</strong>根本條件沒修好之前，反覆重試只是浪費時間與額度。先做確定性清理與條件判斷，再決定要不要重試。</li>
          <li><strong>砍掉空洞套話：</strong>那些放進任何主題都能成立的官腔與廢話，只會拉長篇幅、稀釋重點。刪掉之後剩下的才是真觀點。</li>
          <li><strong>砍掉干擾雜訊：</strong>版面、導覽與說明都要服務於閱讀與理解。讓核心內容清楚浮現，比什麼都重要。</li>
        </ol>
        <div class="thesis-box"><span class="thesis-label">本章核心</span>減法不是變少，而是讓每一個留下的元素都值得存在。</div>
      </section>

      <section class="chapter" id="sec-9">
        <h2 class="chapter-heading">九、GSC 與 AdSense 的長期資產觀</h2>
        <p>談到 Google Search Console 與 Google AdSense，很多人總想找捷徑或猜測某個小技巧能不能立刻見效。但這兩套系統背後看重的其實都很樸素：搜尋引擎希望把使用者帶往清楚、唯一、原創、有價值且結構乾淨的頁面；廣告系統希望把廣告放在內容完整、閱讀體驗健康、主題明確且值得信任的環境裡。</p>
        <p>當你把每一篇內容都當成一份要留給未來讀者看的長期資產，而不是應付交差的免洗品時，canonical、sitemap、內部連結、標題階層與版面留白就會自然往正確的方向靠攏。這不是討好誰，而是讓網站本身具備成為好資產的條件。</p>
        <p>更具體地說，長期資產觀會改變三個決策。第一，你不會為了衝篇數而發文不對題的內容。第二，你會願意花時間把 canonical 與 sitemap 做對，因為那是資產的門牌。第三，你會把「讀者十年後還會不會想看這頁」當成選題標準，而不是「這頁這週會不會有流量」。</p>
      </section>

      <section class="chapter" id="sec-10">
        <h2 class="chapter-heading">十、寫給下一個接手的人：站群治理的十條日常守則</h2>
        <p>如果你明天要接手這個站群，我不會給你一份幾百頁的規格書，我會給你這十條守則。它們不是理論，而是從一次次失誤與修正裡濃縮出來的肌肉記憶。</p>
        <ol>
          <li><strong>先備份，再動手。</strong>任何會改檔案的操作，先建快照、記 HEAD。</li>
          <li><strong>先驗收，再擴充。</strong>一篇沒驗收完，不要開第二篇。</li>
          <li><strong>先減法，再求快。</strong>砍掉重試、套話與雜訊，再談產能。</li>
          <li><strong>canonical 唯一、sitemap 收錄、內部連結成環。</strong>三件事沒做對，等於沒上線。</li>
          <li><strong>分類要誠實。</strong>不對題的內容不硬塞，寧缺勿濫。</li>
          <li><strong>排程要自洽。</strong>時間軸、庫存與循環週期必須對得起來。</li>
          <li><strong>冷卻要設計。</strong>額度用光不是中止，是換軌道。</li>
          <li><strong>短影音與圖文要對齊。</strong>名稱、重點、動線三者一致，導流才成立。</li>
          <li><strong>多子站要有邊界。</strong>用保鮮期、情境與引用機率決定內容落點。</li>
          <li><strong>把每頁當長期資產。</strong>十年後還會被讀的頁，才值得現在花時間。</li>
        </ol>
        <p>站群治理沒有終點，只有一輪又一輪的校準。只要每一步都踩穩在真實的回饋與可驗證的結果上，哪怕每天只往前推進一小格，累積起來也會是一座真正經得起時間考驗的知識庫。</p>
        <div class="thesis-box"><span class="thesis-label">全文總結</span>防呆讓你敢動手，冷卻讓你不亂跑，排程讓你不空轉，誠實讓你走得遠，減法讓你走得輕，長期資產觀讓你走得久。</div>
      </section>
    </article>
  </main>

  <footer class="site-footer">
    <div class="footer-links">
      <a href="https://www.ahpal.com/">雅寶首頁</a>
      <a href="https://library.ahpal.com/index.html">圖書館總館</a>
      <a href="https://library.ahpal.com/strategy/index.html">站長策略</a>
      <a href="https://tools.ahpal.com/">工具箱</a>
      <a href="https://wiki.ahpal.com/">百科全書</a>
    </div>
    <div>雅寶圖書館 · 站長策略專文 · 站群治理全棧方法論</div>
  </footer>
</body>
</html>
'@

# 4. 防呆：內容長度與檔案大小雙重檢查
if ([string]::IsNullOrWhiteSpace($html) -or $html.Length -lt 5000) {
    throw "HTML 內容異常或過短，已中止寫入。"
}
[System.IO.File]::WriteAllText($targetFile, $html, $utf8NoBom)
$info = Get-Item -LiteralPath $targetFile
if ($info.Length -lt 5000) {
    throw "寫入後檔案過小（$($info.Length) bytes），請檢查。"
}
Write-Host "[OK] 已寫入：$($info.FullName)（$($info.Length) bytes）" -ForegroundColor Green
Write-Host "[OK] 備份快照：$backupDir" -ForegroundColor Cyan
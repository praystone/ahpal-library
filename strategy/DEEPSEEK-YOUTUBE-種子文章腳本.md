Set-Location -LiteralPath "C:\Users\User\ahpal-library"
$utf8NoBom = [System.Text.UTF8Encoding]::new($false)

# 1. 先備份 strategy 目錄
$ts = Get-Date -Format "yyyyMMdd_HHmmss"
$backupDir = "C:\Users\User\ahpal-backups\strategy_$ts"
New-Item -ItemType Directory -Path $backupDir -Force | Out-Null
if (Test-Path -LiteralPath "strategy") {
    Copy-Item -LiteralPath "strategy" -Destination (Join-Path $backupDir "strategy") -Recurse -Force
}
$headCommit = (& git rev-parse --short HEAD 2>$null)
Write-Host "[OK] 快照：$backupDir（Git HEAD: $headCommit）" -ForegroundColor Green

# 2. 目標檔（檔名用時間戳）
$targetDir  = Join-Path $PWD "strategy"
$targetFile = Join-Path $targetDir "youtube-channel-strategy-full-report-20261208-063015.html"
New-Item -ItemType Directory -Path $targetDir -Force | Out-Null

# 3. 寫入
$html = @'
<!DOCTYPE html>
<html lang="zh-Hant">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1">
  <title>Paul Kobe 頻道全量數據解讀與未來 90 天治理計劃｜雅寶圖書館</title>
  <meta name="description" content="以 89 支影片完整數據與 YouTube 官方報告為基礎，拆解 Paul Kobe 頻道的流量結構、續看率、縮圖點閱與播放清單缺口，並提出未來 90 天的分類、導流、產線與治理計劃。">
  <meta name="keywords" content="YouTube 數據分析,頻道治理,播放清單,續看率,縮圖點閱率,短影音導流,Paul Kobe,雅寶圖書館">
  <link rel="canonical" href="https://library.ahpal.com/strategy/youtube-channel-strategy-full-report-20261208-063015.html">
  <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-8637791667872348" crossorigin="anonymous"></script>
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
      <span>Paul Kobe 頻道全量數據解讀與未來 90 天治理計劃</span>
    </nav>

    <article class="essay-card">
      <span class="essay-eyebrow">獨立架構觀點 · YouTube 頻道全量數據治理</span>
      <h1 class="essay-title">Paul Kobe 頻道全量數據解讀與未來 90 天治理計劃</h1>
      <p class="essay-subtitle">
        這份報告以 89 支影片的完整統計與 YouTube 官方報告為底，先把「流量從哪裡來、續看率長什麼樣、播放清單為什麼沒發揮作用」講清楚，再提出未來 90 天的分類、導流、產線、工具與治理計劃。它不是感想，而是一份可以直接照表操課的頻道治理藍圖。
      </p>

      <div class="essay-meta">
        <span><strong>資料來源：</strong>89 支影片完整數據（2026-09-08～12-06）＋ YouTube 官方報告（2026-07-11～10-04）</span>
        <span><strong>核心主軸：</strong>流量結構、續看率、播放清單、導流閉環、90 天計劃</span>
        <span><strong>適用對象：</strong>頻道經營者、內容團隊、自動化產線維護者</span>
      </div>

      <aside class="toc-box" aria-label="文章目錄">
        <h2 class="toc-title">全文章節導覽</h2>
        <ol class="toc-grid">
          <li><a href="#sec-1">一、全量數據總覽：頻道現在站在哪裡</a></li>
          <li><a href="#sec-2">二、流量結構拆解：72% 來自 Shorts 動態的意義</a></li>
          <li><a href="#sec-3">三、續看率光譜：旗袍與食譜是兩種完全不同的體質</a></li>
          <li><a href="#sec-4">四、縮圖點閱率：為什麼食譜類多支為 0%</a></li>
          <li><a href="#sec-5">五、播放清單缺口：89 支影片卻幾乎沒有清單觀看</a></li>
          <li><a href="#sec-6">六、觀眾輪廓：55～64 歲為主力，新觀眾佔 99.4%</a></li>
          <li><a href="#sec-7">七、兩種人格的頻道：視覺美學與實用食譜的並存策略</a></li>
          <li><a href="#sec-8">八、播放清單架構：4 個核心清單與導流連結設計</a></li>
          <li><a href="#sec-9">九、未來 90 天行動計劃：從第 1 週到第 13 週</a></li>
          <li><a href="#sec-10">十、工具與產線：Agnes、CapCut 與本機流程</a></li>
          <li><a href="#sec-11">十一、治理指標：每週要看哪五個數字</a></li>
          <li><a href="#sec-12">十二、寫給下一個接手的人：頻道治理十條守則</a></li>
        </ol>
      </aside>

      <section class="chapter" id="sec-1">
        <h2 class="chapter-heading">一、全量數據總覽：頻道現在站在哪裡</h2>
        <p>先把數據攤開。過去三個月（2026 年 9 月 8 日至 12 月 6 日），Paul Kobe 頻道共推出 89 則內容，其中 77 部 Shorts、11 部長篇影片與 1 則貼文。觀看次數達 16,665 次，互動觀看次數 5,164 次，觀看時間 32.09 小時，訂閱淨增 18 人，曝光次數 17,873 次，曝光點閱率 3.08%，平均觀看時間長度 0:20。</p>
        <p>若把時間軸拉長到 YouTube 官方報告的統計區間（2026 年 7 月 11 日至 10 月 4 日），總觀看次數為 14,404 次，互動觀看次數 4,336 次，互動率 30.1%，總觀看時數 25.71 小時，淨訂閱人數 +17（新增 +18、流失 -1），非重複觀眾 3,068 人，YouTube Premium 觀看 2,504 次（10.05 小時）。</p>
        <p>這兩組數據的時間範圍不同，但指向同一個結論：<strong>頻道已經脫離「零流量」階段，進入「有流量但結構未定型」的階段。</strong>這個階段最危險的不是流量不夠，而是「流量進來了，但沒有被接住」。下一章會拆解流量從哪裡來、為什麼沒被接住。</p>
        <div class="table-wrap">
          <table>
            <thead><tr><th>指標</th><th>近 3 個月（9/8～12/6）</th><th>官方報告（7/11～10/4）</th></tr></thead>
            <tbody>
              <tr><td>觀看次數</td><td>16,665</td><td>14,404</td></tr>
              <tr><td>互動觀看次數</td><td>5,164</td><td>4,336</td></tr>
              <tr><td>觀看時間（小時）</td><td>32.09</td><td>25.71</td></tr>
              <tr><td>訂閱淨增</td><td>+18</td><td>+17</td></tr>
              <tr><td>曝光次數</td><td>17,873</td><td>—</td></tr>
              <tr><td>曝光點閱率</td><td>3.08%</td><td>3.11%</td></tr>
              <tr><td>平均觀看時間</td><td>0:20</td><td>0:20</td></tr>
            </tbody>
          </table>
        </div>
      </section>

      <section class="chapter" id="sec-2">
        <h2 class="chapter-heading">二、流量結構拆解：72% 來自 Shorts 動態的意義</h2>
        <p>近 3 個月的流量來源非常集中：Shorts 動態消息 11,993 次觀看（72.0%）、YouTube 頻道頁面 2,988 次（17.9%）、YouTube 搜尋 1,275 次（7.7%）。這三個數字組合起來，勾勒出一個很清楚的畫面：<strong>你的頻道是靠 Shorts 動態在獲取新觀眾，靠頻道頁面在承接部分回訪，搜尋只佔一小塊。</strong></p>
        <p>72% 來自 Shorts 動態，代表演算法願意把你的短片推給新觀眾。這是好事，但也有代價：Shorts 動態的觀眾是「滑過去」的心態，不是「我要找東西」的心態。他們看完一支，很可能就滑下一支，不一定會點進頻道、不一定會看第二支。這就是為什麼你的「非重複觀眾 3,068 人」裡，新觀眾佔 99.4%（3,218 人）、回訪觀眾只佔 0.6%（21 人）。</p>
        <p>17.9% 來自頻道頁面，代表有一部分觀眾是「主動點進頻道」的。這批人是最有價值的，因為他們已經對你的內容產生興趣。但問題是：<strong>他們點進頻道後，看到的是什麼？</strong>如果頻道首頁是零散的影片排列，沒有播放清單、沒有主題分區，他們很可能看一兩支就離開。這就是下一章要談的「續看率」與「播放清單」問題。</p>
        <div class="thesis-box"><span class="thesis-label">本章核心</span>72% 來自 Shorts 動態是「獲客」，17.9% 來自頻道頁是「承接」。獲客已經有了，承接還沒做好。</div>
      </section>

      <section class="chapter" id="sec-3">
        <h2 class="chapter-heading">三、續看率光譜：旗袍與食譜是兩種完全不同的體質</h2>
        <p>把 89 支影片的續看率排開，會看到一個非常清楚的「雙峰分布」：一端是旗袍／視覺類，續看率多在 30%～50% 之間；另一端是食譜類，續看率多在 50%～100% 之間。但兩端的觀看基數完全相反。</p>
        <div class="table-wrap">
          <table>
            <thead><tr><th>類型</th><th>代表影片</th><th>觀看次數</th><th>續看率</th></tr></thead>
            <tbody>
              <tr><td>旗袍視覺</td><td>東方古典旗袍電影感（HY1q7QZPOSM）</td><td>1,471</td><td>42.0%</td></tr>
              <tr><td>旗袍視覺</td><td>青花瓷旗袍靈動姿態（sKu3jZRP8nw）</td><td>1,406</td><td>31.3%</td></tr>
              <tr><td>科幻宮廷</td><td>科幻風 AI 短片（3U18Ov5xZIc）</td><td>1,330</td><td>43.2%</td></tr>
              <tr><td>食譜</td><td>電鍋香菇蒜頭雞湯（zTn6kd4dQJg）</td><td>124</td><td>71.7%</td></tr>
              <tr><td>食譜</td><td>電鍋剝皮辣椒雞湯（WTSWJ1lSaQ0）</td><td>28</td><td>47.1%</td></tr>
              <tr><td>食譜</td><td>九層塔煎蛋（GBqGnB7snw0）</td><td>25</td><td>58.3%</td></tr>
            </tbody>
          </table>
        </div>
        <p>這張表告訴我們兩件事。第一，<strong>食譜類的續看率明顯高於旗袍類</strong>，代表看食譜的人更願意看完、甚至重看。第二，<strong>食譜類的觀看基數只有旗袍類的 1/10 到 1/50</strong>，代表食譜類還沒被推出去。</p>
        <p>這不是「食譜不受歡迎」，而是「食譜還沒有被演算法與觀眾發現」。旗袍類在 9 月密集發布，累積了足夠的曝光與互動，演算法開始推；食譜類在 12 月才密集上線，還在冷啟動階段。這正是為什麼「導流」與「播放清單」現在比「多產片」更重要——你要讓已經進來的觀眾，有路徑看到食譜。</p>
        <div class="warning-box"><span class="warning-label">別誤判</span>食譜續看率高，不代表可以大量產片。續看率高是因為「看的人本來就想做菜」，不是因為「影片特別好看」。真正的成長關鍵，是把這批高意圖觀眾導到 library.ahpal.com 的完整食譜頁。</div>
      </section>

      <section class="chapter" id="sec-4">
        <h2 class="chapter-heading">四、縮圖點閱率：為什麼食譜類多支為 0%</h2>
        <p>看 89 支影片的縮圖點閱率，旗袍類多在 2%～8% 之間，食譜類卻有多支是 0%、0.37%、0.41%、0.57%。這不是隨機現象，而是有結構性原因。</p>
        <p>第一個原因是<strong>曝光太少</strong>。縮圖點閱率的分母是曝光次數，如果一支影片只被推了 50 次，點閱率再高也只有 1～2 次點擊。食譜類在 12 月才上線，曝光還在累積，點閱率自然偏低。</p>
        <p>第二個原因是<strong>縮圖設計</strong>。旗袍類的縮圖是「人＋光影＋青花瓷」，視覺衝擊強；食譜類的縮圖如果只是「一鍋湯」或「一盤菜」，在 Shorts 動態裡很容易被滑過去。12 秒短影音的縮圖，應該抓「動作最精彩的一幀」——例如「起鍋前加鹽」、「蛤蜊開殼瞬間」、「淋醬收汁」——而不是「成品照」。</p>
        <div class="table-wrap">
          <table>
            <thead><tr><th>類型</th><th>代表影片</th><th>縮圖點閱率</th><th>可能原因</th></tr></thead>
            <tbody>
              <tr><td>旗袍</td><td>東方古典旗袍電影感（HY1q7QZPOSM）</td><td>8.58%</td><td>視覺衝擊強、曝光足夠</td></tr>
              <tr><td>旗袍</td><td>月夜典雅旗袍女神（aaJttDIJBJo）</td><td>5.32%</td><td>標題與縮圖一致</td></tr>
              <tr><td>食譜</td><td>電鍋香菇蒜頭雞湯（zTn6kd4dQJg）</td><td>4.95%</td><td>標題有「起鍋前再加鹽」亮點</td></tr>
              <tr><td>食譜</td><td>蝦仁滑蛋（bXtoGNns3_Q）</td><td>0.37%</td><td>曝光少、縮圖無亮點</td></tr>
              <tr><td>食譜</td><td>酸辣高麗菜（D4832MjWc6g）</td><td>0%</td><td>曝光極少</td></tr>
            </tbody>
          </table>
        </div>
        <p>這張表給了一個很明確的行動指引：<strong>食譜類的縮圖要重做，標題要保留「亮點句」。</strong>「電鍋香菇蒜頭雞湯」之所以有 4.95%，是因為標題裡有「起鍋前再加鹽肉才嫩」這個具體亮點；「蝦仁滑蛋」只有 0.37%，是因為標題只寫「清脆彈牙不出水」，不夠具體。</p>
      </section>

      <section class="chapter" id="sec-5">
        <h2 class="chapter-heading">五、播放清單缺口：89 支影片卻幾乎沒有清單觀看</h2>
        <p>看 CSV 的「播放清單觀看時間」與「來自播放清單的觀看次數」兩欄，絕大多數影片都是 0 或 0.00xx。少數有數字的，也只有 0.0028、0.0088 這種等級。這代表一件事：<strong>你已經有 89 支影片，但幾乎沒有觀眾是「從播放清單」進來的。</strong></p>
        <p>這不是觀眾不看清單，而是<strong>清單沒有被建立、沒有被置頂、沒有被放進影片</strong>。YouTube 的播放清單有三個作用：第一，讓觀眾在頻道頁能「連續觀看」同主題影片；第二，讓演算法知道「這批影片屬於同一主題」，提高推薦精準度；第三，讓你能在未來「整包搬遷」到新頻道或新專區。</p>
        <p>你目前的狀況是：清單可能建了，但沒有把影片放進去；或者放了，但沒有置頂在頻道首頁。這等於「買了書櫃，但書還堆在地上」。下一章會給具體的清單架構與導流設計。</p>
        <div class="thesis-box"><span class="thesis-label">本章核心</span>播放清單不是裝飾，是「讓觀眾留下來的路徑」。沒有清單，觀眾看完一支就離開；有清單，觀眾會看第二支、第三支。</div>
      </section>

      <section class="chapter" id="sec-6">
        <h2 class="chapter-heading">六、觀眾輪廓：55～64 歲為主力，新觀眾佔 99.4%</h2>
        <p>近 3 個月共有 3,326 位不重複觀眾，其中新觀眾人數佔 99.4%（3,218 人）、回訪觀眾人數佔 0.6%（21 人）。年齡與性別方面，男性佔 52.8%、女性佔 47.2%；主要觀眾年齡層集中在 55–64 歲（33.4%）、65 歲以上（22.6%）以及 25–34 歲（20.4%）。地區與裝置方面，台灣觀眾佔觀看次數的 30.2%（貢獻 48.2% 觀看時間），其次為日本（7.6%）與泰國（4.5%）；觀看裝置以行動裝置（81.3%）與電腦（13.9%）為主。</p>
        <p>這組數據有兩個很重要的訊號。第一，<strong>55 歲以上觀眾合計超過 56%</strong>，這代表你的內容對中高齡觀眾有吸引力，特別是旗袍／視覺類。第二，<strong>25–34 歲佔 20.4%</strong>，這批人可能是被 Shorts 動態推進來的新觀眾，也可能是對 AI 視覺藝術有興趣的年輕族群。</p>
        <p>這對內容策略的啟示是：<strong>旗袍／視覺類可以繼續走「古典美學」路線，但食譜類要考慮中高齡觀眾的閱讀習慣</strong>——字要大、步驟要清楚、語速要慢。如果你未來的食譜短影音是給 55 歲以上觀眾看的，字幕與旁白就不能太快。</p>
      </section>

      <section class="chapter" id="sec-7">
        <h2 class="chapter-heading">七、兩種人格的頻道：視覺美學與實用食譜的並存策略</h2>
        <p>把前面的數據串起來，會看到一個很清楚的事實：<strong>你的頻道已經長出兩種完全不同的人格。</strong>一種是「視覺美學」人格，靠旗袍、青花瓷、科幻宮廷吸引觀眾，續看率 30%～50%，觀看基數大；另一種是「實用食譜」人格，靠電鍋料理、家常菜吸引觀眾，續看率 50%～100%，觀看基數小但成長空間大。</p>
        <p>這兩種人格不衝突，但需要<strong>分區經營</strong>。如果混在一起，會出現三個問題：第一，想看食譜的人被迫滑過旗袍；第二，想看旗袍的人被食譜打斷；第三，演算法難以判斷「這個頻道到底屬於哪個主題」，推薦精準度下降。</p>
        <p>分區經營的做法不是「開兩個頻道」，而是「在同一個頻道裡，用播放清單把兩種人格分開」。這樣做的好處是：既能保留現有頻道的流量基礎，又能讓兩種內容各自找到觀眾；未來如果真的要把某一條線拆出去獨立經營，清單已經分好，搬遷成本最低。</p>
        <div class="table-wrap">
          <table>
            <thead><tr><th>人格</th><th>核心觀眾</th><th>續看率區間</th><th>經營重點</th></tr></thead>
            <tbody>
              <tr><td>視覺美學（旗袍／青花瓷／科幻）</td><td>55 歲以上、對古典美學有興趣</td><td>30%～50%</td><td>維持視覺衝擊、穩定發布節奏</td></tr>
              <tr><td>實用食譜（電鍋／家常菜）</td><td>25～64 歲、有做菜需求</td><td>50%～100%</td><td>強化標題亮點、導流到完整食譜頁</td></tr>
            </tbody>
          </table>
        </div>
      </section>

      <section class="chapter" id="sec-8">
        <h2 class="chapter-heading">八、播放清單架構：4 個核心清單與導流連結設計</h2>
        <p>基於前面的分析，我建議把播放清單從「5 個」收斂成「4 個核心清單」，避免一開始就分得太碎。這 4 個清單是：</p>
        <ol>
          <li><strong>電鍋料理｜免顧火實戰</strong>：收錄香菇蒜頭雞湯、馬鈴薯燉肉、高麗菜飯、玉米排骨湯等電鍋料理。導流連結放「完整克數比例與火候時間軸 👉 https://library.ahpal.com/recipes/」。</li>
          <li><strong>快炒與家常菜｜12 秒下廚筆記</strong>：收錄塔香炒蛤蜊、蠔油芥藍菜、蒼蠅頭等鍋炒類。導流連結同上。</li>
          <li><strong>東方古典美學｜旗袍與光影</strong>：收錄所有旗袍、青花瓷、月夜系列。導流連結放「更多東方古典美學作品 👉 https://library.ahpal.com/strategy/」。</li>
          <li><strong>AI 視覺與奇幻創作精選</strong>：收錄非旗袍、非食譜的 AI 視覺實驗。導流連結放 library.ahpal.com 首頁。</li>
        </ol>
        <p>每個清單的簡介要寫清楚「這個清單在講什麼、適合誰看、看完可以去哪裡」。不要只寫「歡迎收看」，要寫「這個清單收錄 12 秒電鍋料理實戰，適合想免顧火做菜的人，完整克數比例在 library.ahpal.com/recipes/」。</p>
        <div class="thesis-box"><span class="thesis-label">導流設計原則</span>每一支影片的說明欄第一行，固定放對應清單的導流連結。播放清單簡介也要放同一組連結。這樣不管觀眾從哪裡進來，都能找到下一步。</div>
      </section>

      <section class="chapter" id="sec-9">
        <h2 class="chapter-heading">九、未來 90 天行動計劃：從第 1 週到第 13 週</h2>
        <p>計劃不能只是「繼續產片」，要有明確的階段目標與驗收標準。以下是我建議的 90 天計劃，分成三個 30 天階段。</p>
        <h3 class="sub-heading">第一階段（第 1～4 週）：清單與導流基礎建設</h3>
        <ul>
          <li>第 1 週：建立 4 個播放清單，把現有 89 支影片歸檔（優先歸檔前 20 支）。</li>
          <li>第 2 週：把 4 個清單置頂到頻道首頁，撰寫清單簡介與導流連結。</li>
          <li>第 3 週：修改食譜類影片的標題與縮圖，加入「亮點句」與「動作幀」。</li>
          <li>第 4 週：在每支影片說明欄第一行加入對應導流連結。</li>
        </ul>
        <h3 class="sub-heading">第二階段（第 5～8 週）：內容節奏與導流驗證</h3>
        <ul>
          <li>第 5～6 週：每週固定發布 2 支食譜短影音、1 支旗袍短影音，觀察續看率與導流點擊。</li>
          <li>第 7 週：檢查 library.ahpal.com 的 Google Analytics，確認從 YouTube 導流的實際流量。</li>
          <li>第 8 週：根據導流數據，調整清單順序與影片標題。</li>
        </ul>
        <h3 class="sub-heading">第三階段（第 9～13 週）：拆分評估與規模化</h3>
        <ul>
          <li>第 9～10 週：評估「食譜線」與「視覺線」是否已累積足夠量體，可考慮拆分。</li>
          <li>第 11 週：若拆分，建立新頻道或新專區，把對應清單整包搬遷。</li>
          <li>第 12～13 週：檢視拆分後的流量變化，決定是否繼續或合併。</li>
        </ul>
        <div class="table-wrap">
          <table>
            <thead><tr><th>階段</th><th>週數</th><th>核心任務</th><th>驗收標準</th></tr></thead>
            <tbody>
              <tr><td>第一階段</td><td>1～4 週</td><td>清單建立、歸檔、首頁置頂、導流連結</td><td>4 個清單建立完成、前 20 支歸檔、首頁可見清單</td></tr>
              <tr><td>第二階段</td><td>5～8 週</td><td>內容節奏、導流驗證、標題與縮圖優化</td><td>每週固定發布、導流點擊有數據、續看率提升</td></tr>
              <tr><td>第三階段</td><td>9～13 週</td><td>拆分評估、規模化決策</td><td>明確決定是否拆分、拆分後流量變化</td></tr>
            </tbody>
          </table>
        </div>
      </section>

      <section class="chapter" id="sec-10">
        <h2 class="chapter-heading">十、工具與產線：Agnes、CapCut 與本機流程</h2>
        <p>工具不是萬靈丹，但在「帳號被風控、外部平台額度用完」的現況下，你需要一條「不受平台影響」的產線。我建議三層架構：</p>
        <ol>
          <li><strong>生成層：Agnes Video Generator</strong>。開源、免費、無水印、無用量限制，支援 12 秒直式、內建 TTS 旁白與字幕。適合在本機跑，不受平台風控影響。</li>
          <li><strong>後製層：CapCut</strong>。完全免費，用來調整節奏、加字卡、換音樂。如果 Agnes 生成的片段需要微調，CapCut 是最穩的選擇。</li>
          <li><strong>發布層：YouTube Studio 手動上傳</strong>。不要用任何自動化上傳工具，避免觸發風控。每次上傳 1～2 支，傳完就關。</li>
        </ol>
        <p>為什麼不推薦 Pika、Kling、Hailuo？因為它們的免費方案是 5 秒、有水印、不可商用。你的食譜短影音需要 12 秒、無水印、可導流到 library.ahpal.com，這三個條件它們都不滿足。</p>
        <div class="warning-box"><span class="warning-label">帳號分流提醒</span>剩下 5 個帳號，每個帳號只做一類事、只用一個瀏覽器 Profile、一天只傳 1～2 支。不要短時間內切換多個帳號，避免連坐。</div>
      </section>

      <section class="chapter" id="sec-11">
        <h2 class="chapter-heading">十一、治理指標：每週要看哪五個數字</h2>
        <p>頻道治理不能只看「觀看次數」，因為觀看次數會被 Shorts 動態的隨機推送影響。我建議每週固定看這五個數字：</p>
        <ol>
          <li><strong>播放清單觀看次數</strong>：這是最直接的「清單有沒有發揮作用」指標。目標是從現在的接近 0，提升到每週 100 次以上。</li>
          <li><strong>續看率</strong>：食譜類目標 60% 以上，旗袍類目標 40% 以上。</li>
          <li><strong>縮圖點閱率</strong>：食譜類目標 3% 以上，旗袍類目標 5% 以上。</li>
          <li><strong>回訪觀眾比例</strong>：目前只有 0.6%，目標提升到 5% 以上。</li>
          <li><strong>導流點擊數</strong>：從 YouTube 到 library.ahpal.com 的實際點擊，用 UTM 追蹤。</li>
        </ol>
        <div class="thesis-box"><span class="thesis-label">為什麼是這五個</span>觀看次數是結果，這五個是原因。原因對了，結果自然會來。</div>
      </section>

      <section class="chapter" id="sec-12">
        <h2 class="chapter-heading">十二、寫給下一個接手的人：頻道治理十條守則</h2>
        <p>如果你明天要接手這個頻道，我不會給你一份幾百頁的規格書，我會給你這十條守則。它們是從 89 支影片的數據裡濃縮出來的肌肉記憶。</p>
        <ol>
          <li><strong>先分區，再衝量。</strong>沒有播放清單，產再多片也只是散沙。</li>
          <li><strong>食譜與視覺分開經營。</strong>兩種人格不衝突，但需要不同路徑。</li>
          <li><strong>標題要有亮點句。</strong>「起鍋前再加鹽」比「清脆彈牙」有效。</li>
          <li><strong>縮圖抓動作幀。</strong>不要放成品照，放「蛤蜊開殼瞬間」。</li>
          <li><strong>說明欄第一行放導流。</strong>不要等觀眾自己找，要主動給路。</li>
          <li><strong>播放清單要置頂。</strong>頻道首頁是 17.9% 流量的入口。</li>
          <li><strong>每週看五個數字。</strong>清單觀看、續看率、縮圖點閱、回訪比例、導流點擊。</li>
          <li><strong>帳號分流、環境隔離。</strong>一個帳號一類事，不硬拚。</li>
          <li><strong>工具選本機、不選平台。</strong>Agnes＋CapCut，不受風控影響。</li>
          <li><strong>90 天後再決定拆分。</strong>先累積量體，再談獨立。</li>
        </ol>
        <p>頻道治理沒有終點，只有一輪又一輪的校準。只要每一步都踩穩在真實的數據與可驗證的結果上，哪怕每週只往前推進一小格，累積起來也會是一個真正經得起時間考驗的頻道。</p>
        <div class="thesis-box"><span class="thesis-label">全文總結</span>流量已經進來了，現在該做的是「接住它」：用清單分區、用導流閉環、用標題與縮圖優化、用本機產線穩定輸出。90 天後，你會看到一個結構清楚的頻道，而不是 89 支散落的影片。</div>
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
    <div>雅寶圖書館 · 站長策略專文 · YouTube 頻道全量數據治理</div>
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
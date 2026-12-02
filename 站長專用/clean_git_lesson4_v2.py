# -*- coding: utf-8 -*-
# 只產生預覽檔 git\lesson-4.fixed.html，不覆寫原檔
from pathlib import Path

SRC = Path(r"C:\Users\User\ahpal-library\git\lesson-4.html")
OUT = Path(r"C:\Users\User\ahpal-library\git\lesson-4.fixed.html")

lines = SRC.read_text(encoding="utf-8", errors="ignore").splitlines(keepends=True)
# 第 1~45 行保留（索引 0~44）；第 46~102 行替換（索引 45~101）；第 104 行起保留（索引 103 起）
head = lines[:45]          # 1..45
tail = lines[103:]         # 104..end

replacement = """<h2>開頭痛點：為什麼照直覺做會出事</h2>
<p>終端機那行 <code>Everything up-to-date</code> 或 <code>main -> main</code> 只證明一件事：你的 commit 已經寫進遠端 Git 倉庫。它跟「Cloudflare Pages 已經用這顆 commit 建置完成」「全世界邊緣節點已經換成新檔」「你的瀏覽器已經拿到新檔」是三件完全獨立的事。中間任何一環斷掉，你看到的都會是舊版或 404，而終端機依然一片綠。</p>
<p>換句話說，<strong>推送成功 ≠ 建置成功 ≠ 上線成功</strong>。這篇文章要把這三件事拆開，讓你在「網站沒更新」時知道該查哪一層。</p>
<h2>核心觀念對照表</h2>
<table>
<tr><th>比較維度</th><th>常見誤區做法</th><th>正確產線做法</th><th>關鍵結論</th></tr>
<tr><td>判斷有沒有推上去</td><td>看到 git push 成功就認定網站會更新</td><td>用 <code>git rev-parse HEAD</code> 對照 Deployments 裡的 commit hash</td><td>推送成功 ≠ 建置成功 ≠ 上線成功</td></tr>
<tr><td>純靜態站的 Build command</td><td>隨便填 <code>npm run build</code> 或留著框架預設</td><td>沒有建置流程就整個留空</td><td>Build command 留空 = 直接上傳 Output directory</td></tr>
<tr><td>純靜態站的 Output directory</td><td>留空碰運氣，或填 <code>/index.html</code></td><td>填 HTML 所在目錄；在倉庫根就填 <code>/</code></td><td>填的是目錄，不是檔案</td></tr>
<tr><td>建置型專案的 Output directory</td><td>憑印象填 <code>build</code> 或 <code>public</code></td><td>照框架實際產物填：Vite、Astro 用 <code>dist</code>，CRA 用 <code>build</code></td><td>填錯會建置成功但網站 404</td></tr>
<tr><td>建置紅燈</td><td>在網頁上重新整理猜原因</td><td>打開該次 deployment 的 Build log，看第 1 個 Error 與最後的退出碼</td><td>紅燈只有 Build log 說得準</td></tr>
<tr><td><code>_redirects</code>、<code>_headers</code> 的位置</td><td>放在 repo 根目錄</td><td>必須出現在 Build output directory 的根層</td><td>位置錯就是普通的文字檔，靜默失效</td></tr>
<tr><td>改完看不到新版</td><td>一直按 Ctrl+F5</td><td>開無痕視窗，再用 <code>curl -I</code> 看 <code>cf-cache-status</code> 與 <code>age</code>，並打開部署專屬的預覽網址</td><td>用「部署唯一網址」把快取變數排除掉</td></tr>
</table>
<h2>1. 核心原理與機制拆解</h2>
<p>先把「按了 push 之後到底發生什麼」攤開來看。Cloudflare Pages 收到推送後，會依序做六件事：</p>
<ol>
<li>收到 Git 供應商的 Webhook（它是在你的 repo 上安裝了 GitHub App／整合）。</li>
<li>建立一個 deployment 物件，把 commit hash、branch、commit message 記錄進去。</li>
<li>拉取原始碼、在乾淨容器裡安裝依賴。</li>
<li>執行 Build command（若留空就跳過）。</li>
<li>把 Output directory 的內容整包上傳成這次部署的產物。</li>
<li>綁定到 <code>&lt;project&gt;.pages.dev</code> 與你的自訂網域，邊緣節點開始回傳。</li>
</ol>
<p>這六步裡有四個地方會安靜地失敗：</p>
<ul>
<li>第 1、2 步失敗（webhook 沒到、分支不匹配）→ Deployments 裡根本沒有新紀錄，或只多了一筆 Preview 環境部署，正式網域完全不動。</li>
<li>第 4 步失敗 → 建置紅燈，網站維持舊版。</li>
<li>第 5 步出錯（Output directory 填錯）→ 建置綠燈但產物是空的或不完整，網站 404 或卡在舊版。</li>
<li>第 6 步「看起來沒更新」→ 其實上線了，只是你被快取擋住。</li>
</ul>
<h2>2. 實務細節與常見誤區</h2>
<p>Build command 與 Output directory 的填法，依「純靜態站」與「建置型專案」完全不同：</p>
<p><strong>純靜態站：</strong>Build command 留空，Output directory 填放 <code>index.html</code> 的那個目錄；檔案都在倉庫根目錄就填 <code>/</code>。Cloudflare 不會執行任何命令，直接把那個目錄原封不動上傳。</p>
<p><strong>建置型：</strong>Build command 填你的建置指令（<code>npm run build</code>），Output directory 填建置產物真正落地的目錄。Vite／React／Astro 預設 <code>dist</code>，Create React App 是 <code>build</code>，Hugo 是 <code>public</code>。</p>
<h2>3. 完整可複製執行的實戰腳本</h2>
<p>說明這段腳本解決什麼問題、執行環境要求：這段腳本在推送後自動比對「本機 HEAD」與「Cloudflare Pages 最新 deployment 的 commit hash」，並用 <code>curl</code> 檢查線上檔是否已含新內容，把「推送成功但網站沒更新」的三層問題一次定位。執行環境需要 bash、git、curl，以及一把 Cloudflare API Token（唯讀即可）。</p>
<pre><code>#!/usr/bin/env bash
set -euo pipefail

# 1. 本機最新 commit
LOCAL_SHA="$(git rev-parse HEAD)"
echo "[1/4] 本機 HEAD: $LOCAL_SHA"

# 2. 查 Cloudflare Pages 最新 deployment（需設 CF_API_TOKEN、CF_ACCOUNT_ID、CF_PROJECT）
curl -s -H "Authorization: Bearer $CF_API_TOKEN" \\
  "https://api.cloudflare.com/client/v4/accounts/$CF_ACCOUNT_ID/pages/projects/$CF_PROJECT/deployments?per_page=1" \\
  | grep -o '"commit_hash":"[^"]*"' | head -1

# 3. 檢查線上檔是否含 </html>
echo "[3/4] 線上檔尾檢查："
curl -s "https://library.ahpal.com/git/lesson-4.html" | tail -3

# 4. 檢查快取狀態
echo "[4/4] 快取標頭："
curl -sI "https://library.ahpal.com/git/lesson-4.html" | grep -i -E "cf-cache-status|age"</code></pre>
<div class="ok"><strong>驗證方式：</strong>步驟 2 印出的 commit hash 應與步驟 1 的 <code>LOCAL_SHA</code> 一致，代表 Cloudflare 已收到這顆 commit；若不一致，代表 webhook 沒到或分支不匹配。步驟 3 的輸出結尾必須是 <code>&lt;/html&gt;</code>，否則代表線上檔仍是舊版或建置產物缺尾。步驟 4 若 <code>cf-cache-status</code> 為 <code>HIT</code> 且 <code>age</code> 很大，代表你看到的是 CDN 快取，請改用該次 deployment 的預覽網址驗證。</div>
"""

new_text = "".join(head) + replacement + "".join(tail)
OUT.write_text(new_text, encoding="utf-8")
print(f"預覽檔已寫入：{OUT}")
print(f"原始行數：{len(lines)}，預覽行數：{len(new_text.splitlines())}")
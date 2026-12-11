# ahpal.com 交接摘要（站長 2026-12-10 貼出，第二份）

## 一、專案有哪些

- 主站與內容產線：雅寶社區 · 頂客論壇（www.ahpal.com），靜態知識與娛樂入口站，涵蓋多個分類、每日批次新聞生成與 Giscus 討論；雅寶生活智慧網（life.ahpal.com），生活居家指南與 12 秒直式短影音產線，目前有首頁與 9 篇指南（life-01、life-02、life-03、life-31、life-32、life-33、life-61、life-62、life-63）；雅寶圖書館（library.ahpal.com）；小說庫（novels.ahpal.com）；百科／詞條站（wiki.ahpal.com）；紀念與論壇站（memories.ahpal.com、bbs2.ahpal.com）。
- 互動工具與小遊戲站點：工具與小遊戲中心（tools.ahpal.com），含 HTML5 Canvas 小工具與互動遊戲；虛擬寵物與對戰站（pet.ahpal.com）；農場站（farm.ahpal.com）。
- 系統維運、同步與影音產線：Git 跨機管理工具與同步專案（system-tools、AHPAL-Sync），管理多台機器（Lenovo IdeaPad 主力機、Dell Latitude 副機）上的多個 Git 倉庫，最新 git-manager.ps1 為 v4.3 完整版；AI 檔案與交接備份區（ahpal-AI-archive）；YouTube Shorts 與短影音批次製作區（LIFE_站長專用\life-video_prompts\生產線專用批次\MUSE_AI_專用）。

## 二、每站的路徑和部署方式

- life 專案：C:\Users\User\ahpal-life，建站腳本在 src\build_life_site.py（以 `python -X utf8 build_life_site.py` 產出首頁、guides 詳解頁與 sitemap.xml）。
- life 短影音製作包：C:\Users\User\ahpal-life\LIFE_站長專用\life-video_prompts\生產線專用批次\MUSE_AI_專用。
- Git 管理腳本：C:\Users\User\ahpal-AI-archive\system-tools\git-manager.ps1（v4.3）。
- 主站與其他子網域專案：分別對應各自本機 Git 倉庫（如 ahpal-static、ahpal-library、ahpal-novels、ahpal-wiki、ahpal-memories、ahpal-memories-bbs2、ahpal-tools、ahpal-pet、ahpal-farm、ahpal-ai-archive）。
- 部署與發佈方式：程式碼與靜態內容透過 Git（HTTPS 或 SSH 遠端）在多台電腦間同步並推上 GitHub，再搭配 Cloudflare Pages / Workers / D1 等雲端服務對外發佈，網域與 DNS／安全設定由 Cloudflare 統一管理。
- 各子網域皆設有對應的 /sitemap.xml（例如 https://life.ahpal.com/sitemap.xml、https://www.ahpal.com/sitemap.xml），並於 Google Search Console 提交與追蹤讀取狀態。

## 三、踩過的坑和定版的規則

- PowerShell 編碼與執行防呆：所有 .ps1 腳本統一強制存成 UTF-8 with BOM（[System.Text.UTF8Encoding]::new($true)），避免 PowerShell 5.1 與 7.7 跨版本執行出現中文亂碼或語法解析錯誤。執行腳本或批次工具前先做語法與編碼檢查，確認語法錯誤數為 0 再正式使用。
- 多機 Git 同步規則：採用 git-manager.ps1 v4.3 統整 [P] 全部拉、[U] 全部推、[Y] 全部同步、[Z] 安全同步（Commit + Pull + 處理衝突 + Push），並新增 [M] 缺少專案克隆與 [O] 開啟專案資料夾。同步前先看工作目錄是否乾淨、落後／領先數與遠端狀態，避免漏拉或直接覆蓋。
- life 短影音與提示詞定版規則：規格定版為 9:16 直式、12 秒、4 個場景各 3 秒，台灣居家／暖色極簡場景，由 Dola 一次負責畫面、台灣國語口白與繁體中文字幕。每句口白控制在約 11–14 字、3 秒內講完，口白＝繁體中文字幕逐字相同，不出現簡體字、中國大陸用語、英文或字幕提前／延後。安全提醒不放進 12 秒時間軸或最後 3 秒（如過碳酸鈉、除黴劑警語），一律改放說明欄與指南原文。製作包須拆成單篇 .md 檔再個別餵給 Dola，避免多篇合檔造成主題或模板混亂。
- YouTube Shorts 與 Search Console 判讀規則：標題與標籤不可有錯字（如「小物件」不可誤寫成「小東西件」）或未經確認的語種／實戰標示（如 life-01 音軌為台語或國語需確認後再定）。Search Console Sitemap 影片欄為 0 是因為目前尚未放影片 Sitemap 或 VideoObject 結構化資料，屬於預期現象，不代表 YouTube Shorts 本身有問題。週報判讀嚴格切分「Sitemap 盤點與製作進度」跟「流量成效（曝光、點擊、CTR、排名）」，無成效報表時不自行推估或混入。

## 四、還有哪些待辦沒做完

- life 9 篇短影音與 YouTube 串接：確認 life-01 實際音軌是台語還是國語，決定是否修改「12秒台語實戰」標題；依序產出與檢核剩餘影片（先看 life-01、life-03 對照舊版差異，再批次做 life-32、life-61、life-62、life-63）；補齊 9 支 Shorts 的 YouTube 連結／影片 ID，將影片嵌入對應指南頁、加入 VideoObject JSON-LD 與 Sitemap 影片欄位，並調整 src/build_life_site.py 自動帶入。
- 全站 Sitemap 與 12/13 週報檢核：確認 ahpal-life 最新重建產出的檔案（index.html、sitemap.xml、guides、data 等）已推送並部署到線上環境；留意久未讀取的 Sitemap（如 memories、bbs2、farm、pet），確認是否有新內容需重新送出；準備 12/13 下一輪週報比對清單，若要納入搜尋成效，需另外補匯出 Search Console 成效報表（曝光、點擊、CTR、平均排名）。

---

## 小黑對照註記（2026-12-10）

- 這份與我目前工作完全對得上，life 規格、YouTube 模板、週報切分、待辦順序都一致，沒有衝突。
- 新補的兩點已記入 MEMORY：git-manager.ps1 最新是 v4.3（不是交接包 19 份裡寫的 v4.0），功能有 [P][U][Y][Z][M][O]；life 建站指令是 `python -X utf8 build_life_site.py`。
- 待辦裡新增一項：確認 ahpal-life 最新重建產出的檔案已推送並部署到線上環境，這在 12/13 週報檢核時要一起看。

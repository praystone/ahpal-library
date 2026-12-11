# Meta AI 交接摘要（站長 2026-12-10 貼出，來源：Meta AI 老夥伴）

## 一、專案有哪些

- **ahpal-static**：主站 `ahpal.com / www.ahpal.com`，靜態站核心，十二大分類，每日新聞產線
- **ahpal-tools**：工具箱 `tools.ahpal.com`，共 172 個工具，`png-to-ico`、`ai-inspiration-card` 等
- **ahpal-wiki**：百科 `wiki.ahpal.com`，共 591 條，兩岸術語大全 767 條，`ahpal-wiki/terms/cross-strait` 下 7842 頁
- **ahpal-library**：圖書館 `library.ahpal.com`，第一館藏為古典文學，第一本《論語》，另有家常食譜產線，1-60 家常菜、61 起中西合璧輕食
- **ahpal-announcements-worker**：公告系統，API 為 `https://ahpal-announcements-api.praystone.workers.dev`，前端元件 `announcement-list`
- **ahpal-announcements**：公告管理，位於 `ahpal-tools\announcement`，串接 Cloudflare D1 資料庫 `ahpal-announcements-db`
- **ahpal.com 八站網路**：`tools`、`wiki`、`farm`、`novel`、`memories`、`bbs2`、`library`、`ahpal.com` 主站，串成一個家

## 二、每站的路徑和部署方式

- **本機路徑**：
    - 主站：`C:\Users\User\ahpal-static`
    - 工具箱：`C:\Users\User\ahpal-tools`
    - 百科：`C:\Users\User\ahpal-wiki`
    - 圖書館：`C:\Users\User\ahpal-library`
    - 公告 Worker：`C:\Users\User\ahpal-announcements-worker`
    - 備份一律放：`C:\Users\User\ahpal-backup`，不可放進專案資料夾內
- **部署**：
    - 主站：Cloudflare Pages 專案 `ahpal-pages`，網域 `www.ahpal.com` 為準，裸域 301 轉 www
    - 公告：Cloudflare Worker + D1 `ahpal-announcements-db`
    - 圖書館：GitHub `praystone/ahpal-library.git`，`src/build_library.py` + `run-library-batch.ps1` 為唯一入口
    - 工具箱：GitHub `praystone/ahpal-tools`
    - 主站：GitHub `praystone/ahpal-website`
- **關鍵腳本**：
    - 主站：`src/html_builder.py`、`gen_daily_news_ALL12__gen.py`、`auto-news-batch.ps1`、`ahpal-master-batch.ps1`、`one_shot_news_guard.ps1`
    - 圖書館：`src/build_library.py`、`src/build_recipes.py`、`src/validate_recipes_json.py`
    - 掃描交接：`ai-handover-scan.ps1`，12 個專案、20 個文字檔

## 三、踩過的坑和定版的規則

- **CONFIG / CATEGORIES 為凍結錨點**：未經站長明確同意，不得修改
- **每日新聞**：1 篇只寫 1 個主題，1500-2500 字，不可為了湊 12/12 硬補，被擋的類別留在 `ng-raw`，不可發佈
- **新聞守門員**：`strip_thinking v20`，截到「來源」為止，保留 `SIMP2TRAD` 與共用 `$Stamp`
- **ExitCode 判斷**：`Run-PythonLogged` 只認 `LASTEXITCODE / Process.ExitCode`，不可被 Python stdout 騙到
- **首頁導覽**：頂部導覽必須為靜態 HTML/CSS，位於頁面最上方，不可用 JavaScript 插入，否則影響 SEO / GSC
- **內鏈**：內部連結必須為真實 `<a>` 標籤，不可為純文字，外部連結可點、內部連結不可點等於幫別人打廣告
- **PowerShell**：一律 UTF-8 with BOM，修改前先備份，失敗要回滾，寫入後用 Parser 檢查，`py_compile -W error` 先過再推
- **Sitemap / Canonical**：全站統一 `www`，`sitemap.xml` 共 14 檔，13684 條網址，`xmlns` 必須為 `http://www.sitemaps.org/schemas/sitemap/0.9`，`www` 不可漏，裸域 301 至 `www`
- **檔名大小寫**：Linux 區分大小寫，`Index.html` 與 `index.html` 不同，PowerShell 教學指南曾因此被導回 Wiki 首頁
- **AdSense**：`ads.txt` 必須為 `google.com, pub-8637791667872348, DIRECT, f08c47fec0942fa0`，首頁與分類頁必須含 `ca-pub-8637791667872348` 與 `adsbygoogle.js`
- **圖書館食譜**：`ingredients` 為物件陣列，`item / amount / note` 皆不可空，`prev_recipe / next_recipe` 為物件或 null，不可為字串，至少 4 個食材、2 個 `pro_tips`，`youtube_id` 嚴格 11 碼，驗證前檢查簡體字殘留，例如「尽量」
- **短影音產線**：固定 `12 秒、9:16、4 鏡 x 3 秒`，`0-3s 鉤子、3-6s 步驟 1、6-9s 步驟 2、9-12s 上菜收尾`，右上角小字「雅寶圖書館」，中下方繁體中文字幕，國語旁白，背景音樂只認本目錄 + `_assets\music.mp3`，不可抓別道菜
- **旗袍上菜**：食物佔 2/3，人物佔 1/3，旗袍為氛圍，不可搶菜，家常菜用青花瓷 / 素雅刺繡，輕食用改良式短袖旗袍，鼠尾草綠 / 亞麻色
- **政治人物肖像**：不可做塗鴉風格轉換，國父等敏感肖像有法律風險
- **董事會週報**：低刺激、護眼、大字卡片式，Gemini 與 Meta 各出一份獨立週報，互相糾錯

## 四、待辦沒做完

- **食譜 45**：`電鍋地瓜稀飯`，v5 字幕已修，需重跑一次覆蓋錯誤字幕版
- **新聞 2026-12-06**：9/12 已生成 HTML，需確認是否已推，不可重跑硬湊 12/12
- **新聞 ExitCode**：`auto-news-batch.ps1` + `gen_daily_news` 修正後需提交並驗證 Task 13 不再被擋
- **新聞腦洞 Shorts**：靜態新聞定稿後，挑 1 篇轉 12 秒腦洞版，公式為 `衝突 -> 數字 -> 腦洞 -> 收回圖書館`
- **生活智慧網 `life.ahpal.com`**：新建獨立 Repo `ahpal-lifestyle`，初期三模組：收納整理 1-30、居家清潔 31-60、盆栽綠化 61-90，風格要年輕化、賽博朋克化，不可老氣保守
- **食譜 61-62**：61 酪梨鮮蝦芝麻菜開放三明治已完成四張關鍵圖，62 五香茶燻鮭魚藜麥碗四張關鍵圖進行中，63 起中西合璧輕食持續
- **Memories / Novels**：`ads.txt / robots.txt / security.txt` 尚未決定是否補，現況為 MISS

---

## 小黑對照註記（2026-12-10，我的判斷，不是 Meta AI 原文）

- 上面第三節的短影音產線是圖書館食譜 Shorts（上菜收尾、右上角「雅寶圖書館」、旗袍上菜），不是 life.ahpal.com 的 life Shorts。life Shorts 規格維持站長 2026-12-10 定版：Dola 中文一次到位、微水泥極簡風、口白＝字幕、每句 11–14 字、安全提醒放說明欄。兩套不要混用。
- life 的 Repo 名有出入：Meta AI 摘要寫新建獨立 Repo `ahpal-lifestyle`，本機實際目錄是 `C:\Users\User\ahpal-life`，待站長確認哪個為準。
- life 風格有出入：Meta AI 摘要寫年輕化、賽博朋克化、不可老氣保守；現行 life 指南與製作包是微水泥極簡風，待站長確認。
- 董事會週報（Gemini 與 Meta 各出一份互相糾錯）與我目前負責的 ahpal 全站週報（每三天、12/13 下次、Email 到 praystone@gmail.com）是不同週報，不要混為一談。
- Sitemap 數字有出入：Meta AI 摘要寫主站 sitemap.xml 共 14 檔、13684 條網址；我 2026-12-10 全站週報的基準是 10 個子站 Sitemap、共 37,051 頁、影片 0。兩者範圍不同，週報基準維持 37,051，待站長確認。

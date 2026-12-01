# 每週網站健檢週報 — Gemini 版
報告人：Gemini AI（Gemini 版，與 Meta 版各自獨立對董事會負責）
報告日期：2026-12-02
檢查工具：src/check_sitemap_GEMINI.py（Gemini 版 v1.1）

## 一、 匯整
- Gemini 抽查工具本輪狀態：收錄 27933 筆 / 抽查 63 筆 / 異常 0 筆。
- 全站對照基準（9 站合計 27,933 筆 / 抽查 63 筆）：8 個分站抽查通過，[pet.ahpal.com/](https://pet.ahpal.com/) 首頁 15 字為實質異常，[www.ahpal.com](https://www.ahpal.com) 14 個子 Sitemap 待展開。

## 二、 糾錯
1. **前端動態載入不等同內容損壞**：farm、pet、tools 等互動或工具頁在原始 HTML 中若含「載入中」或 placeholder，屬於前端 JS 渲染特性，應與真正連線失敗或空頁分開看待。
2. **大量短文不應稀釋核心內容評估**：memories 與 bbs2 存量龐大，抽查時容易遇到 130～350 字的舊存檔或會員頁；評估 SEO 與廣告體質時，應把高價值原創與核心知識頁拉出來獨立檢視。
3. **腳本與報表檔名維持清楚歸屬**：Gemini 版與 Meta 版各自維持獨立腳本與週報檔名，避免混用覆蓋造成判讀混淆。

## 三、 檢討
1. **[www.ahpal.com](https://www.ahpal.com) 子 Sitemap 尚未展開成功**：主站是全站門面與搜尋／廣告審核重心，14 個子 Sitemap 尚未展開完成前，主站文章仍不在有效抽查覆蓋內。
2. **[pet.ahpal.com/](https://pet.ahpal.com/) 首頁正文偏短（15 字）**：需確認是前端渲染時序問題還是首頁內容不足，避免爬蟲抓到過薄的首頁內容。
3. **工作區歷史備份與多版腳本共存**：ahpal-library 目錄內仍有備份與歷史腳本，排程與交接時需明確指定目標檔名。

## 四、 總整理
1. 雙軌並行、各自負責：Gemini 版與 Meta 版維持各自獨立分析與檔案歸屬，不互相覆蓋、不替對方背書。
2. 先補齊主站與首頁盲點：優先打通 [www.ahpal.com](https://www.ahpal.com) 子 Sitemap 展開，並確認 [pet.ahpal.com/](https://pet.ahpal.com/) 首頁渲染狀況。
3. 每週固定留存 .html 與 .md 週報，方便橫向追蹤每週異常數變化與修正進度。

## 五、 抽查原始輸出
```text
=== 每週網站抽查與 Sitemap 健檢報告（Gemini 版 v1.3）===
產生時間: 2026-12-02 01:28:33
總收錄網址數（各站去重加總）: 27933（跨站去重: 27933）
本次抽查樣本數: 63（正常 63 / 異常 0）

--- www.ahpal.com ---
Sitemap: https://www.ahpal.com/sitemap.xml | 子 Sitemap: 14 | 收錄: 0 | 抽查: 0
  小結: 抽查 0，正常 0，異常 0

--- library.ahpal.com ---
Sitemap: https://library.ahpal.com/sitemap.xml | 子 Sitemap: 0 | 收錄: 9 | 抽查: 9
  1. [200 OK] https://library.ahpal.com/powershell/
  2. [200 OK] https://library.ahpal.com/powershell/lesson-2.html
  3. [200 OK] https://library.ahpal.com/
  4. [200 OK] https://library.ahpal.com/powershell/lesson-3.html
  5. [200 OK] https://library.ahpal.com/git/
  6. [200 OK] https://library.ahpal.com/powershell/lesson-5.html
  7. [200 OK] https://library.ahpal.com/strategy/
  8. [200 OK] https://library.ahpal.com/powershell/lesson-4.html
  9. [200 OK] https://library.ahpal.com/powershell/lesson-1.html
  小結: 抽查 9，正常 9，異常 0

--- wiki.ahpal.com ---
Sitemap: https://wiki.ahpal.com/sitemap.xml | 子 Sitemap: 0 | 收錄: 1578 | 抽查: 10
  1. [200 OK] https://wiki.ahpal.com/secret-toolkit/天柱山/
  2. [200 OK] https://wiki.ahpal.com/terms/心理測驗/
  3. [200 OK] https://wiki.ahpal.com/terms/牛脂/
  4. [200 OK] https://wiki.ahpal.com/culture-tree/intangible/
  5. [200 OK] https://wiki.ahpal.com/songs-en/hotel-california/
  6. [200 OK] https://wiki.ahpal.com/terms/藻類/
  7. [200 OK] https://wiki.ahpal.com/literature-en/
  8. [200 OK] https://wiki.ahpal.com/literature-en/burns-a-red-red-rose/
  9. [200 OK] https://wiki.ahpal.com/festival-toolkit/清明節/
  10. [200 OK] https://wiki.ahpal.com/terms/琥珀；琥珀色/
  小結: 抽查 10，正常 10，異常 0

--- tools.ahpal.com ---
Sitemap: https://tools.ahpal.com/sitemap.xml | 子 Sitemap: 0 | 收錄: 186 | 抽查: 10
  1. [200 OK] https://tools.ahpal.com/bible-psalm117/
  2. [200 OK] https://tools.ahpal.com/tvet-estimator/
  3. [200 OK] https://tools.ahpal.com/fable-robot-nanny/
  4. [200 OK] https://tools.ahpal.com/fable-index/
  5. [200 OK] https://tools.ahpal.com/text-to-speech/
  6. [200 OK] https://tools.ahpal.com/timezone-converter/
  7. [200 OK] https://tools.ahpal.com/food-toolkit/
  8. [200 OK] https://tools.ahpal.com/multiplication-table/
  9. [200 OK] https://tools.ahpal.com/image-converter/
  10. [200 OK] https://tools.ahpal.com/essay-ai-eyes/
  小結: 抽查 10，正常 10，異常 0

--- novels.ahpal.com ---
Sitemap: https://novels.ahpal.com/sitemap.xml | 子 Sitemap: 0 | 收錄: 3324 | 抽查: 10
  1. [200 OK] https://novels.ahpal.com/novels/jian-dao-tong-shen/0205/
  2. [200 OK] https://novels.ahpal.com/novels/xian-ni/0163/
  3. [200 OK] https://novels.ahpal.com/novels/jian-shen-chong-sheng/0262/
  4. [200 OK] https://novels.ahpal.com/novels/guo-jing-xiao-bing/0148/
  5. [200 OK] https://novels.ahpal.com/novels/jian-dao-tong-shen/0139/
  6. [200 OK] https://novels.ahpal.com/novels/cong-ling-kai-shi/0227/
  7. [200 OK] https://novels.ahpal.com/novels/jian-dao-du-shen/0023/
  8. [200 OK] https://novels.ahpal.com/novels/jie-jie-jin-yao/0003/
  9. [200 OK] https://novels.ahpal.com/novels/xian-ni/0149/
  10. [200 OK] https://novels.ahpal.com/novels/xian-ni/0025/
  小結: 抽查 10，正常 10，異常 0

--- memories.ahpal.com ---
Sitemap: https://memories.ahpal.com/sitemap.xml | 子 Sitemap: 0 | 收錄: 10761 | 抽查: 10
  1. [200 OK] https://memories.ahpal.com/members/38836/
  2. [200 OK] https://memories.ahpal.com/bbs/recipe/thread-13369/
  3. [200 OK] https://memories.ahpal.com/bbs/recipe/thread-17995/
  4. [200 OK] https://memories.ahpal.com/members/21524/
  5. [200 OK] https://memories.ahpal.com/bbs/recipe/thread-14188/
  6. [200 OK] https://memories.ahpal.com/bbs/recipe/thread-17420/
  7. [200 OK] https://memories.ahpal.com/bbs/recipe/thread-14686/
  8. [200 OK] https://memories.ahpal.com/bbs/recipe/thread-16268/
  9. [200 OK] https://memories.ahpal.com/members/20415/
  10. [200 OK] https://memories.ahpal.com/members/21116/
  小結: 抽查 10，正常 10，異常 0

--- bbs2.ahpal.com ---
Sitemap: https://bbs2.ahpal.com/sitemap.xml | 子 Sitemap: 0 | 收錄: 12071 | 抽查: 10
  1. [200 OK] https://bbs2.ahpal.com/bbs/editorial/thread-34449/
  2. [200 OK] https://bbs2.ahpal.com/bbs/language/thread-12475/
  3. [200 OK] https://bbs2.ahpal.com/bbs/funny-pics/thread-8934/
  4. [200 OK] https://bbs2.ahpal.com/bbs/editorial/thread-37642/
  5. [200 OK] https://bbs2.ahpal.com/bbs/beauty/thread-30536/
  6. [200 OK] https://bbs2.ahpal.com/bbs/beauty/thread-33256/
  7. [200 OK] https://bbs2.ahpal.com/bbs/workplace/thread-40885/
  8. [200 OK] https://bbs2.ahpal.com/bbs/essay/thread-21744/
  9. [200 OK] https://bbs2.ahpal.com/bbs/essay/thread-19618/
  10. [200 OK] https://bbs2.ahpal.com/bbs/language/thread-12540/
  小結: 抽查 10，正常 10，異常 0

--- farm.ahpal.com ---
Sitemap: https://farm.ahpal.com/sitemap.xml | 子 Sitemap: 0 | 收錄: 1 | 抽查: 1
  1. [200 OK] https://farm.ahpal.com/
  小結: 抽查 1，正常 1，異常 0

--- pet.ahpal.com ---
Sitemap: https://pet.ahpal.com/sitemap.xml | 子 Sitemap: 0 | 收錄: 3 | 抽查: 3
  1. [200 OK] https://pet.ahpal.com/pet-index/
  2. [200 OK] https://pet.ahpal.com/wall/
  3. [200 OK] https://pet.ahpal.com/
  小結: 抽查 3，正常 3，異常 0

==================================================
分析建議：請確認抽查網址狀態碼是否皆為 200 OK；若某站收錄為 0，請檢查其 Sitemap 結構或子檔路徑。
```

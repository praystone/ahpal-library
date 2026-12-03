# 食譜影片與字幕錨點互動選單（`recipe_video_anchor_menu.py`）使用說明

`recipe_video_anchor_menu.py` 是放在 `C:\Users\User\ahpal-library\scripts\lib\` 下的互動式指令碼，用來在每道食譜生成短影音並上架後，快速把 **11 碼 YouTube ID**、**字幕／旁白重點**與 **HTML 錨點（`#recipe-video-anchor`）** 寫入資料與靜態頁面，並觸發既有驗證與建置管線。

---

## 一、核心設計與運作機制

1. **互動式選單 + 關鍵字搜尋**：
   - 自動讀取 `data\recipes\home_cooking.json` 的 `recipes` 清單，依序顯示編號、Slug、中文菜名（透過 `title`、`name`、`dish_name`、`dish_title`、`recipe_title` 依序取值，找不到才 fallback 至 `slug`）與目前 `youtube_id` 狀態。
   - 支援輸入**編號（`1`～`12`）**、**完整 `slug`（如 `recipe-02`）**或**關鍵字（如 `雞湯`、`杏鮑菇`、`蛋`、`瓜仔`）**搜尋；若有多筆符合，會列出子選單供挑選；輸入 `q` 可正常結束程式。
2. **雙軌資料與錨點同步**：
   - **資料層（`data\recipes\home_cooking.json`）**：更新目標食譜的 `youtube_id`（嚴格驗證 11 碼 `^[A-Za-z0-9_-]{11}$`）與 `video_subtitle`，並執行既有管線（`src\validate_recipes_json.py` 與 `src\build_recipes.py`），確保 `youtube-nocookie` 播放器與 `VideoObject` JSON-LD 維持一致。
   - **HTML 錨點層（`recipes\recipe-XX.html`）**：於 `<!-- RECIPE_VIDEO_ANCHOR:START -->` 與 `<!-- RECIPE_VIDEO_ANCHOR:END -->` 之間維護 `<section id="recipe-video-anchor" data-recipe="...">`。
3. **避免重複渲染雙播放器**：
   - 由於 `build_recipes.py` 已在頁面上方產出主影音區塊（`#sec-video`），因此 `#recipe-video-anchor` 專注在**錨點定位連結（跳至 `#sec-video` 或前往 YouTube Shorts）**與**字幕／旁白重點卡片**；僅在未設定 YouTube ID 且有填寫本機相對影片路徑時才渲染 `<video>` 播放器，避免同一頁出現兩組重複播放器。

---

## 二、執行方式

在 PowerShell 7.7 切換至 `C:\Users\User\ahpal-library` 後執行：

```powershell
Set-Location -LiteralPath "C:\Users\User\ahpal-library"
& python .\scripts\lib\recipe_video_anchor_menu.py
```

### 互動操作流程範例

1. 在主選單輸入編號（例如 `4`）或關鍵字（例如 `瓜仔`）。
2. 輸入 11 碼 YouTube ID（直接按 `Enter` 可保留目前值）。
3. 輸入字幕／旁白重點文字（直接按 `Enter` 可保留目前值）。
4. 若有本機影片相對路徑或 `.vtt` 字幕檔相對路徑可依提示輸入，一般純 YouTube Shorts 情境直接按 `Enter` 留空即可。
5. 程式會自動儲存 JSON、執行驗證與建置，並同步更新對應的 `recipes\recipe-XX.html` 錨點。
6. 全部更新完畢後，在選單提示處輸入 `q` 並按 `Enter` 離開。

---

## 三、既有已更新食譜對照（截至 2026-12-04）

| 編號 | Slug | 料理名稱 | YouTube ID | 狀態 |
| :--- | :--- | :--- | :--- | :--- |
| 01 | `recipe-01` | 電鍋版香菇蒜頭雞湯 | `zTn6kd4dQJg` | 已設定並同步錨點 |
| 02 | `recipe-02` | 台式三杯杏鮑菇（快炒版） | `HY1q7QZPOSM` | 已設定並同步錨點 |
| 03 | `recipe-03` | 番茄滑蛋（嫩蛋不水秘訣） | `sKu3jZRP8nw` | 已設定並同步錨點 |
| 04 | `recipe-04` | 電鍋瓜仔蒸肉餅（古早味下飯菜） | `nohkU6jCMTw` | 已設定並同步錨點 |
| 05～12 | `recipe-05`～`recipe-12` | 其餘 8 道家常與電鍋料理 | 待補 | 視短片上架進度逐筆填入 |

---

## 四、版控與維運提醒

- 修改完 `data\recipes\home_cooking.json` 與受影響的 `recipes\recipe-*.html` 後，請使用 `git add` 明確加入變更檔案、執行 `git commit` 與 `git push origin main`。
- 執行前若有自行修改腳本或說明檔，建議先備份至專案目錄之外的備份資料夾，再進行覆蓋寫入。

# ahpal-library

網址：https://library.ahpal.com/
部署：Cloudflare Pages 獨立專案 ahpal-library，獨立 20,000 檔額度
結構：
- / = 圖書館首頁
- /powershell/ = PowerShell 系列目錄（第一批）
- /git/ = Git 系列（第二批）
- /strategy/ = 站長策略（第三批）
規則：一個主題一個 HTML，不拆碎檔；頂部導覽靜態 HTML/CSS；原創不抄襲。

董事長，我讀完了。你貼的那段 Prompt 是在跟「另外兩個 AI」講話，要他們設計 `ahpal-library` 的自動化產線。**但最後那句「你要我也直接幫你把這套寫出來，直接對齊你 ahpal-static 的 APIClient 嗎？」——這句話是寫給我看的，我現在就以執行長身分回你：要，我直接寫。**

我先講清楚我打算怎麼寫，再給你完整程式碼。

---
Set-Location -LiteralPath "C:\Users\User\ahpal-static"
$logDir = "C:\Users\User\ahpal-backup\news-guard-logs"
New-Item -ItemType Directory -Force -Path $logDir | Out-Null
$startTime = Get-Date

$psExe = (Get-Process -Id $PID).Path
$scriptPath = (Resolve-Path ".\scripts\auto-batch\auto-news-batch.ps1").Path
$proc = Start-Process -FilePath $psExe -ArgumentList @("-NoProfile", "-ExecutionPolicy", "Bypass", "-File", $scriptPath, "-NoPause") -NoNewWindow -PassThru

$lastLineCount = 0
while (-not $proc.HasExited) {
    $latestLog = Get-ChildItem -Path $logDir -Filter "news_guard_*.log" -ErrorAction SilentlyContinue |
        Where-Object { $_.LastWriteTime -ge $startTime.AddSeconds(-5) } |
        Sort-Object LastWriteTime -Descending | Select-Object -First 1

    if ($latestLog -and (Test-Path -LiteralPath $latestLog.FullName)) {
        $allLines = @(Get-Content -LiteralPath $latestLog.FullName -Encoding UTF8 -ErrorAction SilentlyContinue)
        if ($allLines.Count -gt $lastLineCount) {
            for ($i = $lastLineCount; $i -lt $allLines.Count; $i++) {
                Write-Host $allLines[$i]
            }
            $lastLineCount = $allLines.Count
        }

        $joined = $allLines -join "`n"
        $catMatches = [regex]::Matches($joined, '\[(\d{1,2})/12\]\s+(開始|✅|⚠️|❌)?:?\s*([^\r\n]+)')
        if ($catMatches.Count -gt 0) {
            $m = $catMatches[$catMatches.Count - 1]
            $step = [int]$m.Groups[1].Value
            $pct = [math]::Min(95, [math]::Round(($step / 12) * 90))
            Write-Progress -Activity "📰 新聞 ALL12 產線執行中" -Status "$step/12 — $($m.Groups[3].Value.Trim())" -PercentComplete $pct
        } elseif ($joined -match '1/4 產生新聞') {
            Write-Progress -Activity "📰 新聞 ALL12 產線執行中" -Status "1/4 產生新聞中..." -PercentComplete 10
        } elseif ($joined -match '2/4 尋找今天最新新聞檔') {
            Write-Progress -Activity "📰 新聞 ALL12 產線執行中" -Status "2/4 尋找今天最新新聞檔..." -PercentComplete 92
        } elseif ($joined -match '3/4 結構守門驗證') {
            Write-Progress -Activity "📰 新聞 ALL12 產線執行中" -Status "3/4 結構守門驗證中..." -PercentComplete 95
        } elseif ($joined -match '4/4 git add / commit / push') {
            Write-Progress -Activity "📰 新聞 ALL12 產線執行中" -Status "4/4 推送至 GitHub..." -PercentComplete 98
        }
    }
    Start-Sleep -Milliseconds 600
}

$latestLog = Get-ChildItem -Path $logDir -Filter "news_guard_*.log" -ErrorAction SilentlyContinue |
    Where-Object { $_.LastWriteTime -ge $startTime.AddSeconds(-5) } |
    Sort-Object LastWriteTime -Descending | Select-Object -First 1
if ($latestLog -and (Test-Path -LiteralPath $latestLog.FullName)) {
    $allLines = @(Get-Content -LiteralPath $latestLog.FullName -Encoding UTF8 -ErrorAction SilentlyContinue)
    if ($allLines.Count -gt $lastLineCount) {
        for ($i = $lastLineCount; $i -lt $allLines.Count; $i++) {
            Write-Host $allLines[$i]
        }
    }
}

Write-Progress -Activity "📰 新聞 ALL12 產線執行中" -Status "完成" -PercentComplete 100 -Completed
Write-Host "auto-news-batch.ps1 結束代碼: $($proc.ExitCode)"

#"=== 1. 目錄與檔案清單 ==="
cd  C:\Users\User\ahpal-library
Get-ChildItem -Recurse -File | Where-Object { $_.FullName -notmatch '\\\.git\\' } |
Select-Object FullName, Length, LastWriteTime | Format-Table -AutoSize

------------
這段純唯讀的 PowerShell 7.7 檢查腳本會逐一檢查 `powershell\lesson-*.html`、`git\lesson-*.html` 以及 `classical\lunyu\chapter-*.html` 的行數、字數（純文字與原始字元）、是否包含 `</html>`、導覽列／頁尾／AdSense 標記與標題結構，並把各區塊（`<h2>` / `<section>`）標題印出來讓你一次看清有沒有截斷或缺漏。

### 純唯讀 PowerShell 7.7 完整度檢查腳本

請直接在 PowerShell 7.7 貼上並執行（不修改、不建立、不刪除任何檔案）：

```powershell
$ErrorActionPreference = "Stop"

$LibRoot = "C:\Users\User\ahpal-library"
$Targets = @()
$Targets += Get-ChildItem -LiteralPath (Join-Path $LibRoot "powershell") -Filter "lesson-*.html" -File -ErrorAction SilentlyContinue | Sort-Object Name
$Targets += Get-ChildItem -LiteralPath (Join-Path $LibRoot "git")        -Filter "lesson-*.html" -File -ErrorAction SilentlyContinue | Sort-Object Name
$Targets += Get-ChildItem -LiteralPath (Join-Path $LibRoot "classical\lunyu") -Filter "chapter-*.html" -File -ErrorAction SilentlyContinue | Sort-Object Name

$summaryRows = foreach ($file in $Targets) {
    $raw   = Get-Content -LiteralPath $file.FullName -Raw -Encoding utf8
    $lines = ($raw -split "\r?\n").Count
    $chars = $raw.Length
    $plain = ([regex]::Replace($raw, '<script\b[\s\S]*?</script>|<style\b[\s\S]*?</style>|<[^>]+>', ' ') -replace '\s+', ' ').Trim()
    $words = $plain.Length

    $hasHtmlEnd  = [bool]($raw -match '(?i)</html>')
    $hasNav      = [bool]($raw -match '<(header|nav)\b')
    $hasFooter   = [bool]($raw -match '<footer\b')
    $hasAdSense  = [bool]($raw -match 'ca-pub-8637791667872348' -and $raw -match 'adsbygoogle\.js')
    $h1Count     = ([regex]::Matches($raw, '<h1\b[^>]*>', 'IgnoreCase')).Count
    $h2Matches   = [regex]::Matches($raw, '<h2\b[^>]*>([\s\S]*?)</h2>', 'IgnoreCase')
    $h2Titles    = @(
        foreach ($m in $h2Matches) {
            (([regex]::Replace($m.Groups[1].Value, '<[^>]+>', '') -replace '\s+', ' ')).Trim()
        }
    )

    $status = if ($hasHtmlEnd -and $hasNav -and $hasAdSense -and $h1Count -ge 1 -and $h2Titles.Count -ge 2 -and $words -ge 200) {
        "OK"
    } else {
        "CHECK"
    }

    [PSCustomObject]@{
        Status   = $status
        File     = $file.FullName.Substring($LibRoot.Length + 1)
        Lines    = $lines
        Chars    = $chars
        TextLen  = $words
        HtmlEnd  = $hasHtmlEnd
        Nav      = $hasNav
        Footer   = $hasFooter
        AdSense  = $hasAdSense
        H1       = $h1Count
        H2Count  = $h2Titles.Count
        H2Titles = ($h2Titles -join " | ")
    }
}

Write-Host "=== 課程與古典章節完整度總表（唯讀） ===" -ForegroundColor Cyan
$summaryRows | Format-Table Status, File, Lines, Chars, TextLen, HtmlEnd, Nav, Footer, AdSense, H1, H2Count -AutoSize

Write-Host "`n=== 逐檔標題與區塊明細 ===" -ForegroundColor Yellow
foreach ($r in $summaryRows) {
    Write-Host "[$($r.Status)] $($r.File) (行數:$($r.Lines), 原始字元:$($r.Chars), 純文字字數:$($r.TextLen), H1:$($r.H1), H2:$($r.H2Count))"
    Write-Host "   H2 區塊：$($r.H2Titles)"
}

```

*驗證方式：* 終端機完整印出 `powershell\lesson-*.html`、`git\lesson-*.html` 與 `classical\lunyu\chapter-*.html` 的總表與逐檔 `<h2>` 區塊明細，不寫入任何檔案。

跑完把輸出貼回來，若有哪一課少區塊或字數偏短，我們再針對那一課逐一補齊。

好，這個方向對。現在古典三書已經齊了，再往下找書，不要再找「讀起來漂亮但用不上」的，要找「教完就能直接變成產品、變成工具、變成流程」的。

我先把標準定死：每本書都要同時過三關，才值得開：

1. **能教**：3 到 5 課就能講完一個完整做法，不是散文
2. **能做產品**：教完能直接對到工具箱一個工具、圖書館一個系列、或一個自動化腳本
3. **能接產線**：結構夠固定，可以用同一個 JSON Schema + 黃金樣板批量放大

照這個標準，下一批最順的不是再找古書，是這 6 本：

## 下一批最實用的 6 本教書

| 書 | 教什麼 | 直接對到什麼產品 | 為什麼順 |
| --- | --- | --- | --- |
| **Python 自動化實務** | 檔案批次、爬蟲整理、JSON 驗證、RSS 生成 | 圖書館產線、新聞產線、工具箱批次工具 | 你現在每天都在用的流程，直接變教材 |
| **Git 協作與凍結發布** | 分支、rebase、衝突解法、bot 衝突隔離 | 全站發布紀律、F41 協作流程 | 你這幾天卡 `feeds` 衝突、README 衝突，全部都是這本的教材 |
| **PowerShell 7 實戰** | 已有 6 課，再補檔案、排程、驗收三章 | 外出機 / 主力機一鍵腳本、備份流程 | 已經有底，補完就是完整產品 |
| **Cloudflare 靜態站實務** | Pages、快取、404、Sitemap、Search Console | 全網域 8 站上線、燈塔計畫 | 策略第 3 課已經開頭，可以直接擴成一本 |
| **SEO 與內容產品設計** | 標題、內鏈、Canonical、精選摘要、產品頁結構 | 站長精選、百科、工具箱導流 | 決定流量，也決定產品能不能被找到 |
| **工具產品思維** | 一個痛點、一個工具、一個落地頁、一個驗收標準 | 工具箱 172 個工具的選題、排序、淘汰 | 讓你以後不再憑感覺加工具 |

## F41 那邊怎麼接

F41 我先按你現在的用法理解：**一套要同時跑教學、產品、發布的流程**。如果理解錯，你直接糾我一句就好。

這 6 本裡面，對 F41 最直接的是這 3 本，順序也這樣排：

**1. Git 協作與凍結發布先做**
F41 現在最卡的不是內容，是發布會打架。`feeds` bot 推一次、你本地推一次，就 diverge。把「bot 只生成不推、本地凍結才推、README 本地為準」寫成一本書的第 1、2 課，F41 以後就不用每次手動解衝突。

**2. Python 自動化實務第二**
把你現在手動在跑的 `gen_sitemap`、`generate_all_domain_rss`、`build_library` 拆成教材，教完就是產線本身。以後新書、新工具，都照同一個模板接進來。

**3. 工具產品思維第三**
等流程順了，再回來決定「要做什麼工具」。不然工具越做越多，維護成本比流量還大。

## 建議的開法，不要一次開 6 本

照你以前成功的做法，一本一本凍結：

- 先開 **Git 協作與凍結發布**，做 3 篇黃金樣板：rebase 解衝突、bot 隔離、README 保護
- 再開 **Python 自動化實務**，做 3 篇：Sitemap、RSS、品質閘門
- 這兩本齊了，F41 的發布 + 產線就順了，再開 SEO、Cloudflare、產品思維

這樣每本書都不是「多一本書」，是「少一個以後要手動處理的麻煩」。

你說要先開哪一本，我就直接給你那本的 3 篇黃金樣板大綱 + JSON 欄位，不再繞回去重寫種子。

《家常快手與電鍋料理實戰》12 道食譜已全部推送上線並驗證 HTTP 200（`442e133`）。把這 12 道文字食譜做成 AI 料理短片發到 YouTube（Shorts / 長片），再與網站雙向互導流量，是非常高轉換的內容閉環——觀眾看影片看視覺食慾與關鍵動作，點進圖書館看精準克數比例表與失敗救援。

為了讓這條「YouTube AI 料理影片 ↔ `library.ahpal.com` 食譜頁」雙向導流管線最好跑、轉換率最高，建議從三個環節直接對接：

### 1. 雙向導流結構設計（讓觀眾願意點、搜尋引擎也吃得到）

* **YouTube 端（從影片導回食譜頁）**：
* 影片結尾畫面（最後 2 秒）與置頂留言固定放一句短鉤子：「完整克數比例表與『不出水／不變柴』防雷清單，已整理在雅寶圖書館 👉 `[https://library.ahpal.com/recipes/recipe-XX.html](https://library.ahpal.com/recipes/recipe-XX.html)`」。
* 影片資訊欄前兩行放對應的 `recipe-XX.html` 網址，方便觀眾煮飯時直接開網頁對照食材克數，不用一直按暫停倒帶。


* **網站端（在 `recipe-01`～`12.html` 預留影音區塊）**：
* 目前每道食譜已有 `canonical_path` 與結構化的分步步驟，未來你每做好一支影片，只要在 `data/recipes/home_cooking.json` 對應的食譜物件加上 `"youtube_id": "影片ID"`，渲染器 `src/build_recipes.py` 就能自動在「分步烹調與火候時間軸」上方嵌入無廣告感、輕量化的 YouTube 播放器（`youtube-nocookie.com`）與「訂閱頻道看更多 AI 料理實作」按鈕，同時也能自動補上 `VideoObject` 結構化資料（SEO 更容易出現在 Google 影片摘要）。



### 2. 直接從 `home_cooking.json` 自動生成 AI 影片腳本與分鏡提示詞

既然 12 道食譜的食材、步驟與防雷秘訣都已經結構化存在 `data/recipes/home_cooking.json` 裡，我們可以直接寫一支 Python 腳本（放在 `scripts/lib/export_recipe_video_prompts.py`），一鍵把 12 道食譜轉成標準化的**影片製作包**（輸出到 `站長專用/video_prompts/`），每道菜包含：

1. **30～45 秒 Shorts 旁白腳本**：前 3 秒痛點開場（例如：「為什麼你炒的番茄滑蛋總是盤底出水？」）→ 關鍵比例與動作 → 結尾導流網頁。
2. **分段 AI 畫面提示詞（Image-to-Video / Text-to-Video 通用）**：依序拆成「食材特寫定裝照 → 下鍋烹調動態（冒泡／翻炒／開蓋熱氣）→ 成品特寫拉鏡」3 到 4 個鏡頭，方便你直接丟進 Dola AI、Seedance、Vidu 或其他 AI 影片工具生片並用 FFmpeg 串接。
3. **YouTube 標題、資訊欄文案與置頂留言模板**：內建對應的 `[https://library.ahpal.com/recipes/recipe-XX.html](https://library.ahpal.com/recipes/recipe-XX.html)` 追蹤網址。

---

你要先做哪一步來啟動這條影音導流線？

1. **一鍵匯出 12 道食譜的 AI 影片分鏡提示詞＋Shorts 旁白＋YouTube 導流文案**（自動讀取 `home_cooking.json` 產出到 `站長專用/video_prompts/`）。
2. **先幫 `src/build_recipes.py` 與 `validate_recipes_json.py` 加上選填欄位 `youtube_id**`，讓你之後只要填入影片 ID 就能一鍵把 YouTube 影片嵌回對應食譜頁。


PowerShell 7.7.0
PS C:\Users\User> $ErrorActionPreference = "Stop"
PS C:\Users\User> Set-Location -LiteralPath "C:\Users\User\ahpal-library"
PS C:\Users\User\ahpal-library>
PS C:\Users\User\ahpal-library> $utf8NoBom = New-Object System.Text.UTF8Encoding $false
PS C:\Users\User\ahpal-library> New-Item -ItemType Directory -Force -Path "C:\Users\User\ahpal-library\scripts\lib", "C:\Users\User\ahpal-library\站長專用\video_prompts" | Out-Null
PS C:\Users\User\ahpal-library>
PS C:\Users\User\ahpal-library> $exportCode = @'
>> # -*- coding: utf-8 -*-
>> import json
>> from pathlib import Path
>>
>> LIB_ROOT = Path(r"C:\Users\User\ahpal-library")
>>
>> def _build_md(rec: dict) -> str:
>>     slug = rec["slug"]
>>     dish = rec["dish_name"]
>>     appliance = rec["appliance"]
>>     servings = rec["servings"]
>>     prep_m = rec["prep_minutes"]
>>     cook_m = rec["cook_minutes"]
>>     url = rec["canonical_path"]
>>     summary = rec["summary"]
>>     steps = rec.get("steps", [])
>>     tips = rec.get("pro_tips", [])
>>     key_ing = "、".join(x["item"] for x in rec.get("ingredients", [])[:4])
>>     main_tip = tips[0] if tips else "掌握火候與比例是關鍵。"
>>     s1 = steps[0] if len(steps) > 0 else "備齊食材。"
>>     s2 = steps[1] if len(steps) > 1 else "依火候烹調。"
>>     s3 = steps[-1] if len(steps) > 2 else "調味起鍋。"
>>
>>     narration = (
>>         f"【00:00-00:05 痛點開場】\n"
>>         f"想做「{dish}」又怕翻車？這支用 {appliance}，備料約 {prep_m} 分鐘、烹調約 {cook_m} 分鐘搞定！\n\n"
>>         f"【00:05-00:22 核心步驟】\n"
>>         f"先備好 {key_ing}：{s1}\n"
>>         f"火候關鍵：{s2}\n"
>>         f"收尾：{s3}\n\n"
>>         f"【00:22-00:32 防雷秘訣】\n"
>>         f"重點提醒：{main_tip}\n\n"
>>         f"【00:32-00:40 導流收尾】\n"
>>         f"完整克數比例表與防雷救援都在雅寶圖書館，點資訊欄或置頂留言連結就能直接對照開煮！"
>>     )
>>
>>     prompts = (
>>         f"1. **鏡頭一（備料特寫 · 3～5 秒）**：\n"
>>         f"`Overhead food photography and slow push-in shot of fresh ingredients for {dish} ({key_ing}) neatly arranged on a kitchen counter, natural daylight, realistic textures, 4k, no text overlay.`\n\n"
>>         f"2. **鏡頭二（烹調動態 · 6～8 秒）**：\n"
>>         f"`Close-up realistic cooking video using {appliance} for {dish}, gentle steam rising, sauce combining, warm home kitchen lighting, smooth motion, 4k.`\n\n"
>>         f"3. **鏡頭三（防雷關鍵動作 · 5～7 秒）**：\n"
>>         f"`Macro shot of stirring and checking doneness of {dish}, glossy texture and rich colors, home-cooked style, natural camera movement, 4k.`\n\n"
>>         f"4. **鏡頭四（成品上桌 · 4～6 秒）**：\n"
>>         f"`Appetizing finished {dish} in a ceramic dish on a dining table for {servings}, subtle steam, warm atmosphere, slow pull-back shot, 4k.`"
>>     )
>>
>>     yt_title = f"{dish}｜{appliance}家常食譜實戰（{servings}）"
>>     yt_desc = (
>>         f"【完整圖文食譜＋精準克數比例】\n{url}\n\n"
>>         f"【12 道家常與電鍋料理總覽】\nhttps://library.ahpal.com/recipes/index.html\n\n"
>>         f"{summary}\n"
>>         f"器具：{appliance}｜份量：{servings}｜耗時：備料約 {prep_m} 分鐘／烹調約 {cook_m} 分鐘\n"
>>         f"#家常菜 #電鍋料理 #快手料理 #雅寶圖書館"
>>     )
>>     pinned = (
>>         f"完整食材比例表、火候時間軸與失敗救援都在這裡 👉 {url}\n"
>>         f"看更多家常與電鍋食譜 👉 https://library.ahpal.com/recipes/index.html"
>>     )
>>
>>     return (
>>         f"# {slug.upper()}：{dish} — AI 影片製作與導流包\n\n"
>>         f"- 專屬食譜網址：{url}\n"
>>         f"- 食譜總覽網址：https://library.ahpal.com/recipes/index.html\n\n"
>>         f"## 一、30～40 秒 Shorts 旁白腳本\n\n{narration}\n\n"
>>         f"## 二、4 鏡 AI 分鏡畫面提示詞\n\n{prompts}\n\n"
>>         f"## 三、YouTube 發布文案與導流模板\n\n"
>>         f"**標題：** `{yt_title}`\n\n"
>>         f"**資訊欄（第一行固定放本道菜網址）：**\n```text\n{yt_desc}\n```\n\n"
>>         f"**置頂留言：**\n```text\n{pinned}\n```\n"
>>     )
>>
>> def main() -> None:
>>     json_path = LIB_ROOT / "data" / "recipes" / "home_cooking.json"
>>     out_dir = LIB_ROOT / "站長專用" / "video_prompts"
>>     out_dir.mkdir(parents=True, exist_ok=True)
>>     book = json.loads(json_path.read_text(encoding="utf-8"))
>>     recipes = book.get("recipes", [])
>>     idx_lines = [
>>         "# 《家常快手與電鍋料理實戰》12 道 AI 影片製作與導流總表\n\n",
>>         "| 編號 | 料理名稱 | 腳本檔名 | 專屬導流網址 |\n| :--- | :--- | :--- | :--- |\n",
>>     ]
>>     for rec in recipes:
>>         slug = rec["slug"]
>>         fname = f"{slug}-video-pack.md"
>>         (out_dir / fname).write_text(_build_md(rec), encoding="utf-8")
>>         idx_lines.append(f"| `{slug}` | {rec['dish_name']} | `{fname}` | {rec['canonical_path']} |\n")
>>         print(f"[EXPORT OK] {fname}")
>>     (out_dir / "00-index.md").write_text("".join(idx_lines), encoding="utf-8")
>>     print(f"[EXPORT IDX OK] 共 {len(recipes)} 份影片製作包")
>>
>> if __name__ == "__main__":
>>     main()
>> '@
PS C:\Users\User\ahpal-library>
PS C:\Users\User\ahpal-library> [System.IO.File]::WriteAllText("C:\Users\User\ahpal-library\scripts\lib\export_recipe_video_prompts.py", $exportCode, $utf8NoBom)
PS C:\Users\User\ahpal-library> & python .\scripts\lib\export_recipe_video_prompts.py
[EXPORT OK] recipe-01-video-pack.md
[EXPORT OK] recipe-02-video-pack.md
[EXPORT OK] recipe-03-video-pack.md
[EXPORT OK] recipe-04-video-pack.md
[EXPORT OK] recipe-05-video-pack.md
[EXPORT OK] recipe-06-video-pack.md
[EXPORT OK] recipe-07-video-pack.md
[EXPORT OK] recipe-08-video-pack.md
[EXPORT OK] recipe-09-video-pack.md
[EXPORT OK] recipe-10-video-pack.md
[EXPORT OK] recipe-11-video-pack.md
[EXPORT OK] recipe-12-video-pack.md
[EXPORT IDX OK] 共 12 份影片製作包
PS C:\Users\User\ahpal-library> Get-ChildItem -LiteralPath "C:\Users\User\ahpal-library\站長專用\video_prompts" -File | Measure-Object | ForEach-Object {
>>     Write-Host ("站長專用\video_prompts 檔案總數：{0} 個" -f $_.Count) -ForegroundColor Green
>> }
站長專用\video_prompts 檔案總數：13 個
PS C:\Users\User\ahpal-library> $ErrorActionPreference = "Stop"
PS C:\Users\User\ahpal-library> Set-Location -LiteralPath "C:\Users\User\ahpal-library"
PS C:\Users\User\ahpal-library>
PS C:\Users\User\ahpal-library> & python .\src\validate_recipes_json.py
[GATE PASS] 共 12 道食譜通過檢查（youtube_id 選填，嚴格 11 碼）
PS C:\Users\User\ahpal-library> & python .\src\build_recipes.py
[RECIPE OK] recipe-01.html (8452 bytes)
[RECIPE OK] recipe-02.html (8530 bytes)
[RECIPE OK] recipe-03.html (8445 bytes)
[RECIPE OK] recipe-04.html (8695 bytes)
[RECIPE OK] recipe-05.html (8507 bytes)
[RECIPE OK] recipe-06.html (7921 bytes)
[RECIPE OK] recipe-07.html (8053 bytes)
[RECIPE OK] recipe-08.html (7780 bytes)
[RECIPE OK] recipe-09.html (7768 bytes)
[RECIPE OK] recipe-10.html (7846 bytes)
[RECIPE OK] recipe-11.html (8186 bytes)
[RECIPE OK] recipe-12.html (7816 bytes)
[RECIPE IDX OK] index.html (8230 bytes)
[INDEX] 總館首頁計數同步為 12 道
PS C:\Users\User\ahpal-library>
PS C:\Users\User\ahpal-library> & git add src/validate_recipes_json.py src/build_recipes.py scripts/lib/export_recipe_video_prompts.py recipes/ index.html
warning: in the working copy of 'src/build_recipes.py', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'src/validate_recipes_json.py', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'scripts/lib/export_recipe_video_prompts.py', LF will be replaced by CRLF the next time Git touches it
PS C:\Users\User\ahpal-library> & git status --short
M  recipes/index.html
M  recipes/recipe-01.html
M  recipes/recipe-02.html
M  recipes/recipe-03.html
M  recipes/recipe-04.html
M  recipes/recipe-05.html
M  recipes/recipe-06.html
M  recipes/recipe-07.html
M  recipes/recipe-08.html
M  recipes/recipe-09.html
M  recipes/recipe-10.html
M  recipes/recipe-11.html
M  recipes/recipe-12.html
A  scripts/lib/export_recipe_video_prompts.py
M  src/build_recipes.py
M  src/validate_recipes_json.py
?? "\347\253\231\351\225\267\345\260\210\347\224\250/video_prompts/"
PS C:\Users\User\ahpal-library> & git commit -m "feat(recipes): support optional 11-char youtube_id with nocookie embed & VideoObject"
[main 238615a] feat(recipes): support optional 11-char youtube_id with nocookie embed & VideoObject
 16 files changed, 193 insertions(+), 104 deletions(-)
 create mode 100644 scripts/lib/export_recipe_video_prompts.py
PS C:\Users\User\ahpal-library> & git push
Enumerating objects: 42, done.
Counting objects: 100% (42/42), done.
Delta compression using up to 12 threads
Compressing objects: 100% (22/22), done.
Writing objects: 100% (22/22), 7.67 KiB | 3.83 MiB/s, done.
Total 22 (delta 18), reused 0 (delta 0), pack-reused 0 (from 0)
remote: Resolving deltas: 100% (18/18), completed with 18 local objects.
To https://github.com/praystone/ahpal-library.git
   442e133..238615a  main -> main
PS C:\Users\User\ahpal-library> & python .\src\validate_recipes_json.py
[GATE PASS] 共 12 道食譜通過檢查（youtube_id 選填，嚴格 11 碼）
PS C:\Users\User\ahpal-library> & python .\src\build_recipes.py
[RECIPE OK] recipe-01.html (8452 bytes)
[RECIPE OK] recipe-02.html (8530 bytes)
[RECIPE OK] recipe-03.html (8445 bytes)
[RECIPE OK] recipe-04.html (8695 bytes)
[RECIPE OK] recipe-05.html (8507 bytes)
[RECIPE OK] recipe-06.html (7921 bytes)
[RECIPE OK] recipe-07.html (8053 bytes)
[RECIPE OK] recipe-08.html (7780 bytes)
[RECIPE OK] recipe-09.html (7768 bytes)
[RECIPE OK] recipe-10.html (7846 bytes)
[RECIPE OK] recipe-11.html (8186 bytes)
[RECIPE OK] recipe-12.html (7816 bytes)
[RECIPE IDX OK] index.html (8230 bytes)
[INDEX] 總館首頁計數同步為 12 道
PS C:\Users\User\ahpal-library> & git add data/recipes/home_cooking.json recipes/
PS C:\Users\User\ahpal-library> & git commit -m "feat(recipes): embed YouTube video for recipe"
On branch main
Your branch is up to date with 'origin/main'.

Untracked files:
  (use "git add <file>..." to include in what will be committed)
        "\347\253\231\351\225\267\345\260\210\347\224\250/video_prompts/"

nothing added to commit but untracked files present (use "git add" to track)
PS C:\Users\User\ahpal-library> & git push
Everything up-to-date
PS C:\Users\User\ahpal-library>

漂亮！`validate_recipes_json.py` 與 `build_recipes.py` 都已經順利寫入並通過驗證與重新渲染（12 道食譜頁、食譜目錄與總館首頁計數都同步完成）。

接下來我們完成剩下兩步：

1. **匯出 12 份 AI 影片分鏡提示詞＋Shorts 旁白＋YouTube 導流文案**到 `站長專用\video_prompts\`。
2. **安全推送（凍結發版）**：只把 `src/`、`scripts/lib/`、`recipes/`、`index.html` 加入 Git 並推送，**刻意排除 `站長專用/**`，避免工作腳本與未發布草稿外流。

---

### 一、匯出 12 份影片製作包並抽驗檔案數

請直接在 PowerShell 7.7 貼上執行：

```powershell
$ErrorActionPreference = "Stop"
Set-Location -LiteralPath "C:\Users\User\ahpal-library"

$utf8NoBom = New-Object System.Text.UTF8Encoding $false
New-Item -ItemType Directory -Force -Path "C:\Users\User\ahpal-library\scripts\lib", "C:\Users\User\ahpal-library\站長專用\video_prompts" | Out-Null

$exportCode = @'
# -*- coding: utf-8 -*-
import json
from pathlib import Path

LIB_ROOT = Path(r"C:\Users\User\ahpal-library")

def _build_md(rec: dict) -> str:
    slug = rec["slug"]
    dish = rec["dish_name"]
    appliance = rec["appliance"]
    servings = rec["servings"]
    prep_m = rec["prep_minutes"]
    cook_m = rec["cook_minutes"]
    url = rec["canonical_path"]
    summary = rec["summary"]
    steps = rec.get("steps", [])
    tips = rec.get("pro_tips", [])
    key_ing = "、".join(x["item"] for x in rec.get("ingredients", [])[:4])
    main_tip = tips[0] if tips else "掌握火候與比例是關鍵。"
    s1 = steps[0] if len(steps) > 0 else "備齊食材。"
    s2 = steps[1] if len(steps) > 1 else "依火候烹調。"
    s3 = steps[-1] if len(steps) > 2 else "調味起鍋。"

    narration = (
        f"【00:00-00:05 痛點開場】\n"
        f"想做「{dish}」又怕翻車？這支用 {appliance}，備料約 {prep_m} 分鐘、烹調約 {cook_m} 分鐘搞定！\n\n"
        f"【00:05-00:22 核心步驟】\n"
        f"先備好 {key_ing}：{s1}\n"
        f"火候關鍵：{s2}\n"
        f"收尾：{s3}\n\n"
        f"【00:22-00:32 防雷秘訣】\n"
        f"重點提醒：{main_tip}\n\n"
        f"【00:32-00:40 導流收尾】\n"
        f"完整克數比例表與防雷救援都在雅寶圖書館，點資訊欄或置頂留言連結就能直接對照開煮！"
    )

    prompts = (
        f"1. **鏡頭一（備料特寫 · 3～5 秒）**：\n"
        f"`Overhead food photography and slow push-in shot of fresh ingredients for {dish} ({key_ing}) neatly arranged on a kitchen counter, natural daylight, realistic textures, 4k, no text overlay.`\n\n"
        f"2. **鏡頭二（烹調動態 · 6～8 秒）**：\n"
        f"`Close-up realistic cooking video using {appliance} for {dish}, gentle steam rising, sauce combining, warm home kitchen lighting, smooth motion, 4k.`\n\n"
        f"3. **鏡頭三（防雷關鍵動作 · 5～7 秒）**：\n"
        f"`Macro shot of stirring and checking doneness of {dish}, glossy texture and rich colors, home-cooked style, natural camera movement, 4k.`\n\n"
        f"4. **鏡頭四（成品上桌 · 4～6 秒）**：\n"
        f"`Appetizing finished {dish} in a ceramic dish on a dining table for {servings}, subtle steam, warm atmosphere, slow pull-back shot, 4k.`"
    )

    yt_title = f"{dish}｜{appliance}家常食譜實戰（{servings}）"
    yt_desc = (
        f"【完整圖文食譜＋精準克數比例】\n{url}\n\n"
        f"【12 道家常與電鍋料理總覽】\nhttps://library.ahpal.com/recipes/index.html\n\n"
        f"{summary}\n"
        f"器具：{appliance}｜份量：{servings}｜耗時：備料約 {prep_m} 分鐘／烹調約 {cook_m} 分鐘\n"
        f"#家常菜 #電鍋料理 #快手料理 #雅寶圖書館"
    )
    pinned = (
        f"完整食材比例表、火候時間軸與失敗救援都在這裡 👉 {url}\n"
        f"看更多家常與電鍋食譜 👉 https://library.ahpal.com/recipes/index.html"
    )

    return (
        f"# {slug.upper()}：{dish} — AI 影片製作與導流包\n\n"
        f"- 專屬食譜網址：{url}\n"
        f"- 食譜總覽網址：https://library.ahpal.com/recipes/index.html\n\n"
        f"## 一、30～40 秒 Shorts 旁白腳本\n\n{narration}\n\n"
        f"## 二、4 鏡 AI 分鏡畫面提示詞\n\n{prompts}\n\n"
        f"## 三、YouTube 發布文案與導流模板\n\n"
        f"**標題：** `{yt_title}`\n\n"
        f"**資訊欄（第一行固定放本道菜網址）：**\n```text\n{yt_desc}\n```\n\n"
        f"**置頂留言：**\n```text\n{pinned}\n```\n"
    )

def main() -> None:
    json_path = LIB_ROOT / "data" / "recipes" / "home_cooking.json"
    out_dir = LIB_ROOT / "站長專用" / "video_prompts"
    out_dir.mkdir(parents=True, exist_ok=True)
    book = json.loads(json_path.read_text(encoding="utf-8"))
    recipes = book.get("recipes", [])
    idx_lines = [
        "# 《家常快手與電鍋料理實戰》12 道 AI 影片製作與導流總表\n\n",
        "| 編號 | 料理名稱 | 腳本檔名 | 專屬導流網址 |\n| :--- | :--- | :--- | :--- |\n",
    ]
    for rec in recipes:
        slug = rec["slug"]
        fname = f"{slug}-video-pack.md"
        (out_dir / fname).write_text(_build_md(rec), encoding="utf-8")
        idx_lines.append(f"| `{slug}` | {rec['dish_name']} | `{fname}` | {rec['canonical_path']} |\n")
        print(f"[EXPORT OK] {fname}")
    (out_dir / "00-index.md").write_text("".join(idx_lines), encoding="utf-8")
    print(f"[EXPORT IDX OK] 共 {len(recipes)} 份影片製作包")

if __name__ == "__main__":
    main()
'@

[System.IO.File]::WriteAllText("C:\Users\User\ahpal-library\scripts\lib\export_recipe_video_prompts.py", $exportCode, $utf8NoBom)
& python .\scripts\lib\export_recipe_video_prompts.py
Get-ChildItem -LiteralPath "C:\Users\User\ahpal-library\站長專用\video_prompts" -File | Measure-Object | ForEach-Object {
    Write-Host ("站長專用\video_prompts 檔案總數：{0} 個" -f $_.Count) -ForegroundColor Green
}

```

---

### 二、凍結發版推送（排除 `站長專用/`）

確認匯出完成後，如果要把這版支援 `youtube_id` 的建置流程與 12 份食譜頁推上遠端，用這組指令精準只加這四塊：

```powershell
$ErrorActionPreference = "Stop"
Set-Location -LiteralPath "C:\Users\User\ahpal-library"

& python .\src\validate_recipes_json.py
& python .\src\build_recipes.py

& git add src/validate_recipes_json.py src/build_recipes.py scripts/lib/export_recipe_video_prompts.py recipes/ index.html
& git status --short
& git commit -m "feat(recipes): support optional 11-char youtube_id with nocookie embed & VideoObject"
& git push

```

---

### 三、之後每上線一支 YouTube 影片的日常更新流程

1. 在 `data\recipes\home_cooking.json` 對應那道菜加上 `"youtube_id": "你的11碼ID"`。
2. 執行：
```powershell
& python .\src\validate_recipes_json.py
& python .\src\build_recipes.py
& git add data/recipes/home_cooking.json recipes/
& git commit -m "feat(recipes): embed YouTube video for recipe"
& git push

```



先跑完第一段把 12 份製作包匯出來吧；等影片做好要填第一組 `youtube_id` 時，隨時把影片 ID 跟食譜編號丟給我，我幫你核對格式與更新步驟。

------這傢伙竟然知道我的名子看來AI已經量子隧穿了，可以去偷挖比特幣了~~~
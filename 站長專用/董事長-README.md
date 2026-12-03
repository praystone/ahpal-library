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
#Requires -Version 5.1
# run-library-batch.ps1 - 雅寶圖書館一鍵批次產線
param(
    [string]$Series = "",
    [string]$Slug = "",
    [int]$Limit = 0, [switch]$Force,
    [switch]$NoPause
)

[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8
chcp 65001 | Out-Null

$ProjectRoot = "C:\Users\User\ahpal-library"
Set-Location $ProjectRoot$env:PYTHONPATH = "C:\Users\User\ahpal-static;C:\Users\User\ahpal-static\src;C:\Users\User\ahpal-library\src"

function Wait-Exit {
    if (-not $NoPause) {
        Read-Host "按 Enter 鍵關閉視窗..." | Out-Null
    }
}

Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  ?? 雅寶圖書館批次產線" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan

if (-not (Test-Path "$ProjectRoot\src\topics_library.json")) {
    Write-Host "? 找不到 src\topics_library.json" -ForegroundColor Red
    Wait-Exit; exit 1
}
if (-not (Test-Path "$ProjectRoot\src\build_library.py")) {
    Write-Host "? 找不到 src\build_library.py" -ForegroundColor Red
    Wait-Exit; exit 1
}

$pyArgs = @("src\build_library.py")
if ($Series) { $pyArgs += @("--series", $Series) }
if ($Slug)   { $pyArgs += @("--slug", $Slug) }
if ($Limit -gt 0) { $pyArgs += @("--limit", $Limit) }
if ($Force)  {$pyArgs += "--force" }

Write-Host "執行：python $($pyArgs -join ' ')" -ForegroundColor Yellow
& python @pyArgs
if ($LASTEXITCODE -ne 0) {
    Write-Host "? 生成失敗（ExitCode: $LASTEXITCODE）" -ForegroundColor Red
    Wait-Exit; exit 1
}

Write-Host ""
Write-Host "?? 品質閘門檢查..." -ForegroundColor Cyan
$lessons = Get-ChildItem -Path$ProjectRoot -Recurse -Filter "lesson-*.html" -File
$bad = @()
foreach ($f in $lessons) {$raw = Get-Content $f.FullName -Raw -Encoding UTF8$problems = @()
    if ($f.Length -lt 12000) {$problems += "檔案太小($($f.Length) bytes)" }
    if ($raw -notmatch '<link\s+rel="canonical"') { $problems += "缺 canonical" }
    if (([regex]::Matches($raw, '<!DOCTYPE')).Count -gt 1) {$problems += "雙重 DOCTYPE" }
    if (([regex]::Matches($raw, '<h1')).Count -ne 1) {$problems += "H1 數量不是 1" }
    if ($raw -match '<p><li>') {$problems += "<p><li> 巢狀" }
    if ($raw -match '```') { $problems += "殘留 Markdown 程式碼區塊符號" }
    if ($raw -match '\[[^\]]+\]\(https?://') { $problems += "殘留 Markdown 連結語法" }
    if ($raw -match '(用?想要|用戶想要|?构：|結構：)') { $problems += "殘留草稿規劃字樣" }
    if ($raw -match '<[a-zA-Z0-9_-]+(?:\s+[^>]*)?\s*$') { $problems += "結尾有未閉合標籤" }

    $preOpen = ([regex]::Matches($raw, '<pre\b[^>]*>', 'IgnoreCase')).Count
    $preClose = ([regex]::Matches($raw, '</pre\s*>', 'IgnoreCase')).Count
    $codeOpen = ([regex]::Matches($raw, '<code\b[^>]*>', 'IgnoreCase')).Count
    $codeClose = ([regex]::Matches($raw, '</code\s*>', 'IgnoreCase')).Count
    if ($preOpen -ne $preClose) { $problems += "pre 標籤未閉合($preOpen/$preClose)" }
    if ($codeOpen -ne $codeClose) { $problems += "code 標籤未閉合($codeOpen/$codeClose)" }

    if ($raw -notmatch '(踩雷|排查)') { $problems += "缺第 4 節踩雷/排查" }
    if ($raw -notmatch '(邊界|不適用|決策邊界)') { $problems += "缺第 5 節適用邊界" }

    if ($problems.Count -gt 0) {
        $bad += [PSCustomObject]@{ File = $f.Name; Problems = ($problems -join "; ") }
    }
}

if ($bad.Count -gt 0) {
    Write-Host "? 以下檔案未過品質閘門：" -ForegroundColor Red
    $bad | Format-Table -AutoSize
    Wait-Exit; exit 1
}
Write-Host "? 全部 $($lessons.Count) 個 lesson 檔通過品質閘門" -ForegroundColor Green

Write-Host ""
Write-Host "?? 部署至 GitHub / Cloudflare Pages..." -ForegroundColor Cyan
$status = cmd /c "git status --porcelain 2>&1" | Out-String
if (-not $status.Trim()) {
    Write-Host "?? 無變更，跳過部署" -ForegroundColor Yellow
} else {
    cmd /c "git add -A" | Out-Null
    $stamp = Get-Date -Format "yyyy-MM-dd_HH-mm"
    $msg = "library: batch update $stamp"
    cmd /c "git commit -m `"$msg`"" | Out-Null
    cmd /c "git push origin main 2>&1" | Out-String | Write-Host
    Write-Host "? git push 完成" -ForegroundColor Green
}

Write-Host ""
Write-Host "? 全流程完成。線上：[https://library.ahpal.com/](https://library.ahpal.com/)" -ForegroundColor Green
Wait-Exit
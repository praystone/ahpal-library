#Requires -Version 7.0
[CmdletBinding()]
param()

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$RootDir = 'C:\Users\User\ahpal-library'
if (-not (Test-Path -LiteralPath $RootDir -PathType Container)) {
    throw "找不到專案根目錄：$RootDir"
}
Set-Location -LiteralPath $RootDir

function Show-Header {
    Clear-Host
    Write-Host "==========================================================" -ForegroundColor Cyan
    Write-Host "  AHPAL Library Master Console (PowerShell 7+)" -ForegroundColor Cyan
    Write-Host "  根目錄：$RootDir" -ForegroundColor DarkGray
    Write-Host "==========================================================" -ForegroundColor Cyan
}

function Pause-Back {
    Write-Host ""
    Read-Host "按 Enter 回到主選單" | Out-Null
}

function Get-ScanRoots {
    $roots = @($RootDir)
    foreach ($sub in @('scripts', 'src', '站長專用')) {
        $p = Join-Path $RootDir $sub
        if (Test-Path -LiteralPath $p -PathType Container) {
            $roots += $p
        }
    }
    return $roots
}

function List-AllScripts {
    Write-Host "`n[1] 盤點根目錄、scripts、src 與站長專用下的指令碼 (.ps1 / .py)`n" -ForegroundColor Yellow

    foreach ($base in (Get-ScanRoots)) {
        $label = if ($base -eq $RootDir) { '根目錄' } else { $base.Substring($RootDir.Length + 1) }
        Write-Host "--- $label ---" -ForegroundColor Green
        $items = @(Get-ChildItem -LiteralPath $base -Recurse -File -ErrorAction SilentlyContinue |
            Where-Object {
                $_.Extension -in '.ps1', '.py' -and
                $_.FullName -notmatch '\\__pycache__\\' -and
                $_.FullName -ne (Join-Path $RootDir 'ahpal-library-master.ps1')
            } |
            Sort-Object FullName)

        if ($items.Count -eq 0) {
            Write-Host "  (無腳本檔)" -ForegroundColor DarkGray
        }
        else {
            $items |
                Select-Object @{N='Path';E={ $_.FullName.Substring($RootDir.Length + 1) }}, Length, LastWriteTime |
                Format-Table -AutoSize
        }
    }
}

function Show-DirectoryOverview {
    Write-Host "`n[2] 檢視 ahpal-library 各子目錄與檔案統計`n" -ForegroundColor Yellow

    $dirs = @(Get-ChildItem -LiteralPath $RootDir -Directory -ErrorAction SilentlyContinue | Sort-Object Name)
    $rows = foreach ($d in $dirs) {
        $files = @(Get-ChildItem -LiteralPath $d.FullName -Recurse -File -ErrorAction SilentlyContinue)
        $sumObj = $files | Measure-Object Length -Sum
        $totalBytes = if ($null -ne $sumObj -and $null -ne $sumObj.Sum) { [int64]$sumObj.Sum } else { [int64]0 }
        [PSCustomObject]@{
            Directory = $d.Name
            FileCount = $files.Count
            SizeKB    = [math]::Round($totalBytes / 1KB, 1)
            LastWrite = $d.LastWriteTime
        }
    }
    $rows | Format-Table -AutoSize

    Write-Host "--- 根目錄檔案 ---" -ForegroundColor Green
    @(Get-ChildItem -LiteralPath $RootDir -File -ErrorAction SilentlyContinue | Sort-Object Name) |
        Format-Table Name, Length, LastWriteTime -AutoSize
}

function Run-SelectedScript {
    Write-Host "`n[3] 挑選並執行現有腳本 (.ps1 / .py)`n" -ForegroundColor Yellow

    $candidates = @()
    foreach ($base in (Get-ScanRoots)) {
        $found = @(Get-ChildItem -LiteralPath $base -Recurse -File -ErrorAction SilentlyContinue |
            Where-Object {
                $_.Extension -in '.ps1', '.py' -and
                $_.FullName -notmatch '\\__pycache__\\' -and
                $_.FullName -ne (Join-Path $RootDir 'ahpal-library-master.ps1')
            } |
            Sort-Object FullName)
        $candidates += $found
    }

    if ($candidates.Count -eq 0) {
        Write-Host "找不到可執行的 .ps1 或 .py 腳本。" -ForegroundColor DarkGray
        return
    }

    for ($i = 0; $i -lt $candidates.Count; $i++) {
        $rel = $candidates[$i].FullName.Substring($RootDir.Length + 1)
        Write-Host ("  [{0}] {1}" -f ($i + 1), $rel)
    }
    Write-Host "  [0] 取消返回" -ForegroundColor DarkGray

    $choice = Read-Host "`n請輸入編號"
    if ($choice -eq '0' -or [string]::IsNullOrWhiteSpace($choice)) {
        return
    }

    $idx = 0
    if (-not [int]::TryParse($choice, [ref]$idx) -or $idx -lt 1 -or $idx -gt $candidates.Count) {
        Write-Host "輸入無效。" -ForegroundColor Red
        return
    }

    $target = $candidates[$idx - 1].FullName
    $ext = [System.IO.Path]::GetExtension($target).ToLowerInvariant()
    $confirm = Read-Host "確定執行 $target ? (y/N)"
    if ($confirm -notin @('y', 'Y')) {
        Write-Host "已取消。" -ForegroundColor DarkGray
        return
    }

    if ($ext -eq '.ps1') {
        & $target
    }
    elseif ($ext -eq '.py') {
        & python -X utf8 $target
    }
}

function Run-SitemapGenerator {
    Write-Host "`n[4] 重新產生 sitemap.xml (src\gen_sitemap.py)`n" -ForegroundColor Yellow
    $sitemapScript = Join-Path $RootDir 'src\gen_sitemap.py'
    if (-not (Test-Path -LiteralPath $sitemapScript -PathType Leaf)) {
        Write-Host "找不到 $sitemapScript" -ForegroundColor Red
        return
    }
    & python -X utf8 $sitemapScript
    $smPath = Join-Path $RootDir 'sitemap.xml'
    if (Test-Path -LiteralPath $smPath -PathType Leaf) {
        $sm = Get-Item -LiteralPath $smPath
        Write-Host "`nsitemap.xml 大小：$($sm.Length) bytes，更新時間：$($sm.LastWriteTime)" -ForegroundColor Green
    }
}

function Show-GitStatusAndDiff {
    Write-Host "`n[5] 檢視 Git 狀態與最近 Commit`n" -ForegroundColor Yellow
    if (-not (Test-Path -LiteralPath (Join-Path $RootDir '.git') -PathType Container)) {
        Write-Host "此目錄尚未初始化 Git 儲存庫。" -ForegroundColor DarkGray
        return
    }
    git status -s
    Write-Host "`n--- 最近 5 筆 Commit ---" -ForegroundColor Green
    git log -n 5 --oneline
}

function Commit-And-PushMain {
    Write-Host "`n[6] 暫存、Commit 並 Push 到 origin/main`n" -ForegroundColor Yellow
    if (-not (Test-Path -LiteralPath (Join-Path $RootDir '.git') -PathType Container)) {
        Write-Host "此目錄尚未初始化 Git 儲存庫。" -ForegroundColor DarkGray
        return
    }
    git status -s
    $ans = Read-Host "`n確認要執行 git add . 、commit 與 git push origin main 嗎？(y/N)"
    if ($ans -notin @('y', 'Y')) {
        Write-Host "已取消。" -ForegroundColor DarkGray
        return
    }
    $msg = Read-Host "請輸入 commit 訊息（留空則使用預設訊息）"
    if ([string]::IsNullOrWhiteSpace($msg)) {
        $stamp = Get-Date -Format 'yyyy-MM-dd HH:mm'
        $msg = "chore(library): 更新內容與站務檔案 ($stamp)"
    }
    git add .
    git commit -m $msg
    git push origin main
}

function Inspect-TargetFolderFiles {
    Write-Host "`n[7] 查看特定子目錄檔案清單`n" -ForegroundColor Yellow
    $dirs = @(Get-ChildItem -LiteralPath $RootDir -Directory -ErrorAction SilentlyContinue | Sort-Object Name)
    for ($i = 0; $i -lt $dirs.Count; $i++) {
        Write-Host ("  [{0}] {1}" -f ($i + 1), $dirs[$i].Name)
    }
    Write-Host "  [0] 返回" -ForegroundColor DarkGray
    $sel = Read-Host "`n請選擇資料夾編號"
    $num = 0
    if (-not [int]::TryParse($sel, [ref]$num) -or $num -lt 1 -or $num -gt $dirs.Count) {
        return
    }
    $chosen = $dirs[$num - 1].FullName
    @(Get-ChildItem -LiteralPath $chosen -Recurse -File -ErrorAction SilentlyContinue) |
        Select-Object @{N='File';E={ $_.FullName.Substring($chosen.Length + 1) }}, Length, LastWriteTime |
        Format-Table -AutoSize
}

do {
    Show-Header
    Write-Host "  [1] 盤點現有指令碼 (.ps1 / .py)"
    Write-Host "  [2] 檢視各子目錄與檔案統計"
    Write-Host "  [3] 挑選並執行現有腳本"
    Write-Host "  [4] 重新產生 sitemap.xml"
    Write-Host "  [5] 檢視 Git 狀態與最近 Commit"
    Write-Host "  [6] 確認後 Commit 並 Push 到 origin/main"
    Write-Host "  [7] 查看特定子目錄檔案清單"
    Write-Host "  [0] 離開"
    Write-Host "----------------------------------------------------------" -ForegroundColor Cyan

    $op = Read-Host "請選擇功能編號"
    switch ($op) {
        '1' { List-AllScripts; Pause-Back }
        '2' { Show-DirectoryOverview; Pause-Back }
        '3' { Run-SelectedScript; Pause-Back }
        '4' { Run-SitemapGenerator; Pause-Back }
        '5' { Show-GitStatusAndDiff; Pause-Back }
        '6' { Commit-And-PushMain; Pause-Back }
        '7' { Inspect-TargetFolderFiles; Pause-Back }
        '0' { Write-Host "已離開 Master 總控台。" -ForegroundColor Cyan; break }
        default { Write-Host "請輸入有效編號 (0-7)。" -ForegroundColor Red; Start-Sleep -Milliseconds 700 }
    }
} while ($op -ne '0')
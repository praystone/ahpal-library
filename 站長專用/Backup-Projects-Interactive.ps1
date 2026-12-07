#Requires -Version 5.1
param(
    [switch]$Compress,
    [switch]$KeepUncompressed,
    [string]$BackupRoot = 'C:\Users\User\ahpal-backup\all-projects-slim-interactive',
    [int]$KeepCount = 3
)

[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8
$env:LC_ALL = 'C.UTF-8'
try { chcp 65001 | Out-Null } catch {}

# 專案清單（可透過選單 [N] 新增並選擇是否寫回本腳本）
# --- PROJECTS_START ---
[hashtable[]]$Projects = @(
    @{ Name = '01-ahpal-static';        Path = 'C:\Users\User\ahpal-static' }
    @{ Name = '02-system-tools';        Path = 'C:\Users\User\ahpal-AI-archive\system-tools' }
    @{ Name = '03-AHPAL-Sync';          Path = 'C:\Users\User\Desktop\AHPAL-Sync' }
    @{ Name = '04-ahpal-novels';        Path = 'C:\Projects\ahpal_backup\backup-7.10.2025_06-35-38_flwsybvf675b\mysql\hugo_site' }
    @{ Name = '05-ahpal-memories';      Path = 'C:\Projects\ahpal_backup\backup-7.10.2025_06-35-38_flwsybvf675b\mysql\uchome_site' }
    @{ Name = '06-ahpal-memories-bbs2'; Path = 'C:\Projects\ahpal_backup\backup-7.10.2025_06-35-38_flwsybvf675b\mysql\uchome_bbs2_site' }
    @{ Name = '07-ahpal-pet';           Path = 'C:\Users\User\ahpal-pet' }
    @{ Name = '08-ahpal-farm';          Path = 'C:\Users\User\ahpal-farm' }
    @{ Name = '09-ahpal-tools';         Path = 'C:\Users\User\ahpal-tools' }
    @{ Name = '10-ahpal-wiki';          Path = 'C:\Users\User\ahpal-wiki' }
    @{ Name = '11-ahpal-ai-archive';    Path = 'C:\Users\User\ahpal-ai-archive-git' }
    @{ Name = '12-ahpal-library';       Path = 'C:\Users\User\ahpal-library' }
)
# --- PROJECTS_END ---

# 瘦身核心：排除可重建的靜態輸出、歷史備份、版本庫與大型媒體／日誌
$ExcludeDirs = @(
    '.git',
    'node_modules',
    '__pycache__',
    '.venv',
    'venv',
    'resources',
    'public',
    'backups',
    'AI檔案庫',
    'novels.bak*',
    'static-data-old*',
    'json-fix*',
    '_albums-backup*',
    '_blogs-backup*',
    '_rn-backups*',
    'data-backups*',
    '_backup*',
    'images',
    'logs'
)

# 排除備份檔、日誌、暫存與大型資料庫 dump／影音
$ExcludeFiles = @(
    '*.bak',
    '*.bak-*',
    '*.tmp',
    '*.temp',
    '*.log',
    '*.sql',
    '*.zip',
    '*.mp4',
    'Thumbs.db',
    'Desktop.ini'
)

function Test-SafeText([string]$Value) {
    if ([string]::IsNullOrWhiteSpace($Value)) { return $false }
    if ($Value -match '[<>]') { return $false }
    return $true
}

function Save-ProjectToScript([string]$Name, [string]$Path) {
    if (-not $PSCommandPath -or -not (Test-Path -LiteralPath $PSCommandPath)) {
        Write-Host "⚠️ 無法取得腳本路徑，僅於本次工作階段生效。" -ForegroundColor Yellow
        return
    }
    $content = Get-Content -LiteralPath $PSCommandPath -Raw -Encoding UTF8
    $startMarker = '# --- PROJECTS_START ---'
    $endMarker   = '# --- PROJECTS_END ---'
    $sIdx = $content.IndexOf($startMarker)
    $eIdx = $content.IndexOf($endMarker)
    if ($sIdx -lt 0 -or $eIdx -le $sIdx) {
        Write-Host "⚠️ 找不到專案清單標記，僅於本次工作階段生效。" -ForegroundColor Yellow
        return
    }

    $entries = foreach ($p in $Projects) {
        $n = ([string]$p.Name).Replace("'", "''")
        $pt = ([string]$p.Path).Replace("'", "''")
        "    @{ Name = '$n'; Path = '$pt' }"
    }

    $newBlock = "$startMarker`r`n[hashtable[]]`$Projects = @(`r`n" + ($entries -join "`r`n") + "`r`n)`r`n"
    $updated = $content.Substring(0, $sIdx) + $newBlock + $content.Substring($eIdx)
    [System.IO.File]::WriteAllText($PSCommandPath, $updated, [System.Text.UTF8Encoding]::new($true))
    Write-Host "💾 已將新專案寫入腳本：$Name" -ForegroundColor Green
}

function Add-NewProjectInteractive {
    Write-Host "`n--- 新增專案 ---" -ForegroundColor Cyan
    $rawName = Read-Host "請輸入專案代號／名稱（例如 13-new-project，留空取消）"
    if ([string]::IsNullOrWhiteSpace($rawName)) {
        Write-Host "已取消新增。" -ForegroundColor DarkGray
        return $null
    }
    $cleanName = $rawName.Trim()
    if (-not (Test-SafeText $cleanName)) {
        Write-Host "❌ 名稱不可包含 < 或 > 字元。" -ForegroundColor Red
        return $null
    }

    $rawPath = Read-Host "請輸入本機完整路徑（例如 C:\Users\User\my-project）"
    $cleanPath = $rawPath.Trim().Trim('"')
    if (-not (Test-SafeText $cleanPath)) {
        Write-Host "❌ 路徑不可包含 < 或 > 字元。" -ForegroundColor Red
        return $null
    }
    if (-not (Test-Path -LiteralPath $cleanPath)) {
        Write-Host "⚠️ 提醒：目前找不到此路徑（$cleanPath），仍可先加入清單，日後再備份。" -ForegroundColor Yellow
    }

    $newProj = @{ Name = $cleanName; Path = $cleanPath }
    $script:Projects += [hashtable]$newProj
    Write-Host "✅ 已加入目前選單：[$($script:Projects.Count)] $cleanName -> $cleanPath" -ForegroundColor Green

    $persist = Read-Host "是否永久寫入此腳本？(y/N)"
    if ($persist.Trim().ToLower() -eq 'y') {
        Save-ProjectToScript -Name $cleanName -Path $cleanPath
    }
    return $newProj
}

function Show-PathHealth {
    Write-Host "`n--- 專案來源路徑健檢 ---" -ForegroundColor Cyan
    $idx = 1
    foreach ($p in $Projects) {
        $exists = Test-Path -LiteralPath $p.Path
        if ($exists) {
            Write-Host ("  [{0,2}] {1,-22} -> 存在 | {2}" -f $idx, $p.Name, $p.Path) -ForegroundColor Green
        } else {
            Write-Host ("  [{0,2}] {1,-22} -> 遺失 | {2}" -f $idx, $p.Name, $p.Path) -ForegroundColor Red
        }
        $idx++
    }
}

function Show-LatestReport {
    if (-not (Test-Path -LiteralPath $BackupRoot)) {
        Write-Host "⚠️ 尚無備份根目錄：$BackupRoot" -ForegroundColor Yellow
        return
    }
    $latestReport = Get-ChildItem -LiteralPath $BackupRoot -Recurse -Filter 'backup-report.txt' -File -ErrorAction SilentlyContinue |
        Sort-Object LastWriteTime -Descending |
        Select-Object -First 1
    if (-not $latestReport) {
        Write-Host "⚠️ 找不到任何 backup-report.txt。" -ForegroundColor Yellow
        return
    }
    Write-Host "`n--- 最新備份報告：$($latestReport.FullName) ---" -ForegroundColor Cyan
    Get-Content -LiteralPath $latestReport.FullName -Encoding UTF8 | ForEach-Object { Write-Host $_ }
}

function Invoke-SelectedBackup {
    param(
        [Parameter(Mandatory)]
        [hashtable[]]$SelectedList,
        [string]$ModeLabel = '自選備份',
        [switch]$DryRun
    )

    if (-not $SelectedList -or $SelectedList.Count -eq 0) {
        Write-Host "⚠️ 未選擇任何專案。" -ForegroundColor Yellow
        return
    }

    $Timestamp = Get-Date -Format 'yyyy-MM-dd_HH-mm-ss'
    $TargetDir = Join-Path $BackupRoot "${Timestamp}_${ModeLabel}"

    Write-Host "`n============================================================" -ForegroundColor Cyan
    Write-Host "  🦞 雅寶專案【瘦身版】備份 - $ModeLabel" -ForegroundColor Green
    Write-Host "  時間：$Timestamp" -ForegroundColor Cyan
    Write-Host "  目標：$TargetDir" -ForegroundColor Cyan
    Write-Host "  壓縮：$Compress (保留未壓縮：$KeepUncompressed) | 預覽模式：$DryRun" -ForegroundColor Cyan
    Write-Host "============================================================" -ForegroundColor Cyan

    if ($DryRun) {
        foreach ($proj in $SelectedList) {
            $exists = Test-Path -LiteralPath $proj.Path
            $status = if ($exists) { '可備份' } else { '路徑不存在(略過)' }
            Write-Host ("  [預覽] {0,-22} | {1,-16} | {2}" -f $proj.Name, $status, $proj.Path) -ForegroundColor Yellow
        }
        Write-Host "ℹ️ 預覽完成，未建立任何檔案或目錄。" -ForegroundColor DarkGray
        return
    }

    New-Item -ItemType Directory -Path $TargetDir -Force | Out-Null

    $ReportLines = [System.Collections.Generic.List[string]]::new()
    $ReportLines.Add("AHPAL 專案【瘦身版】備份報告 ($ModeLabel) - $Timestamp")
    $ReportLines.Add("備份目錄：$TargetDir")
    $ReportLines.Add('------------------------------------------------------------')

    $TotalFiles = 0
    $TotalBytesAll = 0

    foreach ($proj in $SelectedList) {
        $projName = [string]$proj.Name
        $projPath = [string]$proj.Path
        $destPath = Join-Path $TargetDir $projName

        if (-not (Test-Path -LiteralPath $projPath)) {
            Write-Host "⚠️  略過（路徑不存在）：$projName -> $projPath" -ForegroundColor Yellow
            $ReportLines.Add("[SKIP] $projName | 路徑不存在：$projPath")
            continue
        }

        Write-Host "📦 備份中：$projName" -ForegroundColor Cyan
        New-Item -ItemType Directory -Path $destPath -Force | Out-Null

        $roboArgs = @(
            $projPath,
            $destPath,
            '/E',
            '/R:1',
            '/W:1',
            '/NFL',
            '/NDL',
            '/NJH',
            '/NJS'
        )

        foreach ($d in $ExcludeDirs) {
            $roboArgs += '/XD'
            $roboArgs += $d
        }

        foreach ($f in $ExcludeFiles) {
            $roboArgs += '/XF'
            $roboArgs += $f
        }

        & robocopy @roboArgs | Out-Null
        $exitCode = $LASTEXITCODE

        if ($exitCode -lt 8) {
            $files = Get-ChildItem -LiteralPath $destPath -Recurse -File -ErrorAction SilentlyContinue
            $fileCount = @($files).Count
            $projBytes = ($files | Measure-Object -Property Length -Sum).Sum
            if (-not $projBytes) { $projBytes = 0 }

            $TotalFiles += $fileCount
            $TotalBytesAll += $projBytes
            $sizeMB = [math]::Round($projBytes / 1MB, 2)

            Write-Host "   ✅ 完成：$fileCount 檔，${sizeMB} MB" -ForegroundColor Green
            $ReportLines.Add("[OK]   $projName | 檔案數: $fileCount | 大小: ${sizeMB} MB | 來源: $projPath")
        } else {
            Write-Host "   ❌ 錯誤：Robocopy 代碼 $exitCode ($projName)" -ForegroundColor Red
            $ReportLines.Add("[ERR]  $projName | Robocopy ExitCode: $exitCode | 來源: $projPath")
        }
    }

    $TotalMB = [math]::Round($TotalBytesAll / 1MB, 2)
    $ReportLines.Add('------------------------------------------------------------')
    $ReportLines.Add("總計檔案數：$TotalFiles 檔 | 瘦身後總大小：${TotalMB} MB")

    $ReportPath = Join-Path $TargetDir 'backup-report.txt'
    [System.IO.File]::WriteAllLines($ReportPath, $ReportLines.ToArray(), [System.Text.UTF8Encoding]::new($false))
    Write-Host "`n📊 瘦身後總計：$TotalFiles 檔，${TotalMB} MB" -ForegroundColor Yellow
    Write-Host "📝 已產生報告：$ReportPath" -ForegroundColor Cyan

    if ($Compress) {
        $ZipPath = "$TargetDir.zip"
        Write-Host "🗜️ 壓縮中：$ZipPath" -ForegroundColor Cyan
        Compress-Archive -Path "$TargetDir\*" -DestinationPath $ZipPath -Force
        $zipMB = [math]::Round((Get-Item -LiteralPath $ZipPath).Length / 1MB, 2)
        Write-Host "   ✅ 壓縮完成：${zipMB} MB" -ForegroundColor Green

        if (-not $KeepUncompressed) {
            Remove-Item -LiteralPath $TargetDir -Recurse -Force -ErrorAction SilentlyContinue
            Write-Host '🧹 已刪除未壓縮暫存資料夾（節省磁碟空間）' -ForegroundColor DarkGray
        }
    }

    # 清理過舊備份資料夾與舊壓縮檔（各自保留最近 $KeepCount 份）
    $OldDirs = Get-ChildItem -LiteralPath $BackupRoot -Directory -ErrorAction SilentlyContinue |
        Sort-Object Name -Descending |
        Select-Object -Skip $KeepCount

    foreach ($old in $OldDirs) {
        Remove-Item -LiteralPath $old.FullName -Recurse -Force -ErrorAction SilentlyContinue
        Write-Host "🗑️ 已清理舊備份目錄：$($old.Name)" -ForegroundColor DarkGray
    }

    $OldZips = Get-ChildItem -LiteralPath $BackupRoot -Filter '*.zip' -File -ErrorAction SilentlyContinue |
        Sort-Object Name -Descending |
        Select-Object -Skip $KeepCount

    foreach ($oldZip in $OldZips) {
        Remove-Item -LiteralPath $oldZip.FullName -Force -ErrorAction SilentlyContinue
        Write-Host "🗑️ 已清理舊壓縮檔：$($oldZip.Name)" -ForegroundColor DarkGray
    }

    Write-Host "🎉 本次備份流程結束（$ModeLabel）！" -ForegroundColor Green
}

function Parse-Selection([string]$InputText, [int]$MaxCount) {
    $selectedIndexes = [System.Collections.Generic.SortedSet[int]]::new()
    $tokens = $InputText.Split(',') | ForEach-Object { $_.Trim() } | Where-Object { $_ -ne '' }

    foreach ($tok in $tokens) {
        if ($tok -match '^(\d+)\s*-\s*(\d+)$') {
            $start = [int]$matches[1]
            $end   = [int]$matches[2]
            if ($start -gt $end) {
                $tmp = $start; $start = $end; $end = $tmp
            }
            for ($k = $start; $k -le $end; $k++) {
                if ($k -ge 1 -and $k -le $MaxCount) {
                    [void]$selectedIndexes.Add($k)
                }
            }
        } elseif ($tok -match '^\d+$') {
            $num = [int]$tok
            if ($num -ge 1 -and $num -le $MaxCount) {
                [void]$selectedIndexes.Add($num)
            }
        } else {
            return $null
        }
    }

    if ($selectedIndexes.Count -eq 0) { return $null }
    return @($selectedIndexes)
}

while ($true) {
    Write-Host "`n============================================================" -ForegroundColor Cyan
    Write-Host "  雅寶專案【瘦身版】互動備份控制台" -ForegroundColor Green
    Write-Host "  備份根目錄：$BackupRoot | 保留份數：$KeepCount | 壓縮：$Compress" -ForegroundColor DarkGray
    Write-Host "============================================================" -ForegroundColor Cyan

    for ($i = 0; $i -lt $Projects.Count; $i++) {
        $num = $i + 1
        $p = $Projects[$i]
        $mark = if (Test-Path -LiteralPath $p.Path) { '[OK]' } else { '[--]' }
        Write-Host ("  [{0,2}] {1} {2,-22} ({3})" -f $num, $mark, $p.Name, $p.Path)
    }

    Write-Host "------------------------------------------------------------" -ForegroundColor DarkGray
    Write-Host "  [A] 全部專案一起備份（ALL）" -ForegroundColor Yellow
    Write-Host "  [M] 自選多個／範圍專案備份（例如：1,3,7 或 1-3）" -ForegroundColor Yellow
    Write-Host "  [N] 新增專案（加入清單，可選永久寫入腳本）" -ForegroundColor Cyan
    Write-Host "  [D] 預覽模式（Dry-Run 檢視全部專案排除與路徑狀態）" -ForegroundColor Cyan
    Write-Host "  [Z] 切換是否壓縮成 .zip（目前：$Compress）" -ForegroundColor Cyan
    Write-Host "  [C] 檢查全部專案路徑是否存在" -ForegroundColor Cyan
    Write-Host "  [R] 查看最新一份備份報告" -ForegroundColor Cyan
    Write-Host "  [Q] 離開" -ForegroundColor Gray
    Write-Host "------------------------------------------------------------" -ForegroundColor DarkGray
    Write-Host "  提示：直接輸入單一編號（例如 1）即可只備份該單一專案。" -ForegroundColor DarkGray

    $choice = (Read-Host "請輸入選項").Trim()
    if ([string]::IsNullOrWhiteSpace($choice)) { continue }

    switch ($choice.ToUpper()) {
        'Q' {
            Write-Host "已離開互動備份控制台。" -ForegroundColor Green
            break
        }
        'A' {
            Invoke-SelectedBackup -SelectedList $Projects -ModeLabel 'ALL'
        }
        'M' {
            $pick = Read-Host "請輸入編號或範圍（1..$($Projects.Count)，例如 1,4,7 或 1-3）"
            $idxs = Parse-Selection -InputText $pick -MaxCount $Projects.Count
            if (-not $idxs) {
                Write-Host "❌ 輸入格式無效或超出範圍。" -ForegroundColor Red
                continue
            }
            [hashtable[]]$pickedItems = foreach ($idx in $idxs) { [hashtable]$Projects[$idx - 1] }
            $label = 'PICK_' + ($idxs -join '-')
            Invoke-SelectedBackup -SelectedList $pickedItems -ModeLabel $label
        }
        'N' {
            $added = Add-NewProjectInteractive
            if ($null -ne $added) {
                $goNow = Read-Host "要立刻單獨備份剛剛新增的 [$($added.Name)] 嗎？(y/N)"
                if ($goNow.Trim().ToLower() -eq 'y') {
                    [hashtable[]]$oneItem = @([hashtable]$added)
                    Invoke-SelectedBackup -SelectedList $oneItem -ModeLabel "SINGLE_$($added.Name)"
                }
            }
        }
        'D' {
            Invoke-SelectedBackup -SelectedList $Projects -ModeLabel 'DRYRUN' -DryRun
        }
        'Z' {
            $Compress = -not $Compress
            Write-Host "🗜️ 壓縮狀態已切換為：$Compress" -ForegroundColor Green
        }
        'C' {
            Show-PathHealth
        }
        'R' {
            Show-LatestReport
        }
        default {
            if ($choice -match '^\d+$') {
                $num = [int]$choice
                if ($num -ge 1 -and $num -le $Projects.Count) {
                    $proj = [hashtable]$Projects[$num - 1]
                    [hashtable[]]$oneItem = @($proj)
                    Invoke-SelectedBackup -SelectedList $oneItem -ModeLabel "SINGLE_$($proj.Name)"
                } else {
                    Write-Host "❌ 編號超出範圍（1..$($Projects.Count)）。" -ForegroundColor Red
                }
            } else {
                Write-Host "❌ 無法辨識的選項：$choice" -ForegroundColor Red
            }
        }
    }

    if ($choice.ToUpper() -eq 'Q') { break }
}
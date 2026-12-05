Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$CheckerPy   = "C:\Users\User\ahpal-library\scripts\lib\check_all_sitemaps.py"
$ReportDir   = "C:\Users\User\ahpal-library\站長專用\sitemap_reports"
$LatestJson  = Join-Path $ReportDir "latest.json"
$PrevJson    = Join-Path $ReportDir "previous_latest.json"
$SelfPath    = [System.IO.Path]::GetFullPath($PSCommandPath)
$ScanRoots   = @(
    "C:\Users\User\ahpal-library",
    "C:\Users\User\ahpal-static",
    "C:\Users\User\ahpal-wiki"
)

$KnownSites = @(
    "https://www.ahpal.com",
    "https://wiki.ahpal.com",
    "https://tools.ahpal.com",
    "https://library.ahpal.com",
    "https://memories.ahpal.com",
    "https://bbs2.ahpal.com",
    "https://novels.ahpal.com",
    "https://farm.ahpal.com",
    "https://pet.ahpal.com"
)

$KnownSitemaps = @(
    "https://wiki.ahpal.com/sitemap.xml",
    "https://tools.ahpal.com/sitemap.xml",
    "https://library.ahpal.com/sitemap.xml",
    "https://www.ahpal.com/sitemap.xml",
    "https://memories.ahpal.com/sitemap.xml",
    "https://bbs2.ahpal.com/sitemap.xml",
    "https://novels.ahpal.com/sitemap.xml",
    "https://farm.ahpal.com/sitemap.xml",
    "https://pet.ahpal.com/sitemap.xml"
)

function Write-Utf8NoBom([string]$Path, [string]$Content) {
    $parent = Split-Path -Parent $Path
    if ($parent -and -not (Test-Path -LiteralPath $parent)) {
        New-Item -ItemType Directory -Path $parent -Force | Out-Null
    }
    [System.IO.File]::WriteAllText($Path, $Content, [System.Text.UTF8Encoding]::new($false))
}

function Find-SitemapScripts([switch]$GeneratorsOnly) {
    $found = New-Object System.Collections.Generic.List[object]
    foreach ($root in $ScanRoots) {
        if (-not (Test-Path -LiteralPath $root)) { continue }
        $files = Get-ChildItem -LiteralPath $root -Recurse -File -ErrorAction SilentlyContinue |
            Where-Object {
                $full = [System.IO.Path]::GetFullPath($_.FullName)
                $full -ne $SelfPath -and
                $full -notmatch "\\(\.git|node_modules|public|_gen|dist|_BACKUP|站長專用)\\" -and
                $_.Name -match "sitemap" -and
                $_.Extension -in @(".py", ".ps1", ".js", ".mjs")
            }
        foreach ($f in $files) {
            $isGen = ($f.Name -match "(gen|build|builder)")
            if ($GeneratorsOnly -and -not $isGen) { continue }
            if (-not $GeneratorsOnly -and $isGen) { continue }

            $runner = switch ($f.Extension.ToLower()) {
                ".py"  { "python" }
                ".ps1" { "pwsh" }
                ".js"  { "node" }
                ".mjs" { "node" }
                default { "" }
            }
            if ($runner) {
                $found.Add([PSCustomObject]@{
                    Runner   = $runner
                    Name     = $f.Name
                    FullName = $f.FullName
                })
            }
        }
    }
    return @($found | Sort-Object FullName -Unique)
}

function Compare-WithPrevious([string]$BeforeJsonPath, [string]$AfterJsonPath) {
    if (-not (Test-Path -LiteralPath $BeforeJsonPath) -or -not (Test-Path -LiteralPath $AfterJsonPath)) {
        Write-Host "[INFO] 尚無前次基準報告可供差異比對。" -ForegroundColor DarkGray
        return
    }
    $before = Get-Content -LiteralPath $BeforeJsonPath -Raw -Encoding UTF8 | ConvertFrom-Json
    $after  = Get-Content -LiteralPath $AfterJsonPath -Raw -Encoding UTF8 | ConvertFrom-Json

    $bMap = @{}
    foreach ($item in $before.results) { $bMap[$item.sitemap_url] = $item }

    Write-Host "`n--- 差異比對（前次：$($before.checked_at) -> 本次：$($after.checked_at)）---" -ForegroundColor Cyan
    $anyDiff = $false
    foreach ($cur in $after.results) {
        $url = $cur.sitemap_url
        if (-not $bMap.ContainsKey($url)) {
            Write-Host "  [NEW] $url (entries=$($cur.url_count), status=$($cur.http_status))" -ForegroundColor Yellow
            $anyDiff = $true
            continue
        }
        $prev = $bMap[$url]
        $delta = [int]$cur.url_count - [int]$prev.url_count
        $statusChanged = ([int]$cur.http_status -ne [int]$prev.http_status)
        $issuesChanged = ((@($cur.issues) -join "|") -ne (@($prev.issues) -join "|"))
        $lastmodChanged = ([string]$cur.latest_lastmod -ne [string]$prev.latest_lastmod)

        if ($delta -ne 0 -or $statusChanged -or $issuesChanged -or $lastmodChanged) {
            $anyDiff = $true
            $sign = if ($delta -gt 0) { "+$delta" } else { "$delta" }
            Write-Host "  [CHG] $url | status: $($prev.http_status)->$($cur.http_status) | entries: $($prev.url_count)->$($cur.url_count) ($sign) | lastmod: $($prev.latest_lastmod)->$($cur.latest_lastmod)" -ForegroundColor Yellow
            foreach ($iss in @($cur.issues)) {
                if ($iss) { Write-Host "        ! $iss" -ForegroundColor Red }
            }
        }
    }
    if (-not $anyDiff) {
        Write-Host "  [SAME] 與前次基準相比，狀態碼、條目數與問題清單皆無變化。" -ForegroundColor Green
    }
}

function Invoke-FullSitemapCheck {
    if (-not (Test-Path -LiteralPath $CheckerPy)) {
        Write-Host "[ERR] 找不到巡檢腳本：$CheckerPy" -ForegroundColor Red
        return
    }
    if (Test-Path -LiteralPath $LatestJson) {
        Copy-Item -LiteralPath $LatestJson -Destination $PrevJson -Force
    }
    python $CheckerPy
    if ($LASTEXITCODE -ne 0) {
        Write-Host "[ERR] 巡檢腳本結束碼異常：$LASTEXITCODE" -ForegroundColor Red
        return
    }
    if (Test-Path -LiteralPath $PrevJson) {
        Compare-WithPrevious -BeforeJsonPath $PrevJson -AfterJsonPath $LatestJson
    }
}

function Get-HttpProbe([string]$Url) {
    try {
        $resp = Invoke-WebRequest -Uri $Url -Method Get -TimeoutSec 12 -UseBasicParsing -ErrorAction Stop
        return [PSCustomObject]@{
            Ok         = $true
            StatusCode = [int]$resp.StatusCode
            Content    = [string]$resp.Content
            Error      = ""
        }
    } catch {
        $code = 0
        if ($_.Exception.Response -and $_.Exception.Response.StatusCode) {
            $code = [int]$_.Exception.Response.StatusCode
        }
        return [PSCustomObject]@{
            Ok         = $false
            StatusCode = $code
            Content    = ""
            Error      = $_.Exception.Message
        }
    }
}

function Classify-TextOrHtml([object]$Probe, [string]$KindName) {
    if (-not $Probe.Ok) {
        return [PSCustomObject]@{
            Code = "MISS/ERR"
            Note = "HTTP $($Probe.StatusCode)"
        }
    }
    $body = [string]$Probe.Content
    if ($body -imatch "<html|<!doctype html|<head|<body") {
        $isSoft404 = (
            $body -imatch "<title[^>]*>[^<]*(404|not found|找不到|頁面不存在|查無此頁)[^<]*</title>" -or
            $body -imatch "(?i)(page not found|404\s*error|找不到頁面|此頁面不存在|檔案不存在)"
        )
        if ($isSoft404) {
            return [PSCustomObject]@{
                Code = "SOFT_404"
                Note = "回傳 HTML 404 頁面（疑似自訂 404 回傳 200）"
            }
        }
        return [PSCustomObject]@{
            Code = "HTML_RESP"
            Note = "回傳 HTML 頁面（非純文字 $KindName）"
        }
    }
    return [PSCustomObject]@{
        Code = "OK"
        Note = "HTTP 200"
    }
}

function Invoke-WebEssentialsSuite {
    $sitemapMap = @{}
    if (Test-Path -LiteralPath $LatestJson) {
        $smData = Get-Content -LiteralPath $LatestJson -Raw -Encoding UTF8 | ConvertFrom-Json
        foreach ($r in @($smData.results)) {
            $u = [string]$r.sitemap_url
            $hostName = ([Uri]$u).Host
            $sitemapMap[$hostName] = $r
        }
    }

    $nowTag = Get-Date -Format "yyyy-MM-dd_HHmmss"
    $rows = New-Object System.Collections.Generic.List[object]

    Write-Host "`n=== 站長四件套巡檢（ads.txt / robots.txt / sitemap.xml / security.txt）===" -ForegroundColor Cyan

    foreach ($baseUrl in $KnownSites) {
        $uri = [Uri]$baseUrl
        $hostName = $uri.Host

        # 1. ads.txt
        $adsProbe = Get-HttpProbe "$baseUrl/ads.txt"
        $adsCls = Classify-TextOrHtml -Probe $adsProbe -KindName "ads.txt"
        $adsStatus = $adsCls.Code
        $adsNote = $adsCls.Note
        if ($adsStatus -eq "OK") {
            $lines = @($adsProbe.Content -split "\r?\n" | Where-Object { $_ -and ($_ -notmatch "^\s*#") })
            $hasGoogle = ($adsProbe.Content -match "google\.com")
            $adsNote = "HTTP 200 (規則行:$($lines.Count), google:$(if ($hasGoogle) {'有'} else {'無'}))"
        }

        # 2. robots.txt
        $robProbe = Get-HttpProbe "$baseUrl/robots.txt"
        $robCls = Classify-TextOrHtml -Probe $robProbe -KindName "robots.txt"
        $robStatus = $robCls.Code
        $robNote = $robCls.Note
        if ($robStatus -eq "OK") {
            $blockAll = ($robProbe.Content -match "(?m)^\s*Disallow:\s*/\s*$")
            $hasSmLine = ($robProbe.Content -imatch "(?m)^\s*Sitemap:\s*https?://")
            if ($blockAll) {
                $robStatus = "WARN"
                $robNote = "含 Disallow: / 全站封鎖規則"
            } else {
                $robNote = "HTTP 200 (Sitemap宣告:$(if ($hasSmLine) {'有'} else {'無'}))"
            }
        }

        # 3. sitemap.xml
        $smStatus = "OK"
        $smNote = "未巡檢"
        if ($sitemapMap.ContainsKey($hostName)) {
            $sr = $sitemapMap[$hostName]
            $issCnt = @($sr.issues).Count
            if ([int]$sr.http_status -eq 200 -and $issCnt -eq 0) {
                $smStatus = "OK"
                $smNote = "HTTP 200 (條目:$($sr.url_count))"
            } else {
                $smStatus = "WARN"
                $smNote = "HTTP $($sr.http_status) / 問題:$issCnt"
            }
        } else {
            $smProbe = Get-HttpProbe "$baseUrl/sitemap.xml"
            $smStatus = if ($smProbe.Ok) { "OK" } else { "WARN" }
            $smNote = "HTTP $($smProbe.StatusCode)"
        }

        # 4. .well-known/security.txt
        $secProbe = Get-HttpProbe "$baseUrl/.well-known/security.txt"
        $secCls = Classify-TextOrHtml -Probe $secProbe -KindName "security.txt"
        $secStatus = $secCls.Code
        $secNote = $secCls.Note
        if ($secStatus -eq "MISS/ERR" -and $secProbe.StatusCode -eq 404) {
            $secStatus = "MISS"
            $secNote = "無此檔 (HTTP 404)"
        } elseif ($secStatus -eq "OK") {
            $hasContact = ($secProbe.Content -imatch "(?m)^Contact:\s*")
            $secNote = "HTTP 200 (Contact:$(if ($hasContact) {'有'} else {'無'}))"
        }

        $row = [PSCustomObject]@{
            Host     = $hostName
            Ads      = "$adsStatus | $adsNote"
            Robots   = "$robStatus | $robNote"
            Sitemap  = "$smStatus | $smNote"
            Security = "$secStatus | $secNote"
        }
        $rows.Add($row)

        $hasAlert = ($adsStatus -notin @("OK", "MISS/ERR") -or $robStatus -notin @("OK", "MISS/ERR") -or $smStatus -eq "WARN" -or $secStatus -notin @("OK", "MISS"))
        $prefix = if ($hasAlert) { "[WARN]" } else { "[OK]  " }
        $color  = if ($hasAlert) { "Yellow" } else { "Green" }
        Write-Host "$prefix $hostName" -ForegroundColor $color
        Write-Host "       ads.txt      : $($row.Ads)"
        Write-Host "       robots.txt   : $($row.Robots)"
        Write-Host "       sitemap.xml  : $($row.Sitemap)"
        Write-Host "       security.txt : $($row.Security)"
    }

    $outMd = Join-Path $ReportDir "web_essentials_$nowTag.md"
    $md = New-Object System.Collections.Generic.List[string]
    $md.Add("# 站長四件套巡檢報告（$nowTag）")
    $md.Add("")
    $md.Add("| 網域 | ads.txt | robots.txt | sitemap.xml | security.txt |")
    $md.Add("| :--- | :--- | :--- | :--- | :--- |")
    foreach ($r in $rows) {
        $md.Add("| $($r.Host) | $($r.Ads) | $($r.Robots) | $($r.Sitemap) | $($r.Security) |")
    }
    Write-Utf8NoBom -Path $outMd -Content (($md -join "`n") + "`n")
    Write-Host "`n[OK] 四件套報告已儲存至：$outMd" -ForegroundColor Green
}

function Run-ScriptList([object[]]$Items, [string]$Title) {
    if (-not $Items -or $Items.Count -eq 0) {
        Write-Host "[WARN] 沒有符合的腳本可供執行。" -ForegroundColor Yellow
        return
    }

    Write-Host "`n$Title" -ForegroundColor Cyan
    for ($i = 0; $i -lt $Items.Count; $i++) {
        $g = $Items[$i]
        Write-Host ("  [{0}] ({1}) {2}" -f ($i + 1), $g.Runner, $g.FullName)
    }
    Write-Host "  [A] 全部依序執行"
    Write-Host "  [0] 取消返回"

    $pick = (Read-Host "請輸入編號（可逗號分隔如 1,3，或輸入 A 全部執行）").Trim()
    if (-not $pick -or $pick -eq "0") { return }

    $selected = New-Object System.Collections.Generic.List[object]
    if ($pick -match "^[aA]$") {
        foreach ($g in $Items) { $selected.Add($g) }
    } else {
        foreach ($tok in ($pick -split ",")) {
            $t = $tok.Trim()
            if ($t -match "^\d+$") {
                $idx = [int]$t - 1
                if ($idx -ge 0 -and $idx -lt $Items.Count) {
                    $selected.Add($Items[$idx])
                }
            }
        }
    }

    if ($selected.Count -eq 0) {
        Write-Host "[INFO] 未選取任何有效腳本。" -ForegroundColor Yellow
        return
    }

    Write-Host "`n即將執行以下腳本（共 $($selected.Count) 個）：" -ForegroundColor Yellow
    foreach ($s in $selected) { Write-Host "  - $($s.Runner) `"$($s.FullName)`"" }
    $confirm = (Read-Host "確認執行？輸入 Y 繼續，其他鍵取消").Trim()
    if ($confirm -notmatch "^[yY]$") {
        Write-Host "[INFO] 已取消執行。" -ForegroundColor DarkGray
        return
    }

    foreach ($s in $selected) {
        Write-Host "`n>>> 執行：$($s.FullName)" -ForegroundColor Cyan
        & $s.Runner $s.FullName
        if ($LASTEXITCODE -ne 0) {
            Write-Host "[ERR] 腳本失敗（ExitCode=$LASTEXITCODE），已中止後續批次避免半套狀態：$($s.FullName)" -ForegroundColor Red
            return
        }
    }

    Write-Host "`n[OK] 選取的腳本已全數完成。" -ForegroundColor Green
    $recheck = (Read-Host "是否立刻執行「全站 Sitemap 巡檢」驗證結果？(Y/n)").Trim()
    if (-not $recheck -or $recheck -match "^[yY]$") {
        Invoke-FullSitemapCheck
    }
}

function Invoke-TargetedDeepCheck {
    if (-not (Test-Path -LiteralPath $LatestJson)) {
        Write-Host "[WARN] 尚無 latest.json，請先執行一次全站巡檢。" -ForegroundColor Yellow
        return
    }
    $data = Get-Content -LiteralPath $LatestJson -Raw -Encoding UTF8 | ConvertFrom-Json
    $targets = @($data.results | Where-Object { @($_.issues).Count -gt 0 -or [int]$_.http_status -ne 200 })

    Write-Host "`n目前有問題或狀態非 200 的 Sitemap 數：$($targets.Count)" -ForegroundColor Cyan
    if ($targets.Count -eq 0) {
        Write-Host "[OK] 全部 9 份 Sitemap 目前皆無異常。" -ForegroundColor Green
        return
    }
    foreach ($t in $targets) {
        Write-Host "  - $($t.sitemap_url) (HTTP $($t.http_status), entries=$($t.url_count))" -ForegroundColor Yellow
        foreach ($iss in @($t.issues)) { Write-Host "      ! $iss" -ForegroundColor Red }
    }
}

function Show-RecentReports {
    if (-not (Test-Path -LiteralPath $ReportDir)) {
        Write-Host "[INFO] 尚無報告目錄：$ReportDir" -ForegroundColor DarkGray
        return
    }
    $mds = @(Get-ChildItem -LiteralPath $ReportDir -Filter "*.md" -File | Sort-Object LastWriteTime -Descending | Select-Object -First 8)
    if ($mds.Count -eq 0) {
        Write-Host "[INFO] 尚無歷程 Markdown 報告。" -ForegroundColor DarkGray
        return
    }
    Write-Host "`n最近巡檢報告（最多顯示 8 份）：" -ForegroundColor Cyan
    for ($i = 0; $i -lt $mds.Count; $i++) {
        Write-Host ("  [{0}] {1} ({2:N1} KB)" -f ($i + 1), $mds[$i].Name, ($mds[$i].Length / 1KB))
    }
    $pick = (Read-Host "輸入編號檢視內容，或直接按 Enter 返回").Trim()
    if ($pick -match "^\d+$") {
        $idx = [int]$pick - 1
        if ($idx -ge 0 -and $idx -lt $mds.Count) {
            Write-Host ""
            Get-Content -LiteralPath $mds[$idx].FullName -Encoding UTF8
        }
    }
}

function Export-SubmissionList {
    $outTxt = Join-Path $ReportDir "gsc_sitemap_urls.txt"
    Write-Utf8NoBom -Path $outTxt -Content (($KnownSitemaps -join "`n") + "`n")
    Write-Host "[OK] 已匯出 9 筆 Sitemap 清單至：$outTxt" -ForegroundColor Green
    $KnownSitemaps | ForEach-Object { Write-Host "  $_" }
}

while ($true) {
    Write-Host "`n==========================================" -ForegroundColor Cyan
    Write-Host "  雅寶社區 Sitemap 專業維運選單" -ForegroundColor White
    Write-Host "==========================================" -ForegroundColor Cyan
    Write-Host "  [1] 全部檢查所有專案的 Sitemap（含前次差異比對）"
    Write-Host "  [2] 一次／自選執行各專案 Sitemap 產生器"
    Write-Host "  [3] 站長四件套巡檢（ads.txt / robots.txt / sitemap.xml / security.txt）"
    Write-Host "  [4] 自選執行既有檢查／修復腳本（Check / Fix）"
    Write-Host "  [5] 檢視目前有異常的 Sitemap 清單與原因"
    Write-Host "  [6] 查看最近巡檢歷史報告"
    Write-Host "  [7] 匯出 9 站 Sitemap 提交清單（.txt）"
    Write-Host "  [0] 離開選單"
    Write-Host "------------------------------------------"

    $choice = (Read-Host "請選擇功能編號").Trim()
    switch ($choice) {
        "1" { Invoke-FullSitemapCheck }
        "2" { Run-ScriptList -Items (Find-SitemapScripts -GeneratorsOnly) -Title "找到以下 Sitemap 產生器：" }
        "3" { Invoke-WebEssentialsSuite }
        "4" { Run-ScriptList -Items (Find-SitemapScripts) -Title "找到以下 Sitemap 檢查／修復腳本（建議逐一確認再跑）：" }
        "5" { Invoke-TargetedDeepCheck }
        "6" { Show-RecentReports }
        "7" { Export-SubmissionList }
        "0" { break }
        default { Write-Host "[WARN] 無效選項，請重新輸入。" -ForegroundColor Yellow }
    }
    if ($choice -eq "0") { break }
}
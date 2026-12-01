# Insert-AdSense-LibraryOnly.ps1 — 只處理 ahpal-library，其他專案不動
# 用法：Set-Location C:\Users\User\ahpal-library ; .\Insert-AdSense-LibraryOnly.ps1
# 範圍：C:\Users\User\ahpal-library 底下 .html + .py（src\build_library.py 等模板）
# 不動：ahpal-static / ahpal-wiki / ahpal-tools / 其他專案

$AdSense = '<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-8637791667872348" crossorigin="anonymous"></script>'
$Root = "C:\Users\User\ahpal-library"
$enc = New-Object System.Text.UTF8Encoding($true)
$done = @(); $skip = @(); $nohead = @()

$files = Get-ChildItem -Path $Root -Recurse -File -Include *.html,*.py |
  Where-Object { $_.FullName -notmatch '\\\.git\\' -and $_.FullName -notmatch 'Insert-AdSense' -and $_.FullName -notmatch 'META-gab-垃圾桶' }
foreach ($f in $files) {
  $txt = [System.IO.File]::ReadAllText($f.FullName)
  if ($txt -match 'ca-pub-8637791667872348') { $skip += $f.FullName; continue }
  $m = [regex]::Match($txt, '<head[^>]*>', 'IgnoreCase')
  if (-not $m.Success) {
    # .py 模板：找 GOLDEN_HEADER / <head> 變形，找不到就記 NO-HEAD，不硬插
    $nohead += $f.FullName; continue
  }
  $bak = $f.FullName + ".adsense-bak"
  if (-not (Test-Path $bak)) { Copy-Item $f.FullName $bak }
  $new = $txt.Substring(0, $m.Index + $m.Length) + "`r`n<!-- Google AdSense 自動廣告 -->" + "`r`n" + $AdSense + $txt.Substring($m.Index + $m.Length)
  [System.IO.File]::WriteAllText($f.FullName, $new, $enc)
  $done += $f.FullName
}
Write-Host "===== 圖書館 AdSense（只處理 ahpal-library）====="
Write-Host "新增：$($done.Count) 個"
$done | ForEach-Object { Write-Host "  OK: $_" }
Write-Host "跳過已有：$($skip.Count) 個"
Write-Host "無 <head>（未插）：$($nohead.Count) 個"
$nohead | ForEach-Object { Write-Host "  NO-HEAD: $_" }
Write-Host ""
Write-Host "驗證請跑：Select-String -Path .\*.html,.\powershell\*.html,.\git\*.html,.\strategy\*.html,.\src\*.py -Pattern 'ca-pub-8637791667872348' | Measure-Object"

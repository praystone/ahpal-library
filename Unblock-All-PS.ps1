#Requires -Version 5.1
# ============================================================
# AHPAL-Sync 外面下載的 .ps1 一次全部解鎖
# 原理：Windows 會給外面下載的檔案加 Zone.Identifier
# 這支就是用 Windows 內建的 Unblock-File，把它拿掉
# 等於你右鍵 > 內容 > 解除封鎖，只是幫你一次做全部
# ============================================================
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8
chcp 65001 | Out-Null

$Folder = $PSScriptRoot
if (-not $Folder) { $Folder = "C:\Users\User\Desktop\AHPAL-Sync" }

Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  外面下載的 .ps1 一次全部解鎖" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  資料夾：$Folder" -ForegroundColor Gray
Write-Host ""

$Files = Get-ChildItem $Folder -Filter "*.ps1" -File -Recurse
if ($Files.Count -eq 0) { Write-Host "  沒有 .ps1"; Write-Host "按 Enter 結束..."; $null = Read-Host; exit 0 }

Write-Host "  找到 $($Files.Count) 支，先看哪些被鎖住：" -ForegroundColor Yellow
$locked = 0
foreach ($f in $Files) {
    $zone = Get-Content $f.FullName -Stream Zone.Identifier -ErrorAction SilentlyContinue
    if ($zone) { Write-Host ("  [鎖住] {0}" -f $f.Name) -ForegroundColor Red; $locked++ }
    else { Write-Host ("  [沒鎖] {0}" -f $f.Name) -ForegroundColor Green }
}
Write-Host ""
Write-Host "  被鎖住：$locked 支" -ForegroundColor Yellow
if ($locked -eq 0) { Write-Host "  全部都沒鎖，直接就能跑了。"; Write-Host "按 Enter 結束..."; $null = Read-Host; exit 0 }

$ok = Read-Host "  要一次全部解鎖嗎？輸入 Y 才會解 (Y/N)"
if ($ok -ne "Y" -and $ok -ne "y") { Write-Host "  已取消，沒動任何檔案。"; exit 0 }

Write-Host ""
foreach ($f in $Files) {
    Unblock-File -Path $f.FullName -Confirm:$false
    Write-Host ("  已解鎖：{0}" -f $f.Name) -ForegroundColor Green
}

Write-Host ""
Write-Host "  再驗一次：" -ForegroundColor Cyan
$still = 0
foreach ($f in $Files) {
    $zone = Get-Content $f.FullName -Stream Zone.Identifier -ErrorAction SilentlyContinue
    if ($zone) { $still++; Write-Host ("  還鎖著：{0}" -f $f.Name) -ForegroundColor Red }
}
if ($still -eq 0) { Write-Host "  全部解開了，現在都能跑了！" -ForegroundColor Green }
else { Write-Host "  還有 $still 支還鎖著，右鍵那個檔案 > 內容 > 勾解除封鎖 手動解一次。" -ForegroundColor Yellow }

Write-Host ""
Write-Host "按 Enter 鍵結束..." -ForegroundColor Gray
$null = Read-Host

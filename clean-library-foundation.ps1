# ahpal-library 地基清理 - 只刪雜檔，不動已上線課程
# 執行前會先列出要刪的檔案，確認後才刪
$ProjectRoot = "C:\Users\User\ahpal-library"
Set-Location $ProjectRoot
$targets = @(
  "META-gab-垃圾桶",
  "1111-README.md",
  "Unblock-All-PS.ps1",
  "src\__pycache__"
)
Write-Host "=== 預計刪除 ===" -ForegroundColor Yellow
foreach ($t in $targets) {
  $p = Join-Path $ProjectRoot $t
  if (Test-Path $p) { Write-Host "  $t" -ForegroundColor Red } else { Write-Host "  $t (不存在，跳過)" -ForegroundColor DarkGray }
}
Write-Host ""
Write-Host "=== 保留，不刪除 ===" -ForegroundColor Green
Write-Host "  run-library-batch.ps1 (根目錄 + scripts\)"
Write-Host "  src\build_library.py / src\topics_library.json"
Write-Host "  powershell\lesson-1.html / lesson-2.html / index.html"
Write-Host "  index.html / README.md / .gitignore / _redirects"
Write-Host ""
$ok = Read-Host "確認刪除上面紅字檔案嗎？輸入 YES 才會刪除"
if ($ok -ne "YES") { Write-Host "已取消，未刪除任何檔案。" -ForegroundColor Yellow; exit 0 }
foreach ($t in $targets) {
  $p = Join-Path $ProjectRoot $t
  if (Test-Path $p) { Remove-Item $p -Recurse -Force; Write-Host "已刪除 $t" -ForegroundColor Green }
}
Write-Host ""
Write-Host "=== 清理後目錄 ===" -ForegroundColor Cyan
Get-ChildItem -Recurse -File | Where-Object { $_.FullName -notmatch '\\\.git\\' } | Select-Object FullName, Length, LastWriteTime | Format-Table -AutoSize

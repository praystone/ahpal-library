# one_shot_guard.ps1 — 一條龍守門產線
$ErrorActionPreference = "Stop"
$Root = "C:\Users\User\ahpal-library"
Set-Location $Root
$LogDir = Join-Path $Root "weekly_report"
New-Item -ItemType Directory -Force -Path $LogDir | Out-Null
$Stamp = Get-Date -Format "yyyyMMdd_HHmmss"
$Log = Join-Path $LogDir "one_shot_$Stamp.log"

function Log($m) { $line = "[{0}] {1}" -f (Get-Date -Format "HH:mm:ss"), $m; $line | Tee-Object -FilePath $Log -Append }

try {
    Log "=== 1/6 閘門硬化 ==="
    python .\src\gate_hardening_patch.py | Tee-Object -FilePath $Log -Append

    Log "=== 2/6 呼叫點補丁 ==="
    python .\src\patch_build_library_calls.py | Tee-Object -FilePath $Log -Append

    Log "=== 3/6 語法檢查 ==="
    python -m py_compile .\src\build_library.py
    if ($LASTEXITCODE -ne 0) { throw "build_library.py 語法檢查失敗" }

    Log "=== 4/6 執行產線（git/lesson-5） ==="
    python .\src\build_library.py --series git --slug lesson-5 | Tee-Object -FilePath $Log -Append
    if ($LASTEXITCODE -ne 0) { throw "產線執行失敗，已停止，不 push" }

    Log "=== 5/6 部署後線上自檢 ==="
    $url = "https://library.ahpal.com/git/lesson-5.html"
    $resp = curl.exe -s $url
    if ($resp -notmatch "</html>") { throw "線上檔未以 </html> 結尾，疑似壞檔，停止 push" }
    Log "線上檔尾檢查通過"

    Log "=== 6/6 完成，產出報告 ==="
    Log "日誌：$Log"
    Log "線上：https://library.ahpal.com"
} catch {
    Log "❌ 中止：$($_.Exception.Message)"
    Log "日誌：$Log"
    exit 1
}
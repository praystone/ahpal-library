[CmdletBinding()]
param(
    [ValidateSet("RunOnce", "Register", "Unregister", "Status")]
    [string]$Action = "RunOnce",
    [int]$IntervalMinutes = 30,
    [string]$TaskName = "AhpalRecipeYtIdProbe",
    [switch]$DryRun
)

$ErrorActionPreference = "Stop"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$ProbePy   = Join-Path $ScriptDir "yt_id_probe_sync.py"
$LogDir    = Join-Path $ScriptDir "logs"
$LogFile   = Join-Path $LogDir ("yt-probe-" + (Get-Date -Format "yyyy-MM-dd") + ".log")

if (-not (Test-Path -LiteralPath $LogDir)) {
    New-Item -ItemType Directory -Path $LogDir -Force | Out-Null
}

function Invoke-ProbeNow {
    param([switch]$IsDryRun)

    $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    "=== [$timestamp] 啟動探針 ===" | Tee-Object -FilePath $LogFile -Append

    $pyArgs = @($ProbePy)
    if ($IsDryRun) {
        $pyArgs += "--dry-run"
    }

    & python @pyArgs 2>&1 | Tee-Object -FilePath $LogFile -Append
    if ($LASTEXITCODE -ne 0) {
        throw "yt_id_probe_sync.py 執行失敗，結束碼：$LASTEXITCODE"
    }
}

switch ($Action) {
    "RunOnce" {
        Invoke-ProbeNow -IsDryRun:$DryRun
    }
    "Register" {
        $pwshExe = (Get-Process -Id $PID).Path
        $argStr  = "-NoProfile -ExecutionPolicy Bypass -File `"$PSCommandPath`" -Action RunOnce -TaskName `"$TaskName`""
        $trigger = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) -RepetitionInterval (New-TimeSpan -Minutes $IntervalMinutes)
        $action  = New-ScheduledTaskAction -Execute $pwshExe -Argument $argStr
        $settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries

        Register-ScheduledTask -TaskName $TaskName -Trigger $trigger -Action $action -Settings $settings -Force | Out-Null
        Write-Host "已註冊排程工作：$TaskName（每 $IntervalMinutes 分鐘執行一次）"
    }
    "Unregister" {
        Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false -ErrorAction SilentlyContinue
        Write-Host "已移除排程工作：$TaskName"
    }
    "Status" {
        Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue | Format-List TaskName, State
        Get-ScheduledTaskInfo -TaskName $TaskName -ErrorAction SilentlyContinue | Format-List LastRunTime, LastTaskResult, NextRunTime
    }
}
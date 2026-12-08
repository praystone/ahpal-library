# -*- coding: utf-8 -*-
"""build_shorts_production_menu_v4.py
獨立產線腳本產生器：不要用 PowerShell here-string 貼這支檔。
用法：
  python -X utf8 build_shorts_production_menu_v4.py
產出：
  C:\\Users\\User\\ahpal-library\\站長專用\\recipe-video_prompts\\生產線專用批次\\shorts-production-menu.ps1
  C:\\Users\\User\\ahpal-library\\站長專用\\recipe-video_prompts\\生產線專用批次\\README.md
"""
import os

BASE_DIR = r"C:\Users\User\ahpal-library\站長專用\recipe-video_prompts"
PROD_DIR = os.path.join(BASE_DIR, "生產線專用批次")
os.makedirs(PROD_DIR, exist_ok=True)

PS1 = r'''# -*- coding: utf-8 -*-
<#
.SYNOPSIS
    雅寶圖書館 - 12 秒料理短影音生產線互動式選單 v4（Meta 1/2/3/4 四圖 -> 12s Shorts）
.DESCRIPTION
    產線目錄結構：
      站長專用\recipe-video_prompts\生產線專用批次\
        ├── shorts-production-menu.ps1
        ├── README.md
        ├── 04-recipe ~ 42-recipe ...（各食譜工作目錄，內含 1.jpg~4.jpg 與輸出 mp4）
        └── _assets\ （可放共用背景音樂 music.mp3 等產線素材）
    特色：
      - 自動以「生產線專用批次」為食譜產線根目錄，也相容上層舊目錄
      - 依 1 -> 2 -> 3 -> 4 順序每鏡 3 秒（30fps、90 幀/鏡），精準輸出 12 秒 9:16（1080x1920）MP4
      - 支援自動字級縮放避免長字幕超框、右上角「雅寶圖書館」小字、音量平衡（音樂輕柔不蓋過旁白）
      - 支援單一合成、自訂 4 鏡字幕、批次掃描、就緒狀態檢視、快速開啟輸出資料夾/播放最新成片
#>

[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8

$BatchRootDir = $PSScriptRoot
$LegacyRootDir = Split-Path -Parent $PSScriptRoot
$AssetsDir = Join-Path $BatchRootDir "_assets"
$DefaultMusic = Join-Path $AssetsDir "music.mp3"
$FallbackMusic = Join-Path $LegacyRootDir "41-recipe\生成電鍋滷肉燥美食短影音\music.mp3"

if (-not (Test-Path -LiteralPath $AssetsDir)) {
    New-Item -ItemType Directory -Path $AssetsDir -Force | Out-Null
}

# 預設字幕對照（每鏡 3 秒，共 12 秒）
$DefaultCaptions = @{
    "41" = @("乾香菇泡軟切丁，備絞肉與辛香料", "香菇油蔥先爆香，下絞肉炒香逼油脂", "調味加香菇水入電鍋，外鍋一杯半水", "拌飯開吃｜完整比例看雅寶圖書館")
    "42" = @("備妥絲瓜、蛤蜊、薑絲與調味料", "薑絲與絲瓜入鍋炒香、加水燜煮", "蛤蜊下鍋煮至開殼，湯汁鮮甜", "盛盤上桌｜完整比例看雅寶圖書館")
    "43" = @("雞腿塊川燙去血水，備蒜瓣與薑片", "雞塊與蒜頭加水放內鍋，電鍋蒸煮", "跳起燜十分鐘，最後加鹽調味更嫩", "湯清肉嫩｜完整比例看雅寶圖書館")
    "44" = @("肉片先抓醃調味，青蔥切段把蔥綠分開", "熱鍋先炒肉片到八分熟盛起，保留軟嫩", "爆香蒜末與蔥白，倒回肉片和蔥綠快炒起鍋", "蔥香上桌｜完整比例看雅寶圖書館")
    "45" = @("食材洗淨切配，抓準比例最安心", "先炒香底味再下主料，香氣更立體", "電鍋或爐火穩穩加熱，食材熟透入味", "香噴上桌｜完整比例看雅寶圖書館")
    "46" = @("備料整齊不慌亂，前置處理先做好", "爆香與火候掌控關鍵，避免過老乾柴", "湯汁融合食材本味，鹹淡適中剛剛好", "美味出鍋｜完整比例看雅寶圖書館")
    "47" = @("新鮮食材備妥，刀工大小一致受熱勻", "先煸出香氣再調味，層次更豐富", "穩火燜煮至入味，保留口感不軟爛", "上桌開動｜完整比例看雅寶圖書館")
    "48" = @("備好主副食材與調味料，步驟一目了然", "掌握下鍋順序與油溫，炒出鍋氣", "燜煮入味後微調鹹度，避免死鹹", "端上餐桌｜完整比例看雅寶圖書館")
    "49" = @("食材處理乾淨備齊，料理更順手", "先香後嫩分層處理，口感更有層次", "加蓋燜煮入味，湯汁濃郁不膩口", "熱騰上桌｜完整比例看雅寶圖書館")
    "50" = @("備妥食材與香料，比例先抓準", "煸炒出香再進鍋，風味更集中", "火候到位燜煮熟透，鹹香下飯", "完美上桌｜完整比例看雅寶圖書館")
}

function Test-FfmpegReady {
    if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) {
        Write-Host "[錯誤] 找不到 ffmpeg，請先安裝（例如 winget install Gyan.FFmpeg）。" -ForegroundColor Red
        return $false
    }
    return $true
}

function Get-RecipeFolders {
    $folders = Get-ChildItem -LiteralPath $BatchRootDir -Directory |
        Where-Object { $_.Name -notlike "_*" -and ($_.Name -match '^\d+-recipe$' -or $_.Name -match 'recipe') } |
        Sort-Object {
            if ($_.Name -match '^0?(\d+)') { [int]$matches[1] } else { 9999 }
        }, Name
    if (-not $folders -or $folders.Count -eq 0) {
        $folders = Get-ChildItem -LiteralPath $LegacyRootDir -Directory |
            Where-Object { $_.Name -match '^\d+-recipe$' } |
            Sort-Object {
                if ($_.Name -match '^0?(\d+)') { [int]$matches[1] } else { 9999 }
            }, Name
    }
    return @($folders)
}

function Resolve-RecipeFolder {
    param([string]$InputCode)
    $clean = $InputCode.Trim().Trim('"')
    if ([string]::IsNullOrWhiteSpace($clean)) { return $null }
    if (Test-Path -LiteralPath $clean) {
        return (Get-Item -LiteralPath $clean).FullName
    }
    $candidates = @()
    if ($clean -match '^\d+$') {
        $num = [int]$clean
        $pad2 = $num.ToString("00")
        $candidates += (Join-Path $BatchRootDir "$clean-recipe")
        $candidates += (Join-Path $BatchRootDir "$pad2-recipe")
        $candidates += (Join-Path $BatchRootDir $clean)
        $candidates += (Join-Path $BatchRootDir $pad2)
        $candidates += (Join-Path $LegacyRootDir "$clean-recipe")
        $candidates += (Join-Path $LegacyRootDir "$pad2-recipe")
    } else {
        $candidates += (Join-Path $BatchRootDir $clean)
        $candidates += (Join-Path $BatchRootDir "$clean-recipe")
        $candidates += (Join-Path $LegacyRootDir $clean)
    }
    foreach ($c in $candidates) {
        if (Test-Path -LiteralPath $c) {
            return (Get-Item -LiteralPath $c).FullName
        }
    }
    return $null
}

function Find-FourImages {
    param([string]$TargetFolder)
    $allImgs = Get-ChildItem -LiteralPath $TargetFolder -File -ErrorAction SilentlyContinue |
        Where-Object {
            $_.Extension.ToLower() -in @(".jpg", ".jpeg", ".png", ".webp") -and
            $_.Name -notlike "_tmp_*"
        }
    if (-not $allImgs -or $allImgs.Count -lt 4) {
        return $null
    }
    $picked = @()
    for ($step = 1; $step -le 4; $step++) {
        $match = $allImgs | Where-Object {
            $stem = [System.IO.Path]::GetFileNameWithoutExtension($_.Name).ToLower()
            $stem -eq "$step" -or
            $stem -eq "image$step" -or
            $stem -eq "img$step" -or
            $stem -match "(^|[_-])$step$" -or
            $stem -match "(image|img)[_-]?$step$"
        } | Select-Object -First 1
        if ($match) { $picked += $match }
    }
    if ($picked.Count -lt 4) {
        $already = $picked.FullName
        $rest = $allImgs | Where-Object { $_.FullName -notin $already } | Sort-Object LastWriteTime, Name
        foreach ($r in $rest) {
            if ($picked.Count -ge 4) { break }
            $picked += $r
        }
    }
    return @($picked[0..3])
}

function Find-AudioFile {
    param([string]$TargetFolder)
    # v4：只認兩處（本目錄 / _assets music.mp3 或 music.wav），絕不再遞迴掃別道菜的目錄
    # 1) 該食譜自己目錄裡的音檔
    $localAudio = Get-ChildItem -LiteralPath $TargetFolder -File -ErrorAction SilentlyContinue |
        Where-Object {
            $_.Extension.ToLower() -in @(".mp3", ".wav", ".m4a") -and
            $_.BaseName -notmatch '^(l[1-4]|voice|shiitake_voice)' -and
            $_.Length -ge 200000
        } |
        Sort-Object Length -Descending |
        Select-Object -First 1
    if ($localAudio) { return $localAudio.FullName }
    # 2) 共用底樂 _assets\music.mp3，否則 _assets\music.wav
    if (Test-Path -LiteralPath $DefaultMusic) { return $DefaultMusic }
    $DefaultWav = Join-Path $AssetsDir "music.wav"
    if (Test-Path -LiteralPath $DefaultWav) { return $DefaultWav }
    # 3) 找不到就回 $null，輸出純畫面 12 秒，不抓別人的 l4.mp3、不循環
    return $null
}

function Get-CaptionsForFolder {
    param([string]$FolderName)
    if ($FolderName -match '^0?(\d+)') {
        $numKey = ([int]$matches[1]).ToString()
        if ($DefaultCaptions.ContainsKey($numKey)) {
            return $DefaultCaptions[$numKey]
        }
    }
    return @("新鮮食材備齊，步驟清楚好上手", "抓準火候煸炒出香，風味更立體", "穩火加熱燜煮入味，鹹淡剛剛好", "端上餐桌｜完整比例看雅寶圖書館")
}

function Invoke-Build12sShort {
    param(
        [Parameter(Mandatory = $true)][string]$TargetFolder,
        [string[]]$Captions = $null,
        [string]$OutputName = "",
        [bool]$AutoOpen = $false
    )
    if (-not (Test-FfmpegReady)) { return $false }
    if (-not (Test-Path -LiteralPath $TargetFolder)) {
        Write-Host "[錯誤] 找不到目錄：$TargetFolder" -ForegroundColor Red
        return $false
    }
    $folderInfo = Get-Item -LiteralPath $TargetFolder
    $fourImgs = Find-FourImages -TargetFolder $TargetFolder
    if (-not $fourImgs) {
        Write-Host "[跳過] $($folderInfo.Name)：未備齊 4 張圖片（需 1.jpg~4.jpg 或至少 4 張圖）。" -ForegroundColor Yellow
        return $false
    }
    if (-not $Captions -or $Captions.Count -lt 4) {
        $Captions = Get-CaptionsForFolder -FolderName $folderInfo.Name
    }
    if ([string]::IsNullOrWhiteSpace($OutputName)) {
        $OutputName = "$($folderInfo.Name)-shorts-12s.mp4"
    }
    $outMp4 = Join-Path $TargetFolder $OutputName
    $audioPath = Find-AudioFile -TargetFolder $TargetFolder
    Write-Host ""
    Write-Host "=== 開始合成 12 秒短影音：$($folderInfo.Name) ===" -ForegroundColor Cyan
    for ($i = 0; $i -lt 4; $i++) {
        Write-Host ("  [{0}s-{1}s] 圖片: {2} | 字幕: {3}" -f ($i * 3), (($i + 1) * 3), $fourImgs[$i].Name, $Captions[$i])
    }
    if ($audioPath) {
        Write-Host "  [音訊] 使用: $audioPath"
    } else {
        Write-Host "  [音訊] 無可用音訊，輸出純畫面 12 秒"
    }
    $tmpPy = Join-Path $env:TEMP ("ahpal_shorts_" + [guid]::NewGuid().ToString("N") + ".py")
    $payload = @{
        imgs     = @($fourImgs | ForEach-Object { $_.FullName })
        captions = @($Captions[0..3])
        audio    = $audioPath
        out_mp4  = $outMp4
        brand    = "雅寶圖書館"
    } | ConvertTo-Json -Depth 4 -Compress
    $pyScript = @'
# -*- coding: utf-8 -*-
import json
import shutil
import subprocess
import sys
from pathlib import Path

cfg = json.loads(sys.argv[1])
imgs = [Path(p) for p in cfg["imgs"]]
captions = cfg["captions"]
audio = Path(cfg["audio"]) if cfg.get("audio") else None
out_mp4 = Path(cfg["out_mp4"])
brand = cfg.get("brand", "雅寶圖書館")

font_candidates = [
    r"C:\Windows\Fonts\msjhbd.ttc",
    r"C:\Windows\Fonts\msjh.ttc",
    r"C:\Windows\Fonts\kaiu.ttf",
    r"C:\Windows\Fonts\mingliu.ttc",
]
font_path = None
for fc in font_candidates:
    if Path(fc).exists():
        font_path = fc.replace("\\", "/").replace(":", "\\:")
        break

if not font_path:
    raise SystemExit("找不到可用的繁體中文字型（msjh.ttc / msjhbd.ttc）。")

tmp_dir = out_mp4.parent / ("_tmp_prod_" + out_mp4.stem)
if tmp_dir.exists():
    shutil.rmtree(tmp_dir)
tmp_dir.mkdir(parents=True, exist_ok=True)

def esc_drawtext(txt: str) -> str:
    return (
        txt.replace("\\", "\\\\")
           .replace(":", "\\:")
           .replace("'", "\\'")
           .replace("%", "\\%")
    )

def calc_fontsize(txt: str) -> int:
    n = len(txt.strip())
    if n <= 14:
        return 42
    if n <= 18:
        return 36
    return 32

brand_esc = esc_drawtext(brand)
seg_files = []

try:
    for idx, (img_p, cap_txt) in enumerate(zip(imgs, captions)):
        seg_p = tmp_dir / f"seg_{idx+1}.mp4"
        cap_esc = esc_drawtext(cap_txt)
        fs = calc_fontsize(cap_txt)
        vf = (
            "scale=1080:1920:force_original_aspect_ratio=increase,"
            "crop=1080:1920,"
            f"drawtext=fontfile='{font_path}':text='{brand_esc}':"
            "fontcolor=white@0.90:fontsize=30:box=1:boxcolor=black@0.48:boxborderw=10:"
            "x=w-tw-36:y=72,"
            "drawbox=x=40:y=1540:w=1000:h=130:color=black@0.60:t=fill,"
            f"drawtext=fontfile='{font_path}':text='{cap_esc}':"
            f"fontcolor=white:fontsize={fs}:borderw=2:bordercolor=black@0.85:"
            "x=(w-text_w)/2:y=1585,"
            "format=yuv420p"
        )
        cmd = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-loop", "1", "-i", str(img_p),
            "-vf", vf,
            "-frames:v", "90",
            "-r", "30",
            "-c:v", "libx264", "-preset", "fast", "-crf", "21",
            str(seg_p),
        ]
        subprocess.run(cmd, check=True)
        seg_files.append(seg_p)

    concat_txt = tmp_dir / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{s.as_posix()}'" for s in seg_files) + "\n", encoding="utf-8")

    merged_v = tmp_dir / "merged_12s.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-c", "copy", str(merged_v),
    ], check=True)

    cmd_final = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(merged_v)]
    if audio and audio.exists():
        cmd_final += [
            "-i", str(audio),
            "-filter_complex", "[1:a]volume=0.85,atrim=0:12,apad=whole_dur=12,atrim=0:12,asetpts=PTS-STARTPTS[aout]",
            "-map", "0:v:0", "-map", "[aout]",
            "-t", "12", "-c:v", "copy", "-c:a", "aac", "-b:a", "128k",
        ]
    else:
        cmd_final += ["-t", "12", "-c:v", "copy"]
    cmd_final += ["-movflags", "+faststart", str(out_mp4)]
    subprocess.run(cmd_final, check=True)
finally:
    shutil.rmtree(tmp_dir, ignore_errors=True)

print(f"[OK] 已完成：{out_mp4} ({out_mp4.stat().st_size:,} bytes)")
'@
    [System.IO.File]::WriteAllText($tmpPy, $pyScript, [System.Text.UTF8Encoding]::new($false))
    try {
        python -X utf8 $tmpPy $payload
        $ok = ($LASTEXITCODE -eq 0 -and (Test-Path -LiteralPath $outMp4))
        if ($ok -and $AutoOpen) {
            Start-Process -FilePath $outMp4 | Out-Null
        }
        return $ok
    } finally {
        Remove-Item -LiteralPath $tmpPy -Force -ErrorAction SilentlyContinue
    }
}

function Invoke-BatchAllRecipes {
    $folders = Get-RecipeFolders
    if (-not $folders -or $folders.Count -eq 0) {
        Write-Host "[提示] 找不到任何 *-recipe 目錄。" -ForegroundColor Yellow
        return
    }
    $okCount = 0
    $skipCount = 0
    foreach ($f in $folders) {
        $imgs = Find-FourImages -TargetFolder $f.FullName
        if ($imgs) {
            if (Invoke-Build12sShort -TargetFolder $f.FullName -AutoOpen $false) { $okCount++ }
        } else {
            Write-Host "[略過] $($f.Name)：目前未備齊 4 張圖片（1~4）。" -ForegroundColor DarkGray
            $skipCount++
        }
    }
    Write-Host ""
    Write-Host "批次完成：成功合成 $okCount 支、略過 $skipCount 個未備齊 4 張圖的目錄。" -ForegroundColor Green
}

function Open-LatestOutput {
    $latest = Get-ChildItem -LiteralPath $BatchRootDir -Recurse -Filter "*-shorts-12s.mp4" -ErrorAction SilentlyContinue |
        Sort-Object LastWriteTime -Descending |
        Select-Object -First 1
    if ($latest) {
        Write-Host "開啟最新成片：$($latest.FullName)" -ForegroundColor Cyan
        Start-Process -FilePath $latest.FullName | Out-Null
    } else {
        Write-Host "[提示] 目前尚無 *-shorts-12s.mp4 成片。" -ForegroundColor Yellow
    }
}

function Show-Menu {
    while ($true) {
        Clear-Host
        Write-Host "==========================================================" -ForegroundColor Cyan
        Write-Host "  雅寶圖書館｜12 秒短影音生產線批次選單 v4（Meta 1-2-3-4）" -ForegroundColor Cyan
        Write-Host "==========================================================" -ForegroundColor Cyan
        Write-Host "  產線目錄：$BatchRootDir"
        Write-Host "  共用素材： $AssetsDir"
        Write-Host "----------------------------------------------------------"
        Write-Host "  [1] 單一食譜一鍵合成（輸入如 41、42 或 04-recipe）"
        Write-Host "  [2] 自訂目錄與 4 段字幕（直接指定資料夾 + 1~4 鏡文字）"
        Write-Host "  [3] 批次掃描所有 *-recipe 目錄（有 4 張圖就自動合成）"
        Write-Host "  [4] 查看目前各食譜目錄圖片與成片就緒狀態"
        Write-Host "  [5] 開啟最新生成的 *-shorts-12s.mp4 預覽"
        Write-Host "  [0] 離開選單"
        Write-Host "==========================================================" -ForegroundColor Cyan
        $choice = (Read-Host "請輸入選項編號").Trim()
        switch ($choice) {
            "1" {
                $inputCode = (Read-Host "請輸入食譜編號（例如 41、42）或目錄名稱").Trim()
                $resolved = Resolve-RecipeFolder -InputCode $inputCode
                if ($resolved) {
                    $openAns = (Read-Host "合成完成後是否自動開啟預覽？(y/N)").Trim().ToLower()
                    [void](Invoke-Build12sShort -TargetFolder $resolved -AutoOpen ($openAns -eq "y"))
                } else {
                    Write-Host "[錯誤] 在產線目錄找不到對應的食譜資料夾：$inputCode" -ForegroundColor Red
                }
                Pause
            }
            "2" {
                $customDir = (Read-Host "請輸入完整資料夾路徑").Trim('"').Trim()
                if (-not [string]::IsNullOrWhiteSpace($customDir) -and (Test-Path -LiteralPath $customDir)) {
                    $c1 = Read-Host "0~3秒字幕（留空用預設）"
                    $c2 = Read-Host "3~6秒字幕（留空用預設）"
                    $c3 = Read-Host "6~9秒字幕（留空用預設）"
                    $c4 = Read-Host "9~12秒字幕（留空用預設）"
                    $baseCap = Get-CaptionsForFolder -FolderName (Split-Path -Leaf $customDir)
                    $finalCap = @(
                        $(if ([string]::IsNullOrWhiteSpace($c1)) { $baseCap[0] } else { $c1 }),
                        $(if ([string]::IsNullOrWhiteSpace($c2)) { $baseCap[1] } else { $c2 }),
                        $(if ([string]::IsNullOrWhiteSpace($c3)) { $baseCap[2] } else { $c3 }),
                        $(if ([string]::IsNullOrWhiteSpace($c4)) { $baseCap[3] } else { $c4 })
                    )
                    [void](Invoke-Build12sShort -TargetFolder $customDir -Captions $finalCap -AutoOpen $false)
                } else {
                    Write-Host "[錯誤] 資料夾不存在。" -ForegroundColor Red
                }
                Pause
            }
            "3" {
                Invoke-BatchAllRecipes
                Pause
            }
            "4" {
                $folders = Get-RecipeFolders
                Write-Host ""
                foreach ($f in $folders) {
                    $imgs = Find-FourImages -TargetFolder $f.FullName
                    $mp4s = @(Get-ChildItem -LiteralPath $f.FullName -Filter "*-shorts-12s.mp4" -ErrorAction SilentlyContinue)
                    $imgState = if ($imgs) { "4圖就緒 (" + (($imgs | ForEach-Object { $_.Name }) -join ",") + ")" } else { "缺圖" }
                    $vidState = if ($mp4s.Count -gt 0) { "已有成片 ($($mp4s[0].Name))" } else { "尚未出片" }
                    Write-Host ("  {0,-14} | {1,-34} | {2}" -f $f.Name, $imgState, $vidState)
                }
                Write-Host ""
                Pause
            }
            "5" {
                Open-LatestOutput
                Pause
            }
            "0" {
                Write-Host "已退出生產線批次選單。" -ForegroundColor Green
                return
            }
            default {
                Write-Host "[提示] 請輸入 0 到 5 之間的選項。" -ForegroundColor Yellow
                Start-Sleep -Milliseconds 800
            }
        }
    }
}

Show-Menu
'''

README = """# 生產線專用批次 v2（12 秒 Shorts 一條龍產線）

本目錄是雅寶圖書館 12 秒料理短影音的正式產線工作區，將 Meta 生成的 `1`、`2`、`3`、`4` 四張圖片依序各 3 秒合成為 **12 秒、9:16（1080×1920）** 直式短影音。

## 產線目錄結構

```text
站長專用\\recipe-video_prompts\\生產線專用批次\\
├── shorts-production-menu.ps1   # 互動式生產線選單 v2
├── README.md                    # 產線說明
├── _assets\\                     # 共用音訊／素材目錄（可放 music.mp3）
├── 04-recipe\\                   # 各食譜工作目錄（放 1.jpg~4.jpg，產出 04-recipe-shorts-12s.mp4）
├── 41-recipe\\
└── 42-recipe\\
```

## 啟動方式

```powershell
Set-Location -LiteralPath "C:\\Users\\User\\ahpal-library\\站長專用\\recipe-video_prompts\\生產線專用批次"
pwsh -NoExit -File ".\\shorts-production-menu.ps1"
```

## 選單功能

1. **單一食譜一鍵合成**：輸入編號（例如 `41`、`42`、`04`）或目錄名稱，自動抓取 `1`～`4` 四張圖輸出 `<目錄名>-shorts-12s.mp4`，並可選擇是否自動開啟預覽。
2. **自訂目錄與 4 段字幕**：指定任意圖片目錄與 `0~3s`、`3~6s`、`6~9s`、`9~12s` 四段字幕。
3. **批次掃描所有 `*-recipe` 目錄**：凡已備齊 4 張圖片的食譜目錄會依序自動合成。
4. **查看目前各食譜目錄圖片與成片就緒狀態**：一覽各食譜目錄的 `1~4` 圖片與 `*-shorts-12s.mp4` 產出狀態。
5. **開啟最新生成的 `*-shorts-12s.mp4` 預覽**：快速用預設播放器打開最新完成的影片。
"""

ps1_path = os.path.join(PROD_DIR, "shorts-production-menu.ps1")
readme_path = os.path.join(PROD_DIR, "README.md")

# PS1 用 UTF-8 with BOM，PowerShell 7 才不會亂碼；README 用 UTF-8 無 BOM
with open(ps1_path, "w", encoding="utf-8-sig", newline="\r\n") as f:
    f.write(PS1)
with open(readme_path, "w", encoding="utf-8", newline="\n") as f:
    f.write(README)

print("UPDATED_PS1:", ps1_path, os.path.getsize(ps1_path))
print("UPDATED_README:", readme_path, os.path.getsize(readme_path))

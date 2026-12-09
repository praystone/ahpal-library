# -*- coding: utf-8 -*-
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8

$FallbackBatchDir  = "C:\Users\User\ahpal-library\站長專用\recipe-video_prompts\生產線專用批次"
$FallbackLegacyDir = "C:\Users\User\ahpal-library\站長專用\recipe-video_prompts"

if (-not [string]::IsNullOrWhiteSpace($PSScriptRoot)) {
    $BatchRootDir = $PSScriptRoot
} elseif ($PWD -and -not [string]::IsNullOrWhiteSpace($PWD.Path)) {
    $BatchRootDir = $PWD.Path
} else {
    $BatchRootDir = $FallbackBatchDir
}

$parentDir = Split-Path -Parent $BatchRootDir
if (-not [string]::IsNullOrWhiteSpace($parentDir)) {
    $LegacyRootDir = $parentDir
} else {
    $LegacyRootDir = $FallbackLegacyDir
}

$AssetsDir    = Join-Path $BatchRootDir "_assets"
$DefaultMusic = Join-Path $AssetsDir "music.mp3"
$DefaultWav   = Join-Path $AssetsDir "music.wav"

if (-not (Test-Path -LiteralPath $AssetsDir)) {
    New-Item -ItemType Directory -Path $AssetsDir -Force | Out-Null
}

$DefaultCaptions = @{
    "41" = @("乾香菇泡軟切丁，備絞肉與辛香料", "香菇油蔥先爆香，下絞肉炒香逼油脂", "調味加香菇水入電鍋，外鍋一杯半水", "拌飯開吃｜完整比例看雅寶圖書館")
    "42" = @("備妥絲瓜、蛤蜊、薑絲與調味料", "薑絲與絲瓜入鍋炒香、加水燜煮", "蛤蜊下鍋煮至開殼，湯汁鮮甜", "盛盤上桌｜完整比例看雅寶圖書館")
    "43" = @("雞腿塊川燙去血水，備蒜瓣與薑片", "雞塊與蒜頭加水放內鍋，電鍋蒸煮", "跳起燜十分鐘，最後加鹽調味更嫩", "湯清肉嫩｜完整比例看雅寶圖書館")
    "44" = @("肉片先抓醃調味，青蔥切段把蔥綠分開", "熱鍋先炒肉片到八分熟盛起，保留軟嫩", "爆香蒜末與蔥白，倒回肉片和蔥綠快炒起鍋", "蔥香上桌｜完整比例看雅寶圖書館")
    "45" = @("白米與地瓜洗淨切塊，備妥水分", "地瓜鋪底加米與水放內鍋，電鍋蒸煮", "跳起燜十分鐘，拌勻出鍋口感綿密", "暖胃上桌｜完整比例看雅寶圖書館")
    "46" = @("九層塔洗淨摘葉，蛋液打散加少許鹽", "熱鍋下油炒香九層塔葉，先盛起備用", "蛋液入鍋煎至半熟，倒回九層塔翻炒", "香氣撲鼻｜完整比例看雅寶圖書館")
    "47" = @("排骨川燙去血水，備蒜頭薑片與滷汁", "排骨與辛香料、醬油冰糖入鍋拌炒上色", "移入電鍋外鍋一杯半水蒸煮，跳起燜十分", "入味軟嫩｜完整比例看雅寶圖書館")
    "48" = @("空心菜切段梗葉分開，蒜頭切末備好", "熱鍋蒜頭爆香，先下菜梗加少許水炒勻", "菜葉下鍋加鹽，大火快炒翠綠就起鍋", "完整比例在雅寶圖書館，點連結看食譜")
    "49" = @("牛腩塊川燙去血水，蔥薑蒜與醬汁備好", "爆香蔥薑蒜，下牛腩加醬油米酒冰糖炒勻", "外鍋兩杯水進電鍋蒸，跳起再燜十五分", "完整比例在雅寶圖書館，點連結看食譜")
    "50" = @("番茄切塊，蛋液加少許水打散，蔥花備好", "番茄炒香加水煮滾出酸甜，加鹽與白胡椒", "蛋液細細淋入畫圈成形，撒蔥花香油起鍋", "完整比例在雅寶圖書館，點連結看食譜")
}

function Test-FfmpegReady {
    if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) {
        Write-Host "[錯誤] 找不到 ffmpeg。" -ForegroundColor Red
        return $false
    }
    return $true
}

function Get-RecipeFolders {
    $folders = @()
    if (-not [string]::IsNullOrWhiteSpace($BatchRootDir) -and (Test-Path -LiteralPath $BatchRootDir)) {
        $folders = Get-ChildItem -LiteralPath $BatchRootDir -Directory |
            Where-Object { $_.Name -notlike "_*" -and $_.Name -notlike "1-40*" -and ($_.Name -match '^\d+-recipe$' -or $_.Name -match 'recipe') } |
            Sort-Object {
                if ($_.Name -match '^0?(\d+)') { [int]$matches[1] } else { 9999 }
            }, Name
    }
    if ((-not $folders -or $folders.Count -eq 0) -and (-not [string]::IsNullOrWhiteSpace($LegacyRootDir)) -and (Test-Path -LiteralPath $LegacyRootDir)) {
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

    $clean = if ($null -ne $InputCode) { $InputCode.Trim().Trim('"') } else { "" }
    if ([string]::IsNullOrWhiteSpace($clean)) { return $null }

    if (Test-Path -LiteralPath $clean) {
        return (Get-Item -LiteralPath $clean).FullName
    }

    $candidates = @()
    if ($clean -match '^\d+$') {
        $num = [int]$clean
        $pad2 = $num.ToString("00")
        if (-not [string]::IsNullOrWhiteSpace($BatchRootDir)) {
            $candidates += (Join-Path $BatchRootDir "$clean-recipe")
            $candidates += (Join-Path $BatchRootDir "$pad2-recipe")
            $candidates += (Join-Path $BatchRootDir $clean)
            $candidates += (Join-Path $BatchRootDir $pad2)
        }
        if (-not [string]::IsNullOrWhiteSpace($LegacyRootDir)) {
            $candidates += (Join-Path $LegacyRootDir "$clean-recipe")
            $candidates += (Join-Path $LegacyRootDir "$pad2-recipe")
        }
    } else {
        if (-not [string]::IsNullOrWhiteSpace($BatchRootDir)) {
            $candidates += (Join-Path $BatchRootDir $clean)
            $candidates += (Join-Path $BatchRootDir "$clean-recipe")
        }
        if (-not [string]::IsNullOrWhiteSpace($LegacyRootDir)) {
            $candidates += (Join-Path $LegacyRootDir $clean)
        }
    }

    foreach ($c in $candidates) {
        if (-not [string]::IsNullOrWhiteSpace($c) -and (Test-Path -LiteralPath $c)) {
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

function Find-VoiceFile {
    param([string]$TargetFolder)

    $voice = Get-ChildItem -LiteralPath $TargetFolder -File -ErrorAction SilentlyContinue |
        Where-Object {
            $_.Extension.ToLower() -in @(".wav", ".mp3", ".m4a") -and
            ($_.Name -like "*語音*" -or $_.Name -like "*voice*" -or $_.Name -like "*旁白*" -or $_.Name -like "*narration*")
        } |
        Sort-Object LastWriteTime -Descending |
        Select-Object -First 1

    if ($voice) { return $voice.FullName }
    return $null
}

function Find-MusicFile {
    if (Test-Path -LiteralPath $DefaultMusic) { return $DefaultMusic }
    if (Test-Path -LiteralPath $DefaultWav)   { return $DefaultWav }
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
    $voicePath = Find-VoiceFile -TargetFolder $TargetFolder
    $musicPath = Find-MusicFile

    Write-Host ""
    Write-Host "=== 開始合成 12 秒短影音：$($folderInfo.Name) ===" -ForegroundColor Cyan
    for ($i = 0; $i -lt 4; $i++) {
        Write-Host ("  [{0}s-{1}s] 圖: {2} | 字幕: {3}" -f ($i * 3), (($i + 1) * 3), $fourImgs[$i].Name, $Captions[$i])
    }
    if ($voicePath) { Write-Host "  [口白音檔] $voicePath" -ForegroundColor Green }
    if ($musicPath) { Write-Host "  [背景音樂] $musicPath" }

    $tmpPy = Join-Path $env:TEMP ("ahpal_shorts_" + [guid]::NewGuid().ToString("N") + ".py")
    $payload = @{
        imgs     = @($fourImgs | ForEach-Object { $_.FullName })
        captions = @($Captions[0..3])
        voice    = $voicePath
        music    = $musicPath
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
voice = Path(cfg["voice"]) if cfg.get("voice") else None
music = Path(cfg["music"]) if cfg.get("music") else None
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
    has_v = bool(voice and voice.exists())
    has_m = bool(music and music.exists())

    if has_v and has_m:
        cmd_final += [
            "-i", str(voice),
            "-stream_loop", "-1", "-i", str(music),
            "-filter_complex",
            "[1:a]volume=1.15,atrim=0:12,asetpts=PTS-STARTPTS[vout];"
            "[2:a]volume=0.18,atrim=0:12,asetpts=PTS-STARTPTS[mout];"
            "[vout][mout]amix=inputs=2:duration=first:dropout_transition=2[aout]",
            "-map", "0:v:0", "-map", "[aout]",
            "-t", "12", "-c:v", "copy", "-c:a", "aac", "-b:a", "128k",
        ]
    elif has_v:
        cmd_final += [
            "-i", str(voice),
            "-filter_complex", "[1:a]volume=1.15,atrim=0:12,asetpts=PTS-STARTPTS[aout]",
            "-map", "0:v:0", "-map", "[aout]",
            "-t", "12", "-c:v", "copy", "-c:a", "aac", "-b:a", "128k",
        ]
    elif has_m:
        cmd_final += [
            "-stream_loop", "-1", "-i", str(music),
            "-filter_complex", "[1:a]volume=0.85,atrim=0:12,asetpts=PTS-STARTPTS[aout]",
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
            if (Invoke-Build12sShort -TargetFolder $f.FullName -AutoOpen $false) {
                $okCount++
            }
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
        Write-Host "  雅寶圖書館｜12 秒短影音生產線批次選單（字幕＋口白＋背景音樂）" -ForegroundColor Cyan
        Write-Host "==========================================================" -ForegroundColor Cyan
        Write-Host "  產線目錄：$BatchRootDir"
        Write-Host "  背景音樂： $DefaultMusic"
        Write-Host "----------------------------------------------------------"
        Write-Host "  [1] 單一食譜一鍵合成（輸入如 48、49、50 或 41-recipe）"
        Write-Host "  [2] 自訂目錄與 4 段字幕（直接指定資料夾 + 1~4 鏡文字）"
        Write-Host "  [3] 批次掃描所有 *-recipe 目錄（有 4 張圖就自動合成）"
        Write-Host "  [4] 查看目前各食譜目錄圖片與成片就緒狀態"
        Write-Host "  [5] 開啟最新生成的 *-shorts-12s.mp4 預覽"
        Write-Host "  [0] 離開選單"
        Write-Host "==========================================================" -ForegroundColor Cyan

        $choice = (Read-Host "請輸入選項編號").Trim()
        switch ($choice) {
            "1" {
                $inputCode = (Read-Host "請輸入食譜編號（例如 48、49、50）或目錄名稱").Trim()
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
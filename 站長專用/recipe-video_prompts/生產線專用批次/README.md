# 生產線專用批次 v2（12 秒 Shorts 一條龍產線）

本目錄是雅寶圖書館 12 秒料理短影音的正式產線工作區，將 Meta 生成的 `1`、`2`、`3`、`4` 四張圖片依序各 3 秒合成為 **12 秒、9:16（1080×1920）** 直式短影音。

## 產線目錄結構

```text
站長專用\recipe-video_prompts\生產線專用批次\
├── shorts-production-menu.ps1   # 互動式生產線選單 v2
├── README.md                    # 產線說明
├── _assets\                     # 共用音訊／素材目錄（可放 music.mp3）
├── 04-recipe\                   # 各食譜工作目錄（放 1.jpg~4.jpg，產出 04-recipe-shorts-12s.mp4）
├── 41-recipe\
└── 42-recipe\
```

## 啟動方式

```powershell
Set-Location -LiteralPath "C:\Users\User\ahpal-library\站長專用\recipe-video_prompts\生產線專用批次"
pwsh -NoExit -File ".\shorts-production-menu.ps1"
```

## 選單功能

1. **單一食譜一鍵合成**：輸入編號（例如 `41`、`42`、`04`）或目錄名稱，自動抓取 `1`～`4` 四張圖輸出 `<目錄名>-shorts-12s.mp4`，並可選擇是否自動開啟預覽。
2. **自訂目錄與 4 段字幕**：指定任意圖片目錄與 `0~3s`、`3~6s`、`6~9s`、`9~12s` 四段字幕。
3. **批次掃描所有 `*-recipe` 目錄**：凡已備齊 4 張圖片的食譜目錄會依序自動合成。
4. **查看目前各食譜目錄圖片與成片就緒狀態**：一覽各食譜目錄的 `1~4` 圖片與 `*-shorts-12s.mp4` 產出狀態。
5. **開啟最新生成的 `*-shorts-12s.mp4` 預覽**：快速用預設播放器打開最新完成的影片。

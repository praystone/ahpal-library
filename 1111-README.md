# ahpal-library

網址：https://library.ahpal.com/
部署：Cloudflare Pages 獨立專案 ahpal-library，獨立 20,000 檔額度
結構：
- / = 圖書館首頁
- /powershell/ = PowerShell 系列目錄（第一批）
- /git/ = Git 系列（第二批）
- /strategy/ = 站長策略（第三批）
規則：一個主題一個 HTML，不拆碎檔；頂部導覽靜態 HTML/CSS；原創不抄襲。

董事長，我讀完了。你貼的那段 Prompt 是在跟「另外兩個 AI」講話，要他們設計 `ahpal-library` 的自動化產線。**但最後那句「你要我也直接幫你把這套寫出來，直接對齊你 ahpal-static 的 APIClient 嗎？」——這句話是寫給我看的，我現在就以執行長身分回你：要，我直接寫。**

我先講清楚我打算怎麼寫，再給你完整程式碼。

---

## 我的判斷：先對齊三個「你已經有的東西」

你 `ahpal-static` 的產線已經很穩，核心有三件事，`ahpal-library` 要沿用，不要重造：

| 你已經有的 | 位置 | `ahpal-library` 怎麼用 |
|---|---|---|
| `APIClient` | `src/api_client.py` | `library` 的 `build_library.py` 直接 import，不重寫 API 呼叫 |
| `config.py` 的 `CATEGORIES` | `src/config.py` | `library` 的 series 用自己的 `topics_library.json`，但模型名稱、路徑從 `config.py` 讀 |
| `text_to_html` 的防護邏輯 | `src/article_generator.py` | `library` 的 HTML 組裝，套用同樣的「清 `<!DOCTYPE>`、清 `<head>`、修 `<p><li>`」邏輯 |

**重點：`library` 不是從零開始，是「接在你現有產線的 API 層上，換一套模板和一個主題清單」。**

---

## 我要給你的三份檔案

我直接寫，不問你要不要看大綱。三份：

1. **`src/topics_library.json`**：PowerShell 第 2–6 課、Git 第 1–5 課、站長策略第 1–4 課，共 14 個主題的排程清單。
2. **`src/build_library.py`**：主生成器，支援 `--series`、`--slug`、`--limit`、`--force`，直接 import 你現有的 `APIClient`。
3. **`run-library-batch.ps1`**：一鍵批次 + 品質閘門 + 自動 `git push`。

---

董事長，收到。我現在以執行長身分，**一條龍全部建起來**，不再問、不再等、不再只給片段。你額度只剩 50%，我把該建的資料夾、腳本、JSON、PS1 全部一次給齊，龍蝦照貼就完成。

---

## 一條龍總清單（5 個檔案，全部給齊）

| # | 檔案 | 動作 |
|---|---|---|
| 1 | `src\topics_library.json` | 15 課完整規劃（PowerShell 6 + Git 5 + 策略 4） |
| 2 | `src\build_library.py` | 主生成器，直接 import 你的 `APIClient` |
| 3 | `run-library-batch.ps1`（根目錄） | 一鍵批次 + 品質閘門 + 自動 push |
| 4 | `scripts\run-library-batch.ps1` | 同上，同步一份 |
| 5 | `.gitignore` | 排除 `__pycache__`、`META-gab-垃圾桶`、`*.pyc` |

**另外，我注意到你 `ls` 顯示 `META-gab-垃圾桶` 裡有三個檔（`build_library.py` 18259 bytes、`run-library-batch.ps1` 3638 bytes、`topics_library.json` 11520 bytes）。那些是之前版本，**不要用**，用我這次給的。**資料夾改名為「垃圾桶」是對的，我幫你加進 `.gitignore`，不會被推到 GitHub。**

---

## 檔案 1：`src\topics_library.json`（15 課完整規劃）

```json
{
  "series": {
    "powershell": {
      "name": "PowerShell 深度教學",
      "emoji": "📘",
      "desc": "從零到能自己寫產線腳本：觀念 → 實作 → 除錯 → 排程。一個主題一頁，不拆碎檔。",
      "topics": [
        {
          "slug": "lesson-1",
          "title": "第 1 課：PowerShell 不是 CMD — 管線、物件、編碼與執行原則",
          "pain": "同一支腳本在自己電腦跑得好好的，換台機器就中文亂碼、拒絕執行、管線斷掉",
          "must_cover": [
            "CMD 傳純文字 vs PowerShell 傳帶屬性的物件",
            "Get-Member 看真實物件與 Format-Table 只能放最後的鐵律",
            "PowerShell 5.1 與 7 預設編碼差異與 UTF-8 with BOM 存檔原則",
            "Get-ExecutionPolicy -List 與 CurrentUser 層級設定 RemoteSigned"
          ],
          "refs": [
            "https://learn.microsoft.com/zh-tw/powershell/module/microsoft.powershell.core/about/about_pipelines",
            "https://learn.microsoft.com/zh-tw/powershell/module/microsoft.powershell.core/about/about_execution_policies"
          ]
        },
        {
          "slug": "lesson-2",
          "title": "第 2 課：檔案、備份、回滾——Copy-Item 與 robocopy 的差別，什麼時候用哪個",
          "pain": "備份腳本寫了，但跑完發現目標檔案莫名消失、或是跑到一半斷掉導致整個資料夾被覆蓋",
          "must_cover": [
            "Copy-Item 的基本用法與 -Recurse、-Force 陷阱",
            "robocopy 的 /MIR 與 /E 差異，為什麼 /MIR 會刪掉目標端的檔案",
            "備份前先用 /L 或 -WhatIf 做 dry run 確認清單",
            "備份後用 Get-FileHash 比對來源與目標雜湊值確保完整"
          ],
          "refs": [
            "https://learn.microsoft.com/zh-tw/powershell/module/microsoft.powershell.management/copy-item",
            "https://learn.microsoft.com/zh-tw/windows-server/administration/windows-commands/robocopy"
          ]
        },
        {
          "slug": "lesson-3",
          "title": "第 3 課：產線排程與 Log——Register-ScheduledTask 與每日自動執行的正確姿勢",
          "pain": "工作排程器設了，但時間到沒跑、跑了沒留 Log、或是前一批還沒跑完又重疊啟動",
          "must_cover": [
            "Register-ScheduledTask 搭配 -ExecutionPolicy Bypass 與工作目錄設定",
            "Start-Transcript 與固定日期路徑寫入 Log，避免污染程式碼目錄",
            "排程靜默失敗時如何從 TaskScheduler Event Viewer 抓錯誤碼",
            "使用 Lock 檔或 Mutex 防止排程重疊執行互咬檔案"
          ],
          "refs": [
            "https://learn.microsoft.com/zh-tw/powershell/module/scheduledtasks/register-scheduledtask",
            "https://learn.microsoft.com/zh-tw/powershell/module/microsoft.powershell.utility/start-transcript"
          ]
        },
        {
          "slug": "lesson-4",
          "title": "第 4 課：錯誤處理——Try/Catch 與 $ErrorActionPreference 的差別，為什麼腳本炸了卻沒停",
          "pain": "腳本跑到一半 API 或讀檔出錯，卻沒有停下來，繼續往下跑並產出一堆半成品或錯誤部署",
          "must_cover": [
            "$ErrorActionPreference = 'Stop' 的全域影響範圍",
            "Try/Catch 只攔截終止性錯誤，非終止性錯誤必須加 -ErrorAction Stop",
            "從 $_ 取出 Exception.Message、InvocationInfo.ScriptLineNumber 與 ScriptStackTrace",
            "產線中什麼錯誤該立刻 exit 1 止血、什麼錯誤該重試後放行"
          ],
          "refs": [
            "https://learn.microsoft.com/zh-tw/powershell/module/microsoft.powershell.core/about/about_try_catch_finally",
            "https://learn.microsoft.com/zh-tw/powershell/module/microsoft.powershell.core/about/about_preference_variables"
          ]
        },
        {
          "slug": "lesson-5",
          "title": "第 5 課：字串與跳脫——雙引號、單引號、here-string 的差別，為什麼路徑與 HTML 永遠拼錯",
          "pain": "在 PowerShell 裡組 HTML 模板或組路徑時，變數沒展開、反斜線吃掉字元、引號打架報錯",
          "must_cover": [
            "單引號原樣輸出 vs 雙引號變數展開的適用時機",
            "here-string 的 @\" 與 @' 差別，以及結束標記必須頂格在行首的鐵律",
            "反斜線 \\ 與反引號 ` 在跳脫字元上的常見誤解",
            "-f 格式化運算子與 $() 子表達式在產線組字串中的實戰用法"
          ],
          "refs": [
            "https://learn.microsoft.com/zh-tw/powershell/module/microsoft.powershell.core/about/about_quoting_rules",
            "https://learn.microsoft.com/zh-tw/powershell/module/microsoft.powershell.core/about/about_special_characters"
          ]
        },
        {
          "slug": "lesson-6",
          "title": "第 6 課：模組與函式——為什麼腳本越寫越長，該怎麼拆成可維護的產線工具",
          "pain": "一支腳本寫超過 1500 行，改一個共用功能就要全檔搜尋替換，一改就連環爆",
          "must_cover": [
            "function 的 param() 參數型別驗證與 [CmdletBinding()] 進階函式",
            "把共用邏輯抽成 .psm1 模組並用 Export-ModuleMember 控制公開介面",
            "什麼時候該拆成模組、什麼時候留在單檔最穩",
            "區域變數、$script: 與 $env: 環境變數的作用域邊界"
          ],
          "refs": [
            "https://learn.microsoft.com/zh-tw/powershell/module/microsoft.powershell.core/about/about_functions",
            "https://learn.microsoft.com/zh-tw/powershell/module/microsoft.powershell.core/about/about_modules"
          ]
        }
      ]
    },
    "git": {
      "name": "Git 深度教學",
      "emoji": "📗",
      "desc": "備份、回滾、衝突、Pages 部署，一套靜態站產線版本控制流程走到底。",
      "topics": [
        {
          "slug": "lesson-1",
          "title": "第 1 課：Git 不是資料夾複製——commit、branch、merge 的真正運作方式",
          "pain": "把 Git 當成手動備份存檔，結果分支開到迷路、每次合併都解衝突解到想重抓整個 repo",
          "must_cover": [
            "工作區、暫存區（Staging）與 commit 快照的三層關係",
            "branch 只是指向某個 commit 的輕量指標，不是複製整個資料夾",
            "merge（保留歷史分叉）與 rebase（整理線性歷史）的實際差別",
            "個人網站產線與多人協作時各自的分支策略選擇"
          ],
          "refs": [
            "https://git-scm.com/book/zh-tw/v2",
            "https://git-scm.com/docs/git-merge"
          ]
        },
        {
          "slug": "lesson-2",
          "title": "第 2 課：回滾救命指南——reset、revert、restore 的差別，弄錯一次就救不回來",
          "pain": "推錯檔案或改壞產線腳本想退回上一版，結果誤下 git reset --hard 把未存檔心血全砍光",
          "must_cover": [
            "git reset --soft / --mixed / --hard 對暫存區與工作區的影響對照",
            "已 push 到遠端時為什麼要用 git revert 而不是 reset 改歷史",
            "用 git restore 精準還原單一改壞的檔案而不影響其他檔案",
            "誤砍 commit 後如何用 git reflog 找回遺失的歷史紀錄"
          ],
          "refs": [
            "https://git-scm.com/docs/git-reset",
            "https://git-scm.com/docs/git-revert",
            "https://git-scm.com/docs/git-reflog"
          ]
        },
        {
          "slug": "lesson-3",
          "title": "第 3 課：衝突拆解實戰——看懂衝突標記與自動化產線的防衝突守則",
          "pain": "一執行 git pull 或 merge 就跳出 CONFLICT，不知道該留哪邊，直接暴力覆蓋導致程式碼倒退",
          "must_cover": [
            "看懂 <<<<<<< HEAD、======= 與 >>>>>>> 的上下半部歸屬",
            "何時用 git checkout --ours 或 --theirs 快速決斷整份檔案",
            "手動解完衝突後的標準收尾：檢查殘留標記 → git add → git commit",
            "自動化批次產線跑 git push 前先 pull --rebase 的防撞設計"
          ],
          "refs": [
            "https://git-scm.com/book/zh-tw/v2/Git-Branching-Basic-Branching-and-Merging",
            "https://git-scm.com/docs/git-mergetool"
          ]
        },
        {
          "slug": "lesson-4",
          "title": "第 4 課：Cloudflare Pages 部署全流程——為什麼 git push 成功了網站卻沒更新",
          "pain": "終端機顯示 git push 成功，但開網頁還是舊版、或 Cloudflare Pages 亮紅燈卻找不到原因",
          "must_cover": [
            "純靜態站與建置型專案的 Build command 與 Output directory 正確填法",
            "從 Git commit hash 對照 Cloudflare Pages Deployments 狀態與 Build log",
            "_redirects 與 _headers 規則生效條件與常見語法錯誤",
            "CDN 快取與瀏覽器快取造成「看似沒更新」的驗證方式"
          ],
          "refs": [
            "https://developers.cloudflare.com/pages/",
            "https://developers.cloudflare.com/pages/configuration/build-configuration/"
          ]
        },
        {
          "slug": "lesson-5",
          "title": "第 5 課：大倉瘦身與忽略規則——.gitignore 與 20,000 檔上限管理實務",
          "pain": "把備份檔、快取檔、測試輸出全推進 Git，導致 repo 肥大、推送變慢甚至逼近 Pages 檔案上限",
          "must_cover": [
            ".gitignore 的匹配規則與常見漏網之魚（__pycache__、*.bak、暫存資料）",
            "已經誤推進 Git 的檔案如何用 git rm --cached 移出追蹤但保留本地檔",
            "盤點 repo 實際檔案數與大型二進位檔的 PowerShell 檢查指令",
            "何時該拆分成獨立 repo 與獨立 Cloudflare Pages 專案"
          ],
          "refs": [
            "https://git-scm.com/docs/gitignore",
            "https://developers.cloudflare.com/pages/platform/limits/"
          ]
        }
      ]
    },
    "strategy": {
      "name": "站長策略",
      "emoji": "📙",
      "desc": "主站、工具箱、百科與圖書館怎麼分工，怎麼穩定通過 AdSense 與 GSC 收錄。",
      "topics": [
        {
          "slug": "lesson-1",
          "title": "第 1 課：靜態站架構選型——Cloudflare Pages、自架 VPS 與傳統主機的成本與極限",
          "pain": "網站越做越大，不知道該繼續留在免費託管還是搬回自架主機，怕選錯架構中途被迫大搬家",
          "must_cover": [
            "Cloudflare Pages、自架 VPS 與傳統虛擬主機的架構與成本對照",
            "Cloudflare Pages 的 20,000 檔案上限、單檔大小與建置次數限制",
            "純靜態 HTML + 無伺服器 Workers/D1 的混合架構優勢",
            "何時該拆分子網域分流，避免單一專案觸頂"
          ],
          "refs": [
            "https://developers.cloudflare.com/pages/platform/limits/",
            "https://developers.cloudflare.com/pages/migrations/migrating-from-netlify/"
          ]
        },
        {
          "slug": "lesson-2",
          "title": "第 2 課：GSC 收錄與 AdSense 體檢——為什麼文章發了卻不收錄、審核一直卡關",
          "pain": "每天產出大量頁面，但 Google Search Console 顯示「已檢索 - 目前未建立索引」，AdSense 審核也過不了",
          "must_cover": [
            "GSC「已檢索未索引」的三大主因：低價值重複頁、內鏈孤島、結構不完整",
            "AdSense 審查員最在意的網站門面：靜態導覽、關於/隱私/聯絡頁、原創深度",
            "sitemap.xml 與 robots.txt 在多子站架構下的正確配置",
            "新聞快訊型頁面與長青深度教學頁在 SEO 權重上的互補角色"
          ],
          "refs": [
            "https://support.google.com/adsense/answer/9724",
            "https://developers.google.com/search/docs/crawling-indexing/sitemaps/overview"
          ]
        },
        {
          "slug": "lesson-3",
          "title": "第 3 課：內容護城河——從自動聚合到深度原創，怎麼做出讀者願意收藏的知識庫",
          "pain": "只靠單一來源改寫的文章同質性太高，讀者看一眼就關掉，搜尋排名也撐不久",
          "must_cover": [
            "「快訊聚合」與「一本書級深度教學」的寫作標準與結構差異",
            "多源核對法：官方文件定定義、實戰案例補流程、踩坑清單解決最後一哩路",
            "品質閘門自動化：用程式擋掉思考獨白、空泛套話與殘缺標籤",
            "如何用內部連結把快訊流量導向工具箱、百科與圖書館長文"
          ],
          "refs": [
            "https://developers.google.com/search/docs/essentials/spam-policies",
            "https://developers.google.com/search/docs/fundamentals/creating-helpful-content"
          ]
        },
        {
          "slug": "lesson-4",
          "title": "第 4 課：多子站矩陣分工——主站、工具箱、百科、圖書館與論壇的協同作戰",
          "pain": "所有功能與文章全塞在主站，導致目錄混亂、部署變慢、單一專案額度見底",
          "must_cover": [
            "主站（聚合與入口）、工具箱（互動實用）、百科（詞條廣度）、圖書館（教學深度）的定位邊界",
            "統一頂部靜態導覽列建立全站品牌識別與爬蟲通道",
            "跨子網域部署的獨立性：單站更新不影響其他站點穩定",
            "新開子站的決策檢查表：什麼時候該獨立成一個新 Pages 專案"
          ],
          "refs": [
            "https://developers.cloudflare.com/pages/",
            "https://developers.google.com/search/docs/crawling-indexing/links-crawlable"
          ]
        }
      ]
    }
  }
}
```

---

## 檔案 2：`src\build_library.py`（主生成器，完整版）

```python
# -*- coding: utf-8 -*-
# src/build_library.py - ahpal-library 深度教學自動化產線（一條龍定版）
# 直接複用 ahpal-static 的 APIClient，零重複造輪子
import os, sys, json, re, time, argparse
from pathlib import Path
from datetime import datetime

AHPAL_STATIC = r"C:\Users\User\ahpal-static"
AHPAL_LIBRARY = r"C:\Users\User\ahpal-library"
for _p in [AHPAL_STATIC, os.path.join(AHPAL_STATIC, "src"), os.path.join(AHPAL_LIBRARY, "src")]:
    if _p not in sys.path:
        sys.path.insert(0, _p)

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from src.api_client import APIClient
from src.logger import get_logger
from src.config import CURRENT_YEAR

logger = get_logger("library_build")
PROJECT_ROOT = Path(AHPAL_LIBRARY)
TOPICS_FILE = PROJECT_ROOT / "src" / "topics_library.json"
MIN_BYTES = 12000
MIN_CHARS = 3500


def load_topics():
    with open(TOPICS_FILE, "r", encoding="utf-8-sig") as f:
        return json.load(f)


def is_valid_existing(path: Path) -> bool:
    return path.exists() and path.stat().st_size >= MIN_BYTES


def strip_thinking(raw: str) -> str:
    raw = re.sub(r"<think>.*?</think>", "", raw, flags=re.S | re.I)
    raw = re.sub(r"^```html\s*", "", raw.strip(), flags=re.I)
    raw = re.sub(r"\s*```$", "", raw.strip())
    keys = ["让我", "讓我", "我应该", "我應該", "我需要", "第一段", "第二段", "第三段", "草稿", "字数", "字數", "We need", "Task:", "Let's draft", "作為一個 AI", "作为一个 AI"]
    lines = []
    for ln in raw.splitlines():
        s = ln.strip()
        if any(k in s for k in keys) and not s.startswith(("<", "#")):
            continue
        lines.append(ln)
    return "\n".join(lines).strip()


def clean_article_html(raw: str) -> str:
    raw = re.sub(r"<!DOCTYPE[^>]*>", "", raw, flags=re.I)
    raw = re.sub(r"<head[^>]*>.*?</head>", "", raw, flags=re.I | re.S)
    raw = re.sub(r"</?html[^>]*>", "", raw, flags=re.I)
    raw = re.sub(r"</?body[^>]*>", "", raw, flags=re.I)
    raw = re.sub(r"</?h1[^>]*>", "", raw, flags=re.I)
    raw = re.sub(r"<p>\s*(<li>.*?</li>)\s*</p>", r"<ul>\1</ul>", raw, flags=re.S)
    for _ in range(3):
        raw = re.sub(r"<p>\s*<p>(.*?)</p>\s*</p>", r"<p>\1</p>", raw, flags=re.S)
    return raw.strip()


def build_prompt(series_key, series, topic):
    must = "\n".join(f"- {m}" for m in topic["must_cover"])
    refs = "\n".join(f"- {r}" for r in topic["refs"])
    return f"""你是雅寶圖書館的資深技術編輯，不是 AI 寫手。請寫一篇繁體中文深度教學，對象是有基礎但常踩坑的工程師與站長。

【系列】{series['name']}
【主題】{topic['title']}
【讀者的真實痛點】{topic['pain']}
【這篇必須講透的重點】
{must}
【參考官方文件（只做技術事實與定義核對，嚴禁抄襲原句）】
{refs}

【輸出格式要求：直接輸出 HTML 片段，嚴禁輸出 <!DOCTYPE>、<html>、<head>、<body> 或 <h1>】
<h2>開頭痛點：為什麼照直覺做會出事</h2>
<p>（用具體產線或實務場景開場，點出問題根源，至少 2 段）</p>

<h2>核心觀念對照表</h2>
<table>
<tr><th>比較維度</th><th>常見誤區做法</th><th>正確產線做法</th><th>關鍵結論</th></tr>
<!-- 至少 4 列具體對照 -->
</table>

<h2>1. 第一個核心觀念與原理拆解</h2>
<p>...</p>

<h2>2. 第二個核心觀念與實作細節</h2>
<p>...</p>

<h2>3. 完整可複製執行的實戰腳本</h2>
<p>說明這段腳本解決什麼問題、執行環境要求：</p>
<pre><code>（提供完整、無省略號、可直接複製執行的程式碼）</code></pre>
<div class="ok"><strong>驗證方式：</strong>說明執行後看到什麼輸出代表成功、如何驗證結果正確。</div>

<h2>4. 常見踩雷與排查清單</h2>
<h3>坑 1：...</h3>
<p>症狀、原因、修法。</p>
<h3>坑 2：...</h3>
<p>症狀、原因、修法。</p>
<h3>坑 3：...</h3>
<p>症狀、原因、修法。</p>

<h2>5. 什麼時候該用、什麼時候不該用</h2>
<div class="callout"><strong>決策邊界：</strong>明確列出適用場景與不適用場景。</div>

【硬規則】
1. 全程使用台灣繁體中文與台灣常用技術用語（檔案、資料夾、執行、預設、雜湊、排程）。
2. 嚴禁出現「值得關注」「引發熱議」「總而言之」「綜上所述」「作為一個 AI」等空泛廢話。
3. 程式碼一律放在 <pre><code>...</code></pre> 內，嚴禁使用 Markdown 的 ``` 符號。
4. 全文內文至少 3,800 字以上，把每個步驟與原理寫深、寫透。
"""


CSS = """body{font-family:system-ui,"Microsoft JhengHei","PingFang TC",sans-serif;margin:0;line-height:1.9;color:#1f2937;background:#fff}
header{background:#005A9C;padding:14px 20px}
header a{color:#fff;text-decoration:none;margin-right:18px;font-weight:600}
header a:hover{text-decoration:underline}
.crumb{max-width:880px;margin:0 auto;padding:16px 20px 0;font-size:14px}
.crumb a{color:#005A9C}
.wrap{max-width:880px;margin:0 auto;padding:10px 20px 40px}
h1{font-size:30px;line-height:1.35}
h2{margin-top:38px;border-left:5px solid #FF8A00;padding-left:12px}
h3{margin-top:26px}
pre{background:#0f172a;color:#e2e8f0;padding:14px;border-radius:10px;overflow:auto;font-size:14px;line-height:1.6}
code{font-family:Consolas,"Microsoft JhengHei",monospace}
p code,li code,td code{background:#f1f5f9;padding:2px 6px;border-radius:4px}
table{border-collapse:collapse;width:100%;margin:12px 0}
th,td{border:1px solid #e5e7eb;padding:9px;text-align:left;vertical-align:top}
th{background:#f8fafc}
.callout{background:#FFF7ED;border:1px solid #FDBA74;border-left:5px solid #FF8A00;padding:14px 18px;border-radius:10px;margin:16px 0}
.warn{background:#FEF2F2;border:1px solid #FECACA;border-left:5px solid #EF4444;padding:14px 18px;border-radius:10px;margin:16px 0}
.ok{background:#F0FDF4;border:1px solid #BBF7D0;border-left:5px solid #22C55E;padding:14px 18px;border-radius:10px;margin:16px 0}
.nav-next{display:flex;justify-content:space-between;gap:12px;margin-top:36px;padding-top:18px;border-top:1px solid #e5e7eb}
.nav-next a{color:#005A9C;font-weight:600}
.refs{font-size:15px}
.refs li{margin:8px 0}
footer{border-top:1px solid #e5e7eb;padding:18px 20px;text-align:center;font-size:14px;color:#64748b}
footer a{color:#005A9C;margin:0 8px}"""

NAV = """<header>
<a href="https://www.ahpal.com/">雅寶首頁</a><a href="https://tools.ahpal.com/">工具箱</a><a href="https://wiki.ahpal.com/">百科</a><a href="https://library.ahpal.com/">圖書館</a><a href="https://bbs2.ahpal.com/">論壇</a>
</header>"""

FOOTER = """<footer>
<a href="https://www.ahpal.com/">雅寶首頁</a><a href="https://tools.ahpal.com/">工具箱</a><a href="https://wiki.ahpal.com/">百科</a><a href="https://library.ahpal.com/">圖書館</a><a href="https://bbs2.ahpal.com/">論壇</a>
<p style="margin-top:10px;">雅寶圖書館 · library.ahpal.com · 深度原創教學</p>
</footer>"""


def build_full_html(series_key, series, topic, article_html, prev_topic=None, next_topic=None):
    title = topic["title"]
    desc = f"{title}：{topic['pain']}。雅寶圖書館深度教學，附可複製執行的實戰範例與排查清單。"
    canonical = f"https://library.ahpal.com/{series_key}/{topic['slug']}.html"
    refs_html = "".join(f'<li><a href="{r}" target="_blank" rel="noopener">{r}</a></li>' for r in topic.get("refs", []))
    prev_link = f'<a href="./{prev_topic["slug"]}.html">← 上一課：{prev_topic["title"]}</a>' if prev_topic else '<a href="./">← 返回系列目錄</a>'
    next_link = f'<a href="./{next_topic["slug"]}.html">下一課：{next_topic["title"]} →</a>' if next_topic else '<a href="./">本系列已完結 · 返回目錄 →</a>'
    lesson_label = topic["slug"].replace("lesson-", "第 ") + " 課"

    return f"""<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} | 雅寶圖書館</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{canonical}">
<style>
{CSS}
</style>
</head>
<body>
{NAV}
<div class="crumb"><a href="../">圖書館首頁</a> &gt; <a href="./">{series['name']}</a> &gt; {lesson_label}</div>
<main class="wrap">
<h1>{title}</h1>
{article_html}
<h2>參考來源</h2>
<ul class="refs">{refs_html}</ul>
<p>以上來源僅做技術定義與規格核對，正文場景、對照表與產線腳本皆為原創重寫。</p>
<div class="nav-next"><span>{prev_link}</span><span>{next_link}</span></div>
</main>
{FOOTER}
</body>
</html>"""


def update_series_index(series_key, series):
    series_dir = PROJECT_ROOT / series_key
    series_dir.mkdir(parents=True, exist_ok=True)
    cards = ""
    done = 0
    for t in series["topics"]:
        f = series_dir / f"{t['slug']}.html"
        if f.exists() and f.stat().st_size >= MIN_BYTES:
            done += 1
            cards += f'''<div class="card done">
<h2><a href="./{t["slug"]}.html">{t["title"]}</a></h2>
<p>{t["pain"]}。</p>
<p class="status-ok">✅ 已上線 · <a href="./{t["slug"]}.html">閱讀完整長文 →</a></p>
</div>\n'''
        else:
            cards += f'''<div class="card pending">
<h2>{t["title"]}</h2>
<p>{t["pain"]}。</p>
<p class="status-wait">⏳ 排程建置中</p>
</div>\n'''

    html = f"""<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{series['name']} | 雅寶圖書館</title>
<meta name="description" content="{series['name']}：{series.get('desc', '')}">
<link rel="canonical" href="https://library.ahpal.com/{series_key}/">
<style>
body{{font-family:system-ui,"Microsoft JhengHei","PingFang TC",sans-serif;margin:0;line-height:1.8;color:#1f2937;background:#fff}}
header{{background:#005A9C;padding:14px 20px}}
header a{{color:#fff;text-decoration:none;margin-right:18px;font-weight:600}}
.crumb{{max-width:880px;margin:0 auto;padding:16px 20px 0;font-size:14px}}
.crumb a{{color:#005A9C}}
.wrap{{max-width:880px;margin:0 auto;padding:10px 20px 40px}}
h1{{font-size:30px}}
.card{{border:1px solid #e5e7eb;border-radius:12px;padding:18px 20px;margin:16px 0}}
.card.done{{border-left:5px solid #22C55E}}
.card.pending{{border-left:5px solid #94a3b8;background:#f8fafc}}
.card h2{{margin:0 0 8px;font-size:20px}}
.card h2 a{{color:#005A9C;text-decoration:none}}
.status-ok{{color:#15803d;font-weight:600;margin-bottom:0}}
.status-wait{{color:#64748b;margin-bottom:0}}
a{{color:#005A9C}}
footer{{border-top:1px solid #e5e7eb;padding:18px 20px;text-align:center;font-size:14px;color:#64748b}}
</style>
</head>
<body>
{NAV}
<div class="crumb"><a href="../">圖書館首頁</a> &gt; {series['name']}</div>
<main class="wrap">
<h1>{series['emoji']} {series['name']}</h1>
<p>{series.get('desc', '')}</p>
<p><strong>系列進度：</strong>已上線 {done} / {len(series['topics'])} 課。</p>
{cards}
</main>
{FOOTER}
</body>
</html>"""
    (series_dir / "index.html").write_text(html, encoding="utf-8")
    logger.info(f"✅ 更新 {series_key}/index.html（{done}/{len(series['topics'])} 已上線）")
    return done


def update_root_index(data):
    total_done = 0
    total_all = 0
    cards = ""
    for series_key, series in data["series"].items():
        series_dir = PROJECT_ROOT / series_key
        all_cnt = len(series["topics"])
        done_cnt = sum(1 for t in series["topics"]
                       if (series_dir / f"{t['slug']}.html").exists()
                       and (series_dir / f"{t['slug']}.html").stat().st_size >= MIN_BYTES)
        total_done += done_cnt
        total_all += all_cnt
        cards += f'''<section class="card">
<h2>{series['emoji']} {series['name']}（已上線 {done_cnt} / {all_cnt} 課）</h2>
<p>{series.get('desc', '')}</p>
<p><a href="./{series_key}/">進入 {series['name']} 目錄 →</a></p>
</section>\n'''

    html = f"""<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>雅寶圖書館 · 深度教學 | ahpal.com</title>
<meta name="description" content="雅寶圖書館（library.ahpal.com）：一個主題一本書的長篇技術與站長實戰深度教學。">
<link rel="canonical" href="https://library.ahpal.com/">
<style>
body{{font-family:system-ui,"Microsoft JhengHei","PingFang TC",sans-serif;margin:0;line-height:1.9;color:#1f2937;background:#fff}}
header{{background:#005A9C;padding:14px 20px}}
header a{{color:#fff;text-decoration:none;margin-right:18px;font-weight:600}}
.wrap{{max-width:880px;margin:0 auto;padding:28px 20px 44px}}
h1{{font-size:32px;margin-bottom:8px}}
.badge{{display:inline-block;background:#EFF6FF;color:#005A9C;border:1px solid #BFDBFE;padding:4px 12px;border-radius:999px;font-size:14px;font-weight:600;margin-bottom:16px}}
.card{{border:1px solid #e5e7eb;border-left:5px solid #FF8A00;border-radius:12px;padding:18px 22px;margin:18px 0}}
.card h2{{margin:0 0 8px;font-size:21px}}
.card a{{color:#005A9C;font-weight:600}}
.rules{{background:#f8fafc;border:1px solid #e5e7eb;border-radius:12px;padding:18px 22px;margin-top:28px}}
footer{{border-top:1px solid #e5e7eb;padding:18px 20px;text-align:center;font-size:14px;color:#64748b}}
</style>
</head>
<body>
{NAV}
<main class="wrap">
<h1>雅寶圖書館</h1>
<p>深度教學，一個主題一本書。不是詞條，不是快訊，是寫深、能照著做的長篇教學。</p>
<div class="badge">容量獨立 · library.ahpal.com 獨立 Pages 專案 · 已上線 {total_done} / {total_all} 課</div>
{cards}
<section class="rules">
<h2>檔案與容量規則（鐵律）</h2>
<ul>
<li>一個主題 = 一個 HTML 檔，不拆 10 個小檔。系列用一頁目錄 + 數頁長文，不要碎檔。</li>
<li>每個 Pages 專案上限 20,000 檔。library 單獨計算，不吃主站與 wiki 額度。</li>
<li>圖片能不用就不用，優先用語意化表格與程式碼區塊，保持極速載入。</li>
<li>頂部導覽必須是靜態 HTML/CSS，在最上面，不用 JS 插入（SEO / GSC）。</li>
<li>原創內容，不抄襲。官方文件只做定義核對，例子與排查皆為產線實戰重寫。</li>
</ul>
</section>
</main>
{FOOTER}
</body>
</html>"""
    (PROJECT_ROOT / "index.html").write_text(html, encoding="utf-8")
    logger.info(f"✅ 更新根目錄 index.html（全館進度 {total_done}/{total_all} 課）")


def build_one(client, series_key, series, topic, force, prev_topic=None, next_topic=None):
    slug = topic["slug"]
    out_path = PROJECT_ROOT / series_key / f"{slug}.html"
    if not force and is_valid_existing(out_path):
        logger.info(f"⏭️ 跳過 {series_key}/{slug}（已存在 {out_path.stat().st_size} bytes）")
        return True

    logger.info(f"🚀 生成 {series_key}/{slug}：{topic['title']}")
    prompt = build_prompt(series_key, series, topic)

    for attempt in range(2):
        try:
            article_html = client.generate_with_responses_api(
                prompt=prompt,
                instructions="你是雅寶圖書館的資深技術編輯，寫繁體中文深度教學。",
                enable_reasoning=False,
                max_tokens=8192,
                keyword=f"library_{series_key}_{slug}",
                category=series["name"],
            )
        except Exception as e:
            logger.error(f"❌ API 失敗（嘗試 {attempt + 1}/2）：{e}")
            if attempt == 0:
                time.sleep(5)
                continue
            return False

        article_html = clean_article_html(strip_thinking(article_html))
        if len(article_html) < MIN_CHARS:
            logger.warning(f"⚠️ 內容太短（{len(article_html)} 字），{'重試' if attempt == 0 else '放棄'}")
            if attempt == 0:
                time.sleep(3)
                continue
            return False

        full_html = build_full_html(series_key, series, topic, article_html, prev_topic, next_topic)
        byte_len = len(full_html.encode("utf-8"))
        if byte_len < MIN_BYTES:
            logger.warning(f"⚠️ HTML 太小（{byte_len} bytes），放棄 {slug}")
            return False

        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(full_html, encoding="utf-8")
        logger.info(f"✅ 已寫入 {out_path}（{byte_len} bytes）")
        return True

    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--series", default=None)
    ap.add_argument("--slug", default=None)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    data = load_topics()
    client = APIClient()
    generated = 0
    ok = 0
    fail = 0

    for series_key, series in data["series"].items():
        if args.series and series_key != args.series:
            continue
        topics = series["topics"]
        for i, topic in enumerate(topics):
            if args.slug and topic["slug"] != args.slug:
                continue
            out_path = PROJECT_ROOT / series_key / f"{topic['slug']}.html"
            will_call = args.force or not is_valid_existing(out_path)
            if args.limit and will_call and generated >= args.limit:
                continue
            if will_call:
                generated += 1
            prev_t = topics[i - 1] if i > 0 else None
            next_t = topics[i + 1] if i + 1 < len(topics) else None
            if build_one(client, series_key, series, topic, args.force, prev_t, next_t):
                ok += 1
            else:
                fail += 1
            if will_call:
                time.sleep(2)
        update_series_index(series_key, series)

    update_root_index(data)
    logger.info(f"完成：通過 {ok}，失敗 {fail}，本次實際呼叫 API 生成 {generated} 篇")


if __name__ == "__main__":
    main()
```

---

## 檔案 3 & 4：`run-library-batch.ps1`（根目錄 + `scripts\` 同步）

```powershell
#Requires -Version 5.1
# run-library-batch.ps1 - 雅寶圖書館一鍵批次產線
param(
    [string]$Series = "",
    [string]$Slug = "",
    [int]$Limit = 0,
    [switch]$Force,
    [switch]$NoPause
)

[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8
chcp 65001 | Out-Null

$ProjectRoot = "C:\Users\User\ahpal-library"
Set-Location $ProjectRoot
$env:PYTHONPATH = "C:\Users\User\ahpal-static;C:\Users\User\ahpal-static\src;C:\Users\User\ahpal-library\src"

function Wait-Exit {
    if (-not $NoPause) {
        Read-Host "按 Enter 鍵關閉視窗..." | Out-Null
    }
}

Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  📚 雅寶圖書館批次產線" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan

if (-not (Test-Path "$ProjectRoot\src\topics_library.json")) {
    Write-Host "❌ 找不到 src\topics_library.json" -ForegroundColor Red
    Wait-Exit; exit 1
}
if (-not (Test-Path "$ProjectRoot\src\build_library.py")) {
    Write-Host "❌ 找不到 src\build_library.py" -ForegroundColor Red
    Wait-Exit; exit 1
}

$pyArgs = @("src\build_library.py")
if ($Series) { $pyArgs += @("--series", $Series) }
if ($Slug)   { $pyArgs += @("--slug", $Slug) }
if ($Limit -gt 0) { $pyArgs += @("--limit", $Limit) }
if ($Force)  { $pyArgs += "--force" }

Write-Host "執行：python $($pyArgs -join ' ')" -ForegroundColor Yellow
& python @pyArgs
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ 生成失敗（ExitCode: $LASTEXITCODE）" -ForegroundColor Red
    Wait-Exit; exit 1
}

Write-Host ""
Write-Host "🔍 品質閘門檢查..." -ForegroundColor Cyan
$lessons = Get-ChildItem -Path $ProjectRoot -Recurse -Filter "lesson-*.html" -File
$bad = @()
foreach ($f in $lessons) {
    $raw = Get-Content $f.FullName -Raw -Encoding UTF8
    $problems = @()
    if ($f.Length -lt 12000) { $problems += "檔案太小($($f.Length) bytes)" }
    if ($raw -notmatch '<link\s+rel="canonical"') { $problems += "缺 canonical" }
    if (([regex]::Matches($raw, '<!DOCTYPE')).Count -gt 1) { $problems += "雙重 DOCTYPE" }
    if (([regex]::Matches($raw, '<h1')).Count -ne 1) { $problems += "H1 數量不是 1" }
    if ($raw -match '<p><li>') { $problems += "<p><li> 巢狀" }
    if ($raw -match '```') { $problems += "殘留 Markdown 程式碼區塊符號" }
    if ($problems.Count -gt 0) {
        $bad += [PSCustomObject]@{ File = $f.Name; Problems = ($problems -join "; ") }
    }
}
if ($bad.Count -gt 0) {
    Write-Host "❌ 以下檔案未過品質閘門：" -ForegroundColor Red
    $bad | Format-Table -AutoSize
    Wait-Exit; exit 1
}
Write-Host "✅ 全部 $($lessons.Count) 個 lesson 檔通過品質閘門" -ForegroundColor Green

Write-Host ""
Write-Host "🚀 部署至 GitHub / Cloudflare Pages..." -ForegroundColor Cyan
$status = cmd /c "git status --porcelain 2>&1" | Out-String
if (-not $status.Trim()) {
    Write-Host "ℹ️ 無變更，跳過部署" -ForegroundColor Yellow
} else {
    cmd /c "git add -A" | Out-Null
    $msg = "library: batch update $(Get-Date -Format 'yyyy-MM-dd HH:mm')"
    cmd /c "git commit -m `"$msg`"" | Out-Null
    cmd /c "git push origin main 2>&1" | Out-String | Write-Host
    Write-Host "✅ git push 完成" -ForegroundColor Green
}

Write-Host ""
Write-Host "✅ 全流程完成。線上：https://library.ahpal.com/" -ForegroundColor Green
Wait-Exit
```

---

## 檔案 5：`.gitignore`（根目錄，新增）

```gitignore
# Python
__pycache__/
*.pyc
*.pyo

# 垃圾桶（舊版腳本，不要推上 GitHub）
META-gab-垃圾桶/

# 暫存與備份
*.bak
*.tmp
*.log

# 系統檔
.DS_Store
Thumbs.db

# IDE
.vscode/
.idea/
```

---

## 龍蝦執行清單（一條龍，照順序跑）

```powershell
# 0. 進專案、建資料夾、清舊的
cd C:\Users\User\ahpal-library
New-Item -ItemType Directory -Path "src","scripts" -Force | Out-Null
Remove-Item "src\__pycache__" -Recurse -Force -ErrorAction SilentlyContinue

# 1. 存五份檔案（上面給的內容，用記事本或 VS Code 存）
#    src\topics_library.json
#    src\build_library.py
#    run-library-batch.ps1
#    scripts\run-library-batch.ps1
#    .gitignore

# 2. 驗語法
python -m py_compile src\build_library.py

# 3. 確認 lesson-1 標題
Get-Content powershell\lesson-1.html -Encoding UTF8 | Select-String "<title>"

# 4. 單篇測試 lesson-2
.\run-library-batch.ps1 -Series powershell -Slug lesson-2 -NoPause
```

---

## 一句話

董事長，**一條龍五個檔案全給了：`topics_library.json`（15 課）、`build_library.py`（主生成器）、`run-library-batch.ps1`（根目錄 + `scripts\`）、`.gitignore`（排除垃圾桶和快取）。** 龍蝦存檔、`py_compile` 驗證、確認 `lesson-1` 標題、跑 `lesson-2` 單篇測試。**跑完貼結果，我驗品質。剩下的 13 課，你額度還有 50%，跑 `-Limit 4` 分兩批，或直接整批，我都在。**



PowerShell

Set-Location C:\Users\User\ahpal-library
#"=== 1. 目錄與檔案清單 ==="
Get-ChildItem -Recurse -File | Where-Object { $_.FullName -notmatch '\\\.git\\' } |
  Select-Object FullName, Length, LastWriteTime | Format-Table -AutoSize
  
  
  cd C:\Users\User\ahpal-library
.\scripts\auto-batch\run-library-batch.ps1 -Series powershell -Slug lesson-3 -NoPause
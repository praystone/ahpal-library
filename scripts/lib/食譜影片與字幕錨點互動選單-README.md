這支互動式小工具很適合放在 `C:\Users\User\ahpal-library\scripts\lib\`，讓你在每道食譜做完影片後，不用每次重寫一段 JSON/HTML 替換邏輯：直接開選單選「第幾篇」或「輸入關鍵字搜尋」，貼上影片 ID（以及字幕／說明文字），就能自動回填錨點與資料、重新建置並顯示影片與字幕。

---

### 一、工具設計重點（兼顧「錨點、選單／關鍵字、影片與字幕」）

* **互動式選單＋關鍵字搜尋**：列出 12 道食譜編號、Slug 與菜名，輸入數字（`1`～`12`）、`recipe-01` 或關鍵字（如「雞湯」、「杏鮑菇」、「蛋」）就能快速鎖定目標。
* **食譜頁錨點（Anchor）與資料雙軌**：
* 一方面寫入 `data\recipes\home_cooking.json` 的 `youtube_id`（並可選填字幕／影片說明 `video_caption` / `subtitle_vtt`），跑既有 `validate_recipes_json.py` 與 `build_recipes.py` 維持全站 `youtube-nocookie` 與 `VideoObject` 一致性。
* 另一方面在對應的 `recipes\recipe-XX.html` 保留明確的錨點標記（`id="recipe-video-anchor"` 與 `<!-- RECIPE_VIDEO_ANCHOR:START / END -->`），若你有本機 `.mp4` 或字幕（`.vtt` / 字幕文字），也能在錨點區塊內呈現 `<video controls>` 與字幕／逐字稿說明。



---

### 二、建立 `C:\Users\User\ahpal-library\scripts\lib\recipe_video_anchor_menu.py`

在 PowerShell 7.7 執行以下指令，建立這支互動式指令碼（使用無 BOM UTF-8）：

```powershell
$ErrorActionPreference = "Stop"

$LibScriptDir = "C:\Users\User\ahpal-library\scripts\lib"
$ScriptPath   = Join-Path $LibScriptDir "recipe_video_anchor_menu.py"
$Utf8NoBom    = New-Object System.Text.UTF8Encoding $false

New-Item -ItemType Directory -Force -Path $LibScriptDir | Out-Null

$pyCode = @'
# -*- coding: utf-8 -*-
import html
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(r"C:\Users\User\ahpal-library")
JSON_PATH = ROOT / "data" / "recipes" / "home_cooking.json"
RECIPES_DIR = ROOT / "recipes"
VALIDATE_PY = ROOT / "src" / "validate_recipes_json.py"
BUILD_PY = ROOT / "src" / "build_recipes.py"

ANCHOR_START = "<!-- RECIPE_VIDEO_ANCHOR:START -->"
ANCHOR_END = "<!-- RECIPE_VIDEO_ANCHOR:END -->"
YT_ID_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")


def load_recipes() -> dict:
    return json.loads(JSON_PATH.read_text(encoding="utf-8"))


def save_recipes(data: dict) -> None:
    JSON_PATH.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def find_recipe(recipes: list[dict], query: str) -> list[dict]:
    q = query.strip()
    if not q:
        return []
    if q.isdigit():
        num = int(q)
        if 1 <= num <= len(recipes):
            return [recipes[num - 1]]
    slug_matches = [r for r in recipes if r.get("slug", "").lower() == q.lower()]
    if slug_matches:
        return slug_matches
    return [
        r for r in recipes
        if q.lower() in r.get("title", "").lower()
        or q.lower() in r.get("slug", "").lower()
        or q.lower() in r.get("summary", "").lower()
    ]


def build_anchor_block(rec: dict, yt_id: str, subtitle_text: str, local_mp4: str, vtt_rel: str) -> str:
    title = html.escape(rec.get("title", rec.get("slug", "")))
    slug = html.escape(rec.get("slug", ""))
    safe_sub = html.escape(subtitle_text.strip()) if subtitle_text.strip() else "尚無補充字幕／逐字稿"

    parts = [
        ANCHOR_START,
        f'<section id="recipe-video-anchor" data-recipe="{slug}" style="margin:24px 0;padding:18px;border:1px solid #cbd5e1;border-radius:12px;background:#f8fafc;">',
        f"  <h2>影片與字幕示範｜{title}</h2>",
    ]

    if yt_id:
        embed_url = f"https://www.youtube-nocookie.com/embed/{html.escape(yt_id)}"
        watch_url = f"https://www.youtube.com/shorts/{html.escape(yt_id)}"
        parts.append(
            f'  <div style="position:relative;padding-bottom:56.25%;height:0;overflow:hidden;border-radius:10px;margin:12px 0;">'
            f'<iframe src="{embed_url}" title="{title}" style="position:absolute;top:0;left:0;width:100%;height:100%;border:0;" '
            f'allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe></div>'
        )
        parts.append(f'  <p>YouTube 連結：<a href="{watch_url}" target="_blank" rel="noopener">{watch_url}</a></p>')

    if local_mp4:
        track_tag = ""
        if vtt_rel:
            track_tag = f'<track kind="subtitles" src="{html.escape(vtt_rel)}" srclang="zh-Hant" label="繁體中文字幕" default>'
        parts.append(
            f'  <video controls preload="metadata" style="width:100%;max-height:520px;border-radius:10px;margin:12px 0;" src="{html.escape(local_mp4)}">'
            f"{track_tag}您的瀏覽器不支援 HTML5 影片播放。</video>"
        )

    parts.append(
        f'  <div style="margin-top:12px;padding:12px 14px;background:#ffffff;border-left:4px solid #0f3d5e;border-radius:6px;">'
        f"<strong>字幕／重點摘要：</strong><p style=\"margin:6px 0 0;white-space:pre-line;\">{safe_sub}</p></div>"
    )
    parts.append("</section>")
    parts.append(ANCHOR_END)
    return "\n".join(parts)


def sync_html_anchor(rec: dict, yt_id: str, subtitle_text: str, local_mp4: str, vtt_rel: str) -> bool:
    html_path = RECIPES_DIR / f"{rec['slug']}.html"
    if not html_path.exists():
        return False
    raw = html_path.read_text(encoding="utf-8")
    block = build_anchor_block(rec, yt_id, subtitle_text, local_mp4, vtt_rel)

    if ANCHOR_START in raw and ANCHOR_END in raw:
        pattern = re.compile(re.escape(ANCHOR_START) + r".*?" + re.escape(ANCHOR_END), re.DOTALL)
        updated = pattern.sub(block, raw, count=1)
    elif "</main>" in raw:
        updated = raw.replace("</main>", f"{block}\n</main>", 1)
    else:
        updated = raw.replace("</body>", f"{block}\n</body>", 1)

    html_path.write_text(updated, encoding="utf-8")
    return True


def run_pipeline() -> None:
    if VALIDATE_PY.exists():
        subprocess.run([sys.executable, str(VALIDATE_PY)], check=True)
    if BUILD_PY.exists():
        subprocess.run([sys.executable, str(BUILD_PY)], check=True)


def main() -> None:
    if not JSON_PATH.exists():
        print(f"找不到食譜資料檔：{JSON_PATH}")
        sys.exit(1)

    while True:
        data = load_recipes()
        recipes = data.get("recipes", [])
        print("\n=== 雅寶圖書館｜食譜影片與字幕錨點互動選單 ===")
        for idx, r in enumerate(recipes, start=1):
            cur_yt = r.get("youtube_id") or "未設定"
            print(f"{idx:2d}. [{r.get('slug')}] {r.get('title')}  (YouTube ID: {cur_yt})")
        print("輸入：編號(1-12) / slug / 關鍵字搜尋；輸入 q 離開")

        choice = input("\n請選擇或輸入關鍵字：").strip()
        if choice.lower() == "q":
            print("已結束互動選單。")
            break

        matches = find_recipe(recipes, choice)
        if not matches:
            print("查無符合的食譜，請換個編號或關鍵字再試一次。")
            continue

        if len(matches) > 1:
            print("\n找到多筆符合結果，請輸入編號挑選：")
            for i, m in enumerate(matches, start=1):
                print(f"  {i}) [{m.get('slug')}] {m.get('title')}")
            sub_sel = input("挑選編號（或按 Enter 取消）：").strip()
            if not sub_sel.isdigit() or not (1 <= int(sub_sel) <= len(matches)):
                continue
            target = matches[int(sub_sel) - 1]
        else:
            target = matches[0]

        print(f"\n已選定：[{target.get('slug')}] {target.get('title')}")
        cur_id = (target.get("youtube_id") or "").strip()
        yt_input = input(f"請輸入 11 碼 YouTube ID（目前：{cur_id or '無'}，直接按 Enter 保留）：").strip()
        if yt_input:
            if not YT_ID_RE.match(yt_input):
                print("格式錯誤：YouTube ID 必須為 11 碼英數字或底線/連字號。")
                continue
            final_yt = yt_input
        else:
            final_yt = cur_id

        subtitle_input = input("請輸入字幕／旁白重點文字（可留空）：").strip()
        local_mp4 = input("若有本機影片相對路徑請輸入（例如 ./video/r01.mp4，可留空）：").strip()
        vtt_rel = input("若有字幕檔 .vtt 相對路徑請輸入（可留空）：").strip()

        target["youtube_id"] = final_yt
        if subtitle_input:
            target["video_subtitle"] = subtitle_input
        save_recipes(data)

        run_pipeline()
        anchored = sync_html_anchor(target, final_yt, subtitle_input or target.get("video_subtitle", ""), local_mp4, vtt_rel)
        print(f"[完成] 已更新 {target.get('slug')}｜HTML 錨點同步：{'是' if anchored else '否'}")


if __name__ == "__main__":
    main()
'@

[System.IO.File]::WriteAllText($ScriptPath, ($pyCode.Trim() + "`n"), $Utf8NoBom)
Write-Host "[OK] 已建立互動式指令碼：$ScriptPath" -ForegroundColor Green

```

---

### 三、使用方式

直接在 PowerShell 7.7 執行：

```powershell
Set-Location -LiteralPath "C:\Users\User\ahpal-library"
& python .\scripts\lib\recipe_video_anchor_menu.py

```

### 四、後續小提醒

* **若想在 `build_recipes.py` 裡也自動讀取 `video_subtitle**`：目前這支腳本會先跑 `validate_recipes_json.py` 與 `build_recipes.py`，再把帶有 `id="recipe-video-anchor"` 的影片與字幕區塊寫入對應的 `recipes\recipe-XX.html`，這樣既不會破壞原本建置器，又能確保每次重建後錨點都在。
* **若想直接讓 `build_recipes.py` 內建這段錨點**：把 `build_anchor_block` 的邏輯搬進 `src\build_recipes.py` 即可，之後連後置同步都可以省掉。

你要先跑一次這支互動選單測試看看，還是要順便把第二道食譜（`recipe-02`）的影片 ID 一起填進去？
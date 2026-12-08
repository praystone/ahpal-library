# -*- coding: utf-8 -*-
import json
from pathlib import Path

ROOT = Path(r"C:\Users\User\ahpal-library")
JSON_PATH = ROOT / "data" / "recipes" / "recipes_41_50.json"
OUT_FILE = ROOT / "站長專用" / "recipe-video_prompts" / "影片批量專用-recipes_41_50_PROMPTS.md"
INDEX_URL = "https://library.ahpal.com/recipes/index.html"


def build_entry(item: dict) -> str:
    rid = str(item.get("id", "")).strip()
    slug = str(item.get("slug", "")).strip()
    title = str(item.get("title", "")).strip()
    appliance = str(item.get("appliance", "")).strip()
    servings = str(item.get("servings", "")).strip()
    prep = str(item.get("prep_time", "")).strip()
    cook = str(item.get("cook_time", "")).strip()
    pitfall = str(item.get("pitfall", "")).strip()
    yt_title = str(item.get("yt_title", "")).strip()
    yt_summary = str(item.get("yt_summary", "")).strip()
    yt_tags = str(item.get("yt_tags", "")).strip()
    url = f"https://library.ahpal.com/recipes/{slug}.html"

    shorts = item.get("shorts_12s") or []
    s0 = shorts[0] if len(shorts) > 0 else {"slot": "0~3秒", "caption": "備料切配", "voice": ""}
    s1 = shorts[1] if len(shorts) > 1 else {"slot": "3~6秒", "caption": "熱鍋烹調", "voice": ""}
    s2 = shorts[2] if len(shorts) > 2 else {"slot": "6~9秒", "caption": "關鍵火候防雷", "voice": pitfall}
    s3 = shorts[3] if len(shorts) > 3 else {"slot": "9~12秒", "caption": "雅寶圖書館看食譜", "voice": "完整比例與防雷都在雅寶圖書館！"}

    return f"""## {rid}｜{title}

**標題：**
{yt_title}

**資訊欄：**
【完整圖文食譜＋精準克數比例】
{url}

【家常與電鍋料理總覽】
{INDEX_URL}

{yt_summary}
器具：{appliance}｜份量：{servings}｜耗時：備料{prep}／烹調{cook}
{yt_tags}

**置頂留言：**
完整食材比例表、火候時間軸與失敗救援都在這裡 → {url}
看更多家常與電鍋食譜 → {INDEX_URL}

## 12 秒生片指令（9:16 直式 · 4 鏡 × 3 秒）
生成 1 支 12 秒、9:16（1080×1920）家常料理短影音「{title}」，畫面乾淨寫實、無多餘浮水印與亂碼字元，右上角放小字「雅寶圖書館」，中下方壓繁體中文字幕並搭配自然國語旁白與烹調聲響：
- {s0['slot']}：{s0['caption']}（旁白：{s0['voice']}）
- {s1['slot']}：{s1['caption']}（旁白：{s1['voice']}）
- {s2['slot']}：{s2['caption']}（旁白：{s2['voice']}｜重點防雷：{pitfall}）
- {s3['slot']}：{s3['caption']}（旁白：{s3['voice']}）

---
"""


def main() -> None:
    if not JSON_PATH.exists():
        raise FileNotFoundError(f"找不到來源 JSON：{JSON_PATH}")
    items = json.loads(JSON_PATH.read_text(encoding="utf-8-sig"))
    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    body = "\n".join(build_entry(it) for it in items).rstrip() + "\n"
    OUT_FILE.write_text(body, encoding="utf-8")
    print(f"[OK] 已重產乾淨批次檔：{OUT_FILE}（{OUT_FILE.stat().st_size} bytes，共 {len(items)} 篇）")


if __name__ == "__main__":
    main()
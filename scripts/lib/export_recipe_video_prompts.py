# -*- coding: utf-8 -*-
import json
from pathlib import Path

LIB_ROOT = Path(r"C:\Users\User\ahpal-library")

def _build_md(rec: dict) -> str:
    slug = rec["slug"]
    dish = rec["dish_name"]
    appliance = rec["appliance"]
    servings = rec["servings"]
    prep_m = rec["prep_minutes"]
    cook_m = rec["cook_minutes"]
    url = rec["canonical_path"]
    summary = rec["summary"]
    steps = rec.get("steps", [])
    tips = rec.get("pro_tips", [])
    key_ing = "、".join(x["item"] for x in rec.get("ingredients", [])[:4])
    main_tip = tips[0] if tips else "掌握火候與比例是關鍵。"
    s1 = steps[0] if len(steps) > 0 else "備齊食材。"
    s2 = steps[1] if len(steps) > 1 else "依火候烹調。"
    s3 = steps[-1] if len(steps) > 2 else "調味起鍋。"

    narration = (
        f"【00:00-00:05 痛點開場】\n"
        f"想做「{dish}」又怕翻車？這支用 {appliance}，備料約 {prep_m} 分鐘、烹調約 {cook_m} 分鐘搞定！\n\n"
        f"【00:05-00:22 核心步驟】\n"
        f"先備好 {key_ing}：{s1}\n"
        f"火候關鍵：{s2}\n"
        f"收尾：{s3}\n\n"
        f"【00:22-00:32 防雷秘訣】\n"
        f"重點提醒：{main_tip}\n\n"
        f"【00:32-00:40 導流收尾】\n"
        f"完整克數比例表與防雷救援都在雅寶圖書館，點資訊欄或置頂留言連結就能直接對照開煮！"
    )

    prompts = (
        f"1. **鏡頭一（備料特寫 · 3～5 秒）**：\n"
        f"`Overhead food photography and slow push-in shot of fresh ingredients for {dish} ({key_ing}) neatly arranged on a kitchen counter, natural daylight, realistic textures, 4k, no text overlay.`\n\n"
        f"2. **鏡頭二（烹調動態 · 6～8 秒）**：\n"
        f"`Close-up realistic cooking video using {appliance} for {dish}, gentle steam rising, sauce combining, warm home kitchen lighting, smooth motion, 4k.`\n\n"
        f"3. **鏡頭三（防雷關鍵動作 · 5～7 秒）**：\n"
        f"`Macro shot of stirring and checking doneness of {dish}, glossy texture and rich colors, home-cooked style, natural camera movement, 4k.`\n\n"
        f"4. **鏡頭四（成品上桌 · 4～6 秒）**：\n"
        f"`Appetizing finished {dish} in a ceramic dish on a dining table for {servings}, subtle steam, warm atmosphere, slow pull-back shot, 4k.`"
    )

    yt_title = f"{dish}｜{appliance}家常食譜實戰（{servings}）"
    yt_desc = (
        f"【完整圖文食譜＋精準克數比例】\n{url}\n\n"
        f"【12 道家常與電鍋料理總覽】\nhttps://library.ahpal.com/recipes/index.html\n\n"
        f"{summary}\n"
        f"器具：{appliance}｜份量：{servings}｜耗時：備料約 {prep_m} 分鐘／烹調約 {cook_m} 分鐘\n"
        f"#家常菜 #電鍋料理 #快手料理 #雅寶圖書館"
    )
    pinned = (
        f"完整食材比例表、火候時間軸與失敗救援都在這裡 👉 {url}\n"
        f"看更多家常與電鍋食譜 👉 https://library.ahpal.com/recipes/index.html"
    )

    return (
        f"# {slug.upper()}：{dish} — AI 影片製作與導流包\n\n"
        f"- 專屬食譜網址：{url}\n"
        f"- 食譜總覽網址：https://library.ahpal.com/recipes/index.html\n\n"
        f"## 一、30～40 秒 Shorts 旁白腳本\n\n{narration}\n\n"
        f"## 二、4 鏡 AI 分鏡畫面提示詞\n\n{prompts}\n\n"
        f"## 三、YouTube 發布文案與導流模板\n\n"
        f"**標題：** `{yt_title}`\n\n"
        f"**資訊欄（第一行固定放本道菜網址）：**\n```text\n{yt_desc}\n```\n\n"
        f"**置頂留言：**\n```text\n{pinned}\n```\n"
    )

def main() -> None:
    json_path = LIB_ROOT / "data" / "recipes" / "home_cooking.json"
    out_dir = LIB_ROOT / "站長專用" / "video_prompts"
    out_dir.mkdir(parents=True, exist_ok=True)
    book = json.loads(json_path.read_text(encoding="utf-8"))
    recipes = book.get("recipes", [])
    idx_lines = [
        "# 《家常快手與電鍋料理實戰》12 道 AI 影片製作與導流總表\n\n",
        "| 編號 | 料理名稱 | 腳本檔名 | 專屬導流網址 |\n| :--- | :--- | :--- | :--- |\n",
    ]
    for rec in recipes:
        slug = rec["slug"]
        fname = f"{slug}-video-pack.md"
        (out_dir / fname).write_text(_build_md(rec), encoding="utf-8")
        idx_lines.append(f"| `{slug}` | {rec['dish_name']} | `{fname}` | {rec['canonical_path']} |\n")
        print(f"[EXPORT OK] {fname}")
    (out_dir / "00-index.md").write_text("".join(idx_lines), encoding="utf-8")
    print(f"[EXPORT IDX OK] 共 {len(recipes)} 份影片製作包")

if __name__ == "__main__":
    main()
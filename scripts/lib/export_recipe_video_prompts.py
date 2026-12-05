# -*- coding: utf-8 -*-
import argparse
import json
import re
from pathlib import Path

LIB_ROOT = Path(r"C:\Users\User\ahpal-library")
INDEX_URL = "https://library.ahpal.com/recipes/index.html"


def _smart_short(text: str, max_len: int = 12) -> str:
    cleaned = re.sub(r"\s+", "", text or "")
    cleaned = cleaned.replace("。", "").replace("！", "").replace("？", "")
    if len(cleaned) <= max_len:
        return cleaned
    for sep in ("，", "、", "；", "：", "（"):
        idx = cleaned[: max_len + 1].rfind(sep)
        if idx >= 4:
            return cleaned[:idx]
    return cleaned[:max_len]


def _build_12s_prompt(rec: dict) -> str:
    dish = rec["dish_name"]
    appliance = rec["appliance"]
    steps = rec.get("steps", [])
    tips = rec.get("pro_tips", [])

    l1 = _smart_short(steps[0] if len(steps) > 0 else f"備齊{dish}食材")
    l2 = _smart_short(steps[1] if len(steps) > 1 else f"使用{appliance}加熱烹調")
    l3 = _smart_short(tips[0] if tips else (steps[-1] if steps else "掌握火候拌勻入味"))

    short_dish = _smart_short(dish, max_len=6)
    l4 = f"{short_dish}上桌看雅寶圖書館"
    if len(l4) > 14:
        l4 = f"{short_dish}上桌看雅寶"

    return (
        f"請直接生成 1 支 12 秒、9:16 直式（1080×1920）美食短影音：{dish}。\n"
        f"【已確認規格，請直接開始生成，不要思考或反問】\n"
        f"- 總長 12 秒，4 個鏡頭，每鏡 3 秒。\n"
        f"- 語音方向：親切台灣國語旁白，語速中等、節奏明快，搭配輕快家常背景音與{appliance}烹調聲響。\n"
        f"- 右上角放小小「雅寶圖書館」。\n"
        f"- 中下方壓繁體中文字幕（無簡體字、無亂碼），旁白與字幕同步：\n"
        f"  0~3秒：{l1}（旁白：{l1}。）\n"
        f"  3~6秒：{l2}（旁白：{l2}。）\n"
        f"  6~9秒：{l3}（旁白：{l3}。）\n"
        f"  9~12秒：{l4}（旁白：{l4}。）"
    )


def _build_md(rec: dict, total_count: int) -> str:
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
        f"【{total_count} 道家常與電鍋料理總覽】\n{INDEX_URL}\n\n"
        f"{summary}\n"
        f"器具：{appliance}｜份量：{servings}｜耗時：備料約 {prep_m} 分鐘／烹調約 {cook_m} 分鐘\n"
        f"#家常菜 #電鍋料理 #快手料理 #雅寶圖書館"
    )
    pinned = (
        f"完整食材比例表、火候時間軸與失敗救援都在這裡 👉 {url}\n"
        f"看更多家常與電鍋食譜 👉 {INDEX_URL}"
    )
    prompt_12s = _build_12s_prompt(rec)

    return (
        f"# {slug.upper()}：{dish} — AI 影片製作與導流包\n\n"
        f"- 專屬食譜網址：{url}\n"
        f"- 食譜總覽網址：{INDEX_URL}\n\n"
        f"## 一、30～40 秒 Shorts 旁白腳本\n\n{narration}\n\n"
        f"## 二、4 鏡 AI 分鏡畫面提示詞\n\n{prompts}\n\n"
        f"## 三、YouTube 發布文案與導流模板\n\n"
        f"**標題：** `{yt_title}`\n\n"
        f"**資訊欄（第一行固定放本道菜網址）：**\n```text\n{yt_desc}\n```\n\n"
        f"**置頂留言：**\n```text\n{pinned}\n```\n\n"
        f"## 四、12 秒精簡生片指令（純指令，不含 YouTube 文案）\n\n```text\n{prompt_12s}\n```\n"
    )


def _extract_num(slug: str) -> int:
    m = re.search(r"(\d+)", slug or "")
    return int(m.group(1)) if m else 9999


def main() -> None:
    parser = argparse.ArgumentParser(description="匯出食譜 AI 影片製作包與 12 秒精簡生片指令")
    parser.add_argument("--start", type=int, default=1, help="起始編號（例如 13）")
    parser.add_argument("--end", type=int, default=9999, help="結束編號（例如 20）")
    args = parser.parse_args()

    json_path = LIB_ROOT / "data" / "recipes" / "home_cooking.json"
    out_dir = LIB_ROOT / "站長專用" / "video_prompts"
    out_dir.mkdir(parents=True, exist_ok=True)

    book = json.loads(json_path.read_text(encoding="utf-8"))
    all_recipes = book.get("recipes", [])
    total_count = len(all_recipes)

    selected = [
        r for r in all_recipes
        if args.start <= _extract_num(r.get("slug", "")) <= args.end
    ]

    idx_lines = [
        f"# 《家常快手與電鍋料理實戰》{total_count} 道 AI 影片製作與導流總表\n\n",
        "| 編號 | 料理名稱 | 腳本檔名 | 專屬導流網址 |\n| :--- | :--- | :--- | :--- |\n",
    ]
    for rec in all_recipes:
        slug = rec["slug"]
        fname = f"{slug}-video-pack.md"
        idx_lines.append(f"| `{slug}` | {rec['dish_name']} | `{fname}` | {rec['canonical_path']} |\n")

    for rec in selected:
        slug = rec["slug"]
        fname = f"{slug}-video-pack.md"
        (out_dir / fname).write_text(_build_md(rec, total_count), encoding="utf-8")
        print(f"[EXPORT OK] {fname}")

    (out_dir / "00-index.md").write_text("".join(idx_lines), encoding="utf-8")
    print(f"[EXPORT IDX OK] 總計 {total_count} 道，本次匯出 {len(selected)} 份（編號 {args.start}～{args.end}）")


if __name__ == "__main__":
    main()
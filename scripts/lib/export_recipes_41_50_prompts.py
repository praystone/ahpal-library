# -*- coding: utf-8 -*-
"""export_recipes_41_50_prompts.py
讀取 data/recipes/recipes_41_50.json
產出 站長專用/recipe-video_prompts/recipe-41-video-pack.md ~ recipe-50-video-pack.md
+ 00-recipes-41-50-index.md
用法： python -X utf8 export_recipes_41_50_prompts.py
"""
import json
from pathlib import Path

ROOT = Path(r"C:\Users\User\ahpal-library")
JSON_PATH = ROOT / "data" / "recipes" / "recipes_41_50.json"
OUT_DIR = ROOT / "站長專用" / "recipe-video_prompts"
INDEX_URL = "https://library.ahpal.com/recipes/index.html"

SHOT_LABELS = [
    "備料特寫 · 3~5 秒",
    "烹調動態 · 6~8 秒",
    "防雷關鍵動作 · 5~7 秒",
    "成品上桌 · 4~6 秒",
]


def build_shots_block(shots):
    lines = []
    for i, shot in enumerate(shots):
        lbl = SHOT_LABELS[i] if i < len(SHOT_LABELS) else "分鏡"
        lines.append(f"{i + 1}. **鏡頭{i + 1}（{lbl}）**：")
        lines.append(f"`{shot}`")
        lines.append("")
    return "\n".join(lines).rstrip()


def build_12s_lines(shorts):
    parts = []
    for s in shorts:
        parts.append(f"  {s['slot']}：{s['caption']}（旁白：{s['voice']}）")
    return "\n".join(parts)


def build_embed(video):
    vid = (video.get("video_id") or "").strip()
    if not vid:
        return ""
    return (
        "\n\n### 12秒精華預覽\n"
        '<div class="video-container">\n'
        f'  <iframe src="https://www.youtube.com/embed/{vid}" frameborder="0" '
        'allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" '
        "allowfullscreen></iframe>\n"
        "</div>\n"
    )


def build_md(item):
    guide_url = f"https://library.ahpal.com/recipes/{item['slug']}.html"
    steps_text = "\n\n".join(item["steps"])
    shots_block = build_shots_block(item["shots"])
    lines_12s = build_12s_lines(item["shorts_12s"])
    embed = build_embed(item.get("video", {}))

    md = []
    md.append(f"# {item['id']}：{item['title']} — AI 影片製作與導流包\n")
    md.append(f"- 專屬食譜網址：{guide_url}")
    md.append(f"- 食譜總覽網址：{INDEX_URL}\n")
    md.append("## 一、30~40 秒 Shorts 旁白腳本\n")
    md.append("【00:00-00:05 痛點開場】")
    md.append(f"{item['hook']}\n")
    md.append("【00:05-00:22 核心步驟】")
    md.append(f"{steps_text}\n")
    md.append("【00:22-00:32 防雷秘訣】")
    md.append(f"重點提醒：{item['pitfall']}\n")
    md.append("【00:32-00:40 導流收尾】")
    md.append(f"{item['cta']}\n")
    md.append("## 二、4 鏡 AI 分鏡畫面提示詞\n")
    md.append(f"{shots_block}\n")
    md.append("## 三、YouTube 發布文案與導流模板\n")
    md.append(f"**標題：** `{item['yt_title']}`\n")
    md.append("**資訊欄（第一行固定放本道菜網址）：**")
    md.append("```text")
    md.append("【完整圖文食譜＋精準克數比例】")
    md.append(f"{guide_url}")
    md.append("")
    md.append("【家常與電鍋料理總覽】")
    md.append(f"{INDEX_URL}")
    md.append("")
    md.append(f"{item['yt_summary']}")
    md.append(f"器具：{item['appliance']}｜份量：{item['servings']}｜耗時：備料{item['prep_time']}／烹調{item['cook_time']}")
    md.append(f"{item['yt_tags']}")
    md.append("```\n")
    md.append("**置頂留言：**")
    md.append("```text")
    md.append(f"完整食材比例表、火候時間軸與失敗救援都在這裡 → {guide_url}")
    md.append(f"看更多家常與電鍋食譜 → {INDEX_URL}")
    md.append("```\n")
    md.append("## 四、12 秒精簡生片指令（4 鏡 × 3 秒 · 無英文提示詞）\n")
    md.append("```text")
    md.append(f"請直接生成 1 支 12 秒、9:16 直式（1080×1920）美食短影音：{item['title']}。")
    md.append("【已確認規格，請直接開始生成，不要思考或反問】")
    md.append("- 總長 12 秒，共 4 個鏡頭，每鏡 3 秒，畫面保持乾淨寫實，不要在畫面中自行生成任何文字、招牌、浮水印或直書字元。")
    md.append("- 鏡頭前景保持清爽，不要讓大型食材盆長時間擋住鏡頭；料理順序與食材變化需清楚可見。")
    md.append("- 語音方向：自然親切的標準國語旁白，語速中等、節奏明快，搭配輕快家常背景音與烹調聲響。")
    md.append("- 右上角放小小「雅寶圖書館」。")
    md.append("- 中下方壓繁體中文字幕（嚴格使用繁體中文、字形正確無簡體無錯字），旁白與字幕同步：")
    md.append(lines_12s)
    md.append("```")
    md.append(embed)
    return "\n".join(md)


def main():
    if not JSON_PATH.exists():
        print(f"[中止] 找不到 JSON：{JSON_PATH}")
        return
    items = json.loads(JSON_PATH.read_text(encoding="utf-8-sig"))
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    idx_lines = ["# RECIPE-41～RECIPE-50 影片製作包索引\n\n"]
    ok = 0
    for item in items:
        out_file = OUT_DIR / f"{item['slug']}-video-pack.md"
        out_file.write_text(build_md(item), encoding="utf-8")
        size = out_file.stat().st_size
        if size < 500:
            print(f"[警告] {out_file.name} 只有 {size} bytes")
        else:
            print(f"[OK] {out_file.name}（{size} bytes）")
            ok += 1
        idx_lines.append(
            f"- **{item['id']}**｜{item['title']}（{item['appliance']}，{item['servings']}）→ `{item['slug']}-video-pack.md`\n"
        )
    idx_path = OUT_DIR / "00-recipes-41-50-index.md"
    idx_path.write_text("".join(idx_lines), encoding="utf-8")
    print(f"\n[EXPORT IDX OK] 總計 {len(items)} 篇，成功產出 {ok} 份，索引：{idx_path.name}")


if __name__ == "__main__":
    main()

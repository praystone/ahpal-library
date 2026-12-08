# -*- coding: utf-8 -*-
import argparse
import json
import re
from pathlib import Path

LIB_ROOT = Path(r"C:\Users\User\ahpal-library")
INDEX_URL = "https://library.ahpal.com/shopping/index.html"


def _build_12s_prompt(item: dict) -> str:
    title = item["title"]
    shorts = item.get("shorts_12s", [])

    lines = []
    for s in shorts:
        lines.append(f"  {s['slot']}：{s['caption']}（旁白：{s['voice']}）")
    lines_text = "\n".join(lines)

    return (
        f"請直接生成 1 支 12 秒、9:16 直式（1080×1920）消費指南短影音：{title}。\n"
        f"【已確認規格，請直接開始生成，不要思考或反問】\n"
        f"- 總長 12 秒，4 個鏡頭，每鏡 3 秒。\n"
        f"- 語音方向：自然親切的標準國語旁白，語速中等、節奏明快，搭配輕快乾淨背景音。\n"
        f"- 右上角放小小「雅寶圖書館」。\n"
        f"- 中下方壓繁體中文字幕（嚴格使用繁體中文、字形正確無簡體無錯字），旁白與字幕同步：\n"
        f"{lines_text}"
    )


def _build_md(item: dict, total_count: int) -> str:
    slug = item["slug"]
    title = item["title"]
    url = item["guide_url"]
    hook = item["hook"]
    steps = item.get("steps", [])
    pitfall = item["pitfall"]
    cta = item["cta"]
    shots = item.get("shots", [])
    yt_title = item["yt_title"]
    yt_summary = item["yt_summary"]
    yt_tags = item["yt_tags"]

    steps_text = "\n".join(steps)

    shot_labels = ["痛點特寫", "核對動作", "明細確認", "重點收尾"]
    shots_block = ""
    for i, shot in enumerate(shots):
        lbl = shot_labels[i] if i < len(shot_labels) else "分鏡"
        start, end = i * 3, i * 3 + 3
        shots_block += (
            f"{i+1}. **鏡頭{i+1}（{lbl} · {start}～{end} 秒）**：\n"
            f"`{shot}`\n\n"
        )

    yt_desc = (
        f"【完整購物指南與重點】\n{url}\n\n"
        f"【購物消費指南總覽】\n{INDEX_URL}\n\n"
        f"{yt_summary}\n"
        f"主題：{title}｜分類：消費指南與實務避坑\n"
        f"{yt_tags}"
    )
    pinned = (
        f"{title}完整重點都在這裡 👉 {url}\n"
        f"看更多購物比價與避坑指南 👉 {INDEX_URL}"
    )
    prompt_12s = _build_12s_prompt(item)

    return (
        f"# {item['id']}：{title} — AI 影片製作與導流包\n\n"
        f"- 專屬指南網址：{url}\n"
        f"- 購物總覽網址：{INDEX_URL}\n\n"
        f"## 一、30～40 秒 Shorts 旁白腳本\n\n"
        f"【00:00-00:05 痛點開場】\n{hook}\n\n"
        f"【00:05-00:22 核心步驟】\n{steps_text}\n\n"
        f"【00:22-00:32 防雷秘訣】\n重點提醒：{pitfall}\n\n"
        f"【00:32-00:40 導流收尾】\n{cta}\n\n"
        f"## 二、4 鏡 AI 分鏡畫面提示詞\n\n{shots_block.rstrip()}\n\n"
        f"## 三、YouTube 發布文案與導流模板\n\n"
        f"**標題：** `{yt_title}`\n\n"
        f"**資訊欄（第一行固定放本篇網址）：**\n```text\n{yt_desc}\n```\n\n"
        f"**置頂留言：**\n```text\n{pinned}\n```\n\n"
        f"## 四、12 秒精簡生片指令（4 鏡 × 3 秒 · 無英文提示詞）\n\n```text\n{prompt_12s}\n```\n"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="匯出 shopping AI 影片製作包與 12 秒精簡生片指令")
    parser.add_argument("--start", type=int, default=1, help="起始編號（例如 1）")
    parser.add_argument("--end", type=int, default=9999, help="結束編號（例如 6）")
    args = parser.parse_args()

    json_path = LIB_ROOT / "data" / "shopping" / "shopping_guides.json"
    out_dir = LIB_ROOT / "站長專用" / "shopping-video_prompts"
    out_dir.mkdir(parents=True, exist_ok=True)

    raw = json.loads(json_path.read_text(encoding="utf-8-sig"))
    all_items = raw if isinstance(raw, list) else raw.get("guides", [])
    total_count = len(all_items)

    def _num(item):
        m = re.search(r"(\d+)", str(item.get("id", "")))
        return int(m.group(1)) if m else 9999

    selected = [it for it in all_items if args.start <= _num(it) <= args.end]

    idx_lines = [
        f"# 《生活採買與避坑》{total_count} 篇 AI 影片製作與導流總表\n\n",
        "| 編號 | 主題 | 腳本檔名 | 專屬導流網址 |\n| :--- | :--- | :--- | :--- |\n",
    ]
    for it in all_items:
        slug = it["slug"]
        fname = f"shopping-{slug}-video-pack.md"
        idx_lines.append(f"| `{it['id']}` | {it['title']} | `{fname}` | {it['guide_url']} |\n")

    for it in selected:
        slug = it["slug"]
        fname = f"shopping-{slug}-video-pack.md"
        (out_dir / fname).write_text(_build_md(it, total_count), encoding="utf-8")
        print(f"[EXPORT OK] {fname}")

    (out_dir / "00-shopping-index.md").write_text("".join(idx_lines), encoding="utf-8")
    print(f"[EXPORT IDX OK] 總計 {total_count} 篇，本次匯出 {len(selected)} 份（編號 {args.start}～{args.end}）")


if __name__ == "__main__":
    main()
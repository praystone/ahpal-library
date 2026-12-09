# -*- coding: utf-8 -*-
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

ROOT = Path(r"C:\Users\User\ahpal-library")
JSON_PATH = ROOT / "data" / "recipes" / "home_cooking.json"
VALIDATE_PY = ROOT / "src" / "validate_recipes_json.py"
BACKUP_BASE = Path(r"C:\Users\User\ahpal-library-backup\hub")


def atomic_write_utf8(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="\n",
            dir=str(path.parent),
            prefix=f".{path.name}.",
            suffix=".tmp",
            delete=False,
        ) as tf:
            tmp_path = Path(tf.name)
            tf.write(text)
            tf.flush()
            os.fsync(tf.fileno())
        os.replace(str(tmp_path), str(path))
        tmp_path = None
    finally:
        if tmp_path is not None and tmp_path.exists():
            try:
                tmp_path.unlink()
            except Exception:
                pass


def parse_minutes(val, default: int) -> int:
    if isinstance(val, int) and not isinstance(val, bool):
        return max(1, val)
    if isinstance(val, str):
        m = re.search(r"(\d+)", val)
        if m:
            return max(1, int(m.group(1)))
    return default


def normalize_ingredients(raw_ing, title: str) -> list[dict]:
    items: list[dict] = []
    if isinstance(raw_ing, list):
        for entry in raw_ing:
            if isinstance(entry, dict):
                item_name = str(entry.get("item") or entry.get("name") or "").strip()
                if not item_name:
                    continue
                amount = str(entry.get("amount") or "").strip() or "適量"
                note = str(entry.get("note") or "").strip() or "依個人口味調整"
                items.append({"item": item_name, "amount": amount, "note": note})
            elif isinstance(entry, str) and entry.strip():
                for part in re.split(r"[、,，]", entry):
                    p = part.strip()
                    if p:
                        items.append({"item": p, "amount": "適量", "note": "依個人口味調整"})
    elif isinstance(raw_ing, str) and raw_ing.strip():
        for part in re.split(r"[、,，]", raw_ing):
            p = part.strip()
            if p:
                items.append({"item": p, "amount": "適量", "note": "依個人口味調整"})

    fallback_extras = [
        {"item": "食用油", "amount": "1 大匙", "note": "烹調用"},
        {"item": "鹽巴", "amount": "少許", "note": "起鍋前依鹹淡調整"},
        {"item": "清水", "amount": "適量", "note": "視食材與鍋具調整"},
        {"item": "蔥花或蒜末", "amount": "少許", "note": "提香用"},
    ]
    seen = {x["item"] for x in items}
    for extra in fallback_extras:
        if len(items) >= 4:
            break
        if extra["item"] not in seen:
            items.append(extra)
            seen.add(extra["item"])
    return items


def normalize_steps(raw_steps, title: str) -> list[str]:
    steps: list[str] = []
    if isinstance(raw_steps, list):
        for s in raw_steps:
            if isinstance(s, str) and s.strip():
                steps.append(s.strip())
            elif isinstance(s, dict):
                txt = str(s.get("text") or s.get("desc") or s.get("step") or "").strip()
                if txt:
                    steps.append(txt)
    if not steps:
        steps = [
            f"備齊 {title} 所需食材並清洗切妥。",
            "熱鍋或備妥電鍋，依序放入食材烹調至熟透。",
            "最後調味並確認熟度後即可起鍋盛盤。",
        ]
    return steps


def normalize_tips(raw_tips, steps: list[str], title: str) -> list[str]:
    tips: list[str] = []
    if isinstance(raw_tips, list):
        for t in raw_tips:
            if isinstance(t, str) and t.strip():
                tips.append(t.strip())
    elif isinstance(raw_tips, str) and raw_tips.strip():
        tips.append(raw_tips.strip())

    candidates = [
        f"{title} 建議食材切塊或切段大小一致，受熱會更均勻。",
        steps[-1] if steps else "起鍋前試味再微調鹹淡，避免一次下太重。",
        "烹調時間可依自家爐具火力或電鍋外鍋水量彈性微調。",
    ]
    for c in candidates:
        if len(tips) >= 2:
            break
        if c not in tips:
            tips.append(c)
    return tips


def main() -> int:
    if not JSON_PATH.exists():
        print(f"[錯誤] 找不到 {JSON_PATH}")
        return 1

    raw_text = JSON_PATH.read_text(encoding="utf-8-sig")
    book = json.loads(raw_text)
    if isinstance(book, list):
        book = {"series_title": "家常與電鍋食譜", "recipes": book}
    recipes = book.get("recipes")
    if not isinstance(recipes, list):
        print("[錯誤] home_cooking.json 缺少 recipes 陣列")
        return 1

    day_dir = BACKUP_BASE / datetime.now().strftime("%Y%m%d")
    day_dir.mkdir(parents=True, exist_ok=True)
    bak_path = day_dir / f"home_cooking.json.bak_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    shutil.copy2(JSON_PATH, bak_path)
    print(f"[備份] {bak_path}")

    total = len(recipes)
    for idx, r in enumerate(recipes, start=1):
        if not isinstance(r, dict):
            continue
        slug = str(r.get("slug") or f"recipe-{idx:02d}").strip()
        dish_name = str(
            r.get("dish_name") or r.get("title") or r.get("name") or slug
        ).strip()
        appliance = str(r.get("appliance") or "家常鍋具").strip()
        category = str(r.get("category") or "").strip()
        if not category:
            category = "電鍋料理" if "電鍋" in appliance else "家常快手"

        prep_minutes = parse_minutes(r.get("prep_minutes", r.get("prep_time")), 10)
        cook_minutes = parse_minutes(r.get("cook_minutes", r.get("cook_time")), 15)
        canonical_path = f"https://library.ahpal.com/recipes/{slug}.html"

        summary = str(
            r.get("summary") or r.get("hook") or r.get("yt_summary") or r.get("description") or ""
        ).strip()
        if not summary:
            summary = f"{dish_name} 的家常實作做法，步驟清楚好上手。"

        ingredients = normalize_ingredients(r.get("ingredients"), dish_name)
        steps = normalize_steps(r.get("steps"), dish_name)
        pro_tips = normalize_tips(r.get("pro_tips") or r.get("pitfall"), steps, dish_name)

        raw_cta = r.get("tool_cta")
        if isinstance(raw_cta, dict) and raw_cta.get("label") and raw_cta.get("url"):
            tool_cta = {
                "label": str(raw_cta["label"]).strip(),
                "url": str(raw_cta["url"]).strip(),
            }
        else:
            label = str(r.get("cta") or "前往雅寶工具箱換算比例").strip()
            tool_cta = {"label": label, "url": "https://tools.ahpal.com/"}

        yt_raw = r.get("youtube_id")
        if not yt_raw and isinstance(r.get("video"), dict):
            yt_raw = r["video"].get("video_id")
        youtube_id = str(yt_raw or "").strip()

        video_subtitle = str(r.get("video_subtitle") or "").strip()

        r["slug"] = slug
        r["title"] = str(r.get("title") or dish_name).strip()
        r["dish_name"] = dish_name
        r["category"] = category
        r["appliance"] = appliance
        r["servings"] = str(r.get("servings") or "2～3 人份").strip()
        r["prep_minutes"] = prep_minutes
        r["cook_minutes"] = cook_minutes
        r["canonical_path"] = canonical_path
        r["summary"] = summary
        r["ingredients"] = ingredients
        r["steps"] = steps
        r["pro_tips"] = pro_tips
        r["tool_cta"] = tool_cta
        r["youtube_id"] = youtube_id
        r["video_subtitle"] = video_subtitle
        r["prev_recipe"] = None
        r["next_recipe"] = None

    for i, r in enumerate(recipes):
        if not isinstance(r, dict):
            continue
        if i > 0 and isinstance(recipes[i - 1], dict):
            prev_r = recipes[i - 1]
            r["prev_recipe"] = {
                "title": prev_r["dish_name"],
                "url": prev_r["canonical_path"],
            }
        if i < total - 1 and isinstance(recipes[i + 1], dict):
            next_r = recipes[i + 1]
            r["next_recipe"] = {
                "title": next_r["dish_name"],
                "url": next_r["canonical_path"],
            }

    atomic_write_utf8(JSON_PATH, json.dumps(book, ensure_ascii=False, indent=2) + "\n")
    print(f"[完成] 已正規化 {total} 道食譜並寫入 {JSON_PATH}")

    if VALIDATE_PY.exists():
        res = subprocess.run([sys.executable, "-X", "utf8", str(VALIDATE_PY)], cwd=str(ROOT))
        return res.returncode
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
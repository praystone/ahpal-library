# -*- coding: utf-8 -*-
import json
import re
import sys
from pathlib import Path

FORBIDDEN_RE = re.compile(r"(用户想要|结构：|思考过程|字数规划|顺着|从来|平日里)")
YT_ID_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")
REQUIRED_KEYS = {
    "slug", "dish_name", "category", "appliance", "servings",
    "prep_minutes", "cook_minutes", "canonical_path", "summary",
    "ingredients", "steps", "pro_tips", "tool_cta", "prev_recipe", "next_recipe"
}

def validate_recipes(json_path: Path = Path(r"C:\Users\User\ahpal-library\data\recipes\home_cooking.json")) -> None:
    if not json_path.exists():
        raise FileNotFoundError(f"找不到食譜 JSON：{json_path}")
    raw_text = json_path.read_text(encoding="utf-8")
    if FORBIDDEN_RE.search(raw_text):
        raise ValueError("JSON 內偵測到簡體字或模型規劃殘留字詞！")
    data = json.loads(raw_text)
    recipes = data.get("recipes")
    if not isinstance(recipes, list) or not recipes:
        raise ValueError("recipes 必須是非空陣列")
    seen_slugs = set()
    for idx, rec in enumerate(recipes, start=1):
        missing = REQUIRED_KEYS - set(rec.keys())
        if missing:
            raise ValueError(f"第 {idx} 筆缺少必要欄位：{sorted(missing)}")
        expected_slug = f"recipe-{idx:02d}"
        if rec["slug"] != expected_slug:
            raise ValueError(f"第 {idx} 筆 slug 應為 {expected_slug}，實際為 {rec['slug']}")
        if rec["slug"] in seen_slugs:
            raise ValueError(f"重複的 slug：{rec['slug']}")
        seen_slugs.add(rec["slug"])
        expected_url = f"https://library.ahpal.com/recipes/{expected_slug}.html"
        if rec["canonical_path"] != expected_url:
            raise ValueError(f"{expected_slug} canonical_path 錯誤：{rec['canonical_path']}")
        if not isinstance(rec["prep_minutes"], int) or not isinstance(rec["cook_minutes"], int):
            raise ValueError(f"{expected_slug} 時間欄位必須為整數")
        yt_id = rec.get("youtube_id")
        if yt_id is not None and str(yt_id).strip() != "":
            yt_str = str(yt_id).strip()
            if not YT_ID_RE.match(yt_str):
                raise ValueError(f"{expected_slug} youtube_id 必須為 11 碼合法字元，實際為：{yt_str}")
        if len(rec["ingredients"]) < 4:
            raise ValueError(f"{expected_slug} 食材項目過少（至少 4 項）")
        for ing in rec["ingredients"]:
            if not all(k in ing and str(ing[k]).strip() for k in ("item", "amount", "note")):
                raise ValueError(f"{expected_slug} 食材欄位不完整：{ing}")
        if len(rec["steps"]) < 3:
            raise ValueError(f"{expected_slug} 烹調步驟過少（至少 3 步）")
        if len(rec["pro_tips"]) < 2:
            raise ValueError(f"{expected_slug} 關鍵秘訣過少（至少 2 條）")
        if idx == 1 and rec["prev_recipe"] is not None:
            raise ValueError("recipe-01 的 prev_recipe 必須為 None")
        if idx > 1:
            prev_expected = f"https://library.ahpal.com/recipes/recipe-{idx-1:02d}.html"
            if not rec["prev_recipe"] or rec["prev_recipe"].get("url") != prev_expected:
                raise ValueError(f"{expected_slug} prev_recipe 連結未指向 {prev_expected}")
        if idx == len(recipes) and rec["next_recipe"] is not None:
            raise ValueError(f"{expected_slug}（最後一筆）的 next_recipe 必須為 None")
        if idx < len(recipes):
            next_expected = f"https://library.ahpal.com/recipes/recipe-{idx+1:02d}.html"
            if not rec["next_recipe"] or rec["next_recipe"].get("url") != next_expected:
                raise ValueError(f"{expected_slug} next_recipe 連結未指向 {next_expected}")
    print(f"[GATE PASS] 共 {len(recipes)} 道食譜通過檢查（youtube_id 選填，嚴格 11 碼）")

if __name__ == "__main__":
    try:
        validate_recipes()
    except Exception as exc:
        print(f"[GATE FAIL] {exc}", file=sys.stderr)
        sys.exit(1)
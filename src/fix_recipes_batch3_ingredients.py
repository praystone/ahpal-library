# -*- coding: utf-8 -*-
"""把 batch3 的 ingredients 字串轉成舊格式的物件陣列，並修 recipe-12/13 的 prev/next。"""
import json, re
from pathlib import Path

DATA_FILE = Path(r"C:\Users\User\ahpal-library\data\recipes\home_cooking.json")
data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
items = data["recipes"]
by_slug = {r["slug"]: r for r in items}

# 1. 收集舊格式 ingredient 物件的鍵（item / amount / note）
old_keys = set()
for r in items[:12]:
    for ing in r.get("ingredients", []):
        if isinstance(ing, dict):
            old_keys.update(ing.keys())

def str_to_obj(s):
    m = re.match(r"^(.+?)\s+(\d.*)$", s.strip())
    if m:
        obj = {"item": m.group(1).strip(), "amount": m.group(2).strip()}
    else:
        obj = {"item": s.strip(), "amount": ""}
    for k in old_keys:
        obj.setdefault(k, "")
    return obj

fixed = 0
for r in items:
    if r["slug"] in [f"recipe-{n:02d}" for n in range(13, 21)]:
        ings = r.get("ingredients", [])
        if ings and isinstance(ings[0], str):
            r["ingredients"] = [str_to_obj(x) for x in ings]
            fixed += 1

# 2. 判斷 prev_recipe / next_recipe 是 dict 還是 str，照原格式接通 12 -> 13 -> ... -> 20
sample_next = items[0].get("next_recipe")
is_dict_nav = isinstance(sample_next, dict)

for i, r in enumerate(items):
    slug = r["slug"]
    n = i + 1
    prev_slug = f"recipe-{n-1:02d}" if n > 1 else None
    next_slug = f"recipe-{n+1:02d}" if n < len(items) else None

    if is_dict_nav:
        if prev_slug and prev_slug in by_slug:
            p_item = by_slug[prev_slug]
            r["prev_recipe"] = {
                "title": p_item.get("dish_name", prev_slug),
                "url": f"https://library.ahpal.com/recipes/{prev_slug}.html",
            }
        elif n == 1:
            r["prev_recipe"] = None

        if next_slug and next_slug in by_slug:
            n_item = by_slug[next_slug]
            r["next_recipe"] = {
                "title": n_item.get("dish_name", next_slug),
                "url": f"https://library.ahpal.com/recipes/{next_slug}.html",
            }
        elif n == len(items):
            r["next_recipe"] = None

DATA_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"[FIX] 轉換 ingredients {fixed} 篇，已接通 recipe-01~{len(items):02d} 前後篇導航")

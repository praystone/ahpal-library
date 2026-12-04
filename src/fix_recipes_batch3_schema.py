# -*- coding: utf-8 -*-
"""把 batch3 新寫入的 recipe-13~20 轉成 build_recipes.py 要的舊格式。"""
import json
from pathlib import Path

DATA_FILE = Path(r"C:\Users\User\ahpal-library\data\recipes\home_cooking.json")
data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
items = data["recipes"]

# 以舊的第 1 篇當模板，補預設值
template = items[0]

def fix_one(r, idx):
    # idx = 13..20
    n = int(r.get("no", idx))
    dish = r.get("dish_name", "")
    # slug / canonical_path：照舊規則 recipe-XX
    r["slug"] = f"recipe-{n:02d}"
    r["canonical_path"] = f"https://library.ahpal.com/recipes/recipe-{n:02d}.html"
    # 舊格式沒有 id / no / title / author / date，刪掉
    for k in ["id", "no", "title", "author", "date"]:
        r.pop(k, None)
    # category / appliance：舊的 12 篇都有，先用最保守的通用值，不要亂猜器具
    r.setdefault("category", "家常菜")
    r.setdefault("appliance", "瓦斯爐 / 平底鍋")
    # summary：用第一個步驟當摘要，build 才不會空
    if not r.get("summary"):
        steps = r.get("steps") or [""]
        r["summary"] = steps[0][:80] if steps else dish
    # tips -> pro_tips：舊格式是 list
    if "tips" in r:
        t = r.pop("tips")
        r["pro_tips"] = [t] if isinstance(t, str) else t
    r.setdefault("pro_tips", [])
    # tool_cta / prev / next / youtube_id：照舊格式補齊
    r.setdefault("tool_cta", template.get("tool_cta", ""))
    r["prev_recipe"] = f"recipe-{n-1:02d}" if n > 1 else ""
    r["next_recipe"] = f"recipe-{n+1:02d}" if n < 20 else ""
    r.setdefault("youtube_id", "")
    # 欄位順序照舊格式排好，方便以後 diff
    order = ["slug","dish_name","category","appliance","servings",
             "prep_minutes","cook_minutes","canonical_path","summary",
             "ingredients","steps","pro_tips","tool_cta",
             "prev_recipe","next_recipe","youtube_id"]
    return {k: r.get(k, "") for k in order}

fixed = 0
for i, r in enumerate(items):
    # 只有新 8 篇有 id 欄位，舊 12 篇沒有，就靠這個認
    if "id" in r:
        items[i] = fix_one(r, 13 + fixed)
        fixed += 1

# 去重：萬一已經跑兩次 seed，靠 slug 去重
seen = set()
deduped = []
for r in items:
    s = r.get("slug", "")
    if s not in seen:
        seen.add(s)
        deduped.append(r)
data["recipes"] = deduped
DATA_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"[FIX] 修復 {fixed} 篇，去重後總數：{len(deduped)} 篇")

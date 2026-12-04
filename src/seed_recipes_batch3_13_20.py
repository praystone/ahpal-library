# -*- coding: utf-8 -*-
"""
seed_recipes_batch3_13_20.py
批次種子腳本：在既有食譜產線（data/recipes/home_cooking.json + src/build_recipes.py）上，
從第 13 篇補齊到第 20 篇（共 20 篇），供後續 AI 影片補齊與未來維護參考。
"""
import json
from pathlib import Path

ROOT = Path(r"C:\Users\User\ahpal-library")
DATA_FILE = ROOT / "data" / "recipes" / "home_cooking.json"

RECIPES_13_TO_20 = [
    {
        "id": "recipe-13",
        "no": 13,
        "dish_name": "麻油薑泥拌麵線",
        "title": "麻油薑泥拌麵線",
        "author": "praystone  (Paul Kobe)",
        "date": "2026-12-04",
        "prep_minutes": 10,
        "cook_minutes": 8,
        "servings": "1–2 人份",
        "ingredients": ["手工麵線 2 束", "老薑末 2 大匙", "黑麻油 1.5 大匙", "醬油 1 大匙", "米酒 1 茶匙", "蔥花少許"],
        "steps": [
            "老薑切細末；煮一鍋滾水，手工麵線下鍋煮約 1.5–2 分鐘熟透後立刻撈起瀝乾（勿久煮以免糊爛）。",
            "平底鍋轉中小火倒入黑麻油與薑末，慢慢煸出香氣至薑末微乾、不焦苦。",
            "加入醬油與米酒略滾拌勻，關火後倒入麵線快速拌勻，撒上蔥花即可上桌。"
        ],
        "tips": "麵線本身通常帶鹹度，醬油先少放、試味道再調整；黑麻油忌大火久炸以免發苦。"
    },
    {
        "id": "recipe-14",
        "no": 14,
        "dish_name": "番茄炒蛋家常版",
        "title": "番茄炒蛋家常版",
        "author": "praystone  (Paul Kobe)",
        "date": "2026-12-04",
        "prep_minutes": 10,
        "cook_minutes": 10,
        "servings": "2 人份",
        "ingredients": ["牛番茄 2 顆", "雞蛋 3 顆", "番茄醬 1 大匙", "鹽巴適量", "糖 0.5 茶匙", "食用油 1.5 大匙"],
        "steps": [
            "番茄切塊、雞蛋打散加少許鹽與 1 大匙水打勻。",
            "熱鍋下油，倒入蛋液炒至半熟凝固便先盛出備用。",
            "原鍋下番茄塊翻炒出汁，加番茄醬、少許糖與鹽調味後，把炒蛋回鍋拌勻即可。"
        ],
        "tips": "蛋液加少許水炒起來會更嫩；番茄要炒出紅汁再回鍋蛋，湯汁拌飯最下飯。"
    },
    {
        "id": "recipe-15",
        "no": 15,
        "dish_name": "蒜香奶油煎櫛瓜",
        "title": "蒜香奶油煎櫛瓜",
        "author": "praystone  (Paul Kobe)",
        "date": "2026-12-04",
        "prep_minutes": 5,
        "cook_minutes": 8,
        "servings": "2 人份",
        "ingredients": ["櫛瓜 1.5 條", "蒜末 1 大匙", "無鹽奶油 15g", "黑胡椒與鹽適量"],
        "steps": [
            "櫛瓜洗淨切約 0.8 公分厚片。",
            "平底鍋放少許油熱鍋，放入櫛瓜片中火煎至兩面微焦黃、出水變軟。",
            "轉小火放入奶油與蒜末炒香，撒上鹽與黑胡椒拌勻即可起鍋。"
        ],
        "tips": "櫛瓜切厚一點煎起來外微焦、內多汁；奶油最後放才不會燒焦變黑。"
    },
    {
        "id": "recipe-16",
        "no": 16,
        "dish_name": "醬燒杏鮑菇",
        "title": "醬燒杏鮑菇",
        "author": "praystone  (Paul Kobe)",
        "date": "2026-12-04",
        "prep_minutes": 8,
        "cook_minutes": 10,
        "servings": "2 人份",
        "ingredients": ["杏鮑菇 3 條", "蒜片 3 片", "醬油 1 大匙", "醬油膏 0.5 大匙", "米酒 1 大匙", "水 3 大匙", "九層塔或蔥花少許"],
        "steps": [
            "杏鮑菇切滾刀塊或厚片，鍋熱下少許油先煎出香氣與微焦色。",
            "加入蒜片爆香，倒入醬油、醬油膏、米酒與水。",
            "中小火收汁至醬汁濃稠包覆杏鮑菇，起鍋前拌入九層塔或蔥花即可。"
        ],
        "tips": "杏鮑菇先乾煎或少油煎過再醬燒，口感會更接近肉感且不易出水稀釋醬汁。"
    },
    {
        "id": "recipe-17",
        "no": 17,
        "dish_name": "香菇肉燥拌飯",
        "title": "香菇肉燥拌飯",
        "author": "praystone  (Paul Kobe)",
        "date": "2026-12-04",
        "prep_minutes": 15,
        "cook_minutes": 35,
        "servings": "4 人份",
        "ingredients": ["豬絞肉 300g", "乾香菇 5 朵（泡軟切丁）", "紅蔥酥 2 大匙", "醬油 3 大匙", "米酒 2 大匙", "冰糖 1 茶匙", "白胡椒粉少許", "水或香菇水 250ml"],
        "steps": [
            "豬絞肉下鍋炒散逼出油脂，加入香菇丁炒香。",
            "放入紅蔥酥、醬油、米酒、冰糖與白胡椒略炒出醬香。",
            "倒入香菇水蓋過食材，小火燉煮 25–30 分鐘至入味收汁，淋在熱白飯上即可。"
        ],
        "tips": "一次煮一鍋可分裝冷凍，之後要吃直接加熱拌飯、拌麵或搭燙青菜都很方便。"
    },
    {
        "id": "recipe-18",
        "no": 18,
        "dish_name": "蔥花蛋炒飯",
        "title": "蔥花蛋炒飯",
        "author": "praystone  (Paul Kobe)",
        "date": "2026-12-04",
        "prep_minutes": 8,
        "cook_minutes": 8,
        "servings": "1–2 人份",
        "ingredients": ["隔夜白飯或偏乾冷飯 2 碗", "雞蛋 2 顆", "蔥花 2 大匙", "醬油 1 茶匙", "鹽巴與白胡椒適量", "食用油 1.5 大匙"],
        "steps": [
            "冷飯先用手或飯匙撥鬆；雞蛋打散備用。",
            "熱鍋下油，倒入蛋液略凝固時立刻倒入白飯快速翻炒散開，讓米粒均勻沾附蛋液。",
            "加鹽、白胡椒與沿鍋邊淋入少許醬油炒勻，最後下蔥花翻炒幾下即起鍋。"
        ],
        "tips": "飯不能太濕軟，醬油只要一點點提香就好，太多會讓炒飯變濕黏。"
    },
    {
        "id": "recipe-19",
        "no": 19,
        "dish_name": "酸辣高麗菜",
        "title": "酸辣高麗菜",
        "author": "praystone  (Paul Kobe)",
        "date": "2026-12-04",
        "prep_minutes": 8,
        "cook_minutes": 6,
        "servings": "2–3 人份",
        "ingredients": ["高麗菜半顆", "蒜末 1 大匙", "乾辣椒或辣椒片適量", "白醋或烏醋 1 大匙", "鹽巴適量", "食用油 1 大匙"],
        "steps": [
            "高麗菜手撕或切適口大小，菜梗與菜葉分開。",
            "熱鍋下油爆香蒜末與辣椒，先下較硬的菜梗翻炒 1 分鐘。",
            "放入菜葉快速大火翻炒至熟軟，加鹽調味後沿鍋邊淋醋拌勻即可起鍋。"
        ],
        "tips": "醋在起鍋前淋下香氣最足，全程大火快炒才能保持高麗菜爽脆。"
    },
    {
        "id": "recipe-20",
        "no": 20,
        "dish_name": "海帶芽蛋花湯",
        "title": "海帶芽蛋花湯",
        "author": "praystone  (Paul Kobe)",
        "date": "2026-12-04",
        "prep_minutes": 5,
        "cook_minutes": 7,
        "servings": "2 人份",
        "ingredients": ["乾海帶芽 1 大匙", "雞蛋 1–2 顆", "高湯或水 600ml", "鹽巴、白胡椒與香油少許", "蔥花少許"],
        "steps": [
            "乾海帶芽先泡水泡開並洗淨瀝乾；雞蛋打散備用。",
            "鍋中加水或高湯煮滾，放入海帶芽煮約 2 分鐘，加鹽與白胡椒調味。",
            "轉小火讓湯面微滾，將蛋液慢慢畫圈淋入，等蛋花浮起後關火、滴香油與撒蔥花即成。"
        ],
        "tips": "淋蛋液時火不要太大，等幾秒成形再輕推，蛋花才會漂亮不散成碎屑。"
    }
]

def main():
    if not DATA_FILE.exists():
        raise FileNotFoundError(f"找不到 {DATA_FILE}")
    data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    if isinstance(data, dict):
        items = data.get("recipes") if isinstance(data.get("recipes"), list) else None
        container_is_dict = True
    elif isinstance(data, list):
        items = data
        container_is_dict = False
    else:
        raise ValueError("home_cooking.json 格式非 list 或 dict")

    if items is None:
        raise ValueError("home_cooking.json 找不到 recipes 陣列")

    existing_ids = {str(x.get("id", "")) for x in items}
    added = 0
    for r in RECIPES_13_TO_20:
        if r["id"] not in existing_ids:
            items.append(r)
            added += 1

    if container_is_dict:
        data["recipes"] = items
        out_obj = data
    else:
        out_obj = items

    DATA_FILE.write_text(json.dumps(out_obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[SEED] 新增 {added} 篇食譜，目前總數：{len(items)} 篇")

if __name__ == "__main__":
    main()

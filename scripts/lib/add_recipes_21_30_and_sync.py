import json, os, tempfile
from pathlib import Path

recipe_path = Path(r"C:\Users\User\ahpal-library\data\recipes\home_cooking.json")
curated_path = Path(r"C:\Users\User\ahpal-static\curated.json")
new_items = json.loads(r'''[
  {
    "rescue": "若絲瓜出水偏少可補少量熱水；蛤蜊一開殼就要撈或關火，久煮會縮水變韌。",
    "title": "蛤蜊絲瓜麵線",
    "ingredients": [
      "絲瓜 350g",
      "蛤蜊 300g",
      "手工麵線 120g",
      "薑絲 15g",
      "米酒 1 大匙",
      "鹽 適量"
    ],
    "shorts_hook": "15 分鐘上桌！蛤蜊一開殼就起鍋，絲瓜清甜不發黑。",
    "steps": [
      "蛤蜊吐沙洗淨；絲瓜去皮切滾刀塊；麵線另起滾水煮約 1.5～2 分鐘撈起瀝乾並拌少許油防沾黏。",
      "鍋中放少許油爆香薑絲，下絲瓜塊中火炒軟出水，加入約 150ml 水煮滾。",
      "放入蛤蜊與米酒蓋鍋約 1 分鐘，見蛤蜊陸續開殼立刻放入麵線拌勻，試鹹度後起鍋。"
    ],
    "id": 21,
    "category": "家常快手",
    "slug": "recipe-21",
    "time_minutes": 15
  },
  {
    "rescue": "猴頭菇一定要先擠乾再煸，否則吸飽多餘水分會讓炊飯偏濕軟；黑麻油避免大火久炸發苦。",
    "title": "電鍋麻油猴頭菇炊飯",
    "ingredients": [
      "白米 2 杯",
      "猴頭菇 150g",
      "老薑片 25g",
      "黑麻油 2 大匙",
      "醬油 1.5 大匙",
      "米酒 1.5 大匙",
      "水 2 杯"
    ],
    "shorts_hook": "電鍋一鍵炊飯！麻油薑香先煸再蒸，粒粒分明超下飯。",
    "steps": [
      "白米洗淨沥乾；猴頭菇解凍擠乾水分、切適口塊狀。",
      "平底鍋放黑麻油與老薑片小火煸香至薑片微捲，下猴頭菇拌炒出香氣後關火。",
      "將白米、水、醬油、米酒與煸香的麻油猴頭菇倒入內鍋拌勻，外鍋加 1.5 杯水按下開關，跳起後悶 10 分鐘再鬆飯。"
    ],
    "id": 22,
    "category": "電鍋料理",
    "slug": "recipe-22",
    "time_minutes": 35
  },
  {
    "rescue": "杏鮑菇先乾煸去水再下醬汁，口感會更像肉塊且不易出水稀釋醬汁；九層塔最後下才不會變黑。",
    "title": "塔香三杯杏鮑菇",
    "ingredients": [
      "杏鮑菇 350g",
      "九層塔葉 30g",
      "蒜片 20g",
      "薑片 20g",
      "麻油 1 大匙",
      "醬油膏 1.5 大匙",
      "米酒 1 大匙",
      "糖 1 小匙"
    ],
    "shorts_hook": "免開炸鍋！三杯杏鮑菇先煸再收汁，九層塔香一秒上桌。",
    "steps": [
      "杏鮑菇切滾刀塊，乾鍋或少油中火先煸出水分並表面微焦，盛出備用。",
      "原鍋加麻油、薑片與蒜片小火炒香，倒入杏鮑菇與醬油膏、米酒、糖翻炒均勻。",
      "轉中小火收汁至醬汁巴附杏鮑菇，最後關火拌入九層塔葉利用餘溫炒出香氣即起鍋。"
    ],
    "id": 23,
    "category": "家常快手",
    "slug": "recipe-23",
    "time_minutes": 15
  },
  {
    "rescue": "剝皮辣椒本身已有鹹度，建議最後再微調鹽分避免過鹹；雞肉先川燙能讓湯頭更清澈。",
    "title": "電鍋剝皮辣椒雞湯",
    "ingredients": [
      "去骨雞腿肉 400g",
      "剝皮辣椒 6 條",
      "剝皮辣椒湯汁 4 大匙",
      "乾香菇 4 朵",
      "薑片 15g",
      "水 600ml"
    ],
    "shorts_hook": "天冷必煮！電鍋剝皮辣椒雞湯，微辣回甘暖胃不死鹹。",
    "steps": [
      "雞腿肉切塊川燙去血水洗淨；乾香菇泡軟切絲，香菇水留用。",
      "將雞肉、香菇、薑片、剝皮辣椒與湯汁放入內鍋，加入香菇水與清水至總水量約 600～700ml。",
      "電鍋外鍋放 1.5 杯水蒸至跳起，悶 10 分鐘後試鹹度，若不夠鹹再以少許鹽或剝皮辣椒汁微調。"
    ],
    "id": 24,
    "category": "電鍋料理",
    "slug": "recipe-24",
    "time_minutes": 40
  },
  {
    "rescue": "蛋液加一點太白粉水能鎖住水分，半熟就要關火靠餘溫熟成，炒太老會變乾。",
    "title": "番茄滑蛋炒蝦仁",
    "ingredients": [
      "牛番茄 2 顆（約 300g）",
      "草蝦仁 220g",
      "雞蛋 3 顆",
      "蔥花 15g",
      "米酒 1 小匙",
      "太白粉水 1 大匙",
      "鹽 適量"
    ],
    "shorts_hook": "滑蛋不老的祕訣！番茄蝦仁加這一步，滑嫩多汁超下飯。",
    "steps": [
      "蝦仁開背去腸泥，加少許米酒與白胡椒抓勻；雞蛋打散加入太白粉水拌勻；番茄切小塊。",
      "熱鍋下油先滑炒蝦仁至約八分熟撈起；再下番茄塊炒出茄紅素與微汁。",
      "倒入蛋液輕推至半熟凝固，放回蝦仁與蔥花快速拌合即起鍋。"
    ],
    "id": 25,
    "category": "家常快手",
    "slug": "recipe-25",
    "time_minutes": 15
  },
  {
    "rescue": "梅干菜一定要多洗幾次把細沙洗乾淨，否則咬到沙會影響口感；五花肉先煎過再蒸比較不油膩。",
    "title": "電鍋梅干扣肉",
    "ingredients": [
      "帶皮五花肉 500g",
      "客家梅干菜 60g",
      "蒜末 15g",
      "醬油 2.5 大匙",
      "米酒 1 大匙",
      "冰糖 1 小匙",
      "水 200ml"
    ],
    "shorts_hook": "古早味電鍋扣肉！梅干洗淨不卡沙，軟嫩入味配飯神器。",
    "steps": [
      "梅干菜泡水洗淨多次去除沙粒，擠乾後切段並與蒜末、少許糖拌勻。",
      "五花肉整塊入鍋煎至表皮微焦定型，切片後與梅干菜分層排入內鍋，淋上醬油、米酒與水。",
      "電鍋外鍋放 2 杯水蒸煮，跳起後悶 15 分鐘，肉質軟爛入味即可上桌。"
    ],
    "id": 26,
    "category": "電鍋料理",
    "slug": "recipe-26",
    "time_minutes": 60
  },
  {
    "rescue": "櫛瓜水分多，大火快炒或中火短時間完成即可，炒太久會出水軟爛。",
    "title": "蒜香奶油櫛瓜炒培根",
    "ingredients": [
      "櫛瓜 250g",
      "培根 80g",
      "蒜末 15g",
      "無鹽奶油 10g",
      "黑胡椒 少許"
    ],
    "shorts_hook": "12 分鐘快手菜！培根油脂搭櫛瓜，最後一顆奶油香氣炸裂。",
    "steps": [
      "櫛瓜洗淨切厚片或半月片；培根切小段。",
      "平底鍋放培根中火煎出油脂至微酥，推至一側下蒜末炒香。",
      "放入櫛瓜快速翻炒約 2～3 分鐘至熟透仍保有脆度，最後下無鹽奶油與黑胡椒拌勻起鍋。"
    ],
    "id": 27,
    "category": "家常快手",
    "slug": "recipe-27",
    "time_minutes": 12
  },
  {
    "rescue": "冰糖建議等豆子蒸軟後再放，若太早下糖會讓豆皮不易煮透。",
    "title": "電鍋紫米紅豆甜湯",
    "ingredients": [
      "紫米 0.5 杯",
      "紅豆 0.5 杯",
      "冰糖 40g",
      "水 800ml"
    ],
    "shorts_hook": "綿密不破皮！電鍋紫米紅豆湯，冰糖最後放才煮得透。",
    "steps": [
      "紅豆與紫米分別洗淨，加水浸泡至少 2～4 小時（或冷藏隔夜）。",
      "將泡好的紅豆、紫米與 800ml 水放入內鍋，外鍋加 1.5 杯水蒸至跳起，悶 10 分鐘。",
      "加入冰糖攪拌至融化，再以外鍋 0.5 杯水蒸一次至甜味入心即可。"
    ],
    "id": 28,
    "category": "電鍋料理",
    "slug": "recipe-28",
    "time_minutes": 50
  },
  {
    "rescue": "肉餡填好後可抹一點乾太白粉再煎，能幫助肉與豆腐黏合不易散開。",
    "title": "醬燒豆腐鑲肉",
    "ingredients": [
      "板豆腐 1 塊（約 350g）",
      "豬絞肉 180g",
      "蔥花 15g",
      "醬油 1.5 大匙",
      "米酒 1 大匙",
      "太白粉 1 大匙",
      "水 100ml"
    ],
    "shorts_hook": "家常下飯菜！豆腐鑲肉先煎定型再醬燒，入味不散開。",
    "steps": [
      "板豆腐切厚片，中間輕挖淺凹槽；豬絞肉加蔥花、少許醬油、米酒與太白粉拌出黏性，填入豆腐凹槽並輕壓。",
      "平底鍋放少許油，肉面朝下中火煎定型後翻面略煎。",
      "倒入剩餘醬汁與水加蓋燜煮約 4～5 分鐘至肉熟入味，收汁後即可盛盤。"
    ],
    "id": 29,
    "category": "家常快手",
    "slug": "recipe-29",
    "time_minutes": 20
  },
  {
    "rescue": "冬瓜切薄一點比較快熟透；蛤蜊開殼就要停火，避免肉質縮水。",
    "title": "薑絲蛤蜊冬瓜湯",
    "ingredients": [
      "冬瓜 300g",
      "蛤蜊 300g",
      "嫩薑絲 20g",
      "米酒 1 大匙",
      "鹽 適量",
      "水 650ml"
    ],
    "shorts_hook": "清爽退火！薑絲蛤蜊冬瓜湯，開殼就停火湯頭鮮甜。",
    "steps": [
      "蛤蜊吐沙洗淨；冬瓜去皮去籽切薄片或小塊。",
      "鍋中加 650ml 水與薑絲煮滾，放入冬瓜煮約 5～7 分鐘至半透明熟軟。",
      "加入蛤蜊與米酒，煮至蛤蜊殼打開立即關火，依口味加少許鹽調味即成。"
    ],
    "id": 30,
    "category": "家常快手",
    "slug": "recipe-30",
    "time_minutes": 15
  }
]''')

def atomic_write(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(data, ensure_ascii=False, indent=2)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=str(path.parent), delete=False) as tf:
        tmp = Path(tf.name)
        tf.write(text)
        tf.flush()
        os.fsync(tf.fileno())
    os.replace(str(tmp), str(path))

def main():
    raw = json.loads(recipe_path.read_text(encoding="utf-8")) if recipe_path.exists() else []
    is_dict = isinstance(raw, dict)
    items = raw.get("recipes", []) if is_dict else raw
    existing_slugs = {str(x.get("slug", "")).strip() for x in items if isinstance(x, dict)}
    existing_ids = {x.get("id") for x in items if isinstance(x, dict)}
    added = 0
    for item in new_items:
        if item["slug"] not in existing_slugs and item["id"] not in existing_ids:
            items.append(item)
            added += 1
    out_obj = {**raw, "recipes": items} if is_dict else items
    atomic_write(recipe_path, out_obj)
    print(f"[OK] home_cooking.json 更新完成：新增 {added} 筆，目前共 {len(items)} 筆")

    curated = json.loads(curated_path.read_text(encoding="utf-8")) if curated_path.exists() else []
    if not isinstance(curated, list):
        curated = []
    seen_urls = {str(x.get("url", "")).strip() for x in curated if isinstance(x, dict)}
    c_added = 0
    for item in items:
        slug = str(item.get("slug", "")).strip()
        if not slug:
            continue
        url = f"https://library.ahpal.com/recipes/{slug}.html"
        title = f"【食譜】{(item.get('dish_name') or item.get('title') or '').strip()}"
        desc = str(item.get("shorts_hook") or item.get("summary") or "").strip()
        if url not in seen_urls:
            curated.append({"title": title, "url": url, "desc": desc})
            seen_urls.add(url)
            c_added += 1
    atomic_write(curated_path, curated)
    print(f"[OK] curated.json 同步完成：新增 {c_added} 筆，目前共 {len(curated)} 筆")

if __name__ == "__main__":
    main()
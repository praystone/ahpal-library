import json
import os
import tempfile
from pathlib import Path

VP_DIR = Path(r"C:\Users\User\ahpal-library\站長專用\video_prompts")
HC_PATH = Path(r"C:\Users\User\ahpal-library\data\recipes\home_cooking.json")

SHORT_12S_MAP = {
    21: [
        ("0~3秒", "蛤蜊吐沙絲瓜切塊", "蛤蜊吐沙絲瓜切塊。"),
        ("3~6秒", "絲瓜炒軟下蛤蜊", "絲瓜炒軟下蛤蜊。"),
        ("6~9秒", "開殼立刻放麵線", "開殼立刻放麵線。"),
        ("9~12秒", "蛤蜊絲瓜麵線看雅寶圖書館", "蛤蜊絲瓜麵線看雅寶圖書館。"),
    ],
    22: [
        ("0~3秒", "猴頭菇擠乾薑片煸香", "猴頭菇擠乾薑片煸香。"),
        ("3~6秒", "麻油煸香再拌入米", "麻油煸香再拌入米。"),
        ("6~9秒", "電鍋外鍋一杯半水", "電鍋外鍋一杯半水。"),
        ("9~12秒", "麻油猴頭菇炊飯看雅寶圖書館", "麻油猴頭菇炊飯看雅寶圖書館。"),
    ],
    23: [
        ("0~3秒", "杏鮑菇先乾煸去水", "杏鮑菇先乾煸去水。"),
        ("3~6秒", "薑蒜麻油炒香三杯", "薑蒜麻油炒香三杯。"),
        ("6~9秒", "收汁後關火下九層塔", "收汁後關火下九層塔。"),
        ("9~12秒", "塔香三杯杏鮑菇看雅寶圖書館", "塔香三杯杏鮑菇看雅寶圖書館。"),
    ],
    24: [
        ("0~3秒", "雞腿川燙香菇泡軟", "雞腿川燙香菇泡軟。"),
        ("3~6秒", "剝皮辣椒與湯汁入鍋", "剝皮辣椒與湯汁入鍋。"),
        ("6~9秒", "外鍋一杯半水跳起悶", "外鍋一杯半水跳起悶。"),
        ("9~12秒", "剝皮辣椒雞湯看雅寶圖書館", "剝皮辣椒雞湯看雅寶圖書館。"),
    ],
    25: [
        ("0~3秒", "番茄切塊蝦仁去腸泥", "番茄切塊蝦仁去腸泥。"),
        ("3~6秒", "蛋液加太白粉水更嫩", "蛋液加太白粉水更嫩。"),
        ("6~9秒", "半熟就推勻別炒太老", "半熟就推勻別炒太老。"),
        ("9~12秒", "番茄滑蛋炒蝦仁看雅寶圖書館", "番茄滑蛋炒蝦仁看雅寶圖書館。"),
    ],
    26: [
        ("0~3秒", "梅干洗淨去沙五花煎香", "梅干洗淨去沙五花煎香。"),
        ("3~6秒", "分層排入內鍋淋醬汁", "分層排入內鍋淋醬汁。"),
        ("6~9秒", "電鍋兩杯水蒸透悶15分", "電鍋兩杯水蒸透悶15分。"),
        ("9~12秒", "電鍋梅干扣肉看雅寶圖書館", "電鍋梅干扣肉看雅寶圖書館。"),
    ],
    27: [
        ("0~3秒", "櫛瓜切片培根切小段", "櫛瓜切片培根切小段。"),
        ("3~6秒", "培根出油蒜末炒香", "培根出油蒜末炒香。"),
        ("6~9秒", "快炒保留脆度再下奶油", "快炒保留脆度再下奶油。"),
        ("9~12秒", "蒜香奶油櫛瓜看雅寶圖書館", "蒜香奶油櫛瓜看雅寶圖書館。"),
    ],
    28: [
        ("0~3秒", "紫米紅豆洗淨先泡水", "紫米紅豆洗淨先泡水。"),
        ("3~6秒", "外鍋一杯半水蒸軟豆子", "外鍋一杯半水蒸軟豆子。"),
        ("6~9秒", "跳起再放冰糖防破皮", "跳起再放冰糖防破皮。"),
        ("9~12秒", "紫米紅豆甜湯看雅寶圖書館", "紫米紅豆甜湯看雅寶圖書館。"),
    ],
    29: [
        ("0~3秒", "板豆腐挖槽填入肉餡", "板豆腐挖槽填入肉餡。"),
        ("3~6秒", "抹薄粉肉面朝下煎定型", "抹薄粉肉面朝下煎定型。"),
        ("6~9秒", "淋醬汁加蓋燜煮入味", "淋醬汁加蓋燜煮入味。"),
        ("9~12秒", "醬燒豆腐鑲肉看雅寶圖書館", "醬燒豆腐鑲肉看雅寶圖書館。"),
    ],
    30: [
        ("0~3秒", "冬瓜切薄片蛤蜊吐沙", "冬瓜切薄片蛤蜊吐沙。"),
        ("3~6秒", "薑絲冬瓜先煮至半透明", "薑絲冬瓜先煮至半透明。"),
        ("6~9秒", "蛤蜊開殼立刻關火", "蛤蜊開殼立刻關火。"),
        ("9~12秒", "薑絲蛤蜊冬瓜湯看雅寶圖書館", "薑絲蛤蜊冬瓜湯看雅寶圖書館。"),
    ],
}


def atomic_write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        "w", encoding="utf-8", dir=str(path.parent), delete=False
    ) as tf:
        tmp = Path(tf.name)
        tf.write(content)
        tf.flush()
        os.fsync(tf.fileno())
    os.replace(str(tmp), str(path))


def main() -> None:
    raw = json.loads(HC_PATH.read_text(encoding="utf-8"))
    items = raw.get("recipes", []) if isinstance(raw, dict) else raw

    generated = []
    for r in items:
        if not isinstance(r, dict):
            continue
        rid = r.get("id")
        if not (isinstance(rid, int) and 21 <= rid <= 30):
            continue

        slug = str(r.get("slug", f"recipe-{rid}")).strip()
        dish_name = str(r.get("dish_name") or r.get("title") or slug).strip()
        appliance = str(r.get("appliance") or "家常鍋具").strip()
        servings = str(r.get("servings") or "2～3 人份").strip()
        prep_m = r.get("prep_minutes", 5)
        cook_m = r.get("cook_minutes", 15)
        recipe_url = f"https://library.ahpal.com/recipes/{slug}.html"
        index_url = "https://library.ahpal.com/recipes/index.html"

        ing_list = r.get("ingredients", [])
        ing_names = [
            str(x.get("item", "") if isinstance(x, dict) else x).strip()
            for x in ing_list
        ]
        ing_text = "、".join([n for n in ing_names if n])

        steps = r.get("steps", [])
        s1 = steps[0] if len(steps) > 0 else "備妥食材並完成前置處理。"
        s2 = steps[1] if len(steps) > 1 else "依火候順序烹調至食材熟透。"
        s3 = steps[2] if len(steps) > 2 else "調味收尾後盛盤上桌。"

        tips = r.get("pro_tips", [])
        rescue_text = str(
            (tips[0] if tips else r.get("rescue"))
            or "掌握火候與調味時機，避免久煮或過鹹。"
        ).strip()

        cues = SHORT_12S_MAP.get(rid, [])
        cue_lines = "\n".join(
            [f"  {t}：{sub}（旁白：{nar}）" for t, sub, nar in cues]
        )

        pack_md = (
            f"# RECIPE-{rid}：{dish_name} — AI 影片製作與導流包\n\n"
            f"- 專屬食譜網址：{recipe_url}\n"
            f"- 食譜總覽網址：{index_url}\n\n"
            f"## 一、30～40 秒 Shorts 旁白腳本\n\n"
            f"【00:00-00:05 痛點開場】\n"
            f"想做「{dish_name}」又怕翻車？這支用 {appliance}，"
            f"備料約 {prep_m} 分鐘、烹調約 {cook_m} 分鐘搞定！\n\n"
            f"【00:05-00:22 核心步驟】\n"
            f"先備好 {ing_text}：{s1}\n"
            f"火候關鍵：{s2}\n"
            f"收尾：{s3}\n\n"
            f"【00:22-00:32 防雷秘訣】\n"
            f"重點提醒：{rescue_text}\n\n"
            f"【00:32-00:40 導流收尾】\n"
            f"完整克數比例表與防雷救援都在雅寶圖書館，"
            f"點資訊欄或置頂留言連結就能直接對照開煮！\n\n"
            f"## 二、4 鏡 AI 分鏡畫面提示詞\n\n"
            f"1. **鏡頭一（備料特寫 · 3～5 秒）**：\n"
            f"`Overhead food photography and slow push-in shot of fresh ingredients "
            f"for {dish_name} ({ing_text}) neatly arranged on a kitchen counter, "
            f"natural daylight, realistic textures, 4k, no text overlay.`\n\n"
            f"2. **鏡頭二（烹調動態 · 6～8 秒）**：\n"
            f"`Close-up realistic cooking video using {appliance} for {dish_name}, "
            f"gentle steam rising, sauce combining, warm home kitchen lighting, "
            f"smooth motion, 4k.`\n\n"
            f"3. **鏡頭三（防雷關鍵動作 · 5～7 秒）**：\n"
            f"`Macro shot of stirring and checking doneness of {dish_name}, "
            f"glossy texture and rich colors, home-cooked style, "
            f"natural camera movement, 4k.`\n\n"
            f"4. **鏡頭四（成品上桌 · 4～6 秒）**：\n"
            f"`Appetizing finished {dish_name} in a ceramic dish on a dining table "
            f"for {servings}, subtle steam, warm atmosphere, slow pull-back shot, 4k.`\n\n"
            f"## 三、YouTube 發布文案與導流模板\n\n"
            f"**標題：** `{dish_name}｜{appliance}家常食譜實戰（{servings}）`\n\n"
            f"**資訊欄（第一行固定放本道菜網址）：**\n"
            f"```text\n"
            f"【完整圖文食譜＋精準克數比例】\n"
            f"{recipe_url}\n\n"
            f"【家常與電鍋料理總覽】\n"
            f"{index_url}\n\n"
            f"{s1}\n"
            f"器具：{appliance}｜份量：{servings}｜耗時：備料約 {prep_m} 分鐘／烹調約 {cook_m} 分鐘\n"
            f"#家常菜 #電鍋料理 #快手料理 #雅寶圖書館\n"
            f"```\n\n"
            f"**置頂留言：**\n"
            f"```text\n"
            f"完整食材比例表、火候時間軸與失敗救援都在這裡 👉 {recipe_url}\n"
            f"看更多家常與電鍋食譜 👉 {index_url}\n"
            f"```\n\n"
            f"## 四、12 秒精簡生片指令（純指令，不含 YouTube 文案）\n\n"
            f"```text\n"
            f"請直接生成 1 支 12 秒、9:16 直式（1080×1920）美食短影音：{dish_name}。\n"
            f"【已確認規格，請直接開始生成，不要思考或反問】\n"
            f"- 總長 12 秒，4 個鏡頭，每鏡 3 秒。\n"
            f"- 語音方向：親切台灣國語旁白，語速中等、節奏明快，"
            f"搭配輕快家常背景音與 {appliance} 烹調聲響。\n"
            f"- 右上角放小小「雅寶圖書館」。\n"
            f"- 中下方壓繁體中文字幕（無簡體字、無亂碼），旁白與字幕同步：\n"
            f"{cue_lines}\n"
            f"```\n"
        )

        out_file = VP_DIR / f"{slug}-video-pack.md"
        atomic_write_text(out_file, pack_md)
        generated.append((slug, dish_name, f"{slug}-video-pack.md"))

    index_file = VP_DIR / "00-index.md"
    existing_index = (
        index_file.read_text(encoding="utf-8")
        if index_file.exists()
        else "# 《家常快手與電鍋料理實戰》AI 影片製作與導流總表\n\n| 編號 | 料理名稱 | 腳本檔名 | 專屬導流網址 |\n| :--- | :--- | :--- | :--- |\n"
    )
    for slug, dish_name, fname in generated:
        row = f"| `{slug}` | {dish_name} | `{fname}` | https://library.ahpal.com/recipes/{slug}.html |"
        if row not in existing_index:
            existing_index = existing_index.rstrip() + "\n" + row + "\n"

    atomic_write_text(index_file, existing_index)
    print(f"[OK] 已產出 {len(generated)} 份 video-pack.md 並更新 00-index.md")
    for _, d, fn in generated:
        print(f"  - {fn} ({d})")


if __name__ == "__main__":
    main()
# -*- coding: utf-8 -*-
"""
種子腳本：生成《家常快手與電鍋料理實戰》首批 4 道黃金樣板 JSON
（data/recipes/home_cooking.json），供後續付費 API 批量產線擴充參照。
"""
import json
from pathlib import Path


def run_seed(lib_root: Path = Path(r"C:\Users\User\ahpal-library")) -> None:
    data_dir = lib_root / "data" / "recipes"
    data_dir.mkdir(parents=True, exist_ok=True)
    json_path = data_dir / "home_cooking.json"

    book_data = {
        "series_slug": "recipes",
        "series_title": "家常快手與電鍋料理實戰",
        "subtitle": "零油煙電鍋燉蒸與十分鐘家常快炒｜黃金比例、火候時間軸與失敗救援",
        "description": "專為台灣家庭與租屋族設計的實用食譜庫，每道料理皆拆解精準食材比例、器具火候設定、關鍵防雷技巧與失敗救援方案。",
        "recipes": [
            {
                "slug": "recipe-01",
                "dish_name": "電鍋版香菇蒜頭雞湯",
                "category": "電鍋燉湯",
                "appliance": "大同電鍋／萬用電鍋",
                "servings": "2～3 人份",
                "prep_minutes": 10,
                "cook_minutes": 35,
                "canonical_path": "https://library.ahpal.com/recipes/recipe-01.html",
                "summary": "免顧火、零油煙的經典滋補湯品，掌握冷水川燙去血水與外鍋 1.5 杯水蒸煮節奏，湯頭清澈甘甜、雞腿肉軟嫩不柴。",
                "ingredients": [
                    {"item": "去骨或帶骨雞腿肉（切塊）", "amount": "400 g", "note": "帶骨雞腿熬湯鮮味更足"},
                    {"item": "乾香菇", "amount": "6 朵", "note": "冷水泡軟後去蒂，保留香菇水"},
                    {"item": "去皮蒜頭", "amount": "10～12 瓣", "note": "整顆保留不拍碎，避免煮爛混濁"},
                    {"item": "老薑片", "amount": "3 片", "note": "去腥提暖"},
                    {"item": "過濾清水＋香菇水", "amount": "900 ml", "note": "內鍋水面約蓋過食材 2 公分"},
                    {"item": "米酒", "amount": "1 大匙（15 ml）", "note": "入鍋前淋入去腥"},
                    {"item": "鹽巴", "amount": "1 小匙（約 5 g）", "note": "起鍋前再加，避免肉質提前緊縮"}
                ],
                "steps": [
                    "備料與泡發：乾香菇以冷水浸泡 15 分鐘至回軟，擠乾水分備用，泡香菇的水過濾底部細沙後留作湯底。",
                    "冷水川燙去血水：雞腿塊冷水下鍋，加入 1 片薑片開中小火煮至水將滾未滾、表面浮出灰白浮沫後撈起，以溫水沖淨表面雜質。",
                    "入內鍋擺放：將洗淨的雞腿塊、乾香菇、整顆蒜頭與剩餘薑片放入電鍋內鍋，倒入香菇水與清水共 900 ml，淋入 1 大匙米酒（此時先不放鹽）。",
                    "外鍋蒸煮：電鍋外鍋倒入 1.5 杯量米杯清水（約 270 ml），蓋上鍋蓋按下開關，蒸煮約 30～35 分鐘至開關跳起。",
                    "燜透與調味：開關跳起後先不掀蓋，利用餘溫燜 10 分鐘讓蒜香完全釋放；開蓋後加入 1 小匙鹽巴拌勻試味即可上桌。"
                ],
                "pro_tips": [
                    "為什麼起鍋前才放鹽？過早加鹽會使肌肉纖維滲透壓改變、水分流失，導致雞腿肉變硬變柴。",
                    "湯頭混濁怎麼救？下回務必改用「冷水下鍋川燙」並在滾沸前撈出；若本次已微濁，可用細目濾網撇除表面浮油與碎末，並補 1 小匙米酒提清香。",
                    "蒜頭口感變化：喜歡蒜頭化在湯裡可先乾鍋小火煸至微黃再入電鍋；喜歡完整綿密口感則直接生蒜入鍋。"
                ],
                "tool_cta": {
                    "label": "煮 4～6 人份想等比例放大食材與水量？前往雅寶工具箱換算比例",
                    "url": "https://tools.ahpal.com/"
                },
                "prev_recipe": None,
                "next_recipe": {
                    "title": "台式三杯杏鮑菇（快炒版）",
                    "url": "https://library.ahpal.com/recipes/recipe-02.html"
                }
            },
            {
                "slug": "recipe-02",
                "dish_name": "台式三杯杏鮑菇（快炒版）",
                "category": "十分鐘快炒",
                "appliance": "平底鍋／炒鍋",
                "servings": "2 人份",
                "prep_minutes": 8,
                "cook_minutes": 10,
                "canonical_path": "https://library.ahpal.com/recipes/recipe-02.html",
                "summary": "掌握「黑麻油、醬油、米酒 1:1:1」三杯黃金比例，先乾煸逼出杏鮑菇多餘水氣再嗆醬收汁，做出比擬熱炒店的焦香Q彈口感。",
                "ingredients": [
                    {"item": "杏鮑菇", "amount": "3 根（約 300 g）", "note": "滾刀切大塊，煮熟後會縮水約兩成"},
                    {"item": "老薑", "amount": "8～10 薄片", "note": "切薄片較易煸出香氣"},
                    {"item": "蒜頭", "amount": "6 瓣", "note": "整顆去膜"},
                    {"item": "九層塔葉", "amount": "1 大把（約 25 g）", "note": "只取嫩葉與嫩梗，洗淨擦乾"},
                    {"item": "黑麻油", "amount": "1.5 大匙（22 ml）", "note": "先用一半一般食用油煸薑，後下黑麻油防苦"},
                    {"item": "醬油（或醬油膏各半）", "amount": "1.5 大匙（22 ml）", "note": "建議 1 大匙醬油＋0.5 大匙素蠔油上色更亮"},
                    {"item": "米酒", "amount": "1.5 大匙（22 ml）", "note": "沿鍋邊嗆入激發鍋氣"},
                    {"item": "冰糖（或二砂糖）", "amount": "1.5 小匙（約 7 g）", "note": "平衡鹹度並幫助醬汁掛附"}
                ],
                "steps": [
                    "乾鍋煸香杏鮑菇：平底鍋不放油中火燒熱，直接放入滾刀切塊的杏鮑菇，煎至表面微焦、出水收乾且邊緣金黃後先盛出備用。",
                    "小火煸薑蒜：鍋內倒 1 小匙一般植物油轉中小火，放入薑片與蒜頭慢慢煸至薑片邊緣捲曲微焦，再淋入 1.5 大匙黑麻油拌出香氣。",
                    "合炒嗆醬：將煸好的杏鮑菇倒回鍋中，轉中大火，沿鍋邊嗆入 1.5 大匙米酒，接著加入醬油與冰糖快速翻炒均勻。",
                    "收汁與下九層塔：待鍋底醬汁收至濃稠冒泡、均勻裹附在杏鮑菇表面時關火，立刻丟入九層塔葉利用餘溫拌勻 5 秒即可起鍋。"
                ],
                "pro_tips": [
                    "黑麻油不能一開始就大火久燒：黑麻油發煙點較低，高溫久煎容易產生苦味；先用植物油把薑片煸乾，最後再下黑麻油最香。",
                    "杏鮑菇出水稀釋醬汁怎麼辦？第一步「無油乾煸」是關鍵，先把菇體內部多餘水分逼出，後面下醬汁才不會變成水煮菇。",
                    "素食調整：只要去掉蒜頭、改用純釀造醬油與香菇素蠔油，就是一道極下飯的全素熱炒主菜。"
                ],
                "tool_cta": {
                    "label": "廚房大匙、小匙與毫升重量快速換算？開啟雅寶工具箱",
                    "url": "https://tools.ahpal.com/"
                },
                "prev_recipe": {
                    "title": "電鍋版香菇蒜頭雞湯",
                    "url": "https://library.ahpal.com/recipes/recipe-01.html"
                },
                "next_recipe": {
                    "title": "番茄滑蛋（嫩蛋不水秘訣）",
                    "url": "https://library.ahpal.com/recipes/recipe-03.html"
                }
            },
            {
                "slug": "recipe-03",
                "dish_name": "番茄滑蛋（嫩蛋不水秘訣）",
                "category": "十分鐘快炒",
                "appliance": "不沾平底鍋",
                "servings": "2 人份",
                "prep_minutes": 5,
                "cook_minutes": 7,
                "canonical_path": "https://library.ahpal.com/recipes/recipe-03.html",
                "summary": "破解家常番茄炒蛋最常遇到的「盤底出水、蛋花碎散」難題，透過蛋液加太白粉水與兩段式滑蛋手法，做出滑嫩掛汁的蓋飯神菜。",
                "ingredients": [
                    {"item": "牛番茄", "amount": "2 顆（約 300 g）", "note": "熟透紅潤的牛番茄茄紅素與酸甜度最佳"},
                    {"item": "雞蛋", "amount": "4 顆", "note": "室溫蛋打散後更蓬鬆"},
                    {"item": "太白粉水（蛋液用）", "amount": "太白粉 1 小匙＋清水 1 大匙", "note": "鎖住蛋液水分、滑嫩不老的關鍵"},
                    {"item": "番茄醬", "amount": "1.5 大匙", "note": "補足番茄濃郁度與色澤"},
                    {"item": "細砂糖", "amount": "1.5 小匙", "note": "中和牛番茄自然果酸"},
                    {"item": "鹽巴", "amount": "0.5 小匙", "note": "蛋液與番茄分開微調"},
                    {"item": "蔥花", "amount": "1 根量", "note": "蔥白爆香、蔥綠起鍋點綴"}
                ],
                "steps": [
                    "調製滑蛋液：4 顆雞蛋打入碗中，加入調勻的太白粉水（太白粉 1 小匙＋清水 1 大匙）與少許鹽巴，用筷子打散至蛋白蛋黃均勻融合。",
                    "炒出半熟嫩蛋：平底鍋放 1.5 大匙油中火燒熱，倒入蛋液後靜置 5 秒待底部凝固，用鍋鏟由外往內輕推成大片半熟滑蛋（約七分熟、表面仍帶濕潤蛋液），立刻盛出。",
                    "炒香番茄出茄紅素：同鍋補 1 小匙油爆香蔥白，放入切塊牛番茄翻炒 1.5 分鐘至邊緣軟化，加入番茄醬 1.5 大匙、糖 1.5 小匙、鹽與 3 大匙清水小火熬出濃稠紅醬。",
                    "合體回鍋：轉中小火將半熟滑蛋倒回番茄醬汁中，輕輕翻拌 3～4 下讓蛋塊裹滿醬汁，撒上蔥綠即可關火起鍋。"
                ],
                "pro_tips": [
                    "為什麼蛋液裡要加一點太白粉水？澱粉糊化後能在蛋白質網絡間鎖住水分，即使放涼也不會出水變乾硬。",
                    "番茄酸味太搶戲怎麼救？除了白糖之外，多加 1 大匙市售番茄醬（本身含糖與天然鮮味）比單純猛加白糖更溫潤順口。",
                    "去皮小技巧：在番茄底部劃淺十字，滾水燙 20 秒後泡冷水，外皮即可整片輕鬆剝除，口感更細緻。"
                ],
                "tool_cta": {
                    "label": "想依家中雞蛋顆數自動反推調味料比例？前往雅寶工具箱",
                    "url": "https://tools.ahpal.com/"
                },
                "prev_recipe": {
                    "title": "台式三杯杏鮑菇（快炒版）",
                    "url": "https://library.ahpal.com/recipes/recipe-02.html"
                },
                "next_recipe": {
                    "title": "電鍋瓜仔蒸肉餅（古早味下飯菜）",
                    "url": "https://library.ahpal.com/recipes/recipe-04.html"
                }
            },
            {
                "slug": "recipe-04",
                "dish_name": "電鍋瓜仔蒸肉餅（古早味下飯菜）",
                "category": "電鍋蒸菜",
                "appliance": "大同電鍋／萬用電鍋",
                "servings": "2～3 人份",
                "prep_minutes": 10,
                "cook_minutes": 20,
                "canonical_path": "https://library.ahpal.com/recipes/recipe-04.html",
                "summary": "台灣便當與家常餐桌的不敗經典，透過「3:7 肥瘦絞肉比」與分次打水攪拌出黏性，外鍋 1 杯水蒸出多汁彈牙、湯汁拌飯一絕的瓜仔肉餅。",
                "ingredients": [
                    {"item": "豬絞肉（肥瘦比 3:7）", "amount": "300 g", "note": "建議請肉攤絞兩次（細絞），口感更綿密"},
                    {"item": "市售脆瓜（含瓜仔汁）", "amount": "脆瓜 60 g＋瓜仔汁 2 大匙", "note": "脆瓜切細碎保留顆粒脆感"},
                    {"item": "蒜末", "amount": "2 瓣量", "note": "增添古早味香氣"},
                    {"item": "醬油", "amount": "1 大匙（15 ml）", "note": "依脆瓜鹹度微調"},
                    {"item": "米酒", "amount": "1 大匙（15 ml）", "note": "去豬腥味"},
                    {"item": "白胡椒粉", "amount": "0.25 小匙", "note": "提鮮增香"},
                    {"item": "太白粉（或玉米粉）", "amount": "1 小匙", "note": "鎖住肉汁"},
                    {"item": "冷開水（打水用）", "amount": "2 大匙（30 ml）", "note": "分兩次拌入絞肉中"}
                ],
                "steps": [
                    "切碎配料：將罐頭脆瓜瀝出湯汁後切成細碎顆粒，蒜頭切末備用。",
                    "攪拌上勁與打水：豬絞肉放入深碗，加入醬油、米酒、白胡椒粉與 2 大匙瓜仔汁，順同一方向攪拌 1 分鐘至肉泥產生黏性；接著分兩次加入 2 大匙冷開水攪拌至水分完全被絞肉吸收。",
                    "拌入脆瓜與太白粉：放入切碎的脆瓜、蒜末與 1 小匙太白粉拌勻，將肉泥鋪進有深度的蒸盤中，厚度控制在約 2 公分，表面用湯匙背輕壓平整。",
                    "電鍋蒸熟：電鍋外鍋放 1 杯量米杯清水（約 180 ml），放入蒸架與肉餅盤，蓋鍋蓋蒸約 18～20 分鐘至開關跳起、筷子插入中心無血水滲出即可。"
                ],
                "pro_tips": [
                    "為什麼蒸肉餅要「打水」？純瘦肉或不打水的絞肉蒸熟後會縮成硬邦邦的一團；分次攪入冷開水與瓜仔汁，蒸好後肉餅不僅軟嫩多汁，盤底還會滲出精華肉汁可淋白飯。",
                    "中間挖個淺凹槽熟得更均勻：鋪盤時讓中心比邊緣略薄一點，熱氣能更快穿透中心，避免外圈已老、中心還沒熟。",
                    "創意變化：蒸到一半（約第 12 分鐘）掀蓋在肉餅正中央打入一顆生雞蛋再繼續蒸至跳起，就是雙重享受的「蛋黃瓜仔肉餅」。"
                ],
                "tool_cta": {
                    "label": "想一次蒸兩倍份量招待家人？前往雅寶工具箱換算食材克數",
                    "url": "https://tools.ahpal.com/"
                },
                "prev_recipe": {
                    "title": "番茄滑蛋（嫩蛋不水秘訣）",
                    "url": "https://library.ahpal.com/recipes/recipe-03.html"
                },
                "next_recipe": None
            }
        ]
    }

    json_path.write_text(json.dumps(book_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[SEED RECIPES OK] {json_path} ({len(book_data['recipes'])} recipes)")


if __name__ == "__main__":
    run_seed()
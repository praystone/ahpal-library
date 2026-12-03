# -*- coding: utf-8 -*-
"""
擴充腳本：將《家常快手與電鍋料理實戰》從 4 道擴充至 12 道（recipe-05 ~ recipe-12），
並自動重建全系列 prev_recipe / next_recipe 內鏈與索引計數。
"""
import json
import sys
from pathlib import Path

LIB_ROOT = Path(r"C:\Users\User\ahpal-library")
if str(LIB_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(LIB_ROOT / "src"))

from validate_recipes_json import validate_recipes
from build_recipes import build_recipes

BATCH2_RECIPES = [
    {
        "slug": "recipe-05",
        "dish_name": "電鍋版馬鈴薯燉肉（台式家常版）",
        "category": "電鍋燉菜",
        "appliance": "大同電鍋／萬用電鍋",
        "servings": "2～3 人份",
        "prep_minutes": 12,
        "cook_minutes": 30,
        "canonical_path": "https://library.ahpal.com/recipes/recipe-05.html",
        "summary": "豬梅花肉塊先略煎封鎖肉汁再進電鍋，搭配切大塊的馬鈴薯與紅蘿蔔，醬油與味醂比例平衡，外鍋 1.5 杯水燉出鬆軟綿密、醬汁濃郁的家常下飯菜。",
        "ingredients": [
            {"item": "豬梅花肉塊", "amount": "300 g", "note": "切約 2.5 公分見方塊狀，油花分布均勻較不柴"},
            {"item": "馬鈴薯", "amount": "2 顆（約 300 g）", "note": "削皮滾刀切大塊，避免久蒸散成泥"},
            {"item": "紅蘿蔔", "amount": "半條（約 120 g）", "note": "切塊大小與馬鈴薯相近，受熱更一致"},
            {"item": "洋蔥", "amount": "半顆（約 100 g）", "note": "切粗絲或大塊，提供自然清甜底味"},
            {"item": "醬油", "amount": "2 大匙（30 ml）", "note": "台式家常鹹香基底"},
            {"item": "味醂", "amount": "1.5 大匙（22 ml）", "note": "增加光澤與柔和甜味"},
            {"item": "米酒", "amount": "1 大匙（15 ml）", "note": "去腥提香"},
            {"item": "過濾清水", "amount": "180 ml（約 1 米杯）", "note": "半淹食材即可，保留濃稠收汁感"}
        ],
        "steps": [
            "備料切塊：馬鈴薯、紅蘿蔔去皮切滾刀大塊，馬鈴薯切好可先泡冷水 5 分鐘沖去多餘澱粉；洋蔥切粗塊，豬梅花肉切塊備用。",
            "煎香肉塊與洋蔥：平底鍋放 1 小匙油中火加熱，放入梅花肉塊煎至表面微焦上色後加入洋蔥炒軟出甜香。",
            "入電鍋內鍋：將煎香的梅花肉、洋蔥、馬鈴薯與紅蘿蔔放入電鍋內鍋，加入醬油、味醂、米酒與 180 ml 清水，輕輕晃勻。",
            "外鍋蒸煮與燜透：電鍋外鍋放 1.5 杯水（約 270 ml）按下開關，跳起後不掀蓋再燜 10 分鐘，開蓋輕拌讓醬汁均勻裹附即可上桌。"
        ],
        "pro_tips": [
            "為什麼馬鈴薯不能切太小？切太小塊經過電鍋蒸煮容易崩解成糊，湯汁會變稠濁；維持 2.5～3 公分大塊才能保持外軟內鬆。",
            "想讓醬汁更濃稠怎麼做？開關跳起後若覺得湯汁偏稀，可將內鍋移至瓦斯爐或平底鍋開中小火收汁 2 分鐘，光澤與濃郁度會立刻升級。"
        ],
        "tool_cta": {
            "label": "想依家裡馬鈴薯數量等比例調整醬汁？前往雅寶工具箱換算",
            "url": "https://tools.ahpal.com/"
        }
    },
    {
        "slug": "recipe-06",
        "dish_name": "九層塔煎蛋（蓬鬆焦香厚蛋版）",
        "category": "十分鐘快炒",
        "appliance": "平底鍋",
        "servings": "2 人份",
        "prep_minutes": 5,
        "cook_minutes": 6,
        "canonical_path": "https://library.ahpal.com/recipes/recipe-06.html",
        "summary": "在蛋液中加入少許清水與太白粉水打勻，配合中火熱油下鍋與滑盤翻面技巧，煎出外酥內嫩、九層塔香氣撲鼻的厚實台式煎蛋。",
        "ingredients": [
            {"item": "雞蛋", "amount": "4 顆", "note": "室溫蛋較易打散且受熱均勻"},
            {"item": "九層塔葉", "amount": "1 大把（約 25 g）", "note": "洗淨後務必瀝乾水分，避免下鍋油爆"},
            {"item": "太白粉水", "amount": "太白粉 0.5 小匙＋清水 1 大匙", "note": "增加蛋體蓬鬆度與保水度"},
            {"item": "鹽巴", "amount": "0.5 小匙", "note": "可依口味加少許白胡椒粉"},
            {"item": "食用油", "amount": "1.5 大匙", "note": "煎蛋需要足夠油量才能撐起蓬鬆感"}
        ],
        "steps": [
            "打蛋液與備塔葉：九層塔葉洗淨擦乾，較大的葉片可略切；雞蛋打入碗中，加入鹽巴與調勻的太白粉水充分打散至起細泡，最後拌入九層塔葉。",
            "熱鍋下蛋液：平底鍋倒入 1.5 大匙油以中火燒熱，待油紋微動時倒入蛋液，用鍋鏟輕推底部讓蛋液均勻受熱。",
            "半熟定型與翻面：煎約 1.5～2 分鐘至底部呈金黃、表面約七分熟時，可先用平盤倒扣接出蛋餅，再滑回鍋中續煎另一面約 1 分鐘。",
            "切塊盛盤：兩面皆呈金黃微焦且中心熟透即可起鍋，切塊上桌。"
        ],
        "pro_tips": [
            "九層塔為什麼要擦乾？水分遇熱油會劇烈噴濺，且多餘水分會讓蛋皮變軟塌；擦乾後下鍋香氣更集中。",
            "翻面怕破怎麼救？若不習慣直接甩鍋翻面，用一個比鍋面略大的平盤蓋住鍋口倒扣，再滑入鍋中是最穩當零失誤的做法。"
        ],
        "tool_cta": {
            "label": "想用 3 顆或 6 顆蛋快速換算比例？開啟雅寶工具箱",
            "url": "https://tools.ahpal.com/"
        }
    },
    {
        "slug": "recipe-07",
        "dish_name": "蒜泥白肉（十分鐘快手冷熱吃）",
        "category": "十分鐘快手",
        "appliance": "湯鍋",
        "servings": "2～3 人份",
        "prep_minutes": 6,
        "cook_minutes": 10,
        "canonical_path": "https://library.ahpal.com/recipes/recipe-07.html",
        "summary": "豬五花肉片採用「水滾關火／小火泡熟」而非猛火滾煮，肉質Q彈不乾柴，淋上蒜末、醬油膏與烏醋調成的經典蒜泥醬汁，開胃又下飯。",
        "ingredients": [
            {"item": "豬五花火鍋肉片", "amount": "250 g", "note": "選厚薄適中（約 0.2～0.3 公分）的五花肉片"},
            {"item": "薑片", "amount": "4 片", "note": "煮肉去腥用"},
            {"item": "米酒", "amount": "1 大匙", "note": "煮肉去腥用"},
            {"item": "蒜末", "amount": "2 大匙", "note": "現剁蒜末辛香最足"},
            {"item": "醬油膏", "amount": "2 大匙", "note": "提供濃稠掛醬感與鹹甜味"},
            {"item": "烏醋", "amount": "1 小匙", "note": "提亮酸香、解膩關鍵"},
            {"item": "細砂糖", "amount": "0.5 小匙", "note": "調和醬汁鹹酸平衡"},
            {"item": "香油", "amount": "0.5 小匙", "note": "增香潤口"}
        ],
        "steps": [
            "調蒜泥醬汁：將蒜末、醬油膏、烏醋、細砂糖與香油放入小碗拌勻備用（若醬汁太濃可加 1 小匙冷開水調開）。",
            "煮滾去腥水：湯鍋加水蓋過肉片，放入薑片與米酒煮至水滾。",
            "泡熟五花肉片：將肉片一片片分散放入滾水中，轉小火（維持微冒小泡、不劇烈翻滾）燙約 1.5～2 分鐘至肉色轉白熟透。",
            "瀝乾擺盤淋醬：撈出肉片瀝乾水分（喜歡清爽口感可過一下冰開水再瀝乾），擺盤後淋上蒜泥醬汁即可上桌。"
        ],
        "pro_tips": [
            "為什麼不能大火一直滾煮肉片？大火滾煮會讓肉質纖維快速收縮、逼出肉汁，肉片容易變硬變柴；轉小火微滾泡熟最軟嫩。",
            "蒜泥醬汁想要更香：可先用 1 小匙熱油淋在蒜末上激出香氣，再與醬油膏、烏醋拌勻。"
        ],
        "tool_cta": {
            "label": "想調整醬汁鹹甜與份量比例？前往雅寶工具箱換算",
            "url": "https://tools.ahpal.com/"
        }
    },
    {
        "slug": "recipe-08",
        "dish_name": "電鍋版剝皮辣椒雞湯",
        "category": "電鍋燉湯",
        "appliance": "大同電鍋／萬用電鍋",
        "servings": "2～3 人份",
        "prep_minutes": 10,
        "cook_minutes": 35,
        "canonical_path": "https://library.ahpal.com/recipes/recipe-08.html",
        "summary": "結合剝皮辣椒的甘甜微辣與雞腿肉的鮮美，透過「分兩段下辣椒」技巧讓湯頭夠味又不至於把辣椒煮到軟爛失脆，外鍋 1.5 杯水輕鬆完成。",
        "ingredients": [
            {"item": "雞腿肉塊", "amount": "400 g", "note": "帶骨或去骨皆可，先川燙去血水"},
            {"item": "剝皮辣椒（含少許湯汁）", "amount": "6～8 條＋辣椒汁 2 大匙", "note": "依自家嗜辣程度調整"},
            {"item": "老薑片", "amount": "4 片", "note": "去腥暖胃"},
            {"item": "米酒", "amount": "1 大匙", "note": "提香去腥"},
            {"item": "過濾清水", "amount": "850 ml", "note": "水位約蓋過食材 2 公分"}
        ],
        "steps": [
            "川燙雞肉：雞腿塊冷水下鍋加 2 片薑片，煮至水將滾未滾、浮沫浮出後撈起，用溫水沖淨備用。",
            "第一段入鍋蒸煮：將雞肉、剩餘 2 片薑片、4 條剝皮辣椒、2 大匙辣椒汁、米酒與 850 ml 清水放入電鍋內鍋。",
            "外鍋蒸煮：電鍋外鍋放 1.5 杯水（約 270 ml）蓋鍋按下開關。",
            "第二段補辣椒與試味：開關跳起後放入剩餘 2～4 條剝皮辣椒，蓋鍋燜 8 分鐘；試湯頭鹹度後，若不夠鹹再以少許鹽巴微調即可。"
        ],
        "pro_tips": [
            "剝皮辣椒分兩段放的好處：前半段讓辣椒與湯汁充分釋放甘甜微辣，後半段燜入的辣椒則保有爽脆口感，咬下去層次更豐富。",
            "市售剝皮辣椒本身已有鹹度：建議先試喝湯頭再決定是否加鹽，避免不小心煮得太鹹。"
        ],
        "tool_cta": {
            "label": "想等比例放大湯鍋水量與食材？前往雅寶工具箱換算",
            "url": "https://tools.ahpal.com/"
        }
    },
    {
        "slug": "recipe-09",
        "dish_name": "蝦仁滑蛋（清脆彈牙不出水）",
        "category": "十分鐘快炒",
        "appliance": "不沾平底鍋",
        "servings": "2 人份",
        "prep_minutes": 10,
        "cook_minutes": 7,
        "canonical_path": "https://library.ahpal.com/recipes/recipe-09.html",
        "summary": "蝦仁去腸泥、抓洗去腥並略醃定味，搭配滑嫩蛋液分次推炒，讓蝦仁維持脆彈口感、蛋液濕潤不老，是家常餐桌與便當的高顏值主菜。",
        "ingredients": [
            {"item": "蝦仁", "amount": "180 g", "note": "挑除腸泥，洗淨後用紙巾擦乾"},
            {"item": "雞蛋", "amount": "4 顆", "note": "打散備用"},
            {"item": "蝦仁醃料", "amount": "米酒 1 小匙、白胡椒粉少許、太白粉 0.5 小匙", "note": "抓勻醃 5 分鐘"},
            {"item": "蛋液調味", "amount": "鹽巴 0.25 小匙、清水 1 大匙", "note": "增加滑嫩度"},
            {"item": "蔥花", "amount": "1 根量", "note": "起鍋前撒上提香"}
        ],
        "steps": [
            "處理蝦仁：蝦仁挑去腸泥後以少許鹽抓洗再沖淨，擦乾水分後拌入醃料抓勻。",
            "滑熟蝦仁盛起：不沾平底鍋放 1 小匙油中火加熱，放入蝦仁炒至變紅捲曲（約 8 分熟）先盛出備用，避免久炒變老縮水。",
            "推炒蛋液：鍋中補 1 大匙油轉中小火，倒入蛋液，待底部微凝結時用鍋鏟輕輕往中間推動。",
            "蝦仁回鍋合炒：當蛋液約七分熟時倒回蝦仁與蔥花，輕拌 10～15 秒至蛋液呈滑嫩半熟狀即關火起鍋。"
        ],
        "pro_tips": [
            "蝦仁先盛起再回鍋的原因：蝦仁熟成很快，若全程留在鍋裡等蛋熟，蝦仁容易過熟變硬；分開處理才能兼顧蝦仁脆彈與滑蛋嫩度。",
            "蛋液不要炒到全乾：滑蛋講究「離鍋還有微潤餘溫」，利用餘溫讓蛋體剛好熟透最滑順。"
        ],
        "tool_cta": {
            "label": "想依蝦仁與雞蛋份量換算比例？開啟雅寶工具箱",
            "url": "https://tools.ahpal.com/"
        }
    },
    {
        "slug": "recipe-10",
        "dish_name": "蒼蠅頭（韭菜花炒肉末）",
        "category": "十分鐘快炒",
        "appliance": "炒鍋／平底鍋",
        "servings": "2～3 人份",
        "prep_minutes": 8,
        "cook_minutes": 8,
        "canonical_path": "https://library.ahpal.com/recipes/recipe-10.html",
        "summary": "台式熱炒經典下飯菜，先逼出豬絞肉油脂並炒香豆豉、蒜末與辣椒，最後放入切珠的韭菜花大火快炒數十秒，保持翠綠爽脆、鹹香夠味。",
        "ingredients": [
            {"item": "韭菜花", "amount": "1 把（約 200 g）", "note": "去老梗後切成約 0.5～1 公分小段"},
            {"item": "豬絞肉", "amount": "150 g", "note": "微帶肥油更香"},
            {"item": "豆豉", "amount": "1 大匙", "note": "稍微沖洗後略壓碎，香氣更釋放"},
            {"item": "蒜末", "amount": "1.5 大匙", "note": "爆香基底"},
            {"item": "辣椒末（可選）", "amount": "1 根量", "note": "增色與微辣刺激食慾"},
            {"item": "醬油", "amount": "1 小匙", "note": "豆豉已有鹹度，醬油只需提香上色"},
            {"item": "米酒", "amount": "1 小匙", "note": "去腥提味"}
        ],
        "steps": [
            "炒香豬絞肉：鍋中放 1 小匙油中火加熱，下豬絞肉炒散至變白並逼出油脂。",
            "爆香豆豉與辛香料：加入豆豉、蒜末與辣椒末炒出香氣，淋入米酒與少許醬油拌勻。",
            "快炒韭菜花：轉中大火倒入韭菜花段快速翻炒約 20～40 秒，至韭菜花轉為鮮綠且仍保有脆度。",
            "起鍋裝盤：整體炒勻入味後立刻起鍋，搭配白飯或乾麵都非常對味。"
        ],
        "pro_tips": [
            "韭菜花切勿久炒：炒太久會變黃軟爛且容易出水；看到顏色變翠綠、口感爽脆就要迅速起鍋。",
            "豆豉先試鹹度：不同品牌豆豉鹹度差異大，醬油先放 1 小匙即可，不夠再補。"
        ],
        "tool_cta": {
            "label": "想依家中人數換算絞肉與韭菜花比例？前往雅寶工具箱",
            "url": "https://tools.ahpal.com/"
        }
    },
    {
        "slug": "recipe-11",
        "dish_name": "電鍋版高麗菜飯（一鍋到底懶人餐）",
        "category": "電鍋主食",
        "appliance": "大同電鍋／萬用電鍋",
        "servings": "2～3 人份",
        "prep_minutes": 12,
        "cook_minutes": 25,
        "canonical_path": "https://library.ahpal.com/recipes/recipe-11.html",
        "summary": "把米飯、高麗菜、香菇與肉絲放進電鍋一鍵完成，關鍵在於「調降米水比」並預留高麗菜出水空間，蒸好拌勻後米粒分明、菜甜飯香。",
        "ingredients": [
            {"item": "白米", "amount": "1.5 杯（量米杯）", "note": "洗淨瀝乾"},
            {"item": "高麗菜", "amount": "250 g", "note": "切適口塊狀，葉梗分開口感更佳"},
            {"item": "豬五花肉絲", "amount": "120 g", "note": "增加油脂香氣讓米飯油潤"},
            {"item": "乾香菇", "amount": "3 朵", "note": "泡軟切絲，香菇水留用"},
            {"item": "蝦米", "amount": "1 大匙", "note": "略沖洗提鮮"},
            {"item": "醬油", "amount": "1.5 大匙", "note": "調味上色"},
            {"item": "白胡椒粉與鹽巴", "amount": "適量", "note": "起鍋拌飯時微調"},
            {"item": "內鍋水量（含香菇水）", "amount": "約 1.25 杯（量米杯）", "note": "比純煮飯略少，因高麗菜會出水"}
        ],
        "steps": [
            "炒香配料：平底鍋放 1 小匙油中火加熱，先下五花肉絲炒出油，再放入香菇絲、蝦米爆香，最後淋入醬油炒出醬香。",
            "鋪料入內鍋：洗淨的白米放入內鍋，倒入 1.25 杯水（含香菇水），接著鋪上炒香的配料與高麗菜（先不急著攪拌，讓蒸氣均勻穿透）。",
            "電鍋蒸煮：電鍋外鍋放 1 杯水（約 180 ml）蓋鍋按下開關。",
            "燜熟拌勻：開關跳起後燜 10 分鐘，開蓋用飯匙由下往上輕輕翻拌均勻，依口味撒上少許白胡椒粉或鹽即可盛碗。"
        ],
        "pro_tips": [
            "為什麼內鍋水要略少一點？高麗菜受熱會釋放水分，若按一般純白米 1:1 放水，蒸好的飯容易偏軟爛；略減水量能讓米粒保持Q彈。",
            "翻拌時動作要輕：避免把高麗菜壓碎，讓蔬菜與米飯自然融合。"
        ],
        "tool_cta": {
            "label": "想煮 2 杯米或 3 杯米快速換算水量？開啟雅寶工具箱",
            "url": "https://tools.ahpal.com/"
        }
    },
    {
        "slug": "recipe-12",
        "dish_name": "紫菜蛋花湯（餐廳級絲滑蛋花訣竅）",
        "category": "十分鐘快湯",
        "appliance": "湯鍋",
        "servings": "2～3 人份",
        "prep_minutes": 4,
        "cook_minutes": 6,
        "canonical_path": "https://library.ahpal.com/recipes/recipe-12.html",
        "summary": "不用勾芡也能做出輕薄細緻的蛋花！掌握「水滾轉小火繞圈淋蛋液」與紫菜最後入鍋的節奏，六分鐘端出清香暖胃的日常快湯。",
        "ingredients": [
            {"item": "雞蛋", "amount": "2 顆", "note": "打散成均勻蛋液"},
            {"item": "免洗紫菜（或乾紫菜）", "amount": "1 小把（約 8～10 g）", "note": "剪成適口小片"},
            {"item": "蔥花", "amount": "1 根量", "note": "增色提香"},
            {"item": "高湯或過濾清水", "amount": "700 ml", "note": "搭配柴魚粉或昆布粉風味更足"},
            {"item": "鹽巴", "amount": "0.5 小匙", "note": "依湯底鹹度調整"},
            {"item": "白胡椒粉與香油", "amount": "各 0.25 小匙", "note": "起鍋前提香"}
        ],
        "steps": [
            "煮滾湯底：湯鍋倒入 700 ml 水與鹽巴（若用柴魚粉可在此時加入約 0.5 小匙），開大火煮滾後轉為小火。",
            "製造漩渦淋蛋液：用湯勺在鍋中同向輕輕攪動形成微弱漩渦，將蛋液沿著湯勺背或細水柱緩緩淋入。",
            "放入紫菜與蔥花：蛋花浮起成形後，放入剪好的紫菜與蔥花，輕拌一下。",
            "調味起鍋：關火後滴入香油與撒上白胡椒粉拌勻即可上桌，避免紫菜久煮變黑失去鮮味。"
        ],
        "pro_tips": [
            "蛋花為什麼會結成一塊或散成碎屑？湯水大滾時直接倒蛋液容易衝散成碎末；轉小火微滾並細線淋入，蛋花會呈現輕薄絲滑的雲朵狀。",
            "紫菜最後放最翠綠：紫菜極易熟，最後放入拌開即可，保留海味與色澤。"
        ],
        "tool_cta": {
            "label": "想依湯鍋水量等比例調整雞蛋與調味？前往雅寶工具箱換算",
            "url": "https://tools.ahpal.com/"
        }
    }
]


def run_expand(json_path: Path = LIB_ROOT / "data" / "recipes" / "home_cooking.json") -> None:
    book = json.loads(json_path.read_text(encoding="utf-8"))
    existing = book.get("recipes", [])
    by_slug = {r["slug"]: r for r in existing}

    for item in BATCH2_RECIPES:
        by_slug[item["slug"]] = item

    ordered_slugs = [f"recipe-{i:02d}" for i in range(1, 13)]
    merged = [by_slug[s] for s in ordered_slugs if s in by_slug]

    # 重建連續的 prev_recipe / next_recipe 鏈結
    total = len(merged)
    for idx, rec in enumerate(merged):
        if idx == 0:
            rec["prev_recipe"] = None
        else:
            prev_item = merged[idx - 1]
            rec["prev_recipe"] = {
                "title": prev_item["dish_name"],
                "url": prev_item["canonical_path"],
            }

        if idx == total - 1:
            rec["next_recipe"] = None
        else:
            next_item = merged[idx + 1]
            rec["next_recipe"] = {
                "title": next_item["dish_name"],
                "url": next_item["canonical_path"],
            }

    book["recipes"] = merged
    json_path.write_text(json.dumps(book, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[EXPAND OK] 已更新 {json_path}，目前共 {total} 道食譜")


if __name__ == "__main__":
    run_expand()
    validate_recipes()
    build_recipes()
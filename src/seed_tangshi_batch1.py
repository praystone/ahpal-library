# -*- coding: utf-8 -*-
"""
種子腳本：建立《唐詩三百首・精選》（book_slug: tangshi）首批資料至
data/classical/tangshi.json，並同步更新總館首頁計數。可於本機重複執行。
"""
import json
from pathlib import Path


def run_seed(lib_root: Path = Path(r"C:\Users\User\ahpal-library")) -> None:
    data_dir = lib_root / "data" / "classical"
    data_dir.mkdir(parents=True, exist_ok=True)
    json_path = data_dir / "tangshi.json"
    root_idx_path = lib_root / "index.html"

    book = {
        "book_slug": "tangshi",
        "title": "唐詩三百首・精選",
        "author_dynasty": "蘅塘退士編選（清）・唐代諸家詩作",
        "source": "公版唐詩底本（標點整理版）",
        "summary": "《唐詩三百首》是清代編選的唐詩入門經典，涵蓋五言、七言古詩、律詩與絕句。本館藏採逐篇／逐章獨立頁呈現，將詩作原文、賞析導讀、詞解背景與延伸導覽清楚分區，便於靜心閱讀與對照查閱。",
        "version_note": "本階段以精選節錄驗證版面與導覽動線，標明收錄篇目範圍；後續篇章將分批擴充並同步更新目錄與網站地圖。",
        "chapters": [
            {
                "slug": "chapter-01",
                "chapter_title": "山水與春曉（精選絕句二首）",
                "is_excerpt": True,
                "excerpt_note": "此頁先收錄王之渙〈登鸛雀樓〉與孟浩然〈春曉〉二首代表絕句，維持原文、導讀、詞解與導覽四段結構。",
                "canonical_path": "https://library.ahpal.com/classical/tangshi/chapter-01.html",
                "original_text": [
                    "〈登鸛雀樓〉王之渙：白日依山盡，黃河入海流。欲窮千里目，更上一層樓。",
                    "〈春曉〉孟浩然：春眠不覺曉，處處聞啼鳥。夜來風雨聲，花落知多少。"
                ],
                "guide_paragraphs": [
                    "〈登鸛雀樓〉前兩句寫壯闊景觀：夕陽靠著遠山落下，黃河奔騰流入大海，空間感開闊而沉穩；後兩句轉為哲理與行動意涵，點出若想看得更遠、眼界更開，就必須主動再往高處登一步。",
                    "〈春曉〉則以輕盈日常筆觸捕捉春晨細節：睡得香甜而不知天色已亮，醒來聽見四周鳥鳴；再由一夜風雨聯想到春花凋落，在平淡口吻裡藏著對時序流轉的細膩感知。"
                ],
                "glossary": [
                    {"term": "鸛雀樓（guàn què lóu）", "meaning": "唐代名樓，舊址在今山西永濟一帶，因常有鸛雀棲息而得名。"},
                    {"term": "欲窮千里目", "meaning": "想要看盡千里之外的景致。窮，盡、看盡。"},
                    {"term": "不覺曉", "meaning": "沒有察覺天已經亮了。曉，天亮、破曉。"}
                ],
                "prev_chapter": None,
                "next_chapter": {
                    "title": "邊塞與夜思（精選絕句二首）",
                    "url": "https://library.ahpal.com/classical/tangshi/chapter-02.html"
                },
                "related_links": [
                    {"title": "《唐詩三百首・精選》書首頁", "url": "https://library.ahpal.com/classical/tangshi/index.html"},
                    {"title": "古典文學館藏首頁", "url": "https://library.ahpal.com/classical/index.html"},
                    {"title": "圖書館總館首頁", "url": "https://library.ahpal.com/index.html"}
                ]
            },
            {
                "slug": "chapter-02",
                "chapter_title": "邊塞與夜思（精選絕句二首）",
                "is_excerpt": True,
                "excerpt_note": "此頁先收錄李白〈靜夜思〉與王翰〈涼州詞〉二首代表絕句，維持原文、導讀、詞解與導覽四段結構。",
                "canonical_path": "https://library.ahpal.com/classical/tangshi/chapter-02.html",
                "original_text": [
                    "〈靜夜思〉李白：床前明月光，疑是地上霜。舉頭望明月，低頭思故鄉。",
                    "〈涼州詞〉王翰：葡萄美酒夜光杯，欲飲琵琶馬上催。醉臥沙場君莫笑，古來征戰幾人回？"
                ],
                "guide_paragraphs": [
                    "〈靜夜思〉用極簡字句寫出旅人深夜的思鄉情懷：月光照在床前，乍看像一層白霜，抬頭看月、低頭思鄉，動作單純卻層次分明，把離家的孤寂寫得自然真切。",
                    "〈涼州詞〉將場景轉向邊塞軍旅：美酒、夜光杯與琵琶催飲看似熱鬧豪邁，末兩句卻以「醉臥沙場君莫笑，古來征戰幾人回」收束，在慷慨豁達中透出對戰事無常的深沉感慨。"
                ],
                "glossary": [
                    {"term": "疑是地上霜", "meaning": "懷疑是鋪在地上的白霜，形容月色清冷明亮。"},
                    {"term": "涼州詞", "meaning": "唐代樂府曲名，多描寫西北邊塞風光與戍邊將士生活。"},
                    {"term": "沙場", "meaning": "沙漠、戰場。"}
                ],
                "prev_chapter": {
                    "title": "山水與春曉（精選絕句二首）",
                    "url": "https://library.ahpal.com/classical/tangshi/chapter-01.html"
                },
                "next_chapter": None,
                "related_links": [
                    {"title": "《唐詩三百首・精選》書首頁", "url": "https://library.ahpal.com/classical/tangshi/index.html"},
                    {"title": "古典文學館藏首頁", "url": "https://library.ahpal.com/classical/index.html"},
                    {"title": "圖書館總館首頁", "url": "https://library.ahpal.com/index.html"}
                ]
            }
        ]
    }

    json_path.write_text(json.dumps(book, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[SEED] 已寫入 {json_path}（共 {len(book['chapters'])} 篇）")

    if root_idx_path.exists():
        root_html = root_idx_path.read_text(encoding="utf-8")
        root_html = root_html.replace(
            "古典文學 · 公版典籍（已上線 3 / 3 章）",
            "古典文學 · 公版典籍（論語 3 章・唐詩首批 2 篇）",
            1,
        )
        root_html = root_html.replace(
            "<p>《論語》學而第一、為政第二、八佾第三精選節錄已上線，原文與導讀切開，先驗收再凍結。</p>",
            "<p>《論語》前三章與《唐詩三百首・精選》首批篇章已生成驗收，原文與導讀切開，先驗收再凍結。</p>",
            1,
        )
        root_idx_path.write_text(root_html, encoding="utf-8")
        print("[SEED] 已同步更新總館首頁古典卡片說明")


if __name__ == "__main__":
    run_seed()
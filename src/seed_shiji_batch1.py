# -*- coding: utf-8 -*-
"""
種子腳本：建立《史記・本紀精選》（book_slug: shiji）首批資料至
data/classical/shiji.json，並同步更新總館首頁古典卡片說明。可於本機重複執行。
"""
import json
from pathlib import Path


def run_seed(lib_root: Path = Path(r"C:\Users\User\ahpal-library")) -> None:
    data_dir = lib_root / "data" / "classical"
    data_dir.mkdir(parents=True, exist_ok=True)
    json_path = data_dir / "shiji.json"
    root_idx_path = lib_root / "index.html"

    book = {
        "book_slug": "shiji",
        "title": "史記・本紀精選",
        "author_dynasty": "司馬遷（西漢）・上古至漢初史傳",
        "source": "公版《史記》底本（標點整理版）",
        "summary": "《史記》為西漢司馬遷所撰紀傳體通史，以人物與時代脈絡梳理歷史興衰。本館藏採逐篇／逐章獨立頁呈現，將古籍原文、歷史導讀、詞解背景與延伸導覽清楚分區，便於靜心閱讀與脈絡對照。",
        "version_note": "本階段以精選節錄驗證多書目擴充與四段閱讀動線，標明收錄章句範圍；後續篇章將分批擴充並同步更新目錄與網站地圖。",
        "chapters": [
            {
                "slug": "chapter-01",
                "chapter_title": "項羽本紀・鴻門與垓下（精選節錄二則）",
                "is_excerpt": True,
                "excerpt_note": "《項羽本紀》篇幅宏大，此頁先收錄鴻門宴席間張良應對與垓下悲歌自陳二則代表節錄，維持原文、導讀、詞解與導覽四段結構。",
                "canonical_path": "https://library.ahpal.com/classical/shiji/chapter-01.html",
                "original_text": [
                    "沛公起如廁，因招樊噲出。沛公曰：「今者出，未辭也，為之奈何？」樊噲曰：「大行不顧細謹，大禮不辭小讓。如今人方為刀俎，我為魚肉，何辭為？」",
                    "籍獨不愧於心乎？然今卒困於此，此天之亡我，非戰之罪也。今日固決死，願為諸君快戰，必三勝之，為諸君潰圍，斬將，刈旗，令諸君知天亡我，非戰之罪也。"
                ],
                "guide_paragraphs": [
                    "第一則節錄鴻門宴急迫時刻的決斷：劉邦藉故離席卻未告辭，樊噲以「大行不顧細謹」與「人方為刀俎，我為魚肉」點破形勢懸殊，說明危急關頭該果斷脫身，不必拘泥繁文末節。",
                    "第二則節錄垓下突圍前項羽的心境與氣勢：即便身陷重圍、走投無路，項羽仍將敗局歸於「天之亡我，非戰之罪」，展現剛烈自負與不肯低頭的性格特質，也映照出領導者在決策與勢局上的深層啟示。"
                ],
                "glossary": [
                    {"term": "刀俎與魚肉", "meaning": "刀與砧板（俎）比喻掌握生殺大權的一方，魚肉比喻任人宰割的處境。"},
                    {"term": "大行不顧細謹", "meaning": "做大事不必拘泥於微小的禮節或細節。"},
                    {"term": "刈旗", "meaning": "砍倒軍旗。刈，割、砍。"}
                ],
                "prev_chapter": None,
                "next_chapter": {
                    "title": "太史公自序・述史本旨（精選節錄二則）",
                    "url": "https://library.ahpal.com/classical/shiji/chapter-02.html"
                },
                "related_links": [
                    {"title": "《史記・本紀精選》書首頁", "url": "https://library.ahpal.com/classical/shiji/index.html"},
                    {"title": "古典文學館藏首頁", "url": "https://library.ahpal.com/classical/index.html"},
                    {"title": "圖書館總館首頁", "url": "https://library.ahpal.com/index.html"}
                ]
            },
            {
                "slug": "chapter-02",
                "chapter_title": "太史公自序・述史本旨（精選節錄二則）",
                "is_excerpt": True,
                "excerpt_note": "此頁先收錄司馬遷自述著史緣起與「究天人之際，通古今之變」核心精神二則節錄，維持原文、導讀、詞解與導覽四段結構。",
                "canonical_path": "https://library.ahpal.com/classical/shiji/chapter-02.html",
                "original_text": [
                    "先人有言：「自周公卒五百歲而有孔子。孔子卒後至於今五百歲，有能紹明世，正《易傳》，繼《春秋》，本《詩》《書》《禮》《樂》之際，意在斯乎？意在斯乎！小子何敢讓焉。」",
                    "亦欲以究天人之際，通古今之變，成一家之言。"
                ],
                "guide_paragraphs": [
                    "司馬遷在自序中把修史視為承續文化命脈的使命：從周公到孔子、再從孔子到自身，以五百年為尺度串起典籍傳承，把個人寫作與歷史責任緊密扣合。",
                    "「究天人之際，通古今之變，成一家之言」則濃縮了《史記》的史學格局：既考察自然天道與人事互動的關聯，也贯通古今演變的脈絡，最終形成具有獨立見解與體系的史著。"
                ],
                "glossary": [
                    {"term": "紹明世", "meaning": "繼承並發揚前代典籍與文化精神。"},
                    {"term": "究天人之際", "meaning": "探究自然運行與人類行事之間的關係。"},
                    {"term": "通古今之變", "meaning": "貫通歷代政局、制度與世態的演變规律。"}
                ],
                "prev_chapter": {
                    "title": "項羽本紀・鴻門與垓下（精選節錄二則）",
                    "url": "https://library.ahpal.com/classical/shiji/chapter-01.html"
                },
                "next_chapter": None,
                "related_links": [
                    {"title": "《史記・本紀精選》書首頁", "url": "https://library.ahpal.com/classical/shiji/index.html"},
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
            "古典文學 · 公版典籍（論語 3 章・唐詩精選 4 篇）",
            "古典文學 · 公版典籍（論語 3 章・唐詩 4 篇・史記 2 篇）",
            1,
        )
        root_html = root_html.replace(
            "<p>《論語》前三章與《唐詩三百首・精選》前四篇（五絕、七絕、五律）已生成驗收，原文與導讀切開，先驗收再凍結。</p>",
            "<p>《論語》前三章、《唐詩三百首》四篇與《史記》首批二篇已生成驗收，原文與導讀切開，先驗收再凍結。</p>",
            1,
        )
        root_idx_path.write_text(root_html, encoding="utf-8")
        print("[SEED] 已同步更新總館首頁古典卡片為論語 3 章・唐詩 4 篇・史記 2 篇")


if __name__ == "__main__":
    run_seed()
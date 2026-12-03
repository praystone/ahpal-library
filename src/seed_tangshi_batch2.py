# -*- coding: utf-8 -*-
"""
種子腳本：擴充《唐詩三百首・精選》第二批（五律與七絕各二首）至
data/classical/tangshi.json，並同步更新總館首頁計數。可於本機重複執行。
"""
import json
from pathlib import Path


def run_seed(lib_root: Path = Path(r"C:\Users\User\ahpal-library")) -> None:
    json_path = lib_root / "data" / "classical" / "tangshi.json"
    root_idx_path = lib_root / "index.html"

    book = json.loads(json_path.read_text(encoding="utf-8"))
    chapters = book.get("chapters", [])

    # 讓 chapter-02 的下一章指向 chapter-03
    for ch in chapters:
        if ch.get("slug") == "chapter-02":
            ch["next_chapter"] = {
                "title": "田園與秋色（精選五律二首）",
                "url": "https://library.ahpal.com/classical/tangshi/chapter-03.html",
            }

    chap03 = {
        "slug": "chapter-03",
        "chapter_title": "田園與秋色（精選五律二首）",
        "is_excerpt": True,
        "excerpt_note": "此頁收錄王維〈山居秋暝〉與孟浩然〈過故人莊〉二首代表五言律詩，維持原文、導讀、詞解與導覽四段結構。",
        "canonical_path": "https://library.ahpal.com/classical/tangshi/chapter-03.html",
        "original_text": [
            "〈山居秋暝〉王維：空山新雨後，天氣晚來秋。明月松間照，清泉石上流。竹喧歸浣女，蓮動下漁舟。隨意春芳歇，王孫自可留。",
            "〈過故人莊〉孟浩然：故人具雞黍，邀我至田家。綠樹村邊合，青山郭外斜。開軒面場圃，把酒話桑麻。待到重陽日，還來就菊花。"
        ],
        "guide_paragraphs": [
            "〈山居秋暝〉以秋雨初晴的山村傍晚為背景，先寫明月照松、清泉流石的靜謐畫面，再用竹林笑語與蓮葉搖動帶出浣女歸來、漁舟順流的生活氣息，動靜相映，展現詩人對山林清幽生活的安頓與自得。",
            "〈過故人莊〉則用家常口吻寫訪友聚餐的真摯情誼：從村邊綠樹、城外青山的自然景致，寫到推開窗戶面對打穀場與菜園、舉杯閒聊農事桑麻，最後自然約定重陽賞菊再聚，通篇質樸親切而不見雕琢。"
        ],
        "glossary": [
            {"term": "秋暝（qiū míng）", "meaning": "秋天的傍晚。暝，日落、黃昏。"},
            {"term": "浣女（huàn nǚ）", "meaning": "在溪邊洗衣的女子。"},
            {"term": "具雞黍（jù jī shǔ）", "meaning": "準備雞肉與黃米飯，指農家款待客人的家常飯菜。"},
            {"term": "開軒面場圃", "meaning": "打開窗戶面對著打穀場與菜園。軒，窗戶。"}
        ],
        "prev_chapter": {
            "title": "邊塞與夜思（精選絕句二首）",
            "url": "https://library.ahpal.com/classical/tangshi/chapter-02.html"
        },
        "next_chapter": {
            "title": "邊關與懷古（精選七絕二首）",
            "url": "https://library.ahpal.com/classical/tangshi/chapter-04.html"
        },
        "related_links": [
            {"title": "《唐詩三百首・精選》書首頁", "url": "https://library.ahpal.com/classical/tangshi/index.html"},
            {"title": "古典文學館藏首頁", "url": "https://library.ahpal.com/classical/index.html"},
            {"title": "圖書館總館首頁", "url": "https://library.ahpal.com/index.html"}
        ]
    }

    chap04 = {
        "slug": "chapter-04",
        "chapter_title": "邊關與懷古（精選七絕二首）",
        "is_excerpt": True,
        "excerpt_note": "此頁收錄王昌齡〈出塞〉與杜牧〈泊秦淮〉二首代表七言絕句，維持原文、導讀、詞解與導覽四段結構。",
        "canonical_path": "https://library.ahpal.com/classical/tangshi/chapter-04.html",
        "original_text": [
            "〈出塞〉王昌齡：秦時明月漢時關，萬里長征人未還。但使龍城飛將在，不教胡馬度陰山。",
            "〈泊秦淮〉杜牧：煙籠寒水月籠沙，夜泊秦淮近酒家。商女不知亡國恨，隔江猶唱後庭花。"
        ],
        "guide_paragraphs": [
            "〈出塞〉開篇以「秦時明月漢時關」拉開千年歷史縱深，點出邊塞戰事自古延續、戍邊將士久征未歸的沉重；後兩句借漢代名將李廣的典故，寄託對良將鎮守邊關、早日止息戰禍的深切期盼。",
            "〈泊秦淮〉先以「煙籠寒水月籠沙」勾勒迷濛清冷的江夜畫卷，隨即由酒家傳來的〈玉樹後庭花〉曲調轉入歷史警思，借詠史諷諭晚唐權貴沉溺聲色、忘卻前朝興亡教訓的憂患意識。"
        ],
        "glossary": [
            {"term": "龍城飛將", "meaning": "指漢代名將李廣，匈奴畏稱其為「漢之飛將軍」；龍城為匈奴祭天聖地。"},
            {"term": "秦淮", "meaning": "秦淮河，流經今南京市區，唐代兩岸酒家林立。"},
            {"term": "後庭花", "meaning": "指〈玉樹後庭花〉，南朝陳後主所作樂曲，後世常視為亡國之音的代稱。"}
        ],
        "prev_chapter": {
            "title": "田園與秋色（精選五律二首）",
            "url": "https://library.ahpal.com/classical/tangshi/chapter-03.html"
        },
        "next_chapter": None,
        "related_links": [
            {"title": "《唐詩三百首・精選》書首頁", "url": "https://library.ahpal.com/classical/tangshi/index.html"},
            {"title": "古典文學館藏首頁", "url": "https://library.ahpal.com/classical/index.html"},
            {"title": "圖書館總館首頁", "url": "https://library.ahpal.com/index.html"}
        ]
    }

    by_slug = {c.get("slug"): i for i, c in enumerate(chapters)}
    for new_ch in (chap03, chap04):
        s = new_ch["slug"]
        if s in by_slug:
            chapters[by_slug[s]] = new_ch
            print(f"[SEED] 已更新既有的 {s}")
        else:
            chapters.append(new_ch)
            print(f"[SEED] 已新增 {s}")

    book["chapters"] = chapters
    json_path.write_text(json.dumps(book, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    if root_idx_path.exists():
        root_html = root_idx_path.read_text(encoding="utf-8")
        root_html = root_html.replace(
            "古典文學 · 公版典籍（論語 3 章・唐詩首批 2 篇）",
            "古典文學 · 公版典籍（論語 3 章・唐詩精選 4 篇）",
            1,
        )
        root_html = root_html.replace(
            "<p>《論語》前三章與《唐詩三百首・精選》首批篇章已生成驗收，原文與導讀切開，先驗收再凍結。</p>",
            "<p>《論語》前三章與《唐詩三百首・精選》前四篇（五絕、七絕、五律）已生成驗收，原文與導讀切開，先驗收再凍結。</p>",
            1,
        )
        root_idx_path.write_text(root_html, encoding="utf-8")
        print("[SEED] 已同步更新總館首頁古典卡片為論語 3 章・唐詩精選 4 篇")


if __name__ == "__main__":
    run_seed()
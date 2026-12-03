# -*- coding: utf-8 -*-
"""
種子腳本：擴充《史記・本紀精選》第二批（chapter-03、chapter-04）至
data/classical/shiji.json，湊足 4 篇黃金樣板供後續付費 API 批量產線參照。
"""
import json
from pathlib import Path


def run_seed(lib_root: Path = Path(r"C:\Users\User\ahpal-library")) -> None:
    json_path = lib_root / "data" / "classical" / "shiji.json"
    root_idx_path = lib_root / "index.html"

    book = json.loads(json_path.read_text(encoding="utf-8"))
    chapters = book.get("chapters", [])

    for ch in chapters:
        if ch.get("slug") == "chapter-02":
            ch["next_chapter"] = {
                "title": "高祖本紀・約法三章與大風歌（精選節錄二則）",
                "url": "https://library.ahpal.com/classical/shiji/chapter-03.html",
            }

    chap03 = {
        "slug": "chapter-03",
        "chapter_title": "高祖本紀・約法三章與大風歌（精選節錄二則）",
        "is_excerpt": True,
        "excerpt_note": "《高祖本紀》記劉邦起事至平定天下始末，此頁先收錄入關約法三章與還過沛縣唱〈大風歌〉二則代表節錄，維持原文、導讀、詞解與導覽四段結構。",
        "canonical_path": "https://library.ahpal.com/classical/shiji/chapter-03.html",
        "original_text": [
            "與父老約，法三章耳：殺人者死，傷人及盜抵罪。餘悉除去秦法。諸吏人皆案堵如故。凡吾所以來，為父老除害，非有所侵暴，無恐！",
            "高祖還歸，過沛，留。置酒沛宮，悉召故人父老子弟縱酒……酒酣，高祖擊筑，自為歌詩曰：「大風起兮雲飛揚，威加海內兮歸故鄉，安得猛士兮守四方！」"
        ],
        "guide_paragraphs": [
            "第一則呈現劉邦入關後的政治定心術：秦朝苛法讓百姓苦不堪言，劉邦廢除繁苛舊律、只立「殺人者死，傷人及盜抵罪」三條基本規則，立刻穩定民心與地方秩序，成為贏得關中支持的關鍵轉折。",
            "第二則寫開國之後的深層憂患：衣錦還鄉、君臣同樂之際，劉邦擊筑高歌〈大風歌〉，前三句氣勢豪邁，最後一句卻轉為「安得猛士兮守四方」的急切追問，道出打天下難、守天下更難的治理焦慮。"
        ],
        "glossary": [
            {"term": "案堵如故", "meaning": "安居不遷、秩序照舊。案堵，安居。"},
            {"term": "擊筑（jī zhù）", "meaning": "敲擊古代弦樂器「筑」，形似琴而頸細，以竹尺擊弦發聲。"},
            {"term": "威加海內", "meaning": "聲威覆蓋天下四海之內。"}
        ],
        "prev_chapter": {
            "title": "太史公自序・述史本旨（精選節錄二則）",
            "url": "https://library.ahpal.com/classical/shiji/chapter-02.html"
        },
        "next_chapter": {
            "title": "淮陰侯列傳・背水陣與國士無雙（精選節錄二則）",
            "url": "https://library.ahpal.com/classical/shiji/chapter-04.html"
        },
        "related_links": [
            {"title": "《史記・本紀精選》書首頁", "url": "https://library.ahpal.com/classical/shiji/index.html"},
            {"title": "古典文學館藏首頁", "url": "https://library.ahpal.com/classical/index.html"},
            {"title": "圖書館總館首頁", "url": "https://library.ahpal.com/index.html"}
        ]
    }

    chap04 = {
        "slug": "chapter-04",
        "chapter_title": "淮陰侯列傳・背水陣與國士無雙（精選節錄二則）",
        "is_excerpt": True,
        "excerpt_note": "此頁收錄蕭何月下追韓信推舉「國士無雙」與井陘之戰背水列陣置之死地而後生二則代表節錄，維持原文、導讀、詞解與導覽四段結構。",
        "canonical_path": "https://library.ahpal.com/classical/shiji/chapter-04.html",
        "original_text": [
            "何曰：「諸將易得耳。至如信者，國士無雙。王必欲長王漢中，無所事信；必欲爭天下，非信無所與計事者。顧王策安所決耳。」",
            "信曰：「兵法不曰『陷之死地而後生，置之亡地而後存』？且信非得素撫循士大夫也，此所謂『驅市人而戰之』，其勢非置之死地，使人人自為戰；今予之地，皆走，寧尚可得而用之乎！」"
        ],
        "guide_paragraphs": [
            "蕭何向劉邦力薦韓信一段，直接把用人層次與戰略目標掛鉤：若只想偏安漢中，一般將領便足夠；若要爭奪天下，就必須破格重用無可替代的核心人才，迫使決策者看清格局與用人的對應關係。",
            "井陘背水陣則展現韓信對軍心與處境的精準算計：面對臨時拼湊、缺乏長期訓練的部隊，若留退路反而容易潰散，唯有切斷退路、逼出每個人求生的專注力，才能把兵法原則轉化為實戰勝勢。"
        ],
        "glossary": [
            {"term": "國士無雙", "meaning": "一國之中最傑出、找不到第二位的頂尖人才。"},
            {"term": "素撫循", "meaning": "平日里長期安撫、訓練與建立威信。"},
            {"term": "驅市人而戰之", "meaning": "形容指揮臨時徵召、未經系統操練的平民上陣作戰。"}
        ],
        "prev_chapter": {
            "title": "高祖本紀・約法三章與大風歌（精選節錄二則）",
            "url": "https://library.ahpal.com/classical/shiji/chapter-03.html"
        },
        "next_chapter": None,
        "related_links": [
            {"title": "《史記・本紀精選》書首頁", "url": "https://library.ahpal.com/classical/shiji/index.html"},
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
            "古典文學 · 公版典籍（論語 3 章・唐詩 4 篇・史記 2 篇）",
            "古典文學 · 公版典籍（論語 3 章・唐詩 4 篇・史記 4 篇）",
            1,
        )
        root_html = root_html.replace(
            "<p>《論語》前三章、《唐詩三百首》四篇與《史記》首批二篇已生成驗收，原文與導讀切開，先驗收再凍結。</p>",
            "<p>《論語》前三章、《唐詩三百首》四篇與《史記》四篇黃金樣板已建置，原文與導讀切開，供後續批量產線參照。</p>",
            1,
        )
        root_idx_path.write_text(root_html, encoding="utf-8")
        print("[SEED] 已同步更新總館首頁古典卡片為論語 3 章・唐詩 4 篇・史記 4 篇")


if __name__ == "__main__":
    run_seed()
# -*- coding: utf-8 -*-
"""
種子腳本：擴充《論語・八佾第三（精選節錄三則）》至 data/classical/lunyu.json，
並同步更新總館首頁章節計數。可於本機重複執行。
"""
import json
from pathlib import Path


def run_seed(lib_root: Path = Path(r"C:\Users\User\ahpal-library")) -> None:
    json_path = lib_root / "data" / "classical" / "lunyu.json"
    root_idx_path = lib_root / "index.html"

    book = json.loads(json_path.read_text(encoding="utf-8"))
    chapters = book.get("chapters", [])

    for ch in chapters:
        if ch.get("slug") == "chapter-02":
            ch["next_chapter"] = {
                "title": "八佾第三（精選節錄三則）",
                "url": "https://library.ahpal.com/classical/lunyu/chapter-03.html",
            }

    chap03 = {
        "slug": "chapter-03",
        "chapter_title": "八佾第三（精選節錄三則）",
        "is_excerpt": True,
        "excerpt_note": "《八佾》全篇共二十六章，此頁先收錄禮樂分際與祭祀誠敬代表三則章句，並維持原文、導讀、詞解與導覽四段結構。",
        "canonical_path": "https://library.ahpal.com/classical/lunyu/chapter-03.html",
        "original_text": [
            "孔子謂季氏，「八佾舞於庭，是可忍也，孰不可忍也？」",
            "林放問禮之本。子曰：「大哉問！禮，與其奢也，寧儉；喪，與其易也，寧戚。」",
            "子曰：「祭如在，祭神如神在。」"
        ],
        "guide_paragraphs": [
            "《八佾》聚焦於「禮」與「樂」的秩序與精神。開篇針對季氏僭越使用天子規格的八佾舞於庭院發問，直指禮制分際若被破壞，倫理與政治秩序便失去底線；「是可忍也，孰不可忍也」不只是憤慨，更是對名實失序的警醒。",
            "林放問禮之本，孔子則把焦點從外在排場拉回內在態度：禮的實質重於鋪張，喪禮重在哀戚之情而非儀節形式；至於「祭如在，祭神如神在」，更點出祭祀的核心不在鬼神有無的辯論，而在主祭者當下的專注與誠敬之心。"
        ],
        "glossary": [
            {"term": "八佾（bā yì）", "meaning": "古代樂舞行列，一佾為八人；天子八佾、諸侯六佾、大夫四佾、士二佾。季氏為魯國大夫卻用八佾，屬於僭越。"},
            {"term": "易（yì）與戚（qī）", "meaning": "在喪禮脈絡中，易指治辦儀節、事務周全；戚指內心悲痛哀戚。"},
            {"term": "祭如在", "meaning": "參與祭祀時，彷彿祖先或對象就在眼前，展現敬意與專注。"}
        ],
        "prev_chapter": {
            "title": "為政第二（精選節錄四則）",
            "url": "https://library.ahpal.com/classical/lunyu/chapter-02.html"
        },
        "next_chapter": None,
        "related_links": [
            {"title": "《論語》書首頁", "url": "https://library.ahpal.com/classical/lunyu/index.html"},
            {"title": "古典文學館藏首頁", "url": "https://library.ahpal.com/classical/index.html"},
            {"title": "圖書館總館首頁", "url": "https://library.ahpal.com/index.html"}
        ]
    }

    existing_idx = next((i for i, c in enumerate(chapters) if c.get("slug") == "chapter-03"), None)
    if existing_idx is not None:
        chapters[existing_idx] = chap03
        print("[SEED] 已更新既有的 chapter-03")
    else:
        chapters.append(chap03)
        print("[SEED] 已新增 chapter-03")

    book["chapters"] = chapters
    json_path.write_text(json.dumps(book, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    if root_idx_path.exists():
        root_html = root_idx_path.read_text(encoding="utf-8")
        root_html = root_html.replace(
            "古典文學 · 公版典籍（已上線 2 / 2 章）",
            "古典文學 · 公版典籍（已上線 3 / 3 章）",
            1,
        )
        root_html = root_html.replace(
            "<p>《論語》學而第一、為政第二精選節錄已上線，原文與導讀切開，先驗收再凍結。</p>",
            "<p>《論語》學而第一、為政第二、八佾第三精選節錄已上線，原文與導讀切開，先驗收再凍結。</p>",
            1,
        )
        root_idx_path.write_text(root_html, encoding="utf-8")
        print("[SEED] 已同步更新總館首頁卡片為 3 / 3 章")


if __name__ == "__main__":
    run_seed()
# -*- coding: utf-8 -*-
import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(r"C:\Users\User\ahpal-library")
HC_JSON = ROOT / "data" / "recipes" / "home_cooking.json"
R41_50_JSON = ROOT / "data" / "recipes" / "recipes_41_50.json"
RECIPES_DIR = ROOT / "recipes"


def norm_title(t: str) -> str:
    t = str(t or "").strip()
    t = re.sub(r"（.*?）|\(.*?\)", "", t)
    t = re.sub(r"^(電鍋版?|家常|台式|快手)", "", t)
    return re.sub(r"\s+", "", t).lower()


def load_json_records(path: Path, source_label: str):
    rows = []
    if not path.exists():
        print(f"[WARN] 找不到 {path}")
        return rows
    raw = json.loads(path.read_text(encoding="utf-8-sig"))
    items = raw.get("recipes", []) if isinstance(raw, dict) else raw
    for idx, it in enumerate(items):
        if not isinstance(it, dict):
            continue
        rid = it.get("id")
        slug = str(it.get("slug") or "").strip()
        title = str(it.get("title") or it.get("dish_name") or "").strip()
        rows.append({
            "src": source_label,
            "idx": idx,
            "id": rid,
            "slug": slug,
            "title": title,
            "norm": norm_title(title),
        })
    return rows


def load_html_records(rdir: Path):
    rows = []
    if not rdir.exists():
        return rows
    for hp in sorted(rdir.glob("recipe-*.html")):
        txt = hp.read_text(encoding="utf-8", errors="replace")
        m_h1 = re.search(r"<h1[^>]*>(.*?)</h1>", txt, re.IGNORECASE | re.DOTALL)
        h1 = re.sub(r"<[^>]+>", "", m_h1.group(1)).strip() if m_h1 else hp.stem
        m_num = re.search(r"recipe-(\d+)", hp.stem, re.IGNORECASE)
        num = int(m_num.group(1)) if m_num else None
        rows.append({
            "src": "recipes/*.html",
            "file": hp.name,
            "num": num,
            "slug": hp.stem,
            "title": h1,
            "norm": norm_title(h1),
        })
    return rows


def main():
    json_rows = load_json_records(HC_JSON, "home_cooking.json") + load_json_records(R41_50_JSON, "recipes_41_50.json")
    html_rows = load_html_records(RECIPES_DIR)

    print(f"=== JSON 紀錄總數：{len(json_rows)} 筆 | HTML 檔案總數：{len(html_rows)} 份 ===")

    # 1. 列出 1~50 對應狀態
    by_num = defaultdict(list)
    for r in json_rows:
        if isinstance(r["id"], int):
            by_num[r["id"]].append(f"JSON({r['src']}): {r['title']} [{r['slug']}]")
    for h in html_rows:
        if isinstance(h["num"], int):
            by_num[h["num"]].append(f"HTML({h['file']}): {h['title']}")

    print("\n--- 1 ~ 50 逐號對照 ---")
    for n in range(1, 51):
        entries = by_num.get(n, [])
        status = " | ".join(entries) if entries else "[缺漏]"
        print(f"#{n:02d}: {status}")

    # 2. 檢查重複 slug / id
    slug_map = defaultdict(list)
    for r in json_rows:
        if r["slug"]:
            slug_map[r["slug"]].append(f"{r['src']}#{r['idx']}({r['title']})")
    dup_slugs = {k: v for k, v in slug_map.items() if len(v) > 1}
    print("\n--- 重複 slug 檢查 ---")
    if dup_slugs:
        for k, v in dup_slugs.items():
            print(f"[重複 slug] {k} -> {v}")
    else:
        print("無重複 slug。")

    # 3. 檢查完全相同標題
    exact_title_map = defaultdict(list)
    for r in json_rows:
        if r["title"]:
            exact_title_map[r["title"].strip()].append(f"{r['src']}({r['slug']})")
    for h in html_rows:
        if h["title"]:
            exact_title_map[h["title"].strip()].append(f"{h['file']}")
    dup_exact = {k: v for k, v in exact_title_map.items() if len(v) > 1}
    print("\n--- 完全相同標題檢查 ---")
    if dup_exact:
        for k, v in dup_exact.items():
            print(f"[同名] {k} -> {v}")
    else:
        print("無完全相同標題。")

    # 4. 檢查去括號/去前綴後的相似菜名（例如九層塔煎蛋 vs 九層塔炒蛋、三杯杏鮑菇）
    norm_map = defaultdict(list)
    for r in json_rows:
        if r["norm"]:
            norm_map[r["norm"]].append(f"{r['src']}:{r['title']}({r['slug']})")
    for h in html_rows:
        if h["norm"]:
            norm_map[h["norm"]].append(f"HTML:{h['title']}({h['file']})")
    dup_norm = {k: v for k, v in norm_map.items() if len(v) > 1}
    print("\n--- 相似／同食材主菜名疑似重複檢查 ---")
    if dup_norm:
        for k, v in dup_norm.items():
            print(f"[相似核心: {k}] -> {v}")
    else:
        print("無相似核心菜名。")


if __name__ == "__main__":
    main()
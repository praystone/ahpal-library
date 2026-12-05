
#AI真懶惰連序頭都不寫
#yt_id_probe_sync.py  雅寶食譜YT同步大權 V 1.1
# -*- coding: utf-8 -*-
import argparse
import json
import os
import re
import sys
import tempfile
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

LIB_DIR = Path(__file__).resolve().parent
if str(LIB_DIR) not in sys.path:
    sys.path.insert(0, str(LIB_DIR))

import recipe_video_anchor_menu as menu  # noqa: E402

DEFAULT_CHANNEL_ID = "UC5tmPGcez6ZRlSc1QtQGpqw"
RSS_URL_TEMPLATE = "https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}"

# 食譜自動同步進 curated.json 的路徑（可用環境變數覆寫）
CURATED_JSON_PATH = Path(
    os.environ.get("AHPAL_CURATED_JSON", r"C:\Users\User\ahpal-static\curated.json")
)


def _atomic_write_json(target_path: Path, payload) -> None:
    """使用暫存檔 + os.replace 原子寫入 JSON，避免寫檔中斷損毀目標檔案。"""
    target_path.parent.mkdir(parents=True, exist_ok=True)
    serialized = json.dumps(payload, ensure_ascii=False, indent=2)

    tmp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=str(target_path.parent),
            prefix=f".{target_path.name}.",
            suffix=".tmp",
            delete=False,
        ) as tf:
            tmp_path = Path(tf.name)
            tf.write(serialized)
            tf.flush()
            os.fsync(tf.fileno())

        os.replace(str(tmp_path), str(target_path))
        tmp_path = None
    finally:
        if tmp_path is not None and tmp_path.exists():
            try:
                tmp_path.unlink()
            except Exception:
                pass


def sync_recipes_to_curated(
    curated_path: Path = CURATED_JSON_PATH,
    recipes_path: Path | None = None,
) -> int:
    """
    把 home_cooking.json 的食譜同步進 curated.json（以 url 去重）。
    - 新食譜：新增一筆 {title, url, desc}
    - 舊食譜：title 或 desc 有變更時更新
    - 沒變更：跳過
    回傳實際變更的筆數。
    """
    recipes_file = Path(recipes_path) if recipes_path else Path(menu.JSON_PATH)
    curated_file = Path(curated_path)

    if not recipes_file.exists():
        return 0

    # 讀 curated.json（不存在或格式錯誤時視為空清單）
    if curated_file.exists():
        try:
            curated = json.loads(curated_file.read_text(encoding="utf-8"))
        except Exception:
            curated = []
    else:
        curated = []
    if not isinstance(curated, list):
        curated = []

    # 讀 home_cooking.json
    try:
        raw_recipes = json.loads(recipes_file.read_text(encoding="utf-8"))
    except Exception:
        return 0
    recipes = raw_recipes if isinstance(raw_recipes, list) else raw_recipes.get("recipes", [])
    if not isinstance(recipes, list):
        return 0

    by_url = {
        str(item.get("url", "")).strip(): item
        for item in curated
        if isinstance(item, dict) and str(item.get("url", "")).strip()
    }

    changed = 0
    for idx, r in enumerate(recipes, 1):
        if not isinstance(r, dict):
            continue
        slug = str(r.get("slug") or f"recipe-{idx:02d}").strip()
        title = str(
            r.get("title") or r.get("name") or r.get("dish_name") or slug
        ).strip()
        desc = str(
            r.get("desc")
            or r.get("description")
            or r.get("summary")
            or f"雅寶圖書館家常與電鍋料理實戰：{title}"
        ).strip()
        url = f"https://library.ahpal.com/recipes/{slug}.html"

        if url in by_url:
            entry = by_url[url]
            if entry.get("title") != title or entry.get("desc") != desc:
                entry["title"] = title
                entry["desc"] = desc
                changed += 1
        else:
            new_entry = {"title": title, "url": url, "desc": desc}
            curated.append(new_entry)
            by_url[url] = new_entry
            changed += 1

    if changed > 0:
        try:
            _atomic_write_json(curated_file, curated)
        except Exception as exc:
            print(f"[WARN] 寫入 curated.json 失敗：{exc}")
            return 0

    return changed


def fetch_channel_videos_rss(channel_id: str, timeout: int = 20) -> list[dict]:
    url = RSS_URL_TEMPLATE.format(channel_id=channel_id)
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) ahpal-probe/1.0"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        xml_bytes = resp.read()

    root = ET.fromstring(xml_bytes)
    ns = {
        "atom": "http://www.w3.org/2005/Atom",
        "yt": "http://www.youtube.com/xml/schemas/2015",
    }
    videos: list[dict] = []
    for entry in root.findall("atom:entry", ns):
        vid_el = entry.find("yt:videoId", ns)
        title_el = entry.find("atom:title", ns)
        pub_el = entry.find("atom:published", ns)
        vid = (vid_el.text or "").strip() if vid_el is not None else ""
        title = (title_el.text or "").strip() if title_el is not None else ""
        published = (pub_el.text or "").strip() if pub_el is not None else ""
        if vid and menu.YT_ID_RE.match(vid) and title:
            videos.append({"video_id": vid, "title": title, "published": published})
    return videos


def normalize_text(text: str) -> str:
    cleaned = re.sub(r"【[^】]*】|（[^）]*）|\([^)]*\)", " ", text)
    cleaned = re.sub(r"[｜|／/、，,。！!？?：:（）()\[\]\-—\s]+", "", cleaned)
    return cleaned.lower()


def match_video_for_recipe(rec: dict, idx: int, videos: list[dict]) -> dict | None:
    dish_title = menu.get_recipe_title(rec)
    norm_dish = normalize_text(dish_title)
    core_dish = normalize_text(re.sub(r"（[^）]*）|\([^)]*\)", "", dish_title))
    slug = str(rec.get("slug") or "").lower()

    num_match = re.search(r"(\d{1,2})", slug)
    recipe_num = f"{int(num_match.group(1)):02d}" if num_match else f"{idx:02d}"

    for candidate in (norm_dish, core_dish):
        if not candidate:
            continue
        for v in videos:
            norm_v = normalize_text(v["title"])
            if candidate in norm_v or norm_v in candidate:
                return v

    for v in videos:
        v_lower = v["title"].lower()
        if dish_title and dish_title.lower() in v_lower:
            return v
        if f"recipe-{recipe_num}" in v_lower or f"#{recipe_num}" in v_lower:
            return v

    return None


def get_recipes_list(data) -> list[dict]:
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        recipes = data.get("recipes")
        if isinstance(recipes, list):
            return recipes
    return []


def main() -> None:
    parser = argparse.ArgumentParser(description="全自動探針抓取 YouTube 影片 ID 並回填食譜錨點")
    parser.add_argument("--channel-id", default=os.environ.get("YT_CHANNEL_ID", DEFAULT_CHANNEL_ID))
    parser.add_argument("--dry-run", action="store_true", help="只顯示比對結果，不寫入檔案")
    parser.add_argument("--force-sync", action="store_true", help="即使 ID 未變更也重新執行 build 與 HTML 錨點同步")
    args = parser.parse_args()

    if not menu.JSON_PATH.exists():
        print(f"[ERROR] 找不到食譜資料檔：{menu.JSON_PATH}")
        sys.exit(1)

    try:
        videos = fetch_channel_videos_rss(args.channel_id)
    except Exception as exc:
        print(f"[ERROR] 探針抓取 YouTube RSS 失敗：{exc}")
        sys.exit(1)

    print(f"[PROBE] 頻道 {args.channel_id} 取得 {len(videos)} 筆公開影片")
    data = menu.load_recipes()
    recipes = get_recipes_list(data)

    changed_count = 0
    for idx, rec in enumerate(recipes, start=1):
        dish_title = menu.get_recipe_title(rec)
        cur_id = str(rec.get("youtube_id") or "").strip()
        matched = match_video_for_recipe(rec, idx, videos)

        if not matched:
            continue

        new_id = matched["video_id"]
        if new_id != cur_id:
            print(f"[MATCH] #{idx:02d} {dish_title} -> {new_id} ({matched['title']})")
            if not args.dry_run:
                rec["youtube_id"] = new_id
                changed_count += 1

    if args.dry_run:
        print(f"[DRY-RUN] 預估更新 {changed_count} 筆食譜，未寫入任何檔案。")
        return

    if changed_count > 0:
        menu.save_recipes(data)
        print(f"[SAVE] 已更新 {changed_count} 筆 youtube_id 至 {menu.JSON_PATH}")

    # ── 自動同步食譜進 curated.json（每次寫檔後執行一次，原子寫入） ──
    synced_curated = sync_recipes_to_curated()
    if synced_curated > 0:
        print(f"[CURATED] 已同步 {synced_curated} 筆食譜變更進 {CURATED_JSON_PATH}")
    else:
        print("[CURATED] 食譜與 curated.json 已一致，無需更新。")

    if changed_count > 0 or args.force_sync:
        menu.run_pipeline()
        synced = 0
        for rec in recipes:
            yt_id = str(rec.get("youtube_id") or "").strip()
            sub_text = str(rec.get("video_subtitle") or "").strip()
            if yt_id or sub_text:
                if menu.sync_html_anchor(rec, yt_id, sub_text, "", ""):
                    synced += 1
        print(f"[SYNC] 已完成 pipeline 建置與 {synced} 份食譜 HTML 錨點同步。")
    else:
        print("[SKIP] 無新的 YouTube ID 變更，略過建置與 HTML 同步。")


if __name__ == "__main__":
    main()
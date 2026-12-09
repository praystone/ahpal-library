# -*- coding: utf-8 -*-
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

ROOT = Path(r"C:\Users\User\ahpal-library")
LIB_DIR = ROOT / "scripts" / "lib"
SRC_DIR = ROOT / "src"
JSON_PATH = ROOT / "data" / "recipes" / "home_cooking.json"
RECIPES_DIR = ROOT / "recipes"
PROMPTS_DIR = ROOT / "站長專用" / "video_prompts"
BACKUP_BASE = Path(r"C:\Users\User\ahpal-library-backup\hub")
VIDEO_CACHE_PATH = LIB_DIR / ".video_cache.json"

VALIDATE_PY = SRC_DIR / "validate_recipes_json.py"
BUILD_PY = SRC_DIR / "build_recipes.py"
SITEMAP_PY = SRC_DIR / "gen_sitemap.py"

DEFAULT_CHANNEL_ID = "UC5tmPGcez6ZRlSc1QtQGpqw"
RSS_URL_TEMPLATE = "https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}"
CURATED_JSON_PATH = Path(
    os.environ.get("AHPAL_CURATED_JSON", r"C:\Users\User\ahpal-static\curated.json")
)

ANCHOR_START = "<!-- RECIPE_VIDEO_ANCHOR:START -->"
ANCHOR_END = "<!-- RECIPE_VIDEO_ANCHOR:END -->"
YT_ID_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")
TITLE_KEYS = ("dish_name", "title", "name", "dish_title", "recipe_title")


def get_title(rec: dict) -> str:
    for k in TITLE_KEYS:
        v = rec.get(k)
        if isinstance(v, str) and v.strip():
            return v.strip()
    return str(rec.get("slug") or "").strip()


def get_slug(rec: dict, idx: int) -> str:
    s = str(rec.get("slug") or "").strip()
    return s if s else f"recipe-{idx:02d}"


def get_yt_id(rec: dict) -> str:
    raw = rec.get("youtube_id")
    return "" if raw is None else str(raw).strip()


def extract_num(slug: str, fallback: int) -> int:
    """從 slug 抓任意位數編號，抓不到就用 fallback。"""
    m = re.search(r"(\d+)", slug or "")
    return int(m.group(1)) if m else fallback


def atomic_write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=str(path.parent),
            prefix=f".{path.name}.",
            suffix=".tmp",
            delete=False,
        ) as tf:
            tmp_path = Path(tf.name)
            tf.write(text)
            tf.flush()
            os.fsync(tf.fileno())
        os.replace(str(tmp_path), str(path))
        tmp_path = None
    finally:
        if tmp_path is not None and tmp_path.exists():
            try:
                tmp_path.unlink()
            except Exception:
                pass


def backup_json() -> Path | None:
    if not JSON_PATH.exists():
        return None
    day_dir = BACKUP_BASE / datetime.now().strftime("%Y%m%d")
    day_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    bak = day_dir / f"home_cooking.json.bak_{ts}"
    shutil.copy2(JSON_PATH, bak)
    return bak


def load_book() -> dict:
    raw = json.loads(JSON_PATH.read_text(encoding="utf-8-sig"))
    if isinstance(raw, dict):
        return raw
    return {"series_title": "家常與電鍋食譜", "recipes": raw if isinstance(raw, list) else []}


def save_book(book: dict, make_backup: bool = True) -> Path | None:
    bak = None
    if make_backup:
        bak = backup_json()
        if bak:
            print(f"[備份] {bak}")
    atomic_write_text(JSON_PATH, json.dumps(book, ensure_ascii=False, indent=2) + "\n")
    return bak


def normalize_match_key(s: str, keep_digits: bool = False) -> str:
    cleaned = re.sub(r"【[^】]*】|（[^）]*）|\([^)]*\)", " ", s)
    pattern = (
        r"[｜|／/、，,。！!？?：:（）()\[\]\-—_\s]+"
        if keep_digits
        else r"[｜|／/、，,。！!？?：:（）()\[\]\-—_\s0-9]+"
    )
    cleaned = re.sub(pattern, "", cleaned)
    return cleaned.lower()


def _dir_fingerprint() -> float:
    latest = 0.0
    for target in (PROMPTS_DIR, ROOT / "memorial"):
        if not target.exists():
            continue
        for p in target.rglob("*"):
            if p.is_file():
                try:
                    mt = p.stat().st_mtime
                    if mt > latest:
                        latest = mt
                except OSError:
                    pass
    return latest


def scan_local_videos(use_cache: bool = True) -> list[Path]:
    if not ROOT.exists():
        return []
    fp = _dir_fingerprint()
    if use_cache and VIDEO_CACHE_PATH.exists():
        try:
            cached = json.loads(VIDEO_CACHE_PATH.read_text(encoding="utf-8"))
            if isinstance(cached, dict) and abs(float(cached.get("fp", -1)) - fp) < 1e-6:
                paths = [Path(x) for x in cached.get("files", []) if Path(x).exists()]
                if paths:
                    return sorted(paths)
        except Exception:
            pass

    exts = {".mp4", ".mov", ".webm", ".mkv"}
    found: list[Path] = []
    for p in ROOT.rglob("*"):
        if not p.is_file() or p.suffix.lower() not in exts:
            continue
        rel_parts = set(p.relative_to(ROOT).parts)
        if ".git" in rel_parts or "node_modules" in rel_parts or "__pycache__" in rel_parts:
            continue
        found.append(p)
    found = sorted(found)

    try:
        payload = {"fp": fp, "files": [str(p) for p in found]}
        atomic_write_text(VIDEO_CACHE_PATH, json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
    except Exception:
        pass
    return found


def match_local_videos_for_recipe(rec: dict, idx: int, all_videos: list[Path]) -> list[Path]:
    slug = get_slug(rec, idx).lower()
    num = extract_num(slug, idx)
    num_str = f"{num:02d}"
    num_raw = str(num)

    num_patterns = {
        f"recipe-{num_str}",
        f"recipe_{num_str}",
        f"recipe-{num_raw}",
        f"recipe_{num_raw}",
        f"/{num_str}-",
        f"\\{num_str}-",
        f"/{num_raw}-",
        f"\\{num_raw}-",
        f"#{num_str}",
        f"#{num_raw}",
    }

    dish = get_title(rec)
    core_dish = re.sub(r"（[^）]*）|\([^)]*\)", "", dish).strip()
    key_dish = normalize_match_key(dish)
    key_core = normalize_match_key(core_dish)

    matched: list[Path] = []
    for vf in all_videos:
        rel_low = str(vf.relative_to(ROOT)).lower().replace("\\", "/")
        key_stem = normalize_match_key(vf.stem)

        hit = False
        if slug and slug in rel_low:
            hit = True
        elif any(p in rel_low for p in num_patterns):
            hit = True
        elif key_core and len(key_core) >= 2 and (key_core in key_stem or key_stem in key_core):
            hit = True
        elif key_dish and len(key_dish) >= 2 and (key_dish in key_stem or key_stem in key_dish):
            hit = True

        if hit and vf not in matched:
            matched.append(vf)
    return matched


def inspect_html_status(slug: str) -> tuple[bool, bool, str, bool]:
    hp = RECIPES_DIR / f"{slug}.html"
    if not hp.exists():
        return False, False, "", False
    txt = hp.read_text(encoding="utf-8", errors="ignore")
    m = re.search(
        r"(?:youtube\.com/embed/|youtu\.be/|youtube-nocookie\.com/embed/)([A-Za-z0-9_-]{11})",
        txt,
    )
    emb_id = m.group(1) if m else ""
    has_embed = bool(emb_id)
    has_anchor = (ANCHOR_START in txt) and (ANCHOR_END in txt)
    return True, has_embed, emb_id, has_anchor


def run_audit(verbose: bool = True) -> dict:
    book = load_book()
    recipes = book.get("recipes", [])
    local_videos = scan_local_videos(use_cache=True)

    rows = []
    for idx, r in enumerate(recipes, start=1):
        if not isinstance(r, dict):
            continue
        slug = get_slug(r, idx)
        title = get_title(r)
        yt = get_yt_id(r)
        valid_yt = bool(yt and YT_ID_RE.fullmatch(yt))
        html_ok, has_embed, emb_id, has_anchor = inspect_html_status(slug)
        id_matched = (not valid_yt and not has_embed) or (valid_yt and emb_id == yt)
        vids = match_local_videos_for_recipe(r, idx, local_videos)
        url = str(
            r.get("canonical_path") or f"https://library.ahpal.com/recipes/{slug}.html"
        ).strip()

        rows.append(
            {
                "idx": idx,
                "slug": slug,
                "title": title,
                "url": url,
                "yt": yt,
                "valid_yt": valid_yt,
                "html_ok": html_ok,
                "has_embed": has_embed,
                "emb_id": emb_id,
                "id_matched": id_matched,
                "has_anchor": has_anchor,
                "local_videos": vids,
            }
        )

    has_yt = [x for x in rows if x["valid_yt"]]
    no_yt = [x for x in rows if not x["valid_yt"]]
    urgent_has_video_no_id = [x for x in no_yt if x["local_videos"]]
    need_video_and_id = [x for x in no_yt if not x["local_videos"]]
    yt_sync_issue = [
        x for x in has_yt if not (x["has_embed"] and x["id_matched"] and x["has_anchor"])
    ]

    if verbose:
        print("\n================ 雅寶食譜影音與 ID 總體檢 ================")
        print(
            f"總食譜數：{len(rows)} | 已有 YT ID：{len(has_yt)} | 缺 YT ID：{len(no_yt)} "
            f"| 本機掃描影片檔：{len(local_videos)}"
        )
        print(f"★ 急件（本機已有影片但缺 YT ID）：{len(urgent_has_video_no_id)} 篇")
        print(f"▲ 同步缺漏：{len(yt_sync_issue)} 篇")
        print(f"○ 待生片／待補 ID：{len(need_video_and_id)} 篇")

        if urgent_has_video_no_id:
            print("\n【1. 急件：本機已有影片但缺 YT ID】")
            for x in urgent_has_video_no_id:
                vnames = ", ".join(str(v.relative_to(ROOT)) for v in x["local_videos"])
                print(f"  #{x['idx']:02d} [{x['slug']}] {x['title']}  <-- {vnames}")

        if yt_sync_issue:
            print("\n【2. 同步缺漏：有 YT ID 但 HTML 缺播放器或錨點】")
            for x in yt_sync_issue:
                print(
                    f"  #{x['idx']:02d} [{x['slug']}] {x['title']} "
                    f"(JSON={x['yt']}, HTML={x['emb_id'] or '無'})"
                )

        if need_video_and_id:
            print("\n【3. 尚無影片也尚無 ID】")
            for x in need_video_and_id:
                print(f"  #{x['idx']:02d} [{x['slug']}] {x['title']}")

    return {
        "rows": rows,
        "local_videos": local_videos,
        "has_yt": has_yt,
        "no_yt": no_yt,
        "urgent_has_video_no_id": urgent_has_video_no_id,
        "need_video_and_id": need_video_and_id,
        "yt_sync_issue": yt_sync_issue,
    }


def print_full_list() -> None:
    """動態列出 01～{total:02d} 完整清單。"""
    info = run_audit(verbose=False)
    rows = info["rows"]
    total = len(rows)
    print(f"\n================ 01～{total:02d} 完整清單（含網址與 YouTube ID）================")
    for x in rows:
        yt_disp = x["yt"] if x["valid_yt"] else "無"
        print(f"{x['idx']:02d} | {x['title']} | {x['url']} | YouTube ID: {yt_disp}")


def build_anchor_block(rec: dict, yt_id: str, subtitle_text: str) -> str:
    dish_title = html.escape(get_title(rec))
    slug = html.escape(str(rec.get("slug") or ""))
    clean_sub = subtitle_text.strip()
    safe_sub = html.escape(clean_sub) if clean_sub else "尚未填寫字幕／旁白重點。"

    parts = [
        ANCHOR_START,
        (
            f'<section id="recipe-video-anchor" data-recipe="{slug}" '
            f'style="margin:24px 0;padding:18px;border:1px solid #cbd5e1;'
            f'border-left:4px solid #0f3d5e;border-radius:12px;background:#f8fafc;">'
        ),
        f"  <h2>字幕與重點定位｜{dish_title}</h2>",
    ]
    if yt_id:
        watch_url = f"https://www.youtube.com/shorts/{html.escape(yt_id)}"
        parts.append(
            f'  <p style="margin:8px 0;">影片定位：<a href="#sec-video">跳至上方播放器</a>｜'
            f'<a href="{watch_url}" target="_blank" rel="noopener">前往 YouTube Shorts 觀看</a></p>'
        )
    parts.append(
        '  <div style="margin-top:12px;padding:14px 16px;background:#ffffff;'
        'border:1px solid #e2e8f0;border-radius:8px;">'
        '    <div style="font-weight:700;color:#0f3d5e;margin-bottom:6px;">字幕／旁白重點</div>'
        f'    <p style="margin:0;white-space:pre-line;color:#1f2937;">{safe_sub}</p>'
        "  </div>"
    )
    parts.append("</section>")
    parts.append(ANCHOR_END)
    return "\n".join(parts)


def sync_anchor_for_recipe(rec: dict, idx: int) -> bool:
    slug = get_slug(rec, idx)
    hp = RECIPES_DIR / f"{slug}.html"
    if not hp.exists():
        return False
    yt_id = get_yt_id(rec)
    sub_text = str(rec.get("video_subtitle") or rec.get("summary") or "").strip()
    raw = hp.read_text(encoding="utf-8")
    block = build_anchor_block(rec, yt_id, sub_text)

    if ANCHOR_START in raw and ANCHOR_END in raw:
        pat = re.compile(re.escape(ANCHOR_START) + r".*?" + re.escape(ANCHOR_END), re.DOTALL)
        updated = pat.sub(block, raw, count=1)
    elif "</main>" in raw:
        updated = raw.replace("</main>", f"{block}\n</main>", 1)
    else:
        updated = raw.replace("</body>", f"{block}\n</body>", 1)

    atomic_write_text(hp, updated)
    return True


def sync_curated(book: dict) -> tuple[int, int]:
    recipes = book.get("recipes", [])
    if CURATED_JSON_PATH.exists():
        try:
            curated = json.loads(CURATED_JSON_PATH.read_text(encoding="utf-8"))
        except Exception:
            curated = []
    else:
        curated = []
    if not isinstance(curated, list):
        curated = []

    by_url = {
        str(item.get("url", "")).strip(): item
        for item in curated
        if isinstance(item, dict) and str(item.get("url", "")).strip()
    }

    valid_urls = set()
    changed = 0
    for idx, r in enumerate(recipes, 1):
        if not isinstance(r, dict):
            continue
        slug = get_slug(r, idx)
        title = get_title(r)
        desc = str(
            r.get("desc")
            or r.get("description")
            or r.get("summary")
            or f"雅寶圖書館家常與電鍋料理實戰：{title}"
        ).strip()
        url = f"https://library.ahpal.com/recipes/{slug}.html"
        valid_urls.add(url)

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

    before_len = len(curated)
    curated = [
        item
        for item in curated
        if not (
            isinstance(item, dict)
            and str(item.get("url", "")).strip().startswith("https://library.ahpal.com/recipes/")
            and str(item.get("url", "")).strip() not in valid_urls
        )
    ]
    removed = before_len - len(curated)

    if changed > 0 or removed > 0:
        atomic_write_text(CURATED_JSON_PATH, json.dumps(curated, ensure_ascii=False, indent=2) + "\n")
    return changed, removed


def sync_video_packs(book: dict) -> int:
    if not PROMPTS_DIR.exists():
        return 0
    updated_cnt = 0
    for idx, r in enumerate(book.get("recipes", []), start=1):
        if not isinstance(r, dict):
            continue
        yt = get_yt_id(r)
        if not YT_ID_RE.fullmatch(yt):
            continue
        slug = get_slug(r, idx)
        num = extract_num(slug, idx)
        num2 = f"{num:02d}"
        md_path = PROMPTS_DIR / f"recipe-{num2}-video-pack.md"
        if not md_path.exists():
            continue
        content = md_path.read_text(encoding="utf-8")
        embed_block = (
            f"\n\n### 🎬 12秒精華預覽\n<div class=\"video-container\">\n"
            f"  <iframe src=\"https://www.youtube.com/embed/{yt}\" frameborder=\"0\" "
            f'allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; '
            f'picture-in-picture" allowfullscreen></iframe>\n</div>\n'
        )
        if "### 🎬 12秒精華預覽" in content:
            new_content = re.sub(
                r"### 🎬 12秒精華預覽.*?(?=\n\n#|\Z)",
                embed_block.strip(),
                content,
                flags=re.DOTALL,
            )
        else:
            new_content = content + embed_block
        if new_content != content:
            atomic_write_text(md_path, new_content)
            updated_cnt += 1
    return updated_cnt


def run_build_and_sync_all(last_bak: Path | None = None) -> bool:
    try:
        if VALIDATE_PY.exists():
            subprocess.run([sys.executable, "-X", "utf8", str(VALIDATE_PY)], cwd=str(ROOT), check=True)
        if BUILD_PY.exists():
            subprocess.run([sys.executable, "-X", "utf8", str(BUILD_PY)], cwd=str(ROOT), check=True)
    except subprocess.CalledProcessError as exc:
        print(f"[建置失敗，同步中止] 子程序結束碼 {exc.returncode}：{exc}")
        if last_bak:
            print(f"[備份保留] 可參考備份檔：{last_bak}")
        return False

    book = load_book()
    anchor_cnt = 0
    for idx, r in enumerate(book.get("recipes", []), start=1):
        if isinstance(r, dict) and YT_ID_RE.fullmatch(get_yt_id(r)):
            if sync_anchor_for_recipe(r, idx):
                anchor_cnt += 1

    c_cnt, r_cnt = sync_curated(book)
    p_cnt = sync_video_packs(book)
    print(
        f"[完成同步] 字幕錨點: {anchor_cnt} 篇 | curated 變更: {c_cnt} 筆 / 清理孤兒: {r_cnt} 筆 "
        f"| video-pack 更新: {p_cnt} 份"
    )
    return True


def fetch_rss_videos(channel_id: str) -> list[dict]:
    url = RSS_URL_TEMPLATE.format(channel_id=channel_id)
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 ahpal-hub/1.0"})
        with urllib.request.urlopen(req, timeout=20) as resp:
            status = getattr(resp, "status", 200)
            if status != 200:
                print(f"[警告] YouTube RSS 回傳狀態碼 {status}")
                return []
            xml_bytes = resp.read()
        root = ET.fromstring(xml_bytes)
    except Exception as exc:
        print(f"[警告] 抓取或解析 YouTube RSS 失敗：{exc}")
        return []

    ns = {
        "atom": "http://www.w3.org/2005/Atom",
        "yt": "http://www.youtube.com/xml/schemas/2015",
    }
    out = []
    for entry in root.findall("atom:entry", ns):
        vid_el = entry.find("yt:videoId", ns)
        title_el = entry.find("atom:title", ns)
        vid = (vid_el.text or "").strip() if vid_el is not None else ""
        title = (title_el.text or "").strip() if title_el is not None else ""
        if vid and YT_ID_RE.fullmatch(vid) and title:
            out.append({"video_id": vid, "title": title})
    return out


def run_rss_probe(dry_run: bool = False, channel_id: str = DEFAULT_CHANNEL_ID) -> None:
    videos = fetch_rss_videos(channel_id)
    print(f"[RSS] 頻道 {channel_id} 取得 {len(videos)} 筆公開影片")
    if not videos:
        return

    book = load_book()
    recipes = book.get("recipes", [])
    matched_changes = 0
    last_bak = None

    for idx, r in enumerate(recipes, start=1):
        if not isinstance(r, dict):
            continue
        title = get_title(r)
        cur_id = get_yt_id(r)
        slug = get_slug(r, idx).lower()
        num = extract_num(slug, idx)
        num2 = f"{num:02d}"

        k_dish = normalize_match_key(title, keep_digits=False)
        k_core = normalize_match_key(
            re.sub(r"（[^）]*）|\([^)]*\)", "", title), keep_digits=False
        )

        candidates = []
        for v in videos:
            kv = normalize_match_key(v["title"], keep_digits=False)
            vl = v["title"].lower()
            score = 0
            if k_core and kv == k_core:
                score = 4
            elif k_dish and kv == k_dish:
                score = 3
            elif k_core and (k_core in kv or kv in k_core):
                score = 2
            elif k_dish and (k_dish in kv or kv in k_dish):
                score = 1
            elif (
                f"recipe-{num2}" in vl
                or f"#{num2}" in vl
                or f"recipe-{num}" in vl
                or f"#{num}" in vl
            ):
                score = 1
            if score:
                candidates.append((score, v))

        candidates.sort(key=lambda t: t[0], reverse=True)
        if not candidates:
            found_v = None
        elif len(candidates) == 1 or candidates[0][0] > candidates[1][0]:
            found_v = candidates[0][1]
        else:
            found_v = None
            print(f"  [略過] #{idx:02d} {title} 有多筆同分候選，請人工確認")

        if found_v and found_v["video_id"] != cur_id:
            print(f"  [比對] #{idx:02d} {title} -> {found_v['video_id']} ({found_v['title']})")
            matched_changes += 1
            if not dry_run:
                r["youtube_id"] = found_v["video_id"]

    if dry_run:
        print(f"[DRY-RUN] 預估可更新 {matched_changes} 筆（未寫入檔案）。")
        return

    if matched_changes > 0:
        last_bak = save_book(book, make_backup=True)
        run_build_and_sync_all(last_bak=last_bak)
    else:
        print("[RSS] 沒有新的 YouTube ID 需要寫入。")


def batch_set_ids() -> None:
    print(
        "\n請輸入要補的編號與 11 碼 YouTube ID"
        "（可用逗號分隔，例如：21=xxxxxxxxxxx, 31=yyyyyyyyyyy）："
    )
    raw_in = input("> ").strip()
    if not raw_in:
        print("已取消。")
        return

    pairs = re.findall(
        r"(?:recipe-)?0*(\d+)\s*[:=]\s*([A-Za-z0-9_-]{11})(?![A-Za-z0-9_-])",
        raw_in,
        flags=re.IGNORECASE,
    )
    pairs = [(n, v) for n, v in pairs if YT_ID_RE.fullmatch(v)]
    if not pairs:
        print("[錯誤] 無法辨識有效 11 碼配對，格式需為：編號=11碼ID。")
        return

    book = load_book()
    recipes = book.get("recipes", [])
    id_map = {int(n): vid for n, vid in pairs}
    updated = 0

    for idx, r in enumerate(recipes, start=1):
        if idx in id_map and isinstance(r, dict):
            r["youtube_id"] = id_map[idx]
            print(f"  [設定] #{idx:02d} {get_title(r)} -> {id_map[idx]}")
            updated += 1

    if updated > 0:
        last_bak = save_book(book, make_backup=True)
        run_build_and_sync_all(last_bak=last_bak)


def single_edit() -> None:
    book = load_book()
    recipes = book.get("recipes", [])
    total = len(recipes)
    q = input(f"\n輸入編號 (1-{total})、slug 或菜名關鍵字：").strip()
    if not q:
        return

    target = None
    if q.isdigit():
        num = int(q)
        if 1 <= num <= total:
            target = (num, recipes[num - 1])
    if target is None:
        ql = q.lower()
        for idx, r in enumerate(recipes, start=1):
            if isinstance(r, dict) and (
                ql == get_slug(r, idx).lower() or ql in get_title(r).lower()
            ):
                target = (idx, r)
                break

    if target is None:
        print("[查無符合食譜]")
        return

    idx, r = target
    cur_yt = get_yt_id(r)
    print(f"\n選定 #{idx:02d} [{get_slug(r, idx)}] {get_title(r)}（目前 ID: {cur_yt or '無'}）")
    new_yt = input("輸入新的 11 碼 YouTube ID（Enter 保留）：").strip()
    yt_changed = False
    if new_yt:
        if not YT_ID_RE.fullmatch(new_yt):
            print("[錯誤] YouTube ID 必須是嚴格 11 碼。")
            return
        if new_yt != cur_yt:
            r["youtube_id"] = new_yt
            yt_changed = True

    new_sub = input("輸入新的字幕／旁白重點（Enter 保留）：").strip()
    sub_changed = False
    if new_sub and new_sub != str(r.get("video_subtitle") or "").strip():
        r["video_subtitle"] = new_sub
        sub_changed = True

    if not yt_changed and not sub_changed:
        print("[未變更] 內容與原本相同。")
        return

    last_bak = save_book(book, make_backup=True)
    if yt_changed:
        run_build_and_sync_all(last_bak=last_bak)
    else:
        if sync_anchor_for_recipe(r, idx):
            print(f"[完成] 已更新 [{get_slug(r, idx)}] 字幕重點並同步錨點（未觸發全量重建）。")


def update_sitemap_and_git_status() -> None:
    if SITEMAP_PY.exists():
        try:
            subprocess.run([sys.executable, "-X", "utf8", str(SITEMAP_PY)], cwd=str(ROOT), check=True)
        except subprocess.CalledProcessError as exc:
            print(f"[警告] 更新 sitemap.xml 失敗（結束碼 {exc.returncode}）")
    print("\n--- git status -s ---")
    subprocess.run(["git", "status", "-s"], cwd=str(ROOT), check=False)


def main() -> None:
    while True:
        book = load_book()
        recipes = book.get("recipes", [])
        total = len(recipes) if isinstance(recipes, list) else 0
        print("\n========================================================")
        print("  雅寶圖書館｜食譜影片、ID 缺漏與同步互動總控臺")
        print(f"  目前食譜總數：{total} 筆")
        print("========================================================")
        print("  1. 總體檢：看哪些有 ID、哪些缺 ID、哪些急件有影片待補 ID")
        print(f"  2. 列出 01～{total:02d} 完整清單（含遠端網址與 YouTube ID / 無）")
        print("  3. 跑 YouTube RSS 探針（先乾跑預覽）")
        print("  4. 跑 YouTube RSS 探針（正式寫入並同步網頁/curated/產包）")
        print("  5. 批次補入多個 YouTube ID（例如 21=ID1, 31=ID2）")
        print("  6. 單篇設定 YouTube ID / 字幕重點並同步")
        print("  7. 強制全量重建 HTML + 同步所有有效 ID 的字幕錨點 / curated / video-pack")
        print("  8. 更新 sitemap.xml 並查看 git status")
        print("  q. 離開")

        sel = input("\n請選擇功能編號：").strip().lower()
        if sel == "q":
            print("已離開總控臺。")
            break
        elif sel == "1":
            run_audit(verbose=True)
        elif sel == "2":
            print_full_list()
        elif sel == "3":
            run_rss_probe(dry_run=True)
        elif sel == "4":
            run_rss_probe(dry_run=False)
        elif sel == "5":
            batch_set_ids()
        elif sel == "6":
            single_edit()
        elif sel == "7":
            run_build_and_sync_all()
        elif sel == "8":
            update_sitemap_and_git_status()
        else:
            if len(sel) > 3 or any(c in sel for c in " \\/:：="):
                print("⚠️ 這看起來像命令列指令，不是選單編號。請先按 q 離開，再到 PowerShell 執行。")
            else:
                print("請輸入 1～8 或 q。")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n已中斷。")
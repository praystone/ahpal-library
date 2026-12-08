# -*- coding: utf-8 -*-
import json
import re
import shutil
from datetime import datetime
from pathlib import Path

ROOT = Path(r"C:\Users\User\ahpal-library")
BAK_ROOT = Path(r"C:\Users\User\ahpal-backups\recipe-08-24")
HC_JSON = ROOT / "data" / "recipes" / "home_cooking.json"
R08_HTML = ROOT / "recipes" / "recipe-08.html"
R24_HTML = ROOT / "recipes" / "recipe-24.html"

R08_EXTRA_P = "喜歡帶皮雞腿的濃郁口感，這道是原版；想看清爽去骨版本，請見 電鍋剝皮辣椒雞湯（去骨清爽版）。"
R24_NEW_TITLE = "電鍋剝皮辣椒雞湯（去骨清爽版）"
R24_EXTRA_P = "與 #08 帶皮雞腿版本不同，這道用去骨雞腿、湯頭更清爽，適合怕油膩的人。"


def backup_files(ts: str) -> None:
    target_dir = BAK_ROOT / ts
    target_dir.mkdir(parents=True, exist_ok=True)
    for p in (HC_JSON, R08_HTML, R24_HTML):
        if p.exists():
            shutil.copy2(p, target_dir / p.name)
    print(f"[OK] 已備份至：{target_dir}")


def update_json() -> None:
    if not HC_JSON.exists():
        print(f"[WARN] 找不到 {HC_JSON}")
        return
    data = json.loads(HC_JSON.read_text(encoding="utf-8-sig"))
    items = data.get("recipes", []) if isinstance(data, dict) else data
    changed = 0
    for it in items:
        if not isinstance(it, dict):
            continue
        slug = str(it.get("slug", "")).strip()
        rid = str(it.get("id", "")).strip()
        if slug == "recipe-08" or rid == "RECIPE-08":
            hook = str(it.get("hook", "")).strip()
            if R08_EXTRA_P not in hook:
                it["hook"] = (hook + " " + R08_EXTRA_P).strip()
                changed += 1
        elif slug == "recipe-24" or rid == "RECIPE-24":
            it["title"] = R24_NEW_TITLE
            hook = str(it.get("hook", "")).strip()
            if R24_EXTRA_P not in hook:
                it["hook"] = (hook + " " + R24_EXTRA_P).strip()
            changed += 1

    if changed:
        out_str = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
        HC_JSON.write_text(out_str, encoding="utf-8")
        print(f"[OK] 已更新 {HC_JSON.name}（命中 {changed} 筆）")


def ensure_canonical(html_text: str, expected_url: str) -> str:
    canon_tag = f'<link rel="canonical" href="{expected_url}">'
    if re.search(r'<link\s+rel=["\']canonical["\']', html_text, flags=re.IGNORECASE):
        return re.sub(
            r'<link\s+rel=["\']canonical["\'][^>]*>',
            canon_tag,
            html_text,
            count=1,
            flags=re.IGNORECASE,
        )
    return re.sub(r"</head>", canon_tag + "\n</head>", html_text, count=1, flags=re.IGNORECASE)


def append_to_sec_intro(html_text: str, extra_sentence: str) -> str:
    if extra_sentence in html_text:
        return html_text

    def _repl_sec(m: re.Match) -> str:
        sec_body = m.group(1)
        if re.search(r"<p[^>]*>.*?</p>", sec_body, flags=re.DOTALL):
            sec_body = re.sub(
                r"(<p[^>]*>)(.*?)(</p>)",
                lambda pm: f"{pm.group(1)}{pm.group(2)} {extra_sentence}{pm.group(3)}",
                sec_body,
                count=1,
                flags=re.DOTALL,
            )
        else:
            sec_body = sec_body + f"\n    <p>{extra_sentence}</p>"
        return f'<section id="sec-intro">{sec_body}</section>'

    updated, n = re.subn(
        r'<section\s+id=["\']sec-intro["\'][^>]*>(.*?)</section>',
        _repl_sec,
        html_text,
        count=1,
        flags=re.DOTALL | re.IGNORECASE,
    )
    return updated if n > 0 else html_text


def update_r08_html() -> None:
    if not R08_HTML.exists():
        print(f"[WARN] 找不到 {R08_HTML}")
        return
    txt = R08_HTML.read_text(encoding="utf-8")
    txt = ensure_canonical(txt, "https://library.ahpal.com/recipes/recipe-08.html")
    txt = append_to_sec_intro(txt, R08_EXTRA_P)
    R08_HTML.write_text(txt, encoding="utf-8")
    print(f"[OK] 已更新 {R08_HTML.name}")


def update_r24_html() -> None:
    if not R24_HTML.exists():
        print(f"[WARN] 找不到 {R24_HTML}")
        return
    txt = R24_HTML.read_text(encoding="utf-8")
    txt = ensure_canonical(txt, "https://library.ahpal.com/recipes/recipe-24.html")
    txt = append_to_sec_intro(txt, R24_EXTRA_P)

    # 更新 <title> 開頭菜名
    txt = re.sub(
        r"(<title>)電鍋剝皮辣椒雞湯(｜| - |\s*<)",
        lambda m: f"{m.group(1)}{R24_NEW_TITLE}{m.group(2)}",
        txt,
        count=1,
    )
    # 更新 <h1>
    txt = re.sub(
        r"(<h1[^>]*>)電鍋剝皮辣椒雞湯(</h1>)",
        lambda m: f"{m.group(1)}{R24_NEW_TITLE}{m.group(2)}",
        txt,
        count=1,
        flags=re.DOTALL,
    )
    # 更新 JSON-LD 裡的 headline / name
    txt = txt.replace("電鍋剝皮辣椒雞湯｜", f"{R24_NEW_TITLE}｜")

    R24_HTML.write_text(txt, encoding="utf-8")
    print(f"[OK] 已更新 {R24_HTML.name}")


def main() -> None:
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_files(ts)
    update_json()
    update_r08_html()
    update_r24_html()
    print("[DONE] #08 與 #24 差異化更新完成，各自 canonical 維持指向自身。")


if __name__ == "__main__":
    main()
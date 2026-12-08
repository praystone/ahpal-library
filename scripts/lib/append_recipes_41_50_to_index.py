# -*- coding: utf-8 -*-
import html
import json
import shutil
from pathlib import Path

ROOT = Path(r"C:\Users\User\ahpal-library")
JSON_PATH = ROOT / "data" / "recipes" / "recipes_41_50.json"
INDEX_PATH = ROOT / "recipes" / "index.html"


def build_cards_html(missing_items):
    items_html = []
    for item in missing_items:
        slug = str(item.get("slug") or "").strip()
        title = html.escape(str(item.get("title") or "").strip())
        appliance = html.escape(str(item.get("appliance") or "").strip())
        servings = html.escape(str(item.get("servings") or "").strip())
        prep_time = html.escape(str(item.get("prep_time") or "").strip())
        cook_time = html.escape(str(item.get("cook_time") or "").strip())
        url = f"https://library.ahpal.com/recipes/{html.escape(slug)}.html"
        items_html.append(
            f'    <li><a href="{url}">{title}</a>'
            f' <small style="color:#475569;">（{appliance}・{servings}・備料{prep_time}／烹調{cook_time}）</small></li>'
        )
    joined = "\n".join(items_html)
    return f"""
<!-- RECIPES_41_50_INDEX:START -->
<section id="sec-recipes-41-50" style="max-width:900px;margin:24px auto;padding:18px 22px;background:#ffffff;border:1px solid #e2e8f0;border-left:4px solid #0f3d5e;border-radius:10px;">
  <h2 style="margin:0 0 12px;font-size:1.25rem;color:#0f3d5e;">新增收錄：家常與電鍋料理（RECIPE-41 ～ RECIPE-50）</h2>
  <ul style="padding-left:20px;line-height:1.9;margin:0;">
{joined}
  </ul>
</section>
<!-- RECIPES_41_50_INDEX:END -->
"""


def main():
    if not JSON_PATH.exists():
        raise FileNotFoundError(f"找不到來源 JSON：{JSON_PATH}")
    if not INDEX_PATH.exists():
        raise FileNotFoundError(f"找不到 recipes/index.html：{INDEX_PATH}")

    items = json.loads(JSON_PATH.read_text(encoding="utf-8-sig"))
    raw_html = INDEX_PATH.read_text(encoding="utf-8")

    missing = [
        it for it in items
        if f"{it.get('slug', '')}.html" not in raw_html
    ]
    if not missing:
        print("[SKIP] recipes/index.html 已包含所有 recipe-41～50 連結，無需重複新增。")
        return

    bak_path = INDEX_PATH.with_suffix(".html.bak-41-50")
    shutil.copy2(INDEX_PATH, bak_path)

    block = build_cards_html(missing)
    lower_html = raw_html.lower()
    target_idx = lower_html.rfind("</main>")
    if target_idx == -1:
        target_idx = lower_html.rfind("</body>")
    if target_idx == -1:
        raise RuntimeError("在 recipes/index.html 找不到 </main> 或 </body> 標籤。")

    new_html = raw_html[:target_idx] + block + raw_html[target_idx:]
    INDEX_PATH.write_text(new_html, encoding="utf-8")
    print(f"[OK] 已補入 {len(missing)} 篇至 recipes/index.html（備份：{bak_path.name}）")


if __name__ == "__main__":
    main()
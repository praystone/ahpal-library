# -*- coding: utf-8 -*-
import shutil
from pathlib import Path

ROOT = Path(r"C:\Users\User\ahpal-library")
STRATEGY_DIR = ROOT / "strategy"
INDEX_PATH = STRATEGY_DIR / "index.html"
TARGET_FILE = "ahpal-library-recipes-handover-ai-v1-20261208-214007.html"

START_MARK = "<!-- HANDOVER_RECIPES_V1:START -->"
END_MARK = "<!-- HANDOVER_RECIPES_V1:END -->"

CARD_BLOCK = f"""{START_MARK}
<div class="card done">
<h3><a href="./{TARGET_FILE}">雅寶圖書館食譜體系 AI 交接手冊 v1</a></h3>
<p>聚焦家常快手與電鍋食譜資料層、單篇 HTML 結構、索引增量補入、12 秒短影音批次提示詞、影片 ID 回填與十條可驗收 AI 交接硬規則。</p>
<p class="status-ok">✅ 已上線 · <a href="./{TARGET_FILE}">閱讀交接手冊 →</a></p>
</div>
{END_MARK}
"""


def main():
    if not INDEX_PATH.exists():
        raise FileNotFoundError(f"找不到 {INDEX_PATH}")
    if not (STRATEGY_DIR / TARGET_FILE).exists():
        raise FileNotFoundError(f"找不到目標交接檔：{STRATEGY_DIR / TARGET_FILE}")

    raw = INDEX_PATH.read_text(encoding="utf-8")
    if TARGET_FILE in raw or START_MARK in raw:
        print(f"[SKIP] {INDEX_PATH} 已包含 {TARGET_FILE}，未重複新增。")
        return

    anchor = '<h2 class="section-title">📺 YouTube 數據與短影音策略</h2>'
    idx = raw.find(anchor)
    if idx == -1:
        raise RuntimeError("在 strategy/index.html 找不到「YouTube 數據與短影音策略」區塊錨點。")

    bak_path = INDEX_PATH.with_name("index.html.bak-handover-v1")
    shutil.copy2(INDEX_PATH, bak_path)

    updated = raw[:idx] + CARD_BLOCK + "\n" + raw[idx:]
    INDEX_PATH.write_text(updated, encoding="utf-8")
    print(f"[OK] 已將 {TARGET_FILE} 補入 {INDEX_PATH}（備份：{bak_path.name}）")


if __name__ == "__main__":
    main()
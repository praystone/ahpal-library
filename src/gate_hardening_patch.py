# -*- coding: utf-8 -*-
"""
gate_hardening_patch.py
用途：硬化 build_library.py 的品質閘門，防止「思考草稿寫進正文」「截斷檔」「缺尾」再發生。
特性：先備份、可重複執行（idempotent）、不呼叫任何 API。
"""
from pathlib import Path
import re, shutil, sys, datetime

TARGET = Path(r"C:\Users\User\ahpal-library\src\build_library.py")
BACKUP_DIR = Path(r"C:\Users\User\ahpal-library-backup-20261202\src")

HARD_CHECK_CODE = r'''
# ==== HARD STRUCTURE CHECK (added by gate_hardening_patch.py) ====
import re as _re

_THINKING_BLACKLIST = (
    "内容需要", "需要构思", "只输出", "要繁体", "开头的段落", "现在来写表格",
    "然后补充", "行数：", "嗯，行", "第 1 节的拆解", "然后：", "可能会用多个",
    "好。现在来写", "然后做", "先把「按了 push",
)

def assert_structurally_complete(html: str, keyword: str = "") -> None:
    """硬性結構檢查：任一項不過就 raise，拒絕寫入/放行。"""
    reasons = []
    # 1. 必須以 </html> 結尾（擋截斷）
    if not html.rstrip().lower().endswith("</html>"):
        reasons.append("檔案未以 </html> 結尾（疑似截斷）")
    # 2. 模板必備錨點
    for anchor in ("<footer", "nav-next", "參考來源", "<h1"):
        if anchor not in html:
            reasons.append(f"缺少模板錨點：{anchor}")
    # 3. h2 清單非空且 >= 5
    h2s = _re.findall(r"<h2[^>]*>(.*?)</h2>", html, _re.S)
    h2_titles = [_re.sub(r"<[^>]+>", "", t).strip() for t in h2s]
    if len(h2s) < 5:
        reasons.append(f"h2 只有 {len(h2s)} 個（<5）")
    if not any(h2_titles):
        reasons.append("h2 清單為空（解析失效或內容損壞）")
    # 4. 開頭 300 字不得殘留思考獨白
    head_plain = _re.sub(r"<[^>]+>", "", html[:400]).strip()
    for bad in _THINKING_BLACKLIST:
        if head_plain.startswith(bad) or bad in head_plain[:120]:
            reasons.append(f"開頭殘留思考獨白：{bad}")
            break
    # 5. 全文不得有裸文字規劃語（出現在標籤外的黑名單句）
    for bad in _THINKING_BLACKLIST:
        if bad in html and f">{bad}<" not in html:
            # 放寬：只擋「出現在 <p> 或標籤外、且不在 code/pre 裡」的粗略情況
            if bad in html:
                reasons.append(f"正文殘留規劃語：{bad}")
                break
    # 6. pre/code 必須成對
    if html.count("<pre") != html.count("</pre>"):
        reasons.append(f"pre 開閉不平衡：{html.count('<pre')} vs {html.count('</pre>')}")
    if html.count("<code") != html.count("</code>"):
        reasons.append(f"code 開閉不平衡：{html.count('<code')} vs {html.count('</code>')}")
    if reasons:
        raise ValueError(f"[結構硬檢查失敗] {keyword}：" + "；".join(reasons))
# ==== END HARD STRUCTURE CHECK ====
'''

def main():
    if not TARGET.exists():
        print(f"[中止] 找不到 {TARGET}")
        sys.exit(1)
    src = TARGET.read_text(encoding="utf-8")
    if "assert_structurally_complete" in src and "HARD STRUCTURE CHECK" in src:
        print("[略過] 已含硬化區塊，不重複插入。")
        return
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    bak = BACKUP_DIR / f"build_library.py.bak_{ts}"
    shutil.copy2(TARGET, bak)
    print(f"[備份] {bak}")

    # 插在檔案開頭（import 之後）最安全，函式可用於任何呼叫點
    lines = src.splitlines(keepends=True)
    insert_at = 0
    for i, ln in enumerate(lines):
        if re.match(r"^(import|from)\s", ln):
            insert_at = i + 1
        else:
            if insert_at > 0:
                break
    new_src = "".join(lines[:insert_at]) + HARD_CHECK_CODE + "".join(lines[insert_at:])
    TARGET.write_text(new_src, encoding="utf-8")
    print("[完成] 已插入 assert_structurally_complete() 硬化區塊。")
    print("[提醒] 請在寫檔前呼叫 assert_structurally_complete(html, keyword)，並把空 h2 清單視為硬失敗。")

if __name__ == "__main__":
    main()
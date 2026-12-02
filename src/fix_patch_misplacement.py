# -*- coding: utf-8 -*-
"""
fix_patch_misplacement.py
修正 patch_build_library_calls.py 造成的兩處錯置：
  1. 把 _call_part 裡「h2<min_h2 就 raise」的粗暴檢查移除，恢復成只記 warning、讓重試機制正常運作。
  2. 在 build_one 的 out_path.write_text(full_html, ...) 之前，正確插入 assert_structurally_complete(full_html, slug)。
特性：先備份、可重複執行、不呼叫 API。
"""
from pathlib import Path
import re, shutil, datetime, sys

TARGET = Path(r"C:\Users\User\ahpal-library\src\build_library.py")
BACKUP_DIR = Path(r"C:\Users\User\ahpal-library-backup-20261202\src")

def main():
    if not TARGET.exists():
        print(f"[中止] 找不到 {TARGET}"); sys.exit(1)
    src = TARGET.read_text(encoding="utf-8")
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    bak = BACKUP_DIR / f"build_library.py.fixmis_bak_{ts}"
    shutil.copy2(TARGET, bak)
    print(f"[備份] {bak}")

    # --- 修正 1：移除插錯的 raise（只移除「緊接在 h2清單 append 後的 raise」）---
    pattern1 = re.compile(
        r'(?P<indent>[ \t]*)raise ValueError\("\[閘門硬失敗\] h2清單為空，拒絕放行"\)\n'
    )
    new_src, n1 = pattern1.subn("", src)
    if n1:
        print(f"[修正1] 已移除 {n1} 處插錯的 raise（恢復重試機制）")
    else:
        print("[修正1] 未找到插錯的 raise，略過")

    # --- 修正 2：在 build_one 的 write_text(full_html) 前插入硬檢查 ---
    # 找 build_one 函式內的 out_path.write_text(full_html, encoding="utf-8")
    pat2 = re.compile(
        r'(?P<indent>[ \t]*)out_path\.write_text\(full_html,\s*encoding="utf-8"\)'
    )
    def _ins(m):
        indent = m.group("indent")
        return f'{indent}assert_structurally_complete(full_html, slug)\n{indent}out_path.write_text(full_html, encoding="utf-8")'

    new_src2, n2 = pat2.subn(_ins, new_src)
    if n2:
        print(f"[修正2] 已在 build_one 寫檔前插入 {n2} 處 assert_structurally_complete")
    else:
        print("[修正2] 未找到 out_path.write_text(full_html, ...)，請人工確認")

    TARGET.write_text(new_src2, encoding="utf-8")
    print("[完成] 修正檔已寫入。請跑 python -m py_compile 驗證語法。")

if __name__ == "__main__":
    main()
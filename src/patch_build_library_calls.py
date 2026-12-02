# -*- coding: utf-8 -*-
"""
patch_build_library_calls.py
用途：把 assert_structurally_complete() 接到 build_library.py 的兩個關鍵點。
  A. 空 h2 清單 → 升級為硬失敗（原本只 warning）
  B. 寫檔前 → 呼叫 assert_structurally_complete(html, keyword)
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

    if "assert_structurally_complete" not in src:
        print("[中止] 尚未插入 assert_structurally_complete，請先跑 gate_hardening_patch.py")
        sys.exit(1)

    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    bak = BACKUP_DIR / f"build_library.py.calls_bak_{ts}"
    shutil.copy2(TARGET, bak)
    print(f"[備份] {bak}")

    changed = 0
    lines = src.splitlines(keepends=True)

    # A. 把「h2清單為空」升級為硬失敗：找 _why.append 含 h2清單 的行，後面補 raise
    for i, ln in enumerate(lines):
        if "_why.append" in ln and "h2清單" in ln and "raise" not in lines[i+1] if i+1 < len(lines) else False:
            indent = re.match(r"^(\s*)", ln).group(1)
            lines.insert(i+1, f'{indent}raise ValueError("[閘門硬失敗] h2清單為空，拒絕放行")\n')
            changed += 1
            break

    # B. 寫檔前呼叫硬檢查：找 write_text( 或 open(..., "w") 的寫檔行，前面插 assert
    joined = "".join(lines)
    m = re.search(r"(\n\s*)(\w+)\.write_text\(", joined)
    if m and "assert_structurally_complete(" not in joined[:m.start()]:
        insert = f"{m.group(1)}assert_structurally_complete({m.group(2)}, keyword)\n"
        joined = joined[:m.start()] + insert + joined[m.start():]
        changed += 1

    if changed == 0:
        print("[略過] 未找到可插入點，請人工確認。")
        return

    TARGET.write_text(joined, encoding="utf-8")
    print(f"[完成] 已插入 {changed} 處呼叫。")

if __name__ == "__main__":
    main()
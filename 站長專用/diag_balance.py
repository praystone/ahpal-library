from pathlib import Path
import re
p = Path(r"C:\Users\User\ahpal-library\powershell\lesson-4.html")
lines = p.read_text(encoding="utf-8", errors="ignore").splitlines()
# 逐行追蹤 pre / code 堆疊，抓「還沒開就關」的行
pre_depth = 0
code_depth = 0
for i, ln in enumerate(lines, start=1):
    for m in re.finditer(r"<(/?)(pre|code)\b", ln):
        closing, tag = m.group(1), m.group(2)
        if tag == "pre":
            if closing:
                if pre_depth == 0:
                    print(f"孤兒 </pre> 行 {i}: {ln.strip()[:160]}")
                else:
                    pre_depth -= 1
            else:
                pre_depth += 1
        else:
            if closing:
                if code_depth == 0:
                    print(f"孤兒 </code> 行 {i}: {ln.strip()[:200]}")
                else:
                    code_depth -= 1
            else:
                code_depth += 1
print(f"結尾時 pre_depth={pre_depth} code_depth={code_depth}（應該都是 0）")
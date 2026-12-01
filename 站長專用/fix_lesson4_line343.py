from pathlib import Path
import re
p = Path(r"C:\Users\User\ahpal-library\powershell\lesson-4.html")
lines = p.read_text(encoding="utf-8", errors="ignore").splitlines()
i = 343 - 1
print("改前：", lines[i][:200])
print("改前尾巴：", lines[i][-120:])
# 只清這一行尾巴連續的 </code> / </pre>，句子本身不動
lines[i] = re.sub(r"(</code>|</pre>)+$", "", lines[i]).rstrip()
print("改後：", lines[i])
p.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("已寫回")
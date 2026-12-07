from pathlib import Path
p = Path(r"C:\Users\User\ahpal-library\powershell\lesson-4.html")
lines = p.read_text(encoding="utf-8", errors="ignore").splitlines()
# 1-indexed 行號，倒序刪，避免位移：先刪 346-353，再刪 147-170
for start, end in [(346, 353), (147, 170)]:
    del lines[start-1:end]
p.write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"刪除後總行數：{len(lines)}")
print("147 行附近：", lines[145:150])
print("346 行附近：", lines[344:349] if len(lines) > 349 else lines[-5:])
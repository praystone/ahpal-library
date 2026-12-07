import sys
sys.path.insert(0, r"C:\Users\User\ahpal-library\src")
import build_library as B
from pathlib import Path
import re
for p in sorted(Path(r"C:\Users\User\ahpal-library\powershell").glob("lesson-*.html")):
    raw = p.read_text(encoding="utf-8", errors="ignore")
    hits = [m for m in B.DRAFT_MARKERS if m in raw]
    print(f"{p.name}: is_valid={B.is_valid_existing(p)} size={p.stat().st_size} h2={len(re.findall(r'<h2\\b', raw, flags=re.I))} code={raw.count('<code')}/{raw.count('</code>')} pre={raw.count('<pre')}/{raw.count('</pre>')} draft_hits={hits}")
    for h in hits:
        idx = raw.find(h)
        print(f"  hit [{h}] 上下文: ...{raw[max(0,idx-30):idx+50].replace(chr(10),' ')}...")
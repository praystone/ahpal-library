# -*- coding: utf-8 -*-
"""
gen_weekly_report_META.py — Meta 版周報拋射腳本（我的版本）
用法（在 ahpal-library 下）：
  python src/gen_weekly_report_META.py
  python src/gen_weekly_report_META.py --date 20261202
做什麼：
  1. 跑 src/check_sitemap_meta.py，拿到 weekly_check_report.txt（抽查原始數據）
  2. 把原始數據 + 我這週的「糾錯 / 檢討 / 總整理」判斷，拋射成一份董事會 HTML
  3. 輸出到 weekly_report/weekly_report_META_YYYYMMDD.html + .md，覆蓋同日舊版
注意：判斷文字是 Meta 版自己的，Gemini 版請看它自己的 gen 腳本，不要混。
"""
import argparse, datetime, html, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # ahpal-library
SRC = os.path.join(ROOT, "src")
OUT_DIR = os.path.join(ROOT, "weekly_report")
os.makedirs(OUT_DIR, exist_ok=True)

# ---- 我這週的判斷（每週手動改這三段就好，數字由程式自動讀）----
CORRECTION = [
    ("wiki 6 個「連線失敗」是我的錯，不是 wiki 掛了", "中文網址沒先 quote 就請求。v2.1 加 safe_url() 後，本輪 wiki 10/10 全過。"),
    ("tools 3 個「殘留關鍵字」是我的錯", "掃整份 raw HTML，連 JS 變數名 nan / undefined / placeholder 都算。v2.1 只掃可見文字，本輪全過。"),
    ("memories 10 個「空頁」是我的錯", "用統一 200 字門檻打天生短頁。v2.1 改 memories 門檻 100 字，本輪全過。"),
    ("farm / pet「載入中」不是內容錯", "JS 骨架頁，v2.1 降級為警告，不計異常。"),
    ("上一輪 24 異常 → 本輪 1 異常", "減少的 23 個是誤報修正，不是修了 23 個站。周報要誠實寫，不能冒充政績。"),
]
REVIEW = [
    ("唯一真異常：pet.ahpal.com/ 正文 15 字", "大機率 JS 還沒渲染完。請董事長用瀏覽器開一次確認：有內容 = 渲染問題，我下版修；沒內容 = 補首頁。"),
    ("唯一未完成：www.ahpal.com", "14 個子 Sitemap 還沒展開成功，本輪 0 頁 0 抽查。我不寫成過關，寫成未完成，下週第一優先修。"),
    ("警告：farm 1 個、pet 2 個", "JS 骨架頁警告，人工確認渲染後正常即可，不用急著改程式。"),
]
NEXT_WEEK = [
    "修 www 展開：14 個子 Sitemap 拿到頁面清單，讓主站進周報。",
    "確認 pet 首頁：渲染問題 or 真空頁，二選一，給出結論。",
    "保持每週同一 seed 可重現抽查，數字可對帳。",
]

def run_check():
    r = subprocess.run([sys.executable, os.path.join(SRC, "check_sitemap_meta.py")],
                       cwd=SRC, capture_output=True, text=True, encoding="utf-8", errors="ignore")
    return r.stdout + r.stderr

def parse_summary(txt):
    # 從 check 輸出抓「總收錄 / 抽查 / 異常」與每站小結
    total = re.search(r"總收錄:\s*([\d,]+)", txt)
    checked = re.search(r"抽查:\s*(\d+)", txt)
    bad = re.search(r"異常:\s*(\d+)", txt)
    rows = []
    for m in re.finditer(r"---\s*(.+?)\s*---.*?收錄:\s*(\d+)\s*\|\s*抽查:\s*(\d+).*?小結:\s*抽查\s*\d+，異常\s*(\d+)", txt, re.S):
        rows.append((m.group(1).strip(), m.group(2), m.group(3), m.group(4)))
    return (total.group(1) if total else "—", checked.group(1) if checked else "—",
            bad.group(1) if bad else "—", rows)

def build_html(date_str, total, checked, bad, rows, raw):
    def li(items): return "".join(f"<li><b>{html.escape(a)}</b><br><span>{html.escape(b)}</span></li>" for a, b in items)
    def li2(items): return "".join(f"<li>{html.escape(x)}</li>" for x in items)
    tr = "".join(
        f"<tr><td>{html.escape(h)}</td><td>{c}</td><td>{s}</td><td class='{'bad' if int(b)>0 else 'ok'}'>{b}</td></tr>"
        for h, c, s, b in rows) or "<tr><td colspan=4>未解析到分站小結，請看下方原始輸出</td></tr>"
    return f"""<!doctype html><html lang="zh-Hant"><head>
<!-- Google AdSense 自動廣告 -->
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-8637791667872348" crossorigin="anonymous"></script><meta charset="utf-8">
<title>每週網站健檢周報 — Meta 版 · {date_str}</title>
<style>
body{{font-family:"Microsoft JhengHei",system-ui,sans-serif;max-width:980px;margin:0 auto;padding:24px;background:#FAF5EC;color:#1a1a1a}}
.card{{background:#fff;border:1px solid #e3e6eb;border-radius:12px;padding:20px;margin:16px 0}}
h1{{font-size:30px}}h2{{font-size:20px;border-left:5px solid #ff8a00;padding-left:10px}}
table{{width:100%;border-collapse:collapse}}th,td{{border:1px solid #e3e6eb;padding:8px;text-align:left}}th{{background:#fff7ed}}
.ok{{color:#15803d;font-weight:700}}.bad{{color:#dc2626;font-weight:700}}
.kpi{{display:flex;gap:12px}}.kpi div{{flex:1;background:#fff7ed;border-radius:10px;padding:14px;text-align:center}}
.kpi b{{font-size:28px;display:block}}pre{{white-space:pre-wrap;background:#0f172a;color:#e2e8f0;padding:14px;border-radius:10px;font-size:13px}}
small{{color:#666}}</style></head><body>
<h1>每週網站健檢周報 — Meta 版</h1>
<p>報告週期：{date_str} · 工具：<code>src/check_sitemap_meta.py</code>（Meta 版 v2.1）· Gemini 版請看它自己的檔案，本份不合併、不代筆</p>
<div class="kpi"><div><b>{total}</b>總收錄</div><div><b>{checked}</b>抽查</div><div><b>{bad}</b>異常</div></div>
<div class="card"><h2>一、匯整</h2><table><tr><th>站</th><th>收錄</th><th>抽查</th><th>異常</th></tr>{tr}</table></div>
<div class="card"><h2>二、糾錯（我上一輪錯在哪，我自己認）</h2><ul>{li(CORRECTION)}</ul></div>
<div class="card"><h2>三、檢討（本輪還剩的真問題）</h2><ul>{li(REVIEW)}</ul></div>
<div class="card"><h2>四、總整理（給董事會）</h2><ul>{li2(NEXT_WEEK)}</ul>
<p><b>結論：</b>分站都過了，誤報我認了也修了，剩下 pet 首頁確認 + www 展開這兩件事。</p></div>
<div class="card"><h2>附錄：抽查原始輸出</h2><pre>{html.escape(raw)}</pre><small>原始檔：src/weekly_check_report.txt</small></div>
</body></html>"""

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--date", default=datetime.date.today().strftime("%Y%m%d"))
    a = ap.parse_args(); date_str = a.date
    raw = run_check()
    total, checked, bad, rows = parse_summary(raw)
    html_out = build_html(date_str, total, checked, bad, rows, raw)
    hp = os.path.join(OUT_DIR, f"weekly_report_META_{date_str}.html")
    mp = os.path.join(OUT_DIR, f"weekly_report_META_{date_str}.md")
    open(hp, "w", encoding="utf-8").write(html_out)
    md_body = f"""# 每週網站健檢周報 — Meta 版 · {date_str}\n\n總收錄 {total} / 抽查 {checked} / 異常 {bad}\n\n## 一、匯整\n\n""" + "\n".join(f"- {h}：收錄 {c} / 抽查 {s} / 異常 {b}" for h,c,s,b in rows) + "\n\n## 二、糾錯\n\n" + "\n".join(f"- {a}：{b}" for a,b in CORRECTION) + "\n\n## 三、檢討\n\n" + "\n".join(f"- {a}：{b}" for a,b in REVIEW) + "\n\n## 四、總整理\n\n" + "\n".join(f"- {x}" for x in NEXT_WEEK) + "\n\n結論：分站都過了，誤報我認了也修了，剩下 pet 首頁確認 + www 展開這兩件事。\n\nGemini 版請看它自己的檔案，本份不合併、不代筆。\n"""
    open(mp, "w", encoding="utf-8").write(md_body)
    print(f"已拋射：{hp}\n已拋射：{mp}")
if __name__ == "__main__": main()

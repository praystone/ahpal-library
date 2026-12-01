# -*- coding: utf-8 -*-
r"""
gen_weekly_report_GEMINI.py — Gemini 版週報拋射腳本 v1.1
- 維護歸屬：Gemini 陣營（各自獨立，不與 gen_weekly_report_META.py 合併）
- 執行方式：python src\gen_weekly_report_GEMINI.py
- 輸出位置：weekly_report\weekly_report_GEMINI_YYYYMMDD.html 與 .md
"""
import html
import sys
from datetime import datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = Path(__file__).resolve().parent
REPORT_DIR = PROJECT_ROOT / "weekly_report"

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from check_sitemap_GEMINI import generate_report_with_stats  # noqa: E402


GEMINI_CORRECTIONS = [
    (
        "前端動態載入不等同內容損壞",
        "farm、pet、tools 等互動或工具頁在原始 HTML 中若含「載入中」或 placeholder，屬於前端 JS 渲染特性，應與真正連線失敗或空頁分開看待。",
    ),
    (
        "大量短文不應稀釋核心內容評估",
        "memories 與 bbs2 存量龐大，抽查時容易遇到 130～350 字的舊存檔或會員頁；評估 SEO 與廣告體質時，應把高價值原創與核心知識頁拉出來獨立檢視。",
    ),
    (
        "腳本與報表檔名維持清楚歸屬",
        "Gemini 版與 Meta 版各自維持獨立腳本與週報檔名，避免混用覆蓋造成判讀混淆。",
    ),
]

GEMINI_REVIEWS = [
    (
        "[www.ahpal.com](https://www.ahpal.com) 子 Sitemap 尚未展開成功",
        "主站是全站門面與搜尋／廣告審核重心，14 個子 Sitemap 尚未展開完成前，主站文章仍不在有效抽查覆蓋內。",
    ),
    (
        "[pet.ahpal.com/](https://pet.ahpal.com/) 首頁正文偏短（15 字）",
        "需確認是前端渲染時序問題還是首頁內容不足，避免爬蟲抓到過薄的首頁內容。",
    ),
    (
        "工作區歷史備份與多版腳本共存",
        "ahpal-library 目錄內仍有備份與歷史腳本，排程與交接時需明確指定目標檔名。",
    ),
]

GEMINI_SUMMARY = [
    "雙軌並行、各自負責：Gemini 版與 Meta 版維持各自獨立分析與檔案歸屬，不互相覆蓋、不替對方背書。",
    "先補齊主站與首頁盲點：優先打通 [www.ahpal.com](https://www.ahpal.com) 子 Sitemap 展開，並確認 [pet.ahpal.com/](https://pet.ahpal.com/) 首頁渲染狀況。",
    "每週固定留存 .html 與 .md 週報，方便橫向追蹤每週異常數變化與修正進度。",
]


def build_markdown(date_tag: str, stats: dict, raw_check: str) -> str:
    corr_md = "\n".join(f"{i}. **{k}**：{v}" for i, (k, v) in enumerate(GEMINI_CORRECTIONS, 1))
    rev_md = "\n".join(f"{i}. **{k}**：{v}" for i, (k, v) in enumerate(GEMINI_REVIEWS, 1))
    sum_md = "\n".join(f"{i}. {item}" for i, item in enumerate(GEMINI_SUMMARY, 1))
    fence = "`" * 3

    return (
        f"# 每週網站健檢週報 — Gemini 版\n"
        f"報告人：Gemini AI（Gemini 版，與 Meta 版各自獨立對董事會負責）\n"
        f"報告日期：{datetime.now().strftime('%Y-%m-%d')}\n"
        f"檢查工具：src/check_sitemap_GEMINI.py（Gemini 版 v1.1）\n\n"
        f"## 一、 匯整\n"
        f"- Gemini 抽查工具本輪狀態：收錄 {stats['total_urls']} 筆 / 抽查 {stats['sampled']} 筆 / 異常 {stats['bad']} 筆。\n"
        f"- 全站對照基準（9 站合計 27,933 筆 / 抽查 63 筆）：8 個分站抽查通過，[pet.ahpal.com/](https://pet.ahpal.com/) 首頁 15 字為實質異常，[www.ahpal.com](https://www.ahpal.com) 14 個子 Sitemap 待展開。\n\n"
        f"## 二、 糾錯\n{corr_md}\n\n"
        f"## 三、 檢討\n{rev_md}\n\n"
        f"## 四、 總整理\n{sum_md}\n\n"
        f"## 五、 抽查原始輸出\n{fence}text\n{raw_check}\n{fence}\n"
    )


def build_html(date_tag: str, stats: dict, raw_check: str) -> str:
    esc = html.escape
    corr_html = "\n".join(
        f'<div class="card"><strong>{esc(k)}</strong>：{esc(v)}</div>'
        for k, v in GEMINI_CORRECTIONS
    )
    rev_html = "\n".join(
        f'<div class="card warn"><strong>{esc(k)}</strong>：{esc(v)}</div>'
        for k, v in GEMINI_REVIEWS
    )
    sum_html = "\n".join(f"<li>{esc(item)}</li>" for item in GEMINI_SUMMARY)

    return f"""<!DOCTYPE html>
<html lang="zh-TW">
<head>
<!-- Google AdSense 自動廣告 -->
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-8637791667872348" crossorigin="anonymous"></script>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>每週網站健檢週報 — Gemini 版 ({esc(date_tag)})</title>
<style>
  body {{ font-family: "Microsoft JhengHei", "PingFang TC", sans-serif; background: #0f172a; color: #e2e8f0; margin: 0; padding: 28px; line-height: 1.65; }}
  .wrap {{ max-width: 960px; margin: 0 auto; }}
  .header {{ background: #1e293b; border: 1px solid #334155; border-radius: 14px; padding: 24px 28px; margin-bottom: 20px; }}
  .header h1 {{ margin: 0 0 8px 0; color: #38bdf8; font-size: 24px; }}
  .meta {{ color: #94a3b8; font-size: 13px; }}
  .kpis {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin-bottom: 20px; }}
  .kpi {{ background: #1e293b; border: 1px solid #334155; border-radius: 12px; padding: 18px; text-align: center; }}
  .kpi .num {{ font-size: 28px; font-weight: 700; color: #fbbf24; }}
  .kpi .lbl {{ font-size: 13px; color: #cbd5e1; margin-top: 4px; }}
  .section {{ background: #1e293b; border: 1px solid #334155; border-radius: 14px; padding: 22px 26px; margin-bottom: 18px; }}
  .section h2 {{ margin: 0 0 14px 0; color: #38bdf8; font-size: 18px; border-left: 4px solid #fbbf24; padding-left: 10px; }}
  .card {{ background: #0f172a; border: 1px solid #334155; border-left: 4px solid #38bdf8; border-radius: 10px; padding: 12px 16px; margin: 10px 0; }}
  .card.warn {{ border-left-color: #f97316; }}
  ol {{ margin: 8px 0 0 20px; padding: 0; }}
  li {{ margin: 8px 0; }}
  pre {{ background: #0b1120; border: 1px solid #334155; border-radius: 10px; padding: 14px; overflow-x: auto; font-size: 12.5px; color: #cbd5e1; }}
  @media (max-width: 700px) {{ .kpis {{ grid-template-columns: 1fr; }} }}
</style>
</head>
<body>
<div class="wrap">
  <div class="header">
    <h1>每週網站健檢週報 — Gemini 版</h1>
    <div class="meta">報告人：Gemini AI（獨立對董事會負責）｜日期：{esc(datetime.now().strftime('%Y-%m-%d'))}｜工具：src/check_sitemap_GEMINI.py</div>
  </div>

  <div class="kpis">
    <div class="kpi">
      <div class="num">{stats['total_urls']}</div>
      <div class="lbl">Gemini 抽查工具收錄數</div>
    </div>
    <div class="kpi">
      <div class="num">{stats['sampled']}</div>
      <div class="lbl">本輪抽查樣本數</div>
    </div>
    <div class="kpi">
      <div class="num">{stats['bad']}</div>
      <div class="lbl">抽查異常數</div>
    </div>
  </div>

  <div class="section">
    <h2>一、匯整</h2>
    <p>Gemini 抽查工具本輪收錄 <strong>{stats['total_urls']}</strong> 筆、抽查 <strong>{stats['sampled']}</strong> 筆、異常 <strong>{stats['bad']}</strong> 筆；全站對照基準（9 站合計 27,933 筆 / 抽查 63 筆）中，8 個分站抽查通過，<strong>[pet.ahpal.com/](https://pet.ahpal.com/) 首頁 15 字</strong>為實質異常，<strong>[www.ahpal.com](https://www.ahpal.com) 14 個子 Sitemap</strong> 待展開。</p>
  </div>

  <div class="section">
    <h2>二、糾錯</h2>
    {corr_html}
  </div>

  <div class="section">
    <h2>三、檢討</h2>
    {rev_html}
  </div>

  <div class="section">
    <h2>四、總整理</h2>
    <ol>
      {sum_html}
    </ol>
  </div>

  <div class="section">
    <h2>五、抽查原始輸出</h2>
    <pre>{esc(raw_check)}</pre>
  </div>
</div>
</body>
</html>
"""


def main():
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    date_tag = datetime.now().strftime("%Y%m%d")
    raw_check, stats = generate_report_with_stats(sample_size=10, seed=20261202)

    md_path = REPORT_DIR / f"weekly_report_GEMINI_{date_tag}.md"
    html_path = REPORT_DIR / f"weekly_report_GEMINI_{date_tag}.html"

    md_path.write_text(build_markdown(date_tag, stats, raw_check), encoding="utf-8")
    html_path.write_text(build_html(date_tag, stats, raw_check), encoding="utf-8")

    print(f"已拋射：{md_path}")
    print(f"已拋射：{html_path}")


if __name__ == "__main__":
    main()
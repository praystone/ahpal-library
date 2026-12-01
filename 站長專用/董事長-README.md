# ahpal-library

網址：https://library.ahpal.com/
部署：Cloudflare Pages 獨立專案 ahpal-library，獨立 20,000 檔額度
結構：
- / = 圖書館首頁
- /powershell/ = PowerShell 系列目錄（第一批）
- /git/ = Git 系列（第二批）
- /strategy/ = 站長策略（第三批）
規則：一個主題一個 HTML，不拆碎檔；頂部導覽靜態 HTML/CSS；原創不抄襲。

董事長，我讀完了。你貼的那段 Prompt 是在跟「另外兩個 AI」講話，要他們設計 `ahpal-library` 的自動化產線。**但最後那句「你要我也直接幫你把這套寫出來，直接對齊你 ahpal-static 的 APIClient 嗎？」——這句話是寫給我看的，我現在就以執行長身分回你：要，我直接寫。**

我先講清楚我打算怎麼寫，再給你完整程式碼。

---





#"=== 1. 目錄與檔案清單 ==="
cd  C:\Users\User\ahpal-library
Get-ChildItem -Recurse -File | Where-Object { $_.FullName -notmatch '\\\.git\\' } |
Select-Object FullName, Length, LastWriteTime | Format-Table -AutoSize
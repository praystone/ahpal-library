# ahpal-library

網址：[https://library.ahpal.com/](https://library.ahpal.com/)
部署：Cloudflare Pages 獨立專案 `ahpal-library`（獨立 20,000 檔額度）
結構：
- `/` = 圖書館首頁
- `/powershell/` = PowerShell 深度教學（6 課）
- `/git/` = Git 深度教學（5 課）
- `/strategy/` = 站長策略（4 課）
產線：
- `src/topics_library.json`：課程排程與大綱
- `src/build_library.py`：主生成器
- `run-library-batch.ps1`：一鍵批次生成 + 品質閘門 + 自動部署
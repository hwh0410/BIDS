# 08｜系統架構（候選，未定案）

**前端：** TypeScript + React／Vite、ECharts 或 Plotly，繁體中文、RWD、各圖表標示資料型態與更新時間。
**研究後端：** Python、pandas、pvlib、scikit-learn；數學最佳化可使用 SciPy／Pyomo＋HiGHS。
**資料：** Parquet＋DuckDB 或 SQLite 做概念驗證，長期按規模升級 PostgreSQL／時序儲存。
**部署：** GitHub Pages 可部署靜態展示；需動態 API／運算時再評估 Render 或其他後端。避免免費服務休眠影響基本閱讀體驗。
**自動化：** GitHub Actions 進行定期公開資料更新（須先驗證 API 授權與執行配額）。
**機密：** GitHub Secrets／受控環境變數。公開 repo 禁止內部案場原始資料。

## 目錄預留
`frontend/` 前端、`backend/` API、`src/bids/` 研究套件、`tests/` 測試、`docs/` 知識、`data/sample/` 可公開的合成樣本。

先做 P0 資料可行性與 MVP 決策，再鎖定架構；不要空建立大量依賴或聲稱已部署。

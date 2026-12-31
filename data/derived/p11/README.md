# P1.1 官方資料衍生結果（2026-12-31）
由 BIDS 依上傳的九份公開原始檔彙整，並非官方發布的新資料集。來源及原檔 SHA-256、來源目錄網址、機關見 manifest.json；原始下載時刻未知，故 null。所有來源目錄列[政府資料開放授權條款第1版](https://data.gov.tw/license)，衍生統計依同條款提供，請顯名各來源機關與資料集。原檔、場址/站月明細、核准月明細留在 gitignored data/raw，不上傳。沒有地理座標或內部場址資料。

- county_fit_weights.csv：2014–2025、22縣市×2能源；容量MW、權重分母、年度購電量MWh，不是全台裝置權重。
- national_comparison.csv：同年全國裝置與躉購容量對照；差值非可直接認定的漏報。
- annual_monthly_check.csv：官方年末/12月同口徑比對。
- site_subset_weights.csv：僅台電自有名冊、取得執照或設備登記之地址縣市權重；不代表實際發電/完整全國，且名冊陸域風容量小計存在差異，僅供探索。離岸縣市不代表海上位置。
- audit.json：來源結構、PDF核對、場址小計差、重複站月隔離行號。
- pv_county.svg / wind_unsplit_county.svg：2025地域容量長條圖（非地理點位圖）。

原檔放 data/raw/p11，執行 `python scripts/p11_real.py --raw data/raw/p11 --out data/raw/p11/output`（Python 3.10+、Poppler pdftotext）；產出含未公開明細。用 manifest SHA-256 核對版本。僅選擇上列衍生檔發布。更新時先 QA，不覆寫舊快照而不記錄版本。

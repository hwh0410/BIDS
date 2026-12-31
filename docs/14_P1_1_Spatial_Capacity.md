# 14｜P1.1 太陽光電/風電空間裝置容量規格
查核日期：2026-12-31（Asia/Taipei）。
**狀態：來源目錄已核、可重現離線 ETL/QA 原型已建立；真實官方 CSV、真正容量地圖與官方實數比較尚未完成。**

## 官方來源、尺度、期間、口徑（文件 D、原始下載受阻 B）
| ID | 官方入口及已知欄位 | 最細尺度/歷史證據 | 口徑/判定 |
|---|---|---|---|
| TP-FIT-COUNTY | [台電 29936](https://data.gov.tw/dataset/29936)；[CSV](https://service.taipower.com.tw/data/opendata/apply/file/d007011/001.csv)。年度、縣市、太陽光電躉購容量(KW)、本年累計購電度數 | 縣市×年；官方說明 2014 起、備註至 2025-12。**尚未以 CSV 驗證 min/max** | D/B；**僅躉購**，不含台電自發或全數自發自用；首選能觀測的區域權重 |
| TP-SITES | [台電 17141](https://data.gov.tw/dataset/17141)；[CSV](https://service.taipower.com.tw/data/opendata/apply/file/d693002/001.csv)。場站 ID、能源別、地址、容量(kW)、申設狀態 | 台電自有場址；不定期更新；無明確併網日期 | D/B；不等於全台設備點 |
| LOCAL-CHIAYI | [嘉義市 52424](https://data.gov.tw/dataset/52424)。廳舍地址、容量、台電併聯日期、累計電量 | 公有廳舍場址；年更 | D/B；可查併網時間的局部樣本，不代表全國 |
| LOCAL-TAIPEI | [臺北市 144658](https://data.gov.tw/dataset/144658)。名稱/地址/容量 | 國有或公共場址資源 | D；局部場址補充 |
| EA-APPROVAL | [能源署 16423](https://data.gov.tw/dataset/16423)。年度/縣市備案核准，目錄主欄為 FileName/FileUrl | 縣市×年度核准資料 | D；**核准≠實際併聯容量** |
| EA-NATIONAL | [能源署 160061](https://data.gov.tw/dataset/160061) 月資料、[163718](https://data.gov.tw/dataset/163718) 年資料 | 全國月或年度（年表說明近21年）PV/陸風/離岸風 | D/B；官方全國總量，不與台電購電容量直接要求相等 |
| WIND-COUNTY | [能源署 85762](https://data.gov.tw/dataset/85762)。縣市、民國年、陸域/離岸風裝置容量(kW) | 縣市×年 | D；風力可沿用區域權重，但海域位置需風場專用格網 |
| TP-PV-MONTH | [台電 29938](https://data.gov.tw/dataset/29938)。場站、年月、容量/電量 | 台電自有場站×月 | D；子樣本校核，不等於全國 |
| **EXCLUDED** | [台電 161874](https://data.gov.tw/dataset/161874)。變壓器 TWD67 座標、饋線**可併網容量** | 配電網變壓器/饋線 | D；**可併網剩餘額度不是既有光電設備裝置容量**，不可用於發電權重 |

證據代碼：D=官方目錄規格已閱；B=下載嘗試受阻；S=模擬；R=已讀真實完整原檔（**本階段尚無 R**）。來源上架時間不等於原始觀測起點。GODL 1.0 或各來源授權需逐項遵守。

## 真實下載/API 嘗試
2026-12-31 公開網頁查閱工具實際點選台電 29936、17141 官方 CSV 以及嘉義市 52424 下載資源，回報 inaccessible；本地執行容器曾對台電 17141 端點發出 HTTPS GET，結果 DNS NameResolutionError。**此處不能推斷官方服務故障或 API 404。** 沒有原始 CSV bytes，因此無法確認真實列數、實際地理覆蓋率、資料完整起訖、編碼及逐縣市容量，尚無實數地圖/真實全國交叉驗證。官網 CSV URL 已在下載器白名單，將由合法可連線環境補做。未找到證明可直接查詢每個民間設備座標及逐站併網日期的全國公開 API。

## 資料契約、品質與版本
- 程式 scripts/p11_spatial.py 的 tp_fit_county parser **只接受官方目錄公示的欄位**「年度、縣市、太陽光電躉購容量(KW)」。實際 CSV schema 尚未驗，欄位變動時立即失敗，不猜欄位。
- 輸出 year（民國年轉西元）、county、county_code、capacity_mw（kW/1000）、scope=tp_fit_purchased_pv、source_id、raw_row。原始檔名、bytes SHA-256、retrieved_at 含時區、schema version 保留在 metadata；有逐行 QA errors。
- 去重鍵 year×county_code；缺值/負值/無窮數/未知縣市/全國合計/重複年度縣市不得加總。缺縣市不等於容量零。逐站併網日期未知保留空值，**不得把來源上架日或報表年誤作併網日**；當年年末容量不得回填到每小時。
- 當全國裝設容量與縣市躉購容量為不同母體，crosscheck 的 status 一律 NOT_COMPARABLE，只提供 coverage_percent 作診斷；相同母體才容許 PASS/FAIL 總量容差。資料下載原始 raw/manifest 存 gitignored data/raw，不提交公開資料或內部資訊。
- 真實台灣縣市容量/各年合計及時間分布本次**無已驗值**。sample/p11 是 SIMULATED，所有值均人工編造。

## 權重及空間單元
目前最合理的 **Level 1 縣市×年度**：w(r,y)=C(r,y)/sum of C(valid regions,y)，但 C=台電躉購涵蓋群組，不能說成全台所有已裝置容量。後續若能取得完整且有時間標記的設備層級位置，Level 2 以設備座標/容量聚合至實際天氣模式格網，再計 P_hat(t)=Σ C(r,t)×CF_forecast(r,t)。本版 grid_weights 僅是 EPSG:4326 經緯度等角間距示範，**不是 ERA5 原生網格**，只接受 verified_facility_point，拒絕 county centroid/變壓器座標冒充真設備位置。縣市內未知設備分布只能做明確標示的假設/敏感度測試，不能顯示為已驗證設備圖。
實際日射、雲量和溫度資料以及合法 archived forecast lead 取得後才能進模型；目前不做 ML、回測或真實 24–48h 計算。

## 風力沿用範圍
陸域風可沿用縣市容量 QA/權重，但需輪轂高度風速（10m 站風不能等同）、地形/粗糙度與功率曲線。離岸風的「縣市」僅供統計，應以風場/單機實際海上座標與風場網格預測。不能以 PV 日射公式替代風電性能。

## 執行方式與驗收
Python 3.10+、只用標準函式庫。命令於 repo 根目錄：
    python -m unittest discover -s tests -v
    python scripts/p11_download.py --source tp_fit_county --out data/raw/p11/tp_fit.csv
    python scripts/p11_download.py --source tp_sites --out data/raw/p11/tp_sites.csv
    python scripts/p11_spatial.py normalize --source tp_fit_county --input data/raw/p11/tp_fit.csv --retrieved-at 2026-12-31T15:00:00+08:00 --out data/raw/p11/tp_fit.normalized.json
    python scripts/p11_spatial.py aggregate --input data/raw/p11/tp_fit.normalized.json --year 2025 --out data/raw/p11/pv_2025.json --svg data/raw/p11/pv_2025.svg --label 'TP FIT (source check required)'
    python scripts/p11_spatial.py normalize --source tp_fit_county --input data/sample/p11/simulated_county_fit.csv --retrieved-at 2026-12-31T15:00:00+08:00 --out data/raw/p11/simulated.json
上面 retrieved-at 是示例占位；真實下載必須使用 manifest 的實際下載時間。tp_sites 目前**只有白名單下載**，尚未實作地理編碼或場址 CSV parser。離線程式測試涵蓋來源口徑、重複、缺值、單位、點位限制及安全模擬圖；本地額外完整原型通過21個新測試，本 GitHub 分支版本也有21個對應測試，待 GitHub Actions 確認 CI。

**階段判定**：P1.1 程式框架與來源研究完成；真實縣市裝置容量/裝置級位置/實數地圖與官方容量核對 **BLOCKED**。P1.2 先補實際 CSV QA 再進行時序與天氣，不准把模擬數字當官方或把資料集頁面宣稱的涵蓋起點視為已成功下載。


### P1.1 正式 GitHub CI 補驗（2026-12-31）
PR [#1](https://github.com/hwh0410/BIDS/pull/1)，首版 commit 2a9931c、測試修正 commit 6b9d70a：首版 CI 因測試 fixture 非 ASCII bytes literal 發生 SyntaxError，已修正為 UTF-8 encode。GitHub Actions [run 52927557099](https://github.com/hwh0410/BIDS/actions/runs/52927557099) 的 unittest 步驟 **37 tests PASS**（既有 P0 16 + 新增 P1.1 21）；此為完整 repo 測試，而非僅本地隔離測試。所有真實官方 CSV 下載與資料值驗收依然 BLOCKED，切勿混為同一項驗收。

## 真實資料補驗（2026-12-31，較新狀態）
本文件上方是先前受阻之歷史紀錄。九份官方原件已透過使用者提供取得，真實縣市FIT風光權重及年度交叉驗證完成；詳見 [docs/15](15_P1_1_Real_Data_Audit.md)。原下載器未證明live連通；設備級、海上格網仍受阻。新命令 scripts/p11_real.py 處理實際CSV備註/別名及PDF核准表，舊原型仍保留。

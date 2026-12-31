# 03｜資料來源與資料契約（P0）
查核日：2026-12-31（Asia/Taipei）。本清冊是研究可行性稽核，不代表任何來源已有長期可用性或 SLA。

## 1. 證據等級
- **R（回應已閱）**：查閱官方資料端點的實際回應；不是本機 HTTP 測試，也不證明連續可用。
- **D（文件已核）**：已閱官方目錄／規格／授權，尚未驗證 API 完整回傳或實際歷史覆蓋。
- **B（受阻）**：已嘗試取用但查閱工具無法取得內容，或需授權／憑證尚未提供；非證明服務停機。
- **S（模擬）**：僅合成測試，不可列為實際資料。下載、資料完整性與端點實測分開記錄。

## 2. 資料來源矩陣
以下均於上述日期查核；「最早上架」不等於資料歷史起點。GODL = [政府資料開放授權條款第 1 版](https://data.gov.tw/license)。

| ID／提供者及官方目錄 | 實際資源、存取方式 | 欄位、解析度／更新 | 歷史覆蓋與授權 | 狀態／P1 決策 |
|---|---|---|---|---|
| TP-GEN-LIVE 台電 [8931](https://data.gov.tw/dataset/8931) | [JSON GET](https://service.taipower.com.tw/data/opendata/apply/file/d006001/001.json)，無金鑰 | DateTime, aaData；機組類型、機組名稱、裝置容量(MW)、淨發電量(MW)、比率、備註；每 10 min 更新 | 單一快照；2016-01-01 上架，無回溯參數；GODL 免費 | **R**：已閱 2026-12-31T10:20:00 回應及風光小計；P1 首選採集，非長期歷史 |
| TP-GEN-HIST 台電 [37331](https://data.gov.tw/dataset/37331) | [JSON GET](https://service.taipower.com.tw/data/opendata/apply/file/d006010/001.json) | FUEL_TYPE、UNIT_NAME、DATETIME、NET_P；10 min 淨出力瞬間值，月更 | 官網說明滾動三個月、約 3 個月延遲；12 月底更新 6–8 月，實際 2026 檔期未下載；2016-10-17 上架；GODL | **D/B**：端點內容未能取回；需查實際日期範圍、包裝、NET_P 單位、時區、重複列和電源覆蓋；優先補驗，不假定全年資料 |
| TP-LOAD-LIVE 台電 [162595](https://data.gov.tw/dataset/162595) | [JSON GET](https://service.taipower.com.tw/data/opendata/apply/file/d006020/001.json) | records 內 curr_load、curr_util_rate、預估尖峰負載與供電能力、publish_time、昨日尖峰等；10 min 更新 | 一份當日狀態，不等於逐 10 min 歷史曲線；2023-05-22 上架；GODL | **R**：已閱實際 JSON；curr_load 無明示單位、publish_time 在預估資訊列，不保證是負載量測時刻；待確認後才可與風光併表 |
| TP-LOAD-DAILY 台電 [19995](https://data.gov.tw/dataset/19995) | [CSV GET](https://service.taipower.com.tw/data/opendata/apply/file/d006005/001.csv) | 每日尖峰及機組影響，風光/尖峰等欄位（萬瓩）；每月更新 | 上年度與本年度至上月底；2015-08-14 上架；GODL | **D/B**：CSV 未取回；僅日級統計核對，不能替代小時級負載真值 |
| EA-CAP 經濟部能源署 [160061](https://data.gov.tw/dataset/160061)、[163718](https://data.gov.tw/dataset/163718) | [當月 CSV](https://www.moeaea.gov.tw/ECW/populace/opendata/wHandOpenData_File.ashx?set_id=49)、[能源統計月報](https://www.esist.org.tw/publication/monthly) | 年/月、單位、光電、陸/離岸風、生質固/氣態等裝置量；月更，年度表年更 | 當月表；年度表列近 21 年，非逐時容量；GODL | **D/B**：CSV 未取回；全國容量口徑與 EMS 可觀測機組不一定一致，不直接拿全國容量除 EMS 出力 |
| CWA-OBS 中央氣象署 [O-A0001-001](https://opendata.cwa.gov.tw/dataset/observation/O-A0001-001) | [REST API 說明](https://opendata.cwa.gov.tw/dist/opendata-swagger.html)，GET /api/v1/rest/datastore/O-A0001-001（opendata.cwa.gov.tw），需會員 Authorization | StationId、DateTime、座標、風速風向、氣溫、濕度、氣壓等；整點逐時觀測，目錄每 10 min 更新 | 頁面未承諾完整歷史序列；CWA 使用規範，免費 | **D/B**：目錄已核、未帶授權碼測試；不是光電日射量必然可得，注意缺測／站高與站點選擇 |
| CWA-FC 中央氣象署 [F-D0047-089](https://opendata.cwa.gov.tw/dataset/all/F-D0047-089)、[沿海 F-D0047-095](https://opendata.cwa.gov.tw/dataset/forecast/F-D0047-095) | REST GET /api/v1/rest/datastore/{dataset_id}，需會員 Authorization；[產品文件](https://opendata.cwa.gov.tw/opendatadoc/Forecast/F-D0047-001_093.pdf) | 1 日部分要素逐 1h；3 日風速、風向、溫濕等逐 3h；7 日逐 12h；更新 6h（沿海含雲量、海象）；保存發布與有效時刻 | 即期預報，不保證歷史各次 run；CWA 規範免費 | **D/B**：目錄有欄位／預覽，但非已驗證 REST；鄉鎮代表點非風機高度、無可靠逐時日射就不能當 PV 真值 |
| CWA-HIST [CODiS](https://codis.cwa.gov.tw/StationData)、[C-B0024-002](https://opendata.cwa.gov.tw/dataset/observation/C-B0024-002) | 測站查詢／下載，後者需會員 | 歷史站測風速、氣溫、日照，CODiS 頁面包括全天空日射；站點及資料期間需逐項查 | 一年觀測資料候選；CODiS 不同站有不同起迄與要素；查核實際下載與授權 | **D**：未下載，不推定所有站具日射或同一期間，僅觀測校核候選 |
| OM-FC Open-Meteo [Forecast](https://open-meteo.com/en/docs)、[model updates](https://open-meteo.com/en/docs/model-updates) | GET https://api.open-meteo.com/v1/forecast，經緯度、hourly、timezone、forecast_days、models；免費端點無 key，但只限非商用 | temperature_2m (°C)、wind_speed_10m/100m（指定 m/s）、shortwave_radiation (W/m²，前一小時平均)、cloud_cover (%)；輸出 1h（可能插值），模型更新數小時不一 | 預設 7 天，依模型最長 16 天；單次最新混合預報不是原始 run；CC BY 4.0 資料授權，API 服務另有條款 | **D/B**：實際測試網址查閱回傳 inaccessible；未取得 JSON，P1 需合法環境實測 |
| OM-REAN [Historical Weather](https://open-meteo.com/en/docs/historical-weather-api) | GET https://archive-api.open-meteo.com/v1/archive，起迄日期、經緯度、hourly、models | 小時級；ERA5 0.25°、ERA5-Land 0.1°、IFS 9 km；選模型及變數須一致；ERA5-Land 並非獨立提供 100m 風／日射所有欄位 | ERA5 自 1940、ERA5-Land 自 1950、IFS 自 2017；ERA5 有發布延遲；CC BY 4.0 及上游來源歸屬 | **D**：未拉樣本；reanalysis 用作事後分析／訓練輔助，不是歷史預報 |
| OM-HISTFC [Historical Forecast](https://open-meteo.com/en/docs/historical-forecast-api) | GET https://historical-forecast-api.open-meteo.com/v1/forecast | 各 run 開頭接續之 1h 天氣模式值 | 文件約 2021–2022 起依模型而異；實際歷史起迄未測；CC BY 4.0 | **D**：不可用接續之近時預報作 24–48h 固定提前量回測 |
| OM-PREV [Previous Runs](https://open-meteo.com/en/docs/previous-runs-api) | 官方文件端點 previous-runs-api.open-meteo.com/v1/forecast；固定 lead offset | 1h，支援 previous_day1 至 day7（依模型與變數）；全球模型多 6h 更新 | 通常自 2024-01，部分模型例外，覆蓋需驗證；CC BY 4.0 | **D**：待驗證臺灣點位、欄位、lead；固定 lead skill 候選 |
| OM-RUN [Single Runs](https://open-meteo.com/en/docs/single-runs-api) | GET https://single-runs-api.open-meteo.com/v1/forecast，明定 models、run（UTC 初始化時刻） | 保留選定 run 預報 horizon；1h 或模型原生解析度 | 文件：IFS HRES 2024-03-14 起，其他多自 2026-04-02；初始化不等於可取得時間；CC BY 4.0 | **D**：優先評估無洩漏回測，需實驗 run 可用時間（不能直接用初始化時間） |
| CONTRACT／虛擬企業及案場 | 依法授權的計量檔、電量分配／簽約資訊；未公開 API | 15 min 計量區間 kWh/電號、技術別、契約有效期及結算 regime；案場資源／設備資訊 | 實際範圍由授權決定；無公開樣本 | **B/S**：只做明確標註合成示例，禁止將全台系統功率當企業計量；不接內部資料／真實電號 |

CWA [開發指南](https://opendata.cwa.gov.tw/devManual/insrtuction) 明示資料介接需有效會員授權碼；[使用規範](https://opendata.cwa.gov.tw/about/rules) 已於瀏覽器讀取：開放資料可依約利用及改作，須顯名提供機關與資料名，遵守服務規定，不代表官方保證。REST 原始完整路徑為 https://opendata.cwa.gov.tw/api/v1/rest/datastore/{dataid}；官方指南允許 Authorization HTTP header，優先用 header。程式應由受控環境讀取授權碼，不列印完整請求 URL、不寫入公開 repo。API 配額與歷史批次下載能力仍待會員端核實。

Open-Meteo 資料 [CC BY 4.0](https://open-meteo.com/en/license)，與 [API 服務條款](https://open-meteo.com/en/terms) 必須分開：免費 API 僅限非商業、每日少於 10,000、每時 5,000、每分鐘 600 次；不保證供應。商業/機構用途須判定適用性並使用 [合法方案](https://open-meteo.com/en/pricing) 或符合上游條款自建服務，不將免費端點當正式商業基礎設施。程式不含任何 key，未自動排程請求。

## 3. 實際回應與可重現查核
2026-12-31 透過公開網頁查閱工具打開台電官方資料連結，取得：
- TP-GEN-LIVE JSON，含 BOM、根物件 DateTime/aaData，風光分類與小計存在，部分個別容量是 "-"、數值為字串、官方小計帶括號百分比。來源時標 10:20；太陽能小計 5,125.0 MW／15,581.2 MW；風力 209.8 MW／4,187.1 MW。只取小計，不能再把個別列加入小計；部分測試運轉或其他購電群組使國家總容量口徑有差異。
- TP-LOAD-LIVE JSON，success 字串、records 多物件；curr_load 原字串 2989.2，publish_time 115.12.31(四)15:00。未證明 curr_load 單位或量測時刻；兩次所見回應不同時，**沒有**計算淨負載。
- TP-GEN-HIST、TP-LOAD-DAILY、EA-CAP 下載連結及 OM-FC 測試 URL 取用工具無法取得內容（未收到可稽核 payload 或 HTTP 狀態）。CWA 未使用授權碼發正式 API 請求。不得標記可用。OM 試用 URL 用一個任意公開測試網格 (23.5,120.5)，非任何案場。
- 兩個成功取得的 JSON 做了少量手動摘錄，見 [data/sample/p0](../data/sample/p0/README.md)，非原始完整回應。以 P0 probe 重讀兩份摘錄，並使用模擬資料測試未實測來源形狀與錯誤處理。詳細見 [驗證紀錄](10_Validation_Report.md)。

## 4. P1 共同資料契約（草案升級）
所有紀錄具 source_id、source_url（去除 credentials）、retrieved_at_utc、raw_sha256、revision、region、technology、data_kind、quality_flag、原始單位與來源時間；主鍵須包含來源、原始機組或區域、變數、有效時刻、run/revision（如適用）。
- observed / forecast / reanalysis / simulated / estimated 不可混稱。氣象值的 unit、height_m、model_id、lat/lon、valid_time_utc、run_init_utc、available_at_utc（確知或保守假設並標示）、lead_hours 保留；初始化時間早於實際發布時間。
- timestamp_utc 儲存，timestamp_local (Asia/Taipei) 供展示；原始格式、明示偏移、區間起訖一併保存。無法確定時區或量測時間的來源不跨資料連接。天氣 API 測試請求 GMT，氣象輻射回溯平均時窗與功率時窗需一致。
- generation_mw、load_mw 是功率；interval_energy_mwh 只在足以積分或已有區間電量時填。平均 MW × 區間小時 = MWh；瞬時樣本估計積分標 estimated，缺值不補零。萬瓩確認後 ×10 = MW；kWh ÷1000 = MWh。
- 歷史容量使用同日期、相同機組覆蓋的 capacity_mw，容量無值為 null（估計需標示），不得用現值回填全歷史。分類字典版本化、去除小計與總計雙算；日／月容量及發電統計只做核對。
- 品質旗標建議 ok / missing / duplicate / stale / outlier / unit_unknown / time_unknown / estimated。對 10 min 出力每小時至少 6 個預期時標才做完整小時平均；非等距、跨缺口、測試運轉、負值、超容量皆保留原始值並標記，評估是否排除。不可硬截負值或以 0 隱藏缺測。
- 可重現儲存：原始 payload 及來源版本本地/受控物件儲存（不進公開 repo），Parquet + DuckDB 做 P1；以內容雜湊與拉取時間去重/追蹤修訂；公開 repo 只放可授權精簡樣本、測試與清單。

## 5. 後續資料關卡
1. **優先**在具合法網路環境下載 TP-GEN-HIST，列出日期範圍、斷點、機組分類、單位與時標；累積每 10 分鐘 TP-GEN-LIVE 的快照（先核實頻率/使用政策）。
2. TP-LOAD-LIVE 找到正式量測時刻/單位並採同步序列；若不能取得真正同口徑小時負載，只畫風光低谷，不產出歷史淨負載。
3. Open-Meteo 合法使用方案及 CWA 授權，先取一個點一日檢核變數與時標，再擴充代表區域、24–48 h 及歷史 overlap。未取得 archived run 不做宣稱為操作回測的 weather-based skill。
4. 實場/企業資料僅持權方同意且經授權後 private ingest；P1/P2 先用明確合成曲線。

## P1.1 補充（2026-12-31）
P1.1 新來源請見 docs/14_P1_1_Spatial_Capacity.md。台電 29936 縣市×年躉購容量（非全國全數已裝置容量）；17141 台電自有場址；52424 嘉義市部分公有併聯日期；能源署 16423 備案/核准不能視為併網，85762 風電縣市年統計。台電 161874 可併網剩餘容量嚴禁用來當已裝置容量。所有新增官方原始 CSV 本次查閱受阻（D/B），未取得資料值。

## P1.1 真實檔案補驗（2026-12-31，取代前述未取得狀態）
九份官方使用者提供快照已讀並驗欄位、期間、單位、口徑與 hash；未直接驗連線。詳見 docs/15 與 data/derived/p11/manifest.json。新增發電量月表 112650（2007-01–2026-10，全国月電量）。85762 檔中備註明示同意備案而非完工併網；禁止作已裝置權重。原始檔不入庫。

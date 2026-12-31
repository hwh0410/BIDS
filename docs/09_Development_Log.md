# 09｜開發進度與跨對話交接（Single Source of Truth）

## 當前狀態（2026-12-31）
- 完成：公開 GitHub 初始化、研究章程與分階段提示詞；P0 官方資料清冊、公開端點回應證據、制度及文獻盤點、MVP conditional GO、P0 Python smoke probe 和離線測試。
- **P0 部分實測關卡未解除**：台電 8931／162595 官方 JSON 內容已閱，兩份公開精簡摘錄可解析；未完整下載台電歷史機組、每日負載、能源署容量檔；未完成 CWA 有效會員 API 與 Open-Meteo 真實回應。因此不宣稱正式連線、完整時序資料集或回測已完成。
- 未開始：P1 正式 ETL、氣象預測/回測、P2–P5 生質能數位模型、最佳化、財務系統、網站/部署。
- 下一步：P1-A 資料補驗與 ETL 起步；若受阻，用明確 simulated 樣本做最小管線，不可宣稱真實資料已可用。
- 本 repo 公開；禁止未授權內部案場、客戶與 credentials。不要以真實企業電號或 internal runs 當展示資料。

## 開發紀錄
| 日期 | 階段 | 變更 | 測試／驗證 | GitHub |
|---|---|---|---|---|
| 2026-12-31 | 初始化 | 建立研究／開發文件骨架 | 文件建立，尚無軟體功能可測 | [main 舊基準 fde9390](https://github.com/hwh0410/BIDS/commit/fde9390deb4fe968941b8b6b13495e610bd922b3) |
| 2026-12-31 | P0 | docs/01–03、04、08、10、12、13、README；scripts/p0_probe.py、tests/test_p0_probe.py、data/sample/p0 公開摘錄 | 16 unittest PASS、2 離線 CLI PASS；官方 JSON 8931/162595 回應已閱，不代表本機 live；其他關鍵資料待驗 | [P0 成果 a5fc270](https://github.com/hwh0410/BIDS/commit/a5fc2700cbc862bf4a651fcf43c9d09daac3a966) |

此次交接為 P0 成果 commit 的後續文件 commit；以 main 最新 HEAD 與 GitHub 紀錄為準。本次未創建 PR，未進行部署或自動請求排程。

## 下一對話交接區塊（每次開發必更新）
**目前階段：** P0 文件與可執行 smoke checks 完成；研究原型 Conditional GO，正式外部 API 完整驗收未通過。

**上次完成：** 著重 P0 資料與研究可行性；源矩陣及真實 response evidence（docs/03）、政策版本（docs/01）、6 筆研究來源（docs/02）、MVP／P1 gate（docs/12）、操作指南（docs/13）、驗證日誌（docs/10）。

**已驗證能力：** 台電官方即時 8931 有 DateTime/aaData 風光小計；162595 有 curr_load/records 與 publish_time；透過公開查閱工具取回證據，不是本機直接 HTTP。使用摘錄離線探針及模擬資料單元測試 16/16 通過、2/2 CLI exit 0（Python 3.12.16）。

**資料版本：** 2026-12-31 查核；TP-GEN-LIVE DateTime 10:20，TP-LOAD-LIVE publish_time 15:00；不可相減，負載單位及量測時標待核。37331 目錄列 10min 瞬時出力，月更，三個月滾動及約數月延遲，實際檔案未取回。CWA API 需授權碼；Open-Meteo 免費服務僅非商業，資料 license 與服務條款不同；真實天氣端點 payload 未驗。樣本授權、摘錄 hash 在 docs/10 與 data/sample/p0/README.md。

**已知制度變更（重要）：** 2026-09-03 修正彈性分配試行計畫，2026-10-01 起導入高壓/特高壓時間電價四時段同段月結，延長至 2028-09-30；以台電函轉載與國發會資料核實，最新完整官方契約附件細節仍待取得。工程逐 15min/1h 匹配 ≠ 契約同時段月結增量；不能承諾溢價或疊加收益。P1/P4 必須保留 regime_id、計量區間及契約權利界線。

**尚未驗證：** 37331 真實歷史覆蓋、NET_P 單位/時間與封裝；同步歷史負載；能源署容量實際檔；CWA/API 授權、Open-Meteo 合規服務與 archived run 覆蓋；最新一般／試行分配契約與實際交易資格；所有真實預測、調度、財務與部署。

**下一件事（P1-A）**：
1. 先讀 AGENTS.md、README.md、docs/03、04、09、10、11、12、13 及 docs/01，核對 GitHub 兩個最新提交。
2. 在有合法公開網路的環境依 docs/13 重跑探針；首次實測完整 37331，核對實際起迄、資料列、10min 覆蓋、異常與單位/時間；取得同步負載之前不計真實淨負載。保留原始版本或 hash，raw/private 不提交。
3. 實作 P1 ETL、時間/品質/單位檢查，再做 1h 基準預測與低風光歷史分析。真實資料仍受阻時，用明示 simulated 資料走最小 ETL→baseline→事件測試；天氣預報要有當時可取得時刻及固定 lead，不能用事後再分析冒充 forecast。
4. P2-P4 一律使用虛擬場址與假設情境，等相應數據授權後才進入受控真實實驗；P0 不預設提供實場控制、認列或商業收益。

**重跑指令（repo 根目錄）**：
```sh
python -m unittest discover -s tests -v
python scripts/p0_probe.py tp-generation --input data/sample/p0/tp-generation-excerpt.json --input-kind public_excerpt
python scripts/p0_probe.py tp-load --input data/sample/p0/tp-load-excerpt.json --input-kind public_excerpt
```

**交接規則：** 每階段完成後更新此區、實際測試及未驗證事項，不可只寫在對話。

## P1.1 補充（2026-12-31）
**2026-12-31 P1.1 新增交接（下列為較新狀態，前文 P0 狀態屬歷史）**：建立 feat/p1-1-spatial-capacity 分支，新增 scripts/p11_download.py、p11_spatial.py、src/bids/spatial.py、tests/test_p11_*、.github/workflows/p11-tests.yml、SIMULATED 範例及 docs/14。來源台電 29936/17141 及嘉義 52424 官方資料集/下載 URI 已核，CSV 查閱不可取；本地台電 API DNS failed，不代表服務停機。來源證據 D/B，沒有真實原始 CSV/真實容量數字，沒有設備地圖或全國容量實數比較。離線 21 個新測試於本地原型成功，GitHub CI 還需檢查；原 P0 測試本次隔離環境沒有聯合重跑。資料單位為 kW→MW，年份 ROC→AD，metadata hash/source/timestamp，scope 不同回傳 NOT_COMPARABLE。下一對話先讀 AGENTS、README、docs/03、04、09、12、14 與新程式，確認 PR/CI；首先在合法網路執行 python scripts/p11_download.py --source tp_fit_county --out data/raw/p11/tp_fit.csv；驗證 CSV 表頭、實際年份、縣市缺漏、重複、官方同母體比較；之後 P1.2 歷史發電量/天氣。公開 repo 禁止內部資料、客戶數據、金鑰；raw 僅 ignored data/raw。**P1.1 研究/程式完成，真實資料 gate BLOCKED。**


### P1.1 正式 GitHub CI 補驗（2026-12-31）
PR [#1](https://github.com/hwh0410/BIDS/pull/1)，首版 commit 2a9931c、測試修正 commit 6b9d70a：首版 CI 因測試 fixture 非 ASCII bytes literal 發生 SyntaxError，已修正為 UTF-8 encode。GitHub Actions [run 52927557099](https://github.com/hwh0410/BIDS/actions/runs/52927557099) 的 unittest 步驟 **37 tests PASS**（既有 P0 16 + 新增 P1.1 21）；此為完整 repo 測試，而非僅本地隔離測試。所有真實官方 CSV 下載與資料值驗收依然 BLOCKED，切勿混為同一項驗收。

## P1.1 真實資料補驗與最新跨對話交接（2026-12-31）
基準 main b9d94a2（PR #1 已合併）。此次九份官方用戶提供原檔全讀、可重現 scripts/p11_real.py、tests/test_p11_real.py、衍生輸出 data/derived/p11、真實稽核 docs/15。2014–2025 FIT 22縣市×2能源528權重；2025 PV 14,504.284784 MW/全國15,474.019976、風4,071.7662/全國4,517.1962，跨母體僅覆蓋比例。76項年/月同口徑檢核通過，PDF 11份，站月衝突4列隔離、台電場址小計差異未修正。45本地 unittest PASS；GitHub CI 尚未獨立驗證。提交以本次 GitHub commit 為準。九份授權目錄已核，原始檔與明細不公開。

**最新判定**：P1.1 縣市代理權重與來源稽核完成，真正全國設備位置、分陸離岸區域存量、歷史發布日期及 live API 未驗。無預測訓練。

**下一件事 P1.2**：讀 AGENTS、README、docs/03、04、09、12、14、15；確認本次提交與CI。先下載 37331 真實歷史10min出力，確認單位/完整性/負載；輸入合法氣象觀測與歷史預報，保留 lead、availability。利用FIT縣市權重作代理而不是全國精確位置；不要拿核准流量或年末快照回填逐時。原始官方資料存 data/raw/p11，跑 python scripts/p11_real.py --raw data/raw/p11 --out data/raw/p11/output；原始檔 hash 見 manifest。若需求網格/陸離岸實際容量，先向官方取得真實位置與有效期。

### P1.1 真實資料 GitHub CI 與合併補驗（2026-12-31）
PR [#2](https://github.com/hwh0410/BIDS/pull/2)、feature commit `f6a38bb`；GitHub Actions [52931496522](https://github.com/hwh0410/BIDS/actions/runs/52931496522) unit-tests workflow 及 `python -m unittest discover -s tests -v` 步驟成功，已合併 main `7b15884`。九檔真實 ETL 本地重跑兩個輸出目錄逐檔一致；CI 不含原件，並非線上真實資料下載實測。前文「CI 尚未獨立驗證」為合併前歷史狀態。原始檔仍留在受控 raw，不進 repo。

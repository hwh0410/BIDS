# 10｜驗證與驗收基準

## 資料
來源／授權／更新時點可追溯；單位、時區、缺失與異常處理有測試；區分預報發布時間與有效時間。

## 預測
時間切分、walk-forward、baseline 對照、無資訊洩漏、MAE/RMSE 與事件 Recall／Precision。

## 工程
質能守恆、初末庫存、容量上下限、機組啟停、熱／燃料需求及排放等限制；調度前後以同一資源條件比較。

## 經濟
逐項明列 CAPEX／OPEX／價格來源，避免雙重收益；可回算增額現金流、IRR／NPV／損益兩平溢價。

## 軟體
測試可重跑；圖表標記 data_kind、時間基準與來源；不含 secrets 或內部資料；網站無假 API 成功聲明。

## 階段完成條件
P0：來源矩陣與關鍵 API 實測；P1：ETL／回測；P2：模型守恆測試；P3：調度可行性與 baseline；P4：現金流可核對；P5：部署與端到端驗收。

## P0 執行紀錄（2026-12-31）

| 項目 | 實際結果 | 判定 |
|---|---|---|
| 資料清冊／授權 | 實際回應 R、文件 D、阻塞 B、模擬 S 已區分；見 docs/03 | 文件完成 |
| 8931 即時機組 JSON | 以公開查閱工具讀取官方 JSON，DateTime 2026-12-31T10:20:00；觀察 BOM、aaData、風光小計、缺容量與括號數值 | 回應已閱，非本機連續連線測試 |
| 162595 系統供需 JSON | 以公開查閱工具讀取官方 JSON；curr_load=2989.2、publish_time 115.12.31(四)15:00，未證明量測時刻/單位 | 回應已閱，未可與前者對齊 |
| 37331 歷史、19995 每日、160061 容量 | 官網資料下載連結已查；查閱工具無法取得檔案內容 | 未完成實際資料驗證 |
| CWA 觀測／預報 | 官方目錄、REST guide、使用規範已核，未提供有效會員授權碼 | 未正式發出 API 請求 |
| Open-Meteo | 規格、授權與預報/歷史模式區分已核；公開測試 GET 查閱工具不可取用 | 未取得完整 payload；無真實天氣回測 |
| 策略與制度 | 已確認 2026-09-03 試行計畫改為同時間電價時段月結；完整最新契約待核 | 文件／範圍決策完成 |
| Python 檢查程式 | Python 3.12.16，本機離線 16 項 unittest 通過，兩份真實公開摘錄 CLI exit 0、shape_ok；無外部依賴 | **PASS（離線）** |
| 回測／實場／部署 | 無執行 | 不屬本次功能，不得標通過 |

### 可重現測試（最後執行 2026-12-31 15:24 Asia/Taipei）

```sh
python -m unittest discover -s tests -v
python scripts/p0_probe.py tp-generation --input data/sample/p0/tp-generation-excerpt.json --input-kind public_excerpt
python scripts/p0_probe.py tp-load --input data/sample/p0/tp-load-excerpt.json --input-kind public_excerpt
```

- 16 tests：公開出力與負載摘錄、暫定時區、去除小計重計、缺容量、重複/缺小計、服務失敗、歷史候選格式/重複、氣象合成欄位/單位/長度/重複/缺測、BOM/錯誤 JSON、回應大小上限、NaN/缺失、免費服務使用授權 gate。皆 PASS。
- 摘錄 SHA-256（**不是完整來源快照 hash**）：generation 82dcbd41f915b1504a8159d9cfe64663d4cae5e1708d1c3caa3fb6b8e3d5b4a0；load f41657975fc0cf594b2750b9dfac56494ff59d2763f6df2c5eeea60c9d0c69cb。樣本來源在 data/sample/p0/README.md。
- 本次只有公開查閱工具取得這兩份端點內容、並以摘錄驗證程式；沒有本機對外完整下載或自動採集。歷史候選解析只用 simulated tests，未證明服務 schema；天氣候選亦 simulated。
- P0 階段判定：**Conditional GO**；完成研究文件及可執行原型檢查，但關鍵 API 實測仍部分受阻，不能宣稱全部通過。P1 首先補驗未解除關卡，再決定真實資料或合成資料回測。詳見 docs/12、13。

## P1.1 補充（2026-12-31）
P1.1 本地隔離原型（2026-12-31）：21/21 新增 unittest PASS，模擬 normalize/aggregate/SVG/crosscheck CLI 運作；scope mismatch 返回 NOT_COMPARABLE。原 P0 16 tests 未於此隔離工作環境聯合執行，GitHub CI 需另驗。官方台電 29936/17141 CSV 查閱 inaccessible，容器 DNS failed；真實來源資料/全縣市裝置容量、精確位置、實數 crosscheck 均未驗。見 docs/14。


### P1.1 正式 GitHub CI 補驗（2026-12-31）
PR [#1](https://github.com/hwh0410/BIDS/pull/1)，首版 commit 2a9931c、測試修正 commit 6b9d70a：首版 CI 因測試 fixture 非 ASCII bytes literal 發生 SyntaxError，已修正為 UTF-8 encode。GitHub Actions [run 52927557099](https://github.com/hwh0410/BIDS/actions/runs/52927557099) 的 unittest 步驟 **37 tests PASS**（既有 P0 16 + 新增 P1.1 21）；此為完整 repo 測試，而非僅本地隔離測試。所有真實官方 CSV 下載與資料值驗收依然 BLOCKED，切勿混為同一項驗收。

## P1.1 真實原件補驗（2026-12-31）
實際九原檔執行 scripts/p11_real.py 成功，45本地 unittest PASS；76項同母體官方年/月容量比對PASS，台電躉購與全國比較為不同母體。衝突站月及場址小計差異記錄於 docs/15 及 audit.json。無模型訓練或氣象/高頻API實測。

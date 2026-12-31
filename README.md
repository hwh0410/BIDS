# BIDS｜生質能智慧調度決策平台
**Bioenergy Intelligent Dispatch System**

以風光發電預測、綠電供需缺口辨識及生質能儲存／設備模型，探索沼氣與固態生質能的彈性調度價值。

> **核心問題：** 在不違反工程與市場制度限制的前提下，如何將有限的生質能源配置到更有價值的發電時段？

## 重要界線
- 台灣**系統層級的低風光／淨負載事件**與**企業契約層級的綠電媒合缺口**是不同指標，不得混用。
- 「電力缺口」不等於實際停電或供電不足；「時間媒合改善」不等於已實現售電收入。
- FIT、CPPA、T-REC、輔助服務與時間媒合適用性須逐案核實，不能預設可以重複領取。
- 目前為**研究／決策支援平台**，不直接下達實場控制指令。
- 公開資料、氣象預報、歷史觀測、模擬與商業假設需標示來源及時間戳記。
- 本 repo 為**公開**；禁止放入工研院內部資料、客戶資訊、實場敏感參數與密鑰。

## 開發路線
| 階段 | 工作主題 | 主要成果 |
|---|---|---|
| P0 | 研究與資料可行性 | 資料來源清冊、制度／文獻、MVP 規格 |
| P1 | 風光資料與缺口分析 | 可重現 ETL、歷史圖表、基準預測與驗證 |
| P2 | 生質能場數位模型 | 沼氣／儲氣／發電、固態燃料模型及單元測試 |
| P3 | 智慧調度最佳化 | Rule-based、MILP、滾動排程及可行性驗證 |
| P4 | 技術經濟評估 | 比較情境、成本／溢價、敏感度 |
| P5 | 整合與實場驗證 | 專業儀表板、API、公開展示與授權實場驗證 |

各階段可在不同 ChatGPT 對話進行，但共享本 repo 文件。先讀 [AGENTS.md](AGENTS.md)、[專案章程](docs/00_Project_Charter.md)、[目前狀態](docs/09_Development_Log.md)，再閱讀對應階段文件。每次完成工作**必須同步更新進度日誌與交接區塊**。

## 文件索引
- [專案章程](docs/00_Project_Charter.md)
- [電力制度](docs/01_Energy_Policy.md)
- [研究文獻](docs/02_Literature_Review.md)
- [資料契約](docs/03_Data_Sources.md)
- [預測模型](docs/04_Forecasting_Model.md)
- [生質能模型](docs/05_Bioenergy_Model.md)
- [調度模型](docs/06_Dispatch_Optimization.md)
- [技術經濟](docs/07_Techno_Economic_Analysis.md)
- [架構與部署](docs/08_System_Architecture.md)
- [進度與交接](docs/09_Development_Log.md)
- [驗證標準](docs/10_Validation_Report.md)
- [各階段可複製提示詞](docs/11_Phase_Prompts.md)

- [P0 MVP 決策與 P1 規格](docs/12_P0_MVP_Decision.md)
- [P0 來源檢查操作指南](docs/13_P0_Probe_Guide.md)

**2026-12-31 狀態：** P0 公開來源研究、兩個台電 JSON 回應稽核、離線 smoke probe 與測試已完成。歷史出力完整檔、氣象授權/API、同時負載及部分契約仍未驗證；P1 原型 Conditional GO。尚無正式時序資料集、預測、調度演算法或部署。

離線快速檢查（Python 3.10+）：

```sh
python -m unittest discover -s tests -v
python scripts/p0_probe.py tp-generation --input data/sample/p0/tp-generation-excerpt.json --input-kind public_excerpt
```

## P1.1 補充（2026-12-31）
P1.1 2026-12-31：新增縣市光電躉購容量 ETL、白名單 CSV 下載器、嚴格 QA、容量權重、模擬 SVG、測試；見 docs/14_P1_1_Spatial_Capacity.md。官方原始 CSV 下載受阻，故無真實容量地圖或官方實數總量驗收。P1.1 部分完成，下一階段優先補實測。

## P1.1 真實資料補驗（2026-12-31）
已使用九份官方原始檔完成 FIT 縣市風光2014–2025容量權重與全國容量交叉驗證，見[真實資料稽核](docs/15_P1_1_Real_Data_Audit.md)及[公開衍生結果](data/derived/p11/README.md)。P1.1 縣市代理權重達成，設備級與分陸離岸全國區域存量仍待驗；P1.2 優先逐時風光/氣象資料，未訓練模型。

# 02｜文獻與國際實務（P0）
查核日 2026-12-31。原始報告目錄、摘要及部分正文核對；不是完整系統性回顧或已校準工程參數。以下引用為研究證據，非台灣費率或實際案場參數。

| 文獻／機構、年份與原始來源 | 地區／研究方法、條件 | 結論與 BIDS 可採用項目 | 適用限制 |
|---|---|---|---|
| IEA Bioenergy Task 44, [Flexible Bioenergy](https://task44.ieabioenergy.com/flexible-bioenergy/)（現行網站） | 國際技術概念，時間、空間、燃料、產品、操作彈性 | 儲能、尖峰供熱與可調度供電可在不同時間尺度互補風光；以可用功率/持續時間/能源庫存建模 | 概念不等於市場報價及實場可用率 |
| IEA Bioenergy Task 44, [Technologies for Flexible Bioenergy (Updated)](https://task44.ieabioenergy.com/publications/technologies-for-flexible-bioenergy-updated/)（2025-04） | 跨技術調查、成熟度及技術示例；[報告附錄](https://task44.ieabioenergy.com/wp-content/uploads/sites/12/2025/04/IEAB-Task-44_2025_-Report-Technologies-for-Flexible-Bioenergy-Update.pdf) | 沼氣、固態燃燒 CHP 與熱儲存可提供短/長期不同彈性；P2 分開模型；固態至少有熱慣性、蒸汽/熱需求、最低出力與啟停 | 技術差異大，不能用單一效率、爬坡或國外補貼代入 |
| IEA Bioenergy Task 37, [Integration of biogas systems into the energy system: Technical aspects of flexible plant operation](https://task37.ieabioenergy.com/technical-reports/integration-of-biogas-systems/)（2020-08；[報告](https://www.ieabioenergy.com/wp-content/uploads/2020/09/Integration-of-biogas-systems-into-the-energy-system-Report.pdf) §2.4 等） | 國際沼氣應用及控制；氣體、電、熱多能量向量 | 可將相對持續產氣與可變發電解耦，較大轉換容量和儲氣支援時移；需考慮可控產氣、廢熱承諾、運轉排程與安全儲量 | 必須有足夠儲氣／設備與合約，不能推定任意變更進料都安全 |
| Dotzauer et al. (2019), [How to measure flexibility – Performance indicators for demand driven power generation from biogas plants](https://doi.org/10.1016/j.renene.2018.10.021)，Renewable Energy 134, 135–146；[UFZ 研究機構摘要](https://www.ufz.de/index.php?en=20939&pub_id=21031) | 多個歐洲研究案例與模擬比較，八項指標 | 短期彈性以 CHP 功率帶與變動速率為關鍵，長期受儲氣與操作和產氣調節所限。P2/3 KPI：MW/min、可調 MW、持續 h、庫存與爬坡 | 數據依設備/操作而變；不直接搬用案例數值 |
| Körber, Weinrich, Span, Gerber (2022), [Demand-oriented biogas production to cover residual load of an electricity self-sufficient community using a simple kinetic model](https://doi.org/10.1016/j.biortech.2022.127664)，Bioresource Technology | 實驗室 AD 以玉米青貯和甜菜、模型控制、合成社群殘餘負載 | 作者示範可調產氣與供氣排程可降低緩衝容量需求；也評估消化穩定。BIDS 先固定產氣/調發電，P2 之後才考慮受限產氣模型與動態穩定性 | 原料、槽型、時間尺度與台灣場址不同；不可套用其儲氣尺寸/進料策略 |
| [Estimating the revenue potential of flexible biogas plants in the power sector](https://doi.org/10.1016/j.enpol.2019.01.007) (2019), Energy Policy 128, 402–410；[出版社摘要](https://www.sciencedirect.com/science/article/pii/S0301421519300072) | 德國及義大利區域，2008–2017 逐時價格、混整數機組排程 | 案例增額收入隨市場變化而縮減，額外收益不一定足夠支撐擴充設備。P4 同資源固定/彈性對照增額收入、CAPEX/OPEX、所需溢價 | 國外現貨價格制度非台灣市場；只採比較方法，不採研究價格 |

## 研究假設與下一步
- 假設 H1：具可控 CHP 與安全可用庫存的虛擬沼氣場，可在同等總產氣資源及末端庫存條件下，提高指定低風光時段的供電量。由 P2/3 測試，不預設必然成立。
- H2：時移可提高企業逐時綠電匹配，但真正可結算增量須依 [制度與版本](01_Energy_Policy.md)；比較無價差基準及有溢價情境，不能用國外市場價格直接估台灣收入。
- H3：固態生質能的彈性受燃料庫存、含水率、熱慣性、啟停、空污與熱需求限制，需獨立技術/經濟參數，先不納入沼氣 MVP。
- P1 待驗證：persistence、同時刻前日季節性、氣象預測模型的時間切分與固定 lead 回測。預測不確定性必須傳入 P3，而非直接使用事後真值排程。
- 將設備數據與文獻參數保存為值、單位、來源、地域、適用條件、範圍與 uncertainty；尚無授權設備數據，首版只做假設參數敏感度而非個案套用。

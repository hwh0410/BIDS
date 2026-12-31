# 03｜資料來源與資料契約

## 候選資料
- 台電公開即時／歷史發電資訊、負載與機組容量（公開欄位、機組分類、更新頻率與歷史完整性均**待逐項實測**）。
- 中央氣象署觀測、預報及能源氣象產品（API 資格與授權待確認）。
- Open-Meteo／ERA5（留意 license、時間代表性與 forecast vs reanalysis）。
- 企業與案場資料：僅在合法授權且有保護措施時使用。

## 共同欄位草案
`timestamp_utc`, `timestamp_local`, `source`, `source_url`, `retrieved_at_utc`, `region`, `technology`, `capacity_mw`, `generation_mw`, `energy_mwh`, `data_kind`, `quality_flag`, `revision`。

`data_kind`: observed | forecast | reanalysis | simulated | estimated。資料修訂與單位轉換需保留 lineage。

## 檢查事項
[ ] 各來源 API 是否實際可存取
[ ] 時區／夏令時間／API 時戳定義
[ ] 發電量「功率」與「區間電量」區分
[ ] 裝置容量歷史變動與技術分類
[ ] 缺失／延遲／重複／負值／異常
[ ] 與公開授權相容的資料保存策略
[ ] 預報發布時刻與預測有效時刻，避免事後資訊洩漏

對外展示數值需具備來源、更新時間及實際／模擬標示。

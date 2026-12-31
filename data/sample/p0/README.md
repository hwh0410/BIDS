# P0 公開資料摘錄（非完整快照／非即時資料）

由 2026-12-31 查閱台灣電力公司官方 JSON 所見的少量公開欄位手動摘錄，重新排版，**不是原始檔、不是完整機組列、不可用於回測或代表現在時刻**。兩份摘錄時間不一致，不可相減。

- `tp-generation-excerpt.json`：台灣電力公司，[各機組發電量即時資訊（8931）](https://data.gov.tw/dataset/8931)，[原始 JSON](https://service.taipower.com.tw/data/opendata/apply/file/d006001/001.json)，來源 DateTime 2026-12-31T10:20:00。僅保留太陽能及風力官方小計列。
- `tp-load-excerpt.json`：台灣電力公司，[今日系統供需狀況（162595）](https://data.gov.tw/dataset/162595)，[原始 JSON](https://service.taipower.com.tw/data/opendata/apply/file/d006020/001.json)，來源 publish_time 115.12.31(四)15:00。僅保留目前負載及預估欄位兩筆；publish_time 不證明目前負載的量測時刻。
- 授權：[政府資料開放授權條款第 1 版](https://data.gov.tw/license)，資料提供機關為台灣電力股份有限公司。改作僅為欄位節錄／格式整理。
- 測試中另建的假資料為 simulated，非真實氣象或發電歷史。

# 13｜P0 可執行來源檢查
使用 Python 3.10+ 標準函式庫，無 pip 套件、無 API key、無資料上傳及自動排程。
`scripts/p0_probe.py` 只檢查回應形狀、部分數值與時間欄、摘要及 payload SHA-256；`shape_ok` 不等同資料完整、來源可長期連線、可直接回測、或單位與時間已核實。

## 離線重現（不需要網路）
於 repo 根目錄執行：
```sh
python -m unittest discover -s tests -v
python scripts/p0_probe.py tp-generation --input data/sample/p0/tp-generation-excerpt.json --input-kind public_excerpt
python scripts/p0_probe.py tp-load --input data/sample/p0/tp-load-excerpt.json --input-kind public_excerpt
```
input-kind 為人工標示來源類型，程式本身不驗證其真偽；不確定時維持 unverified。合成資料請明示 `--input-kind simulated`。樣本來源及授權見 [README](../data/sample/p0/README.md)。

## 在允許公開網路的合法環境再測一次
以下是尚未在本機進行成功 HTTP 請求的待執行命令；摘要會顯示 HTTP 狀態、回應 bytes/hash 與解析結果，失敗以 exit code 1，參數錯誤 2 結束。每次 request 有 30s timeout 並預設 8 MiB 回應限制（最多 256 MiB 可配置），不以重試迴圈超量請求。
```sh
python scripts/p0_probe.py tp-generation --live
python scripts/p0_probe.py tp-load --live
python scripts/p0_probe.py tp-history --live --max-mib 128
```
如果歷史回應大於上限，先查明檔案大小、格式，P1 採受控下載和流式解析；若 envelope 不在目前候選形狀，手動查核並更新 parser，不要假造格式。NET_P 單位與時區未確認，即使 shape_ok 也不可直接拿去整合。即時負載目前無獨立量測時標和單位證據，不能與即時發電直接相減。

Open-Meteo 免費端點只允許非商業使用。僅在確認用途符合其條款時執行以下一次小型公開網格測試：
```sh
python scripts/p0_probe.py om-forecast --live --allow-noncommercial
```
正式商業或超額用途要採合適有授權的服務／自建；未執行成功測試前維持 D/B。CWA 需有效會員授權碼；不在此版程式接入 credentials。依官方 [開發指南](https://opendata.cwa.gov.tw/devManual/insrtuction) 用授權 header，例：
```sh
# 先在本機受控環境設定 CWA_AUTHORIZATION（不將值寫入命令、repo 或日誌）
# 例如將私有目錄設好後才運行；先檢查環境變數非空
test -n "$CWA_AUTHORIZATION" && curl --fail --silent --show-error --max-time 30 \
  -H "Authorization: $CWA_AUTHORIZATION" \
  'https://opendata.cwa.gov.tw/api/v1/rest/datastore/O-A0001-001?format=JSON' \
  -o /tmp/bids-cwa-observation.json
```
不要貼出完整含金鑰 URL 或 request header；原始資料保存在受控環境。此命令未執行、未取得憑證；先核對 API 配額、資料權利及授權，且不得取得/公開任何內部案場、企業電號或私有資料。

## P0 驗證紀錄
詳見 [10 驗證報告](10_Validation_Report.md)。兩個台電官方端點回應透過公開查閱工具確認後，手動節錄部分 JSON 供上述離線 smoke test。並未以程式即時下載完整原始檔；即時端點會變動，原始完整內容 hash 無法從摘錄恢復。測試所用歷史和天氣是假資料，未推定其 API 結構完全相同。

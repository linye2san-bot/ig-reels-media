# YouTube Shorts 自動上傳（只用 requests）

目標頻道：CozyToBaddie（`@xingwaulin9750`）。
注意：这个 URL 是频道页面，不能當 IG 的 `video_url` 用；這支是另一條上傳線。

## 準備（一次就好）
1. Google Cloud 開專案，啟用 YouTube Data API v3。
2. 建 OAuth Client ID（桌面應用），下載不用，直接抄 ID/Secret。
3. `複製 config.example.env 為 .env`，填 CLIENT_ID/SECRET。
4. `python get_refresh_token.py`，照指示開網址選頻道，拿 refresh_token 回填 `.env`。
5. 第一次建議 `PRIVACY=unlisted`，成功後再改 public。

## 使用
1. `python build_yt_queue.py` 產生 `yt_queue.csv`（18 列，明天起每天 1 支，標題都帶 #Shorts）。
2. 打開 `yt_queue.csv` 改標題/說明（標題 100 字內、說明 5000 字內）。
3. `python yt_shorts_upload.py --dry-run` 先驗證。
4. `python yt_shorts_upload.py --limit 1` 傳 1 支測試。
5. `setup_yt_task.ps1` 設每天 19:30 自動傳（跟 IG 19:00 錯開）。

## 配額
- 1 支上傳約 1600 單位，每日上限通常 10000，每天 1 支很安全。
- 直式 10 秒會被自動判 Shorts，標題/說明有 #Shorts 更穩。

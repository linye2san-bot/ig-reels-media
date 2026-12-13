# IG 自動發文（官方 Graph API / Reels）

## 你要準備的 3 件事
1. IG 已是商業/創作者帳號，且已連結 FB 粉專。
2. Meta App 有 `instagram_basic` + `instagram_content_publish` 權限，取得長期權杖。
3. 18 支 MP4 已放到公開 HTTPS 網址（R2/S3/主機皆可，需能直接下載）。

## 使用步驟
1. 複製 `config.example.env` 為 `.env`，填入 `IG_USER_ID`、`ACCESS_TOKEN`、`VIDEO_BASE_URL`。
2. `python build_queue.py` 產生 `queue.csv`（18 列，明天起每天 1 支）。
3. 打開 `queue.csv` 改文案（`caption` 欄，2200 字內）。
4. `python ig_reels_publish.py --dry-run` 先驗證不發文。
5. `python ig_reels_publish.py --limit 1` 發 1 支測試。
6. `setup_task.ps1` 設每天 19:00 自動跑 `run_daily.bat`。

## 注意
- API 只吃公開 `video_url`，本機路徑發不出去。
- 權杖約 60 天過期，過期換一組更新 `.env` 即可。
- 你的 txt 是 AI 生成指令，不是貼文文案，`build_queue.py` 已按檔名自動產生短文案。

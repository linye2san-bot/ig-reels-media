# 用 GitHub Release 當 IG 公開片源

## 重要：不要推整顆 F 槽
本機 git 根在 `F:/`，且還沒連遠端。千萬別在那裡 `git add .`，
會把整顆硬碟推進去。做法是在專案下另建獨立 repo，只放腳本。

## 快速步驟（repo 已定：linye2san-bot/ig-reels-media）
1. 確認 repo 是公開（IG 抓檔必須公開）。
2. 在能上 github.com 的電腦跑 `push_to_github.ps1`（本機 proxy 會擋）。
   它會把 `ig_autopost/`、`yt_autopost/` 推上 main，再發 `videos-v1` Release。
   `.gitignore` 已擋掉 `.env` 和 `*.mp4`，權杖不會外流。
3. `queue.csv` 的 18 個 `video_url` 已填好 Release 直連，
   發版後跑 `python ig_autopost/ig_reels_publish.py --dry-run` 驗證。

## 手動步驟（不用腳本時）
4. 跑 `python ig_autopost/prepare_github_release.py`，
   會在 `release_assets/` 產生 18 個 ASCII 檔名（`richang-10.mp4` 等）。
5. 上傳 Release：
   `gh release create videos-v1 release_assets/*.mp4 --title videos-v1 --notes "18支公開片源"`
6. `.env` 的 `VIDEO_BASE_URL` 已設為：
   `https://github.com/linye2san-bot/ig-reels-media/releases/download/videos-v1/`

## 限制
- Release 單檔上限 2GB，這批每支 4~9MB，共 90MB，沒問題。
- 改片要發新版 Release 或換檔名，IG 排程才不會抓到舊快取。
- 影片放在公開 repo 代表任何人可下載，可接受才用這招，
  否則改用 R2/S3 並設防盜連。

# 每天 19:30 自動上傳 1 支 Shorts（IG 排 19:00 錯開）
$task = "AI影片自動上傳YTShorts"
$bat = Join-Path $PSScriptRoot "run_yt_daily.bat"
schtasks /create /tn $task /tr "`"$bat`"" /sc daily /st 19:30 /f
schtasks /query /tn $task

# 每天 19:00 自動發 1 支（需先測過 .env + 公開網址）
$task = "AI影片自動發IG"
$bat = Join-Path $PSScriptRoot "run_daily.bat"
schtasks /create /tn $task /tr "`"$bat`"" /sc daily /st 19:00 /f
schtasks /query /tn $task

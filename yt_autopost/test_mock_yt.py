"""Mock 測試：不打真實 YouTube，只驗 metadata 與流程。"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from unittest.mock import patch, MagicMock
import yt_shorts_upload as yt

row = {"title": "test｜AI 質感短片 #Shorts", "description": "d #Shorts",
       "tags": "Shorts|AI影片", "privacy": "unlisted"}
cfg = {"CATEGORY_ID": "22", "PRIVACY": "unlisted", "MADE_FOR_KIDS": "false"}
body = yt.build_body(row, cfg)
assert body["snippet"]["title"].endswith("#Shorts")
assert body["status"]["privacyStatus"] == "unlisted"
assert len(body["snippet"]["tags"]) == 2

with patch.object(yt.requests.Session, "post") as mp, patch.object(yt.requests.Session, "put") as mu:
    init = MagicMock(status_code=200, headers={"location": "https://upload/session/123"})
    done = MagicMock(status_code=200)
    done.json.return_value = {"id": "vid999"}
    mp.return_value = init
    mu.return_value = done
    vid = yt.upload_one("fake-token", body, __file__)
    assert vid == "vid999", vid
print("mock yt upload flow OK")

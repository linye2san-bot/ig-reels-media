"""Mock 測試：不打真實 API，驗證建容器->輪詢->發布流程。"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from unittest.mock import patch, MagicMock
import ig_reels_publish as pub

cfg = {"IG_USER_ID": "123", "ACCESS_TOKEN": "tok", "API_VERSION": "v21.0",
       "POLL_INTERVAL_SEC": "0", "POLL_TIMEOUT_SEC": "10"}

queue = [{"id": "container1"}, {"id": "media99"}]
with patch.object(pub.requests, "post") as mp, patch.object(pub.requests, "get") as mg:
    # requests.post(...).json() 需回 MagicMock
    def pj(url, data=None, timeout=30):
        m = MagicMock()
        m.status_code = 200
        m.json.return_value = queue.pop(0)
        return m
    mp2 = MagicMock(side_effect=pj)
    with patch.object(pub.requests, "post", mp2):
        mgm = MagicMock()
        mgm.status_code = 200
        mgm.json.return_value = {"status_code": "FINISHED"}
        with patch.object(pub.requests, "get", return_value=mgm):
            cid = pub.create_container(cfg, "https://cdn.example.com/a.mp4", "test")
            assert cid == "container1", cid
            pub.wait_finished(cfg, cid)
            mid = pub.publish(cfg, cid)
            assert mid == "media99", mid
print("mock publish flow OK")

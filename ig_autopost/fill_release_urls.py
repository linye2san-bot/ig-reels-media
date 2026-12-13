"""把 queue.csv 的 video_url 填成 GitHub Release 直連（含 ASCII 檔名對應）。"""
import csv, pathlib, urllib.parse, sys

HERE = pathlib.Path(__file__).resolve().parent
BASE = sys.argv[1] if len(sys.argv) > 1 else \
    "https://github.com/linye2san-bot/ig-reels-media/releases/download/videos-v1/"
if not BASE.endswith("/"):
    BASE += "/"

mapping = {r["original"]: r["asset"] for r in
           csv.DictReader(open(HERE / "asset_map.csv", encoding="utf-8-sig"))}
qp = HERE / "queue.csv"
rows = list(csv.DictReader(open(qp, encoding="utf-8-sig")))
assert len(rows) == 18 and len(mapping) == 18
for r in rows:
    asset = mapping[r["video_file"]]
    r["video_url"] = urllib.parse.urljoin(BASE, urllib.parse.quote(asset))
with open(qp, "w", newline="", encoding="utf-8-sig") as fp:
    w = csv.DictWriter(fp, fieldnames=rows[0].keys())
    w.writeheader()
    w.writerows(rows)
print(f"filled {len(rows)} video_url with base {BASE}")

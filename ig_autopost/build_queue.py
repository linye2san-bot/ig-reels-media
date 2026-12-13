"""掃描上層 18 支 MP4，產生 queue.csv，每天 1 支。"""
import csv, os, pathlib, datetime, urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = pathlib.Path(__file__).resolve().parent / "queue.csv"

CAPTIONS = {
    "日系": "日系氛圍感變裝，一秒切換氣場\n10 秒短片，每天一款\n\n#日系 #日系穿搭 #變裝 #換裝挑戰 #AI影片 #reels",
    "日常": "日常氛圍感變裝，一秒切換氣場\n10 秒短片，每天一款\n\n#日常 #日系穿搭 #變裝 #換裝挑戰 #AI影片 #reels",
    "性感": "性感氛圍小短片，鏡頭感拉滿\n喜歡這種風格請留言敲碗下一套\n\n#性感 #氛圍感 #穿搭 #AI影片 #reels",
    "gemini": "AI 生成短片，每日更新\n10 秒質感畫面\n\n#AI影片 #AIGC #短影音 #reels #質感",
}

def pick_caption(name: str) -> str:
    if "日系" in name:
        base = CAPTIONS["日系"]
    elif "日常" in name:
        base = CAPTIONS["日常"]
    elif "性感" in name:
        base = CAPTIONS["性感"]
    else:
        base = CAPTIONS["gemini"]
    title = pathlib.Path(name).stem
    return f"{title}｜{base}"

def main(start: str = "", per_day: int = 1):
    mp4s = sorted([f for f in os.listdir(ROOT) if f.lower().endswith(".mp4")])
    assert len(mp4s) == 18, f"預期 18 支，實際 {len(mp4s)}"
    d0 = datetime.date.fromisoformat(start) if start else datetime.date.today() + datetime.timedelta(days=1)
    with open(OUT, "w", newline="", encoding="utf-8-sig") as fp:
        w = csv.DictWriter(fp, fieldnames=[
            "order", "video_file", "video_url", "caption",
            "scheduled_date", "status", "container_id",
            "media_id", "permalink", "error"])
        w.writeheader()
        for i, name in enumerate(mp4s):
            d = d0 + datetime.timedelta(days=i // per_day)
            w.writerow({
                "order": i + 1,
                "video_file": name,
                "video_url": "",
                "caption": pick_caption(name),
                "scheduled_date": d.isoformat(),
                "status": "pending",
                "container_id": "",
                "media_id": "",
                "permalink": "",
                "error": "",
            })
    print(f"wrote {OUT} rows={len(mp4s)} from={d0}")

if __name__ == "__main__":
    import sys
    start = sys.argv[1] if len(sys.argv) > 1 else ""
    main(start)

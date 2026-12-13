"""掃描上層 18 支 MP4，產生 yt_queue.csv。"""
import csv, os, pathlib, datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = pathlib.Path(__file__).resolve().parent / "yt_queue.csv"

def build_title(stem: str) -> str:
    if "日系" in stem or "日常" in stem:
        t = f"{stem}｜日常氛圍感變裝 #Shorts"
    elif "性感" in stem:
        t = f"{stem}｜性感氛圍短片 #Shorts"
    else:
        t = f"{stem}｜AI 質感短片 #Shorts"
    return t[:95]

def build_description(stem: str) -> str:
    if "日系" in stem or "日常" in stem:
        tags = "#Shorts #日常 #變裝 #換裝挑戰 #AI影片"
    elif "性感" in stem:
        tags = "#Shorts #氛圍感 #穿搭 #AI影片"
    else:
        tags = "#Shorts #AI影片 #AIGC #短影音"
    return f"{stem} 10 秒質感短片，每日更新\n喜歡請訂閱＋留言敲碗下一套\n\n{tags}"[:4800]

def build_tags(stem: str) -> str:
    base = ["Shorts", "AI影片"]
    if "日系" in stem or "日常" in stem:
        base += ["日常", "變裝", "換裝挑戰"]
    elif "性感" in stem:
        base += ["氛圍感", "穿搭"]
    else:
        base += ["AIGC", "短影音"]
    return "|".join(base)

def main(start: str = ""):
    mp4s = sorted([f for f in os.listdir(ROOT) if f.lower().endswith(".mp4")])
    assert len(mp4s) == 18, f"預期 18 支，實際 {len(mp4s)}"
    d0 = datetime.date.fromisoformat(start) if start else datetime.date.today() + datetime.timedelta(days=1)
    with open(OUT, "w", newline="", encoding="utf-8-sig") as fp:
        w = csv.DictWriter(fp, fieldnames=[
            "order", "video_file", "title", "description",
            "tags", "scheduled_date", "privacy",
            "status", "video_id", "url", "error"])
        w.writeheader()
        for i, name in enumerate(mp4s):
            stem = pathlib.Path(name).stem
            d = d0 + datetime.timedelta(days=i)
            w.writerow({
                "order": i + 1,
                "video_file": name,
                "title": build_title(stem),
                "description": build_description(stem),
                "tags": build_tags(stem),
                "scheduled_date": d.isoformat(),
                "privacy": "unlisted",
                "status": "pending",
                "video_id": "",
                "url": "",
                "error": "",
            })
    print(f"wrote {OUT} rows={len(mp4s)} from={d0}")

if __name__ == "__main__":
    import sys
    main(sys.argv[1] if len(sys.argv) > 1 else "")

"""YouTube Shorts 自動上傳，只用 requests，不需 google-api-client。"""
import csv, pathlib, sys, argparse
import requests

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
QUEUE = HERE / "yt_queue.csv"

def load_env(path):
    env = {}
    p = pathlib.Path(path)
    if p.exists():
        for line in open(p, encoding="utf-8"):
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip()
    return env

def get_access_token(client_id, client_secret, refresh_token):
    r = requests.post("https://oauth2.googleapis.com/token", data={
        "client_id": client_id,
        "client_secret": client_secret,
        "refresh_token": refresh_token,
        "grant_type": "refresh_token",
    }, timeout=30)
    j = r.json()
    if r.status_code >= 400 or "access_token" not in j:
        raise RuntimeError(f"換 access_token 失敗 {r.status_code}: {j}")
    return j["access_token"]

def build_body(row, cfg):
    tags = [t for t in row["tags"].split("|") if t][:8]
    return {
        "snippet": {
            "title": row["title"][:100],
            "description": row["description"][:5000],
            "tags": tags,
            "categoryId": cfg.get("CATEGORY_ID", "22"),
        },
        "status": {
            "privacyStatus": row.get("privacy") or cfg.get("PRIVACY", "unlisted"),
            "madeForKids": cfg.get("MADE_FOR_KIDS", "false").lower() == "true",
            "selfDeclaredMadeForKids": cfg.get("MADE_FOR_KIDS", "false").lower() == "true",
        },
    }

def upload_one(access_token, body, video_path):
    size = pathlib.Path(video_path).stat().st_size
    s = requests.Session()
    init = s.post(
        "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json; charset=UTF-8",
            "X-Upload-Content-Length": str(size),
            "X-Upload-Content-Type": "video/mp4",
        },
        json=body, timeout=30)
    if init.status_code not in (200, 201) or "location" not in init.headers:
        raise RuntimeError(f"建上傳工作階段失敗 {init.status_code}: {init.text[:500]}")
    with open(video_path, "rb") as fp:
        put = s.put(init.headers["location"],
                    headers={"Content-Length": str(size)},
                    data=fp, timeout=300)
    if put.status_code not in (200, 201):
        raise RuntimeError(f"上傳失敗 {put.status_code}: {put.text[:500]}")
    return put.json()["id"]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--limit", type=int, default=1)
    ap.add_argument("--env", default=str(HERE / ".env"))
    ap.add_argument("--date", default="")
    args = ap.parse_args()

    cfg = {"PRIVACY": "unlisted", "CATEGORY_ID": "22",
           "MADE_FOR_KIDS": "false", "MAX_PER_RUN": "1"}
    cfg.update(load_env(args.env))
    if not args.dry_run and ("請填" in cfg.get("CLIENT_ID", "") or "請填" in cfg.get("REFRESH_TOKEN", "")):
        print("請先複製 config.example.env 為 .env 並填入 CLIENT_ID/SECRET/REFRESH_TOKEN")
        return 2

    import datetime
    today = args.date or datetime.date.today().isoformat()
    rows = list(csv.DictReader(open(QUEUE, encoding="utf-8-sig")))
    due = [r for r in rows if r["status"] == "pending" and r["scheduled_date"] <= today][:args.limit]
    print(f"today={today} pending={sum(1 for r in rows if r['status']=='pending')} due={len(due)}")
    token = None
    if not args.dry_run and due:
        token = get_access_token(cfg["CLIENT_ID"], cfg["CLIENT_SECRET"], cfg["REFRESH_TOKEN"])
    for r in due:
        assert len(r["title"]) <= 100, "標題超過 100 字"
        assert len(r["description"]) <= 5000, "說明超過 5000 字"
        vp = ROOT / r["video_file"]
        assert vp.exists(), f"找不到 {r['video_file']}"
        assert "#Shorts" in r["title"] or "#Shorts" in r["description"], "缺 #Shorts 易被判成長片"
        print(f"[{r['order']}] {r['video_file']} | {r['title']}")
        if args.dry_run:
            continue
        try:
            vid = upload_one(token, build_body(r, cfg), str(vp))
            r["video_id"] = vid
            r["url"] = f"https://youtube.com/shorts/{vid}"
            r["status"] = "published"
            print(f"  uploaded {vid}")
        except Exception as e:
            r["status"] = "failed"
            r["error"] = str(e)[:500]
            print(f"  FAILED: {e}")
    if not args.dry_run:
        with open(QUEUE, "w", newline="", encoding="utf-8-sig") as fp:
            w = csv.DictWriter(fp, fieldnames=rows[0].keys())
            w.writeheader()
            w.writerows(rows)
    return 0

if __name__ == "__main__":
    sys.exit(main())

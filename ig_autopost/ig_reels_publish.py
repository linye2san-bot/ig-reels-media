"""官方 Graph API 發 Reels：建容器 -> 輪詢 -> 發布。"""
import csv, os, pathlib, sys, time, urllib.parse, argparse
import requests

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
QUEUE = HERE / "queue.csv"

def load_env(path):
    env = {}
    if not pathlib.Path(path).exists():
        return env
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip()
    return env

def api_post(url, params):
    r = requests.post(url, data=params, timeout=30)
    try:
        j = r.json()
    except Exception:
        j = {"raw": r.text}
    if r.status_code >= 400 or "error" in j:
        raise RuntimeError(f"API {r.status_code}: {j}")
    return j

def create_container(cfg, video_url, caption):
    url = f"https://graph.facebook.com/{cfg['API_VERSION']}/{cfg['IG_USER_ID']}/media"
    p = {
        "access_token": cfg["ACCESS_TOKEN"],
        "media_type": "REELS",
        "video_url": video_url,
        "caption": caption,
        "share_to_feed": "true",
    }
    return api_post(url, p)["id"]

def wait_finished(cfg, container_id):
    url = f"https://graph.facebook.com/{cfg['API_VERSION']}/{container_id}"
    t0 = time.time()
    while True:
        r = requests.get(url, params={
            "access_token": cfg["ACCESS_TOKEN"],
            "fields": "status_code,status",
        }, timeout=30)
        j = r.json()
        if r.status_code >= 400 or "error" in j:
            raise RuntimeError(f"poll {r.status_code}: {j}")
        code = j.get("status_code")
        if code == "FINISHED":
            return
        if code in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"container {code}: {j}")
        if time.time() - t0 > int(cfg.get("POLL_TIMEOUT_SEC", "300")):
            raise RuntimeError(f"poll timeout: {j}")
        time.sleep(int(cfg.get("POLL_INTERVAL_SEC", "10")))

def publish(cfg, container_id):
    url = f"https://graph.facebook.com/{cfg['API_VERSION']}/{cfg['IG_USER_ID']}/media_publish"
    return api_post(url, {
        "access_token": cfg["ACCESS_TOKEN"],
        "creation_id": container_id,
    })["id"]

def resolve_url(cfg, row):
    if row.get("video_url"):
        return row["video_url"].strip()
    base = cfg.get("VIDEO_BASE_URL", "").strip()
    if not base:
        raise RuntimeError("缺 VIDEO_BASE_URL，請先把影片放到公開 HTTPS 空間")
    return urllib.parse.urljoin(base, urllib.parse.quote(row["video_file"]))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--limit", type=int, default=1)
    ap.add_argument("--env", default=str(HERE / ".env"))
    ap.add_argument("--date", default="")
    args = ap.parse_args()

    cfg = {"API_VERSION": "v21.0", "POLL_INTERVAL_SEC": "10",
           "POLL_TIMEOUT_SEC": "300", "MAX_PER_RUN": "1"}
    cfg.update(load_env(args.env))
    if not args.dry_run and ("請填" in cfg.get("IG_USER_ID", "") or "請填" in cfg.get("ACCESS_TOKEN", "")):
        print("請先複製 config.example.env 為 .env 並填入真實值")
        return 2

    import datetime
    today = args.date or datetime.date.today().isoformat()
    rows = list(csv.DictReader(open(QUEUE, encoding="utf-8-sig")))
    due = [r for r in rows if r["status"] == "pending" and r["scheduled_date"] <= today][:args.limit]
    print(f"today={today} pending={sum(1 for r in rows if r['status']=='pending')} due={len(due)}")
    for r in due:
        url = resolve_url(cfg, r)
        cap = r["caption"]
        assert len(cap) <= 2200, "文案超過 IG 2200 字上限"
        assert (ROOT / r["video_file"]).exists(), f"找不到 {r['video_file']}"
        print(f"[{r['order']}] {r['video_file']} -> {url[:80]}...")
        if args.dry_run:
            continue
        try:
            cid = create_container(cfg, url, cap)
            r["container_id"] = cid
            wait_finished(cfg, cid)
            mid = publish(cfg, cid)
            r["media_id"] = mid
            r["status"] = "published"
            print(f"  published media_id={mid}")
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

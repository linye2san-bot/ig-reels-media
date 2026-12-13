"""把 18 支 MP4 複製成 ASCII 檔名，準備上傳 GitHub Release。

為什麼要轉：原檔名有中文、全形和反引號（`），放 URL 易被 IG 抓檔失敗。
ASCII 名最穩。原檔不動，新檔放在 release_assets/。
"""
import os, pathlib, shutil, csv

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUTDIR = pathlib.Path(__file__).resolve().parent / "release_assets"
MAP = pathlib.Path(__file__).resolve().parent / "asset_map.csv"

def safe_name(original: str, seen: set) -> str:
    stem = pathlib.Path(original).stem
    table = {"性感": "xinggan", "日系": "rixi", "日常": "richang"}
    for k, v in table.items():
        if k in stem:
            digits = "".join(c for c in stem if c.isdigit()) or "00"
            stem = f"{v}-{int(digits):02d}"
            break
    else:
        stem = stem.replace("`", "").replace(" ", "_")
    name = stem + ".mp4"
    n, i = name, 2
    while n in seen:
        n = f"{stem}-{i}.mp4"
        i += 1
    seen.add(n)
    return n

def main():
    mp4s = sorted([f for f in os.listdir(ROOT) if f.lower().endswith(".mp4")])
    assert len(mp4s) == 18, f"預期 18 支，實際 {len(mp4s)}"
    OUTDIR.mkdir(exist_ok=True)
    seen: set = set()
    rows = []
    for original in mp4s:
        safe = safe_name(original, seen)
        shutil.copyfile(ROOT / original, OUTDIR / safe)
        rows.append({"original": original, "asset": safe})
    with open(MAP, "w", newline="", encoding="utf-8-sig") as fp:
        w = csv.DictWriter(fp, fieldnames=["original", "asset"])
        w.writeheader()
        w.writerows(rows)
    print(f"copied {len(rows)} -> {OUTDIR}")
    print("接著跑：gh release create videos-v1 release_assets/*.mp4 --title videos-v1 --notes 18支公開片源")

if __name__ == "__main__":
    main()

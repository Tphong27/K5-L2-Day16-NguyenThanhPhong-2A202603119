import imagehash
from PIL import Image
import pandas as pd
from pathlib import Path
from datetime import date

BASE_DIR = Path(__file__).resolve().parent
IMG_DIR = BASE_DIR / "images_selected"
OUT_DIR = BASE_DIR / "submission_D"
if not IMG_DIR.is_dir() or not any(IMG_DIR.glob("*.png")):
    raise FileNotFoundError(
        f"Không tìm thấy ảnh PNG trong {IMG_DIR}. Chạy python download_kitti.py trước."
    )
OUT_DIR.mkdir(exist_ok=True)
(OUT_DIR / "evidence").mkdir(exist_ok=True)

# 1. Tính pHash
records = []
hashes = {}
for p in sorted(IMG_DIR.glob("*.png")):
    img = Image.open(p)
    h = imagehash.phash(img)
    hashes[p.name] = h
    records.append({
        "sample_id": p.stem,
        "source_name": "KITTI",
        "source_url": "https://www.cvlibs.net/datasets/kitti/",
        "source_version": "object_detection_2d",
        "source_item_id": p.name,
        "access_date": str(date.today()),
        "license_ref": "CC BY-NC-SA 3.0",
        "rights_status": "allowed",
        "approved_use": "lab",
        "rights_checked_on": str(date.today()),
        "rights_checked_by": "group",
        "share_allowed": "no",
        "transformations": "none",
        "checksum": "",
        "role": "pool",
        "group_id": "kitti_seq_000002_000142"
    })

df_manifest = pd.DataFrame(records)
df_manifest.to_csv(OUT_DIR / "data_manifest.csv", index=False, encoding="utf-8")
print(f"Đã tạo data_manifest.csv ({len(df_manifest)} dòng)")

# 2. Tìm cặp gần trùng (Hamming distance <= 8)
pairs = []
names = list(hashes.keys())
for i in range(len(names)):
    for j in range(i+1, len(names)):
        dist = hashes[names[i]] - hashes[names[j]]
        if dist <= 8:
            pairs.append({
                "left_id": names[i].replace(".png", ""),
                "right_id": names[j].replace(".png", ""),
                "grouped": "true",
                "near_duplicate": "true",   # giả định tạm, bạn có thể kiểm bằng mắt một số cặp
                "reference": "analyze_duplicates.py"
            })

df_pairs = pd.DataFrame(pairs)
df_pairs.to_csv(OUT_DIR / "evidence" / "pairs.csv", index=False, encoding="utf-8")
print(f"Đã tạo pairs.csv ({len(df_pairs)} cặp gần trùng)")

# 3. observations.csv (tạm gán tất cả vào 1 scene vì là ảnh liên tiếp)
observations = []
for r in records:
    observations.append({
        "sample_id": r["sample_id"],
        "cell_id": "day_unknown",
        "scene_id": "kitti_seq_000002_000142"
    })
pd.DataFrame(observations).to_csv(OUT_DIR / "evidence" / "observations.csv", index=False, encoding="utf-8")

# 4. quota.csv (ví dụ đơn giản)
quota = pd.DataFrame([
    {"cell_id": "day_unknown", "target": 5}
])
quota.to_csv(OUT_DIR / "evidence" / "quota.csv", index=False, encoding="utf-8")

print("\n=== Kết quả sơ bộ ===")
print(f"Tổng ảnh: {len(records)}")
print(f"Số cặp near-duplicate (dist<=8): {len(pairs)}")
print(f"Thư mục nộp bài tạm: {OUT_DIR}")

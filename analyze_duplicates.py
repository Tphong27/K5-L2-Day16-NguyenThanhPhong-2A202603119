"""Generate pHash candidates without changing manually reviewed evidence."""

import csv
from pathlib import Path

import imagehash
from PIL import Image


ROOT = Path(__file__).resolve().parent
IMAGE_DIR = ROOT / "images_selected"
OUTPUT = ROOT / "submission_D" / "evidence" / "phash_candidates.csv"
EXPECTED_IMAGES = 120
MAX_DISTANCE = 8


def main() -> None:
    images = sorted(IMAGE_DIR.glob("*.png"))
    if len(images) != EXPECTED_IMAGES:
        raise ValueError(
            f"Cần đúng {EXPECTED_IMAGES} ảnh PNG trong {IMAGE_DIR}, hiện có {len(images)}. "
            "Chạy python download_kitti.py và kiểm tra thư mục ảnh."
        )

    hashes = {}
    for path in images:
        with Image.open(path) as image:
            hashes[path.stem] = imagehash.phash(image, hash_size=8)

    candidates = []
    ids = sorted(hashes)
    for index, left_id in enumerate(ids):
        for right_id in ids[index + 1 :]:
            distance = hashes[left_id] - hashes[right_id]
            if distance <= MAX_DISTANCE:
                candidates.append((left_id, right_id, distance))

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(("left_id", "right_id", "phash_distance"))
        writer.writerows(candidates)

    comparisons = len(ids) * (len(ids) - 1) // 2
    print(f"Đã xét {comparisons} cặp từ {len(ids)} ảnh.")
    print(f"Đã ghi {len(candidates)} cặp ứng viên pHash ≤ {MAX_DISTANCE}: {OUTPUT}")
    print("Cần kiểm bằng mắt trước khi điền near_duplicate vào evidence/pairs.csv.")


if __name__ == "__main__":
    main()

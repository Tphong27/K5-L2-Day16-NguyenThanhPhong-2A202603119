"""Gán cell_id cho từng ảnh từ nhãn YOLO, theo protocol nhóm 03119 (đề D).

- vru_presence: có ít nhất một đối tượng lớp 3/4/5 (pedestrian, Person_sitting, cyclist).
- road_vehicle_count_bin: số đối tượng lớp 0/1/2/6 (car, van, truck, tram) là 0-1 hoặc >=2.
- Lớp 7 (misc) không dùng. Thiếu hoặc không đọc được file nhãn -> cell_id=unknown.

Script chỉ cập nhật cột cell_id trong submission_D/evidence/observations.csv.
scene_id kiểm tay được giữ nguyên; mã cảnh chung tạm từ lần chạy sơ bộ đổi thành unknown.
"""
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
IMG_DIR = BASE_DIR / "images_selected"
LABEL_DIR = BASE_DIR / "kitti_full" / "labels" / "train"
OBS_PATH = BASE_DIR / "submission_D" / "evidence" / "observations.csv"

VRU_CLASSES = {3, 4, 5}
VEHICLE_CLASSES = {0, 1, 2, 6}
PLACEHOLDER_SCENE = "kitti_seq_000002_000142"


def cell_for(sample_id: str) -> tuple[str, int, int]:
    label = LABEL_DIR / f"{sample_id}.txt"
    try:
        classes = [int(line.split()[0]) for line in label.read_text().splitlines() if line.strip()]
    except (OSError, ValueError, IndexError):
        return "unknown", -1, -1
    n_vru = sum(c in VRU_CLASSES for c in classes)
    n_veh = sum(c in VEHICLE_CLASSES for c in classes)
    vru = "vru" if n_vru else "no_vru"
    veh = "veh_2plus" if n_veh >= 2 else "veh_0_1"
    return f"{vru}_{veh}", n_vru, n_veh


def main() -> None:
    if not LABEL_DIR.is_dir():
        raise FileNotFoundError(f"Không thấy {LABEL_DIR}. Chạy python download_kitti.py trước.")
    sample_ids = sorted(p.stem for p in IMG_DIR.glob("*.png"))

    old_scene = {}
    if OBS_PATH.exists():
        old = pd.read_csv(OBS_PATH, dtype=str)
        old_scene = dict(zip(old["sample_id"], old["scene_id"]))

    rows = []
    for sid in sample_ids:
        cell, n_vru, n_veh = cell_for(sid)
        scene = old_scene.get(sid, "unknown")
        if not isinstance(scene, str) or scene in ("", PLACEHOLDER_SCENE):
            scene = "unknown"
        rows.append({"sample_id": sid, "cell_id": cell, "scene_id": scene})
        print(f"{sid}: vru={n_vru} veh={n_veh} -> {cell}")

    df = pd.DataFrame(rows)
    df.to_csv(OBS_PATH, index=False, encoding="utf-8", lineterminator="\r\n")
    print(f"\nĐã ghi {len(df)} dòng vào {OBS_PATH.relative_to(BASE_DIR)}")
    print(df["cell_id"].value_counts().to_string())


if __name__ == "__main__":
    main()

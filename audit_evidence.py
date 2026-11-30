"""Check consistency of track D evidence before presenting results."""

import csv
import hashlib
from collections import defaultdict
from itertools import combinations
from pathlib import Path

from evaluate_coverage import evaluate, read_rows


ROOT = Path(__file__).resolve().parent
SUBMISSION = ROOT / "submission_D"
EVIDENCE = SUBMISSION / "evidence"
IMAGE_DIR = ROOT / "images_selected"
LABEL_DIR = ROOT / "kitti_full" / "labels" / "train"


def pair_key(left: str, right: str) -> tuple[str, str]:
    if not left or not right or left == right:
        raise ValueError(f"Cặp ảnh không hợp lệ: {left!r}, {right!r}")
    return tuple(sorted((left, right)))


def check() -> None:
    manifest = read_rows(
        SUBMISSION / "data_manifest.csv",
        {"sample_id", "group_id", "checksum", "role", "rights_status"},
    )
    observations = read_rows(
        EVIDENCE / "observations.csv", {"sample_id", "cell_id", "scene_id"}
    )
    candidates = read_rows(
        EVIDENCE / "phash_candidates.csv",
        {"left_id", "right_id", "phash_distance"},
    )
    pairs = read_rows(
        EVIDENCE / "pairs.csv",
        {"left_id", "right_id", "grouped", "near_duplicate", "reference"},
    )
    summary, unknown_cells, included = evaluate(SUBMISSION)
    recorded_summary = read_rows(
        EVIDENCE / "coverage_summary.csv", set(summary[0])
    )
    expected_summary = [{key: str(value) for key, value in row.items()} for row in summary]
    if recorded_summary != expected_summary:
        raise ValueError("coverage_summary.csv khác kết quả evaluate_coverage.py")

    manifest_by_id = {row["sample_id"]: row for row in manifest}
    obs_by_id = {row["sample_id"]: row for row in observations}
    if len(manifest_by_id) != len(manifest) or set(manifest_by_id) != set(obs_by_id):
        raise ValueError("Manifest/observations có ID lặp hoặc không cùng tập mẫu")

    groups = defaultdict(list)
    for sample_id, row in obs_by_id.items():
        scene_id = row["scene_id"]
        if scene_id == "unknown":
            raise ValueError(f"{sample_id}: cảnh chưa được xác định")
        if manifest_by_id[sample_id]["group_id"] != scene_id:
            raise ValueError(f"{sample_id}: group_id khác scene_id")
        groups[scene_id].append(sample_id)

    candidate_keys = set()
    for row in candidates:
        key = pair_key(row["left_id"], row["right_id"])
        if key in candidate_keys or not set(key) <= set(manifest_by_id):
            raise ValueError(f"Ứng viên lặp hoặc không có trong manifest: {key}")
        if not 0 <= int(row["phash_distance"]) <= 8:
            raise ValueError(f"Ứng viên không đạt ngưỡng pHash ≤ 8: {key}")
        candidate_keys.add(key)

    pair_keys = set()
    counts = defaultdict(int)
    for row in pairs:
        key = pair_key(row["left_id"], row["right_id"])
        if key in pair_keys or not set(key) <= set(manifest_by_id):
            raise ValueError(f"Cặp lặp hoặc không có trong manifest: {key}")
        pair_keys.add(key)
        grouped = str(key in candidate_keys).lower()
        near_duplicate = str(obs_by_id[key[0]]["scene_id"] == obs_by_id[key[1]]["scene_id"]).lower()
        if row["grouped"] != grouped or row["near_duplicate"] != near_duplicate:
            raise ValueError(f"Cờ grouped/near_duplicate không khớp: {key}")
        if not row["reference"] or not (SUBMISSION / row["reference"]).is_file():
            raise ValueError(f"Cặp {key} không có tệp ghi chú kiểm tay")
        counts[(grouped, near_duplicate)] += 1

    same_scene_keys = {
        pair_key(*pair)
        for members in groups.values()
        for pair in combinations(members, 2)
    }
    if not candidate_keys <= pair_keys or not same_scene_keys <= pair_keys:
        raise ValueError("pairs.csv thiếu ứng viên pHash hoặc cặp cùng cảnh")

    if IMAGE_DIR.is_dir() and LABEL_DIR.is_dir():
        for sample_id, row in obs_by_id.items():
            image = IMAGE_DIR / f"{sample_id}.png"
            label = LABEL_DIR / f"{sample_id}.txt"
            if not image.is_file() or not label.is_file():
                raise ValueError(f"Thiếu ảnh hoặc nhãn cho {sample_id}")
            digest = "sha256:" + hashlib.sha256(image.read_bytes()).hexdigest()
            if manifest_by_id[sample_id]["checksum"] != digest:
                raise ValueError(f"Checksum ảnh không khớp: {sample_id}")
            classes = [int(line.split()[0]) for line in label.read_text().splitlines() if line.strip()]
            vru = "vru" if any(cls in {3, 4, 5} for cls in classes) else "no_vru"
            vehicles = "veh_2plus" if sum(cls in {0, 1, 2, 6} for cls in classes) >= 2 else "veh_0_1"
            if row["cell_id"] != f"{vru}_{vehicles}":
                raise ValueError(f"cell_id khác nhãn YOLO: {sample_id}")
        image_check = f"đã kiểm {len(obs_by_id)} ảnh/nhãn và checksum"
    else:
        image_check = "không có ảnh/nhãn local; bỏ qua đối chiếu với tệp gốc"

    print(f"Hợp lệ: {included} ảnh, {len(groups)} cảnh ước lượng, {unknown_cells} ảnh chưa rõ ô.")
    print(f"Ứng viên pHash: {len(candidate_keys)}; cặp ghi nhận: {len(pair_keys)}; cặp cùng cảnh: {len(same_scene_keys)}.")
    print(f"Cờ cặp: {dict(counts)}.")
    print(f"Bảng độ phủ khớp phép tính; {image_check}.")


if __name__ == "__main__":
    try:
        check()
    except (OSError, ValueError) as error:
        raise SystemExit(f"Kiểm tra bằng chứng thất bại: {error}") from error

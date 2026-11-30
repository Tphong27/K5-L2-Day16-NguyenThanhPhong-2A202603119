"""Compare raw image counts with distinct scene counts for track D."""

import argparse
import csv
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parent
UNKNOWN = "unknown"


def read_rows(path: Path, required: set[str]) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        missing = required - set(reader.fieldnames or ())
        if missing:
            raise ValueError(f"{path}: thiếu cột {', '.join(sorted(missing))}")
        return list(reader)


def evaluate(submission_dir: Path) -> tuple[list[dict[str, int | str]], int, int]:
    manifest = read_rows(
        submission_dir / "data_manifest.csv",
        {"sample_id", "group_id", "role", "rights_status"},
    )
    quota = read_rows(
        submission_dir / "evidence" / "quota.csv", {"cell_id", "target"}
    )
    observations = read_rows(
        submission_dir / "evidence" / "observations.csv",
        {"sample_id", "cell_id", "scene_id"},
    )

    manifest_by_id = {}
    included_ids = set()
    for row in manifest:
        sample_id = row["sample_id"].strip()
        if not sample_id or sample_id in manifest_by_id:
            raise ValueError(f"sample_id trống hoặc lặp trong manifest: {sample_id!r}")
        manifest_by_id[sample_id] = row
        if row["role"].strip() != "excluded":
            if row["rights_status"].strip() != "allowed":
                raise ValueError(
                    f"{sample_id}: quyền chưa được phép dùng; đặt role=excluded hoặc xác minh quyền"
                )
            included_ids.add(sample_id)

    targets = {}
    for row in quota:
        cell_id = row["cell_id"].strip()
        if not cell_id or cell_id == UNKNOWN or cell_id in targets:
            raise ValueError(f"cell_id quota trống, unknown hoặc lặp: {cell_id!r}")
        try:
            target = int(row["target"])
        except ValueError as error:
            raise ValueError(f"{cell_id}: target phải là số nguyên dương") from error
        if target <= 0:
            raise ValueError(f"{cell_id}: target phải là số nguyên dương")
        targets[cell_id] = target
    if not targets:
        raise ValueError("quota.csv không có ô điều kiện nào")

    seen_ids = set()
    by_cell = defaultdict(list)
    unknown_cell_count = 0
    for row in observations:
        sample_id = row["sample_id"].strip()
        cell_id = row["cell_id"].strip()
        scene_id = row["scene_id"].strip()
        if sample_id not in manifest_by_id:
            raise ValueError(f"observations: sample_id không có trong manifest: {sample_id}")
        if sample_id in seen_ids:
            raise ValueError(f"observations: sample_id lặp: {sample_id}")
        seen_ids.add(sample_id)
        if sample_id not in included_ids:
            continue
        if not cell_id or not scene_id:
            raise ValueError(f"{sample_id}: dùng 'unknown' thay cho cell_id/scene_id trống")
        if cell_id == UNKNOWN:
            unknown_cell_count += 1
        elif cell_id not in targets:
            raise ValueError(f"{sample_id}: cell_id không có trong quota: {cell_id}")
        else:
            group_id = manifest_by_id[sample_id]["group_id"].strip()
            if group_id not in {"", UNKNOWN} and scene_id != UNKNOWN and group_id != scene_id:
                raise ValueError(
                    f"{sample_id}: group_id={group_id} khác scene_id={scene_id}"
                )
            by_cell[cell_id].append(scene_id)

    missing_ids = included_ids - seen_ids
    if missing_ids:
        raise ValueError(
            "Thiếu observations cho sample_id: " + ", ".join(sorted(missing_ids)[:10])
        )

    summary = []
    for cell_id, target in targets.items():
        scenes = by_cell[cell_id]
        n_images = len(scenes)
        known = len({scene for scene in scenes if scene != UNKNOWN})
        unknown = scenes.count(UNKNOWN)
        summary.append({
            "cell_id": cell_id,
            "target": target,
            "n_images": n_images,
            "n_scenes_known": known,
            "n_scene_unknown": unknown,
            "n_scenes_min": known,
            "n_scenes_max": known + unknown,
            "gap_images": max(0, target - n_images),
            "gap_scenes_min": max(0, target - known - unknown),
            "gap_scenes_max": max(0, target - known),
        })
    return summary, unknown_cell_count, len(included_ids)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--submission-dir", type=Path, default=ROOT / "submission_D"
    )
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        summary, unknown_cells, included = evaluate(args.submission_dir)
    except (OSError, ValueError) as error:
        parser.exit(2, f"Không thể tính độ phủ: {error}\n")
    output = args.output or args.submission_dir / "evidence" / "coverage_summary.csv"
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(summary[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(summary)
    print(f"Đã ghi bảng {len(summary)} ô: {output}")
    print(f"Ảnh trong phép đo: {included}; ảnh chưa rõ ô: {unknown_cells}")
    if any(row["n_scene_unknown"] for row in summary):
        print("Còn scene_id=unknown: khoảng thiếu cảnh chưa phải một số chính xác.")


if __name__ == "__main__":
    main()

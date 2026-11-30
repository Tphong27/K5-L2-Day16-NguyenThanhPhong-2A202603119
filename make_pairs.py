"""Tạo submission_D/evidence/pairs.csv từ kết quả kiểm tay (scene_id) và ứng viên pHash.

- grouped: cặp có trong evidence/phash_candidates.csv (pHash <= 8), tức thuật toán đã gộp.
- near_duplicate: hai ảnh có cùng scene_id trong evidence/observations.csv (kiểm bằng mắt).
Bảng gồm: mọi ứng viên pHash, mọi cặp cùng cảnh, và các cặp đã xem nhưng kết luận khác cảnh
(CHECKED_DIFFERENT). Lý do từng cặp nằm trong evidence/pair_review_notes.md.
"""
from itertools import combinations
from pathlib import Path

import pandas as pd

EVID = Path(__file__).resolve().parent / "submission_D" / "evidence"
REFERENCE = "evidence/pair_review_notes.md"

# Cặp đã xem bằng mắt: cùng khu vực/tuyến đường nhưng khác vị trí hoặc góc máy -> khác cảnh.
CHECKED_DIFFERENT = [
    ("000016", "000131"), ("000029", "000094"), ("000110", "000120"),
    ("000069", "000133"), ("000036", "000101"), ("000087", "000097"),
    ("000087", "000127"), ("000097", "000127"), ("000027", "000072"),
    ("000080", "000128"),
]


def main() -> None:
    obs = pd.read_csv(EVID / "observations.csv", dtype=str)
    scene = obs.drop_duplicates("sample_id").set_index("sample_id")["scene_id"].to_dict()
    cand = pd.read_csv(EVID / "phash_candidates.csv", dtype=str)
    grouped = {tuple(sorted(p)) for p in zip(cand.left_id, cand.right_id)}

    same = set()
    for sid, members in obs.drop_duplicates("sample_id").groupby("scene_id")["sample_id"]:
        if sid != "unknown":
            same |= {tuple(sorted(p)) for p in combinations(members, 2)}

    pairs = sorted(grouped | same | {tuple(sorted(p)) for p in CHECKED_DIFFERENT})
    rows = []
    for a, b in pairs:
        if "unknown" in (scene[a], scene[b]):
            raise ValueError(f"{a}-{b}: scene_id=unknown, chưa kết luận được near_duplicate")
        rows.append({
            "left_id": a, "right_id": b,
            "grouped": str((a, b) in grouped).lower(),
            "near_duplicate": str(scene[a] == scene[b]).lower(),
            "reference": REFERENCE,
        })
    df = pd.DataFrame(rows)
    df.to_csv(EVID / "pairs.csv", index=False, encoding="utf-8", lineterminator="\r\n")
    print(f"Đã ghi {len(df)} cặp vào evidence/pairs.csv")
    print(df.groupby(["grouped", "near_duplicate"]).size().to_string())


if __name__ == "__main__":
    main()

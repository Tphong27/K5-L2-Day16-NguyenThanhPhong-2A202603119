# Lab 16 — Đề D: độ phủ và ảnh gần trùng

Repo làm việc của nhóm **03119** (2 người). Trạng thái hiện tại là **phân tích sơ bộ**, chưa phải kết quả PoC đã kiểm chứng. Có 120 ảnh được chọn từ bản KITTI do Ultralytics đóng gói và 7 cặp ứng viên có khoảng cách pHash ≤ 8. Các cặp chưa được nhóm kiểm bằng mắt. Quy tắc đo nằm trong `submission_D/README.md` và `submission_D/submission.json`.

## Bắt đầu trên máy mới

Yêu cầu Python 3.12. Từ thư mục repo, chạy:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python download_kitti.py
python analyze_duplicates.py
```

`download_kitti.py` tải gói khoảng 390 MB từ [Ultralytics assets](https://github.com/ultralytics/assets/releases/download/v0.0.0/kitti.zip), kiểm SHA-256, giải nén rồi chọn 120 ảnh đầu tiên theo **tên** trong tập train (`000002.png` đến `000142.png`, có tên bị khuyết). Chọn theo tên **không chứng minh ảnh liên tiếp về thời gian hoặc cùng cảnh**. Cần chỗ trống cho gói tải và bản giải nén. Nếu đã có đúng dữ liệu, script kiểm và dùng lại.

`analyze_duplicates.py` xét toàn bộ 7.140 cặp ảnh và chỉ ghi `submission_D/evidence/phash_candidates.csv` gồm ID và khoảng cách pHash. Script **không ghi đè** `pairs.csv`, `observations.csv`, `quota.csv` hoặc manifest. Hai thành viên điền `pairs.csv` sau khi kiểm ảnh thật. Ngưỡng 8 là quy tắc chọn ứng viên của PoC, không phải bảo đảm cùng cảnh.

Khi đã sửa xong các CSV kiểm tay, chạy:

```powershell
python evaluate_coverage.py
```

Script kiểm tra ID, ô/quota, quyền dùng và mã cảnh rồi mới ghi `submission_D/evidence/coverage_summary.csv`. Mỗi ô có số ảnh thô, số cảnh đã biết, số ảnh chưa biết cảnh và khoảng thiếu cảnh. **Hiện lệnh này dừng có chủ ý** vì `observations.csv` còn `day_unknown` trong khi quota đã chốt bốn ô mới. Cần sửa dữ liệu theo `submission_D/README.md` trước khi công bố số liệu. Chạy kiểm tra logic bằng `python -m unittest discover -s tests -v`.

Ảnh gốc và gói tải không nằm trong Git vì manifest hiện ghi `share_allowed=no`; mỗi thành viên tự tải để làm việc. Chỉ commit mã và các bảng CSV được phép chia sẻ. Trước khi nộp, nhóm cần kiểm lại quyền sử dụng, đối chiếu bằng mắt, xác minh mã cảnh và hoàn thiện báo cáo. Đừng dùng các giá trị tạm trong CSV làm bằng chứng đã xác minh.

## Phân công nhóm

| Thành viên | Việc chính |
| --- | --- |
| Phong | Chuẩn bị mã tải/phát hiện ứng viên, phép tính đối chứng, tích hợp báo cáo. |
| Hân | Xác minh nguồn/quyền, kiểm ảnh, gán cảnh và ô độ phủ, cung cấp ca sai/giới hạn. |

Hai thành viên có thể điều chỉnh phân công và làm việc qua nhánh/PR sau khi clone.

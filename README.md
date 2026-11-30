# Lab 16 — Đề D: độ phủ và ảnh gần trùng

Repo làm việc của nhóm 2 người. Trạng thái hiện tại là **phân tích sơ bộ**, chưa phải kết quả PoC đã kiểm chứng. Có 120 ảnh được chọn từ bộ dữ liệu KITTI và 7 cặp có khoảng cách pHash ≤ 8. Các cặp này chưa được xác nhận bằng mắt; mã cảnh, ô độ phủ và quota trong CSV hiện là giả định tạm.

## Bắt đầu trên máy mới

Yêu cầu Python 3.12. Từ thư mục repo, chạy:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python download_kitti.py
python analyze_duplicates.py
```

`download_kitti.py` tải gói khoảng 390 MB từ [Ultralytics assets](https://github.com/ultralytics/assets/releases/download/v0.0.0/kitti.zip), giải nén rồi chọn 120 ảnh đầu tiên theo tên trong tập train. Cần chỗ trống cho cả gói tải và bản giải nén. Nếu đã có ảnh hợp lệ trong `images_selected/`, có thể bỏ qua bước tải. Script phân tích tạo `submission_D/data_manifest.csv` và các bảng trong `submission_D/evidence/`.

Ảnh gốc và gói tải không nằm trong Git vì manifest ghi `share_allowed=no`; mỗi thành viên tự tải để làm việc. Chỉ commit mã và các bảng CSV. Trước khi nộp, nhóm cần kiểm lại quyền sử dụng, đối chiếu bằng mắt các cặp, xác minh mã cảnh và điều kiện độ phủ, rồi hoàn thiện báo cáo/đối chứng theo yêu cầu đề D. Đừng dùng các giá trị tạm trong CSV làm bằng chứng đã xác minh.

## Phân công nhóm

| Thành viên | Việc chính |
| --- | --- |
| Thành viên 1 | Chuẩn bị dữ liệu, script pHash, manifest sơ bộ. |
| Thành viên 2 | Kiểm tra cặp ảnh, xác minh cảnh và ô độ phủ, làm đối chứng và báo cáo. |

Hai thành viên có thể điều chỉnh phân công và làm việc qua nhánh/PR sau khi clone.

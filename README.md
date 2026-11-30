# Lab 16 — Đề D: độ phủ và ảnh gần trùng

PoC của nhóm **03119** (Phong và Hân). Trên 120 ảnh từ bản KITTI của Ultralytics, nhóm so sánh đếm **ảnh** với đếm **cảnh ước lượng từ kiểm ảnh** trong bốn ô điều kiện. Ô `vru_veh_0_1` có 16 ảnh nhưng chỉ 10 cảnh theo cách gán hiện tại, còn thiếu 5 cảnh so với quota 15. [Báo cáo đầy đủ và giới hạn](submission_D/README.md) giải thích cách gán, đối chứng và độ nhạy của kết quả.

## Chạy lại

Yêu cầu Python 3.12 và dung lượng trống cho ZIP khoảng 390 MB cùng bản giải nén. Trên PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python download_kitti.py
python analyze_duplicates.py
python assign_cells.py
python make_pairs.py
python evaluate_coverage.py
python audit_evidence.py
python -m unittest discover -s tests -v
```

Trên macOS/Linux, thay lệnh kích hoạt bằng `source .venv/bin/activate` và dùng `python3` nếu máy không có lệnh `python`.

`download_kitti.py` tải [gói KITTI từ Ultralytics assets](https://github.com/ultralytics/assets/releases/download/v0.0.0/kitti.zip), kiểm SHA-256, giải nén và chọn 120 ảnh đầu tiên **theo tên** trong tập train. Ảnh và nhãn gốc không nằm trong repo; mỗi người tự tải. Nếu ZIP đã có đúng phiên bản, script dùng lại.

`analyze_duplicates.py` chỉ tạo danh sách ứng viên pHash và không ghi đè bảng kiểm tay. `assign_cells.py` đọc nhãn YOLO và giữ mã cảnh kiểm tay đang có; `make_pairs.py` tạo lại bảng cặp; `evaluate_coverage.py` tính độ phủ; `audit_evidence.py` kiểm chéo các CSV, nhãn và checksum ảnh. Mã cảnh kiểm tay nằm trong `submission_D/data_manifest.csv` và `submission_D/evidence/observations.csv`; thuật toán không tự tái tạo được các quyết định kiểm ảnh.

**Giới hạn quan trọng:** 105 mã cảnh là ước lượng có kiểm tay, vì bản dữ liệu này không có metadata vị trí/chuỗi để xác minh độc lập. PoC cho thấy lỗi **đếm ảnh như cảnh**, không chứng minh mô hình phát hiện vật thể cải thiện. Xem [ghi chú kiểm tay](submission_D/evidence/pair_review_notes.md) và phân tích độ nhạy trong báo cáo trước khi trình bày kết quả.

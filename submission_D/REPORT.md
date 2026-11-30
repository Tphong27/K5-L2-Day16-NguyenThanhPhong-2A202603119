# Lab Day 16 · Đề D · Nhóm 03119

- **Số thành viên:** 2
- **Repository nộp bài:** [Tphong27/K5-L2-Day16-NguyenThanhPhong-2A202603119](https://github.com/Tphong27/K5-L2-Day16-NguyenThanhPhong-2A202603119), nhánh `main`.
- **Mã nhóm:** 03119 · **Đề:** D.

## Danh sách thành viên và phân công

| Họ và tên | MSHV | Tài khoản GitHub | Phần chính trong đề D |
| --- | --- | --- | --- |
| Nguyễn Thanh Phong | 2A202603119 | [Tphong27](https://github.com/Tphong27) | Thiết kế protocol; mã tải dữ liệu, tìm cặp pHash và tính độ phủ; kiểm tra chéo bằng chứng; nghiên cứu, báo cáo và rà ba cặp ranh giới. |
| Huỳnh Ngọc Gia Hân | 2A202603128 | [suadaunanh](https://github.com/suadaunanh) | Kiểm nguồn và quyền dùng; gán ô từ nhãn YOLO; xem ảnh, gán cảnh, kiểm cặp; lập bảng kết quả và ghi chú ca sai/giới hạn. |

**PoC:** tìm lỗ hổng độ phủ do đếm nhiều ảnh của cùng một cảnh. Kết quả dưới đây chạy lại được từ CSV trong repo. Mã cảnh là **ước lượng dựa trên kiểm ảnh**, không phải ground truth có metadata chuỗi hoặc GPS; kết luận chỉ áp dụng cho 120 ảnh đã chọn.

## Vấn đề và nghiên cứu

**Câu hỏi:** với cùng kho ảnh và cùng quota, đếm ảnh thô có che lấp ô còn thiếu **cảnh khác nhau** không? Giả thuyết là có, vì nhiều khung hình của một góc nhìn có thể làm tăng số ảnh mà không tăng số cảnh.

Nhóm dùng pHash để **tìm ứng viên** cần xem, không dùng pHash làm nhãn thật. [Zauner (2010)](https://www.phash.org/docs/pubs/thesis_zauner.pdf) khảo sát các hàm băm tri giác và cách đánh giá chúng. [Mã nguồn `ImageHash.phash`](https://github.com/JohannesBuchner/imagehash/blob/master/imagehash/__init__.py) cho thấy phiên bản Python đang dùng chuyển ảnh sang mức xám, thu về 32×32, lấy hệ số DCT 8×8 và so với trung vị để tạo 64 bit. Khoảng cách Hamming ≤ 8 là **ngưỡng thực nghiệm của nhóm để chọn cặp**, không phải ngưỡng tối ưu được tài liệu chứng minh cho KITTI. Phương pháp chạy được bằng CPU, nhưng có thể bỏ sót cảnh khi người/xe hoặc góc máy thay đổi.

## Dữ liệu và quyền sử dụng

- Nguồn gốc: [KITTI Vision Benchmark Suite](https://www.cvlibs.net/datasets/kitti/) của KIT và TTIC; nhóm tải bản đóng gói từ [Ultralytics assets](https://github.com/ultralytics/assets/releases/download/v0.0.0/kitti.zip). [Tài liệu Ultralytics](https://docs.ultralytics.com/datasets/detect/kitti) mô tả bản này có 5.985 ảnh train và 1.496 ảnh validation với 8 lớp. Bản chia này khác tập train 7.481 ảnh ở [benchmark gốc](https://www.cvlibs.net/datasets/kitti/eval_object.php).
- Pool: 120 ảnh PNG đầu theo **thứ tự tên** trong `images/train`, từ `000002.png` đến `000142.png` (có ID khuyết). Đây là cách lấy mẫu tất định, không phải mẫu ngẫu nhiên; ID gần nhau không chứng minh ảnh liên tiếp hoặc cùng cảnh. Không huấn luyện mô hình, không có test độc lập.
- Gói ZIP đã dùng có SHA-256 `1ab901eec94c6bb53182330aa8b3eaed92bc1df4c55a06b3abd8b8a2eca3b8f7`. `data_manifest.csv` ghi URL mirror, phiên bản/checksum ZIP, đường dẫn ảnh gốc, SHA-256 từng ảnh, ngày truy cập và người kiểm quyền. `audit_evidence.py` đã đối chiếu 120 checksum local với manifest.
- [Trang KITTI chính thức](https://www.cvlibs.net/datasets/kitti/) công bố bộ dữ liệu theo **CC BY-NC-SA 3.0** và giới hạn sử dụng học thuật; nhóm dùng trong bài lab phi thương mại, ghi nguồn và không đưa ảnh/nhãn gốc vào Git (`share_allowed=no`). Hân đã kiểm nguồn và điền `rights_status=allowed`, `approved_use=lab_noncommercial_academic`, `rights_checked_by=Han` cho 120 mẫu. Ultralytics là mirror/chuyển đổi nhãn; nhóm không có bảng đối chiếu từng ảnh với bản gốc, nên đây vẫn là giới hạn nguồn gốc. Nếu phát hiện mẫu có quyền dùng không rõ, cần đưa vào `excluded` và tính lại phạm vi, không giữ số 120 bằng cách chọn thay tùy ý.

## Protocol và quy tắc kiểm

**Một cảnh** là một góc nhìn tại cùng khu vực gần như trùng nhau: các mốc nền tĩnh (nhà, biển, cây, vạch đường...) chồng lấn và giữ gần cùng vị trí tương đối. Người/xe di chuyển hoặc camera dịch nhẹ trong cùng khung cảnh không tự tạo cảnh mới. Cùng tuyến đường, cùng loại đường hoặc ID gần nhau **không đủ** để gộp. Khi ranh giới không chắc, giữ `scene_basis=estimate` và kiểm độ nhạy bằng cách tách cặp gây tranh luận. Quy tắc này được chốt trước khi tính bảng kết quả.

**Hai trục độ phủ** lấy từ nhãn YOLO đi kèm, không đo thời tiết/ngày đêm:

| Trục                     | Cách gán                                                                                     |
| ------------------------ | -------------------------------------------------------------------------------------------- |
| `vru_presence`           | Có (`vru`) hoặc không (`no_vru`) lớp 3 pedestrian, 4 Person_sitting, 5 cyclist.              |
| `road_vehicle_count_bin` | Có 0–1 (`veh_0_1`) hoặc ít nhất 2 (`veh_2plus`) đối tượng lớp 0 car, 1 van, 2 truck, 6 tram. |

Lớp 7 `misc` không quyết định hai trục. Nếu thiếu/không đọc được nhãn, đặt `cell_id=unknown`. Bốn ô `no_vru_veh_0_1`, `no_vru_veh_2plus`, `vru_veh_0_1`, `vru_veh_2plus` đều có **target 15 cảnh** trong `evidence/quota.csv`. Đây là quota cân bằng của PoC được chốt trước khi đếm cảnh, không phải chuẩn vận hành hay ước lượng thống kê.

Hân đã xem cả 120 ảnh qua thumbnail theo ô, xem lớn các nhóm nghi cùng cảnh và mọi cặp pHash ≤ 18; 7 ứng viên pHash ≤ 8 được xem trực tiếp. `evidence/observations.csv` ghi một ô và một `scene_id` cho mỗi ảnh; `group_id` trong manifest dùng cùng mã cảnh. `evidence/pairs.csv` chứa 7 ứng viên, mọi cặp trong nhóm cùng cảnh và 10 cặp được xem nhưng kết luận khác cảnh. `grouped` phản ánh pHash ≤ 8; `near_duplicate` phản ánh gán nhóm từ kiểm ảnh. Lý do từng nhóm/cặp nằm ở [ghi chú kiểm tay](evidence/pair_review_notes.md). Các cặp còn lại chỉ được xem qua thumbnail, nên vẫn có thể còn nhóm bị bỏ sót.

## Cài đặt và chạy lại

Đã kiểm trên Windows với Python 3.12; Hân báo chạy lại trên macOS với Python 3.12. Phiên bản phụ thuộc được cố định trong `requirements.txt`. Từ thư mục gốc repo:

```powershell
python -m pip install -r requirements.txt
python download_kitti.py
python analyze_duplicates.py
python assign_cells.py
python make_pairs.py
python evaluate_coverage.py
python audit_evidence.py
python -m unittest discover -s tests -v
```

`download_kitti.py` kiểm SHA-256 ZIP, chọn 120 ảnh và kiểm nhãn tương ứng. `analyze_duplicates.py` chỉ tạo `evidence/phash_candidates.csv`, không ghi đè kiểm tay. `assign_cells.py` cập nhật ô từ nhãn và giữ `scene_id` đã gán; `make_pairs.py` tạo lại bảng cặp từ mã cảnh kiểm tay, ứng viên pHash và 10 cặp khác cảnh đã ghi chú. `evaluate_coverage.py` kiểm ID, quyền, ô, quota và xuất bảng kết quả. `audit_evidence.py` kiểm chéo manifest/observations/pairs/candidates/bảng kết quả; nếu có ảnh local, kiểm cả nhãn và checksum. **Mã cảnh kiểm tay không thể tái tạo chỉ bằng thuật toán**; chúng được lưu trong CSV và giải thích trong ghi chú.

## Đối chứng và kết quả

Cùng một pool, cùng ô và cùng quota: đối chứng đếm `n_images`; phương pháp đề xuất đếm `scene_id` **khác nhau trong từng ô**. Một cảnh thuộc nhiều ô được tính một lần ở **mỗi ô**. Nếu có ảnh chưa rõ cảnh, với `K` cảnh đã biết và `U` ảnh `scene_id=unknown`, số cảnh khả dĩ nằm trong `[K,K+U]`; khoảng thiếu là `[max(0,target-K-U), max(0,target-K)]`. Hiện `U=0`, nên các số bên dưới là **chính xác theo mã cảnh đã gán**, dù bản thân mã cảnh vẫn là ước lượng kiểm tay.

| Ô điều kiện          | Target cảnh | Ảnh thô | Cảnh ước lượng | Thiếu theo ảnh | Thiếu theo cảnh |
| -------------------- | ----------: | ------: | -------------: | -------------: | --------------: |
| `no_vru_veh_0_1`     |          15 |      13 |             12 |              2 |               3 |
| `no_vru_veh_2plus`   |          15 |      68 |             63 |              0 |               0 |
| `vru_veh_0_1`        |          15 |      16 |             10 |          **0** |           **5** |
| `vru_veh_2plus`      |          15 |      23 |             20 |              0 |               0 |
| **Tổng lượt theo ô** |      **60** | **120** |        **105** |          **2** |           **8** |

Nguồn số: [bảng kết quả](evidence/coverage_summary.csv), [observations](evidence/observations.csv), [quota](evidence/quota.csv). Trong pool này mỗi cảnh đã gán chỉ thuộc một ô, nên 105 cũng là số mã cảnh khác nhau của toàn pool. **Kết quả chính:** ô `vru_veh_0_1` có 16 ảnh, đủ quota nếu đếm ảnh, nhưng chỉ có 10 cảnh ước lượng, còn thiếu 5. Tổng thiếu tăng từ 2 lên 8 lượt cảnh khi đổi đơn vị đếm.

Trong 120 ảnh có `120×119/2 = 7.140` cặp không thứ tự. pHash ≤ 8 chọn **7/7.140 cặp (0,098%)**. So với **28 cặp cùng cảnh theo gán nhóm kiểm tay**: 7 ứng viên đều nằm cùng cảnh (`7/7` cặp chọn đúng trong tập đã kiểm), còn **21/28 cặp cùng cảnh không được ngưỡng 8 chọn**. `7/28 = 25%` là mức bắt được cặp **so với các nhóm đã gán**, không phải recall tổng quát trên dữ liệu có ground truth độc lập. Có thêm 10 cặp được xem và gán khác cảnh; không gặp ca pHash ≤ 8 gộp sai trong 7 ứng viên.

## Phân tích lỗi và bước tiếp theo

**Ca bỏ sót cụ thể:** sáu ảnh của cảnh `S000028` có tường gạch xanh và góc máy gần trùng, nhưng pHash ≤ 8 chỉ nối `{000028,000070,000103}` và `{000058,000130}`; `000054` bị bỏ ngoài. Cặp `000028–000130` có khoảng cách pHash 16. Vì vậy chỉ đếm các cụm pHash sẽ vẫn đếm thừa cảnh. Ngược lại, một số cặp pHash 12–14 ở hai vị trí khác nhau (`000027–000072`, `000080–000128`), nên không thể chỉ tăng ngưỡng để sửa bỏ sót.

**Rà soát thứ hai các ranh giới:** trợ lý Codex đã xem lại ảnh gốc của `000051–000091` (biển Euromaster/rào công trường), `000041–000115` (hàng cây/biển tròn) và `000038–000111` (Hotel Sonne/dải cỏ giữa đường). Mốc nền trùng mạnh, nhưng camera có dịch chuyển; quyết định giữ chúng trong cùng cảnh **theo quy tắc góc nhìn gần trùng**, đồng thời giữ `scene_basis=estimate`. Đây là đối chiếu trực quan có hỗ trợ AI, không phải metadata vị trí/thời gian hoặc xác nhận của người dùng.

**Độ nhạy:** nếu tách cả ba cặp gây tranh luận, số cảnh tăng từ 105 lên 108; ô `vru_veh_0_1` tăng từ 10 lên 11 (vẫn thiếu 4), ô `no_vru_veh_0_1` tăng từ 12 lên 13 (thiếu 2), ô `no_vru_veh_2plus` tăng từ 63 lên 64 (vẫn đủ). Tổng thiếu khi đó là 6, so với 8 theo cách gán hiện tại. **Kết luận ô `vru_veh_0_1` bị che lấp khi đếm ảnh vẫn đúng trong cả hai cách gán.** Chưa có GPS/sequence metadata hoặc kiểm độc lập toàn bộ mọi cặp; số cảnh khác có thể thay đổi nếu phát hiện thêm nhóm.

**Thu bù:** với cách gán hiện tại, cần 5 cảnh mới ở ô `vru_veh_0_1` (có người đi bộ/đi xe đạp, tối đa một xe) và 3 cảnh mới ở `no_vru_veh_0_1` (không có VRU, tối đa một xe). Có thể tìm trong phần KITTI train chưa chọn; ưu tiên địa điểm/góc nhìn khác các cảnh hiện có. Mỗi ảnh bổ sung phải qua cùng bước kiểm quyền, gán ô từ nhãn, xem cảnh và chạy lại phép tính. Đây là **đề xuất thu bù**, chưa phải số ảnh đã thu thêm. PoC này chỉ chứng minh cách đo độ phủ; không suy ra recall hay hiệu năng của mô hình phát hiện vật thể đã tăng.

## Demo và đóng góp

**Phong:** chọn kho, viết/cải thiện script tải và tìm ứng viên pHash, cố định phiên bản/ZIP, viết phép tính và bộ kiểm tra chéo, nghiên cứu pHash, đối chiếu lần hai ba cặp ranh giới, tổng hợp báo cáo. Trên Windows đã chạy lại chuỗi lệnh ở trên: 120 ảnh, 7 ứng viên, 38 cặp ghi nhận, 4 ô, 105 mã cảnh ước lượng, 0 ảnh chưa rõ ô; `audit_evidence.py` đạt và 2 kiểm thử logic đạt.

**Hân:** kiểm nguồn/giấy phép và SHA-256 từng ảnh, xem 120 ảnh và gán mã cảnh, viết `assign_cells.py`/`make_pairs.py`, kiểm 38 cặp có ghi chú, tạo bảng độ phủ và chạy lại trên macOS. Giới hạn của phần kiểm tay được ghi ở [pair_review_notes.md](evidence/pair_review_notes.md). Khi demo, nhóm có thể chạy `python analyze_duplicates.py` rồi `python evaluate_coverage.py` và giải thích vì sao ô `vru_veh_0_1` đổi từ “đủ” sang “thiếu 5” khi đổi đơn vị đếm.

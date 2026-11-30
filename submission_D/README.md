# Day 16 · Đề D · Tìm lỗ hổng độ phủ do ảnh gần trùng

So sánh số ảnh trước khi gộp với số cảnh khác nhau sau khi gộp. Tìm các điều kiện còn thiếu và đề xuất thu bù. Đây là bài làm theo nhóm.

## Protocol của nhóm 03119 — đã chốt, chưa hoàn tất kiểm chứng

**Kho và đơn vị đo.** Dùng cùng 120 ảnh PNG đầu tiên theo thứ tự tên trong `kitti_full/images/train` (gói KITTI từ Ultralytics assets) cho cả đối chứng và phương pháp đề xuất. Đối chứng đếm **ảnh** theo ô; phương pháp đề xuất đếm **cảnh** khác nhau theo ô. Không chia train/test vì đây là kiểm tra độ phủ của một kho cố định, không phải đánh giá mô hình dự đoán. Không thay ảnh, ngưỡng hay quota sau khi nhìn kết quả sau gộp.

**Một cảnh** là một vị trí và góc máy mà các mốc nền tĩnh (mặt đường, nhà, cây, biển báo...) giữ gần như cùng vị trí tương đối. Xe/người di chuyển trong khung không tạo cảnh mới. Cùng tuyến đường, cùng loại đường hoặc tên file gần nhau chưa đủ để kết luận cùng cảnh. Khi không chắc, ghi `scene_id=unknown` và `group_id=unknown`; nếu `group_id` thực sự là mã cảnh thì hai mã phải khớp. Chưa có metadata chuỗi/thời gian để chứng minh mọi ảnh, vì vậy `scene_basis=estimate`; chỉ đổi thành `verified` khi đã xác minh đầy đủ bằng metadata đáng tin hoặc kiểm tay có ghi bằng chứng.

**Trục độ phủ đo bằng nhãn có sẵn.** File `kitti_full/kitti.yaml` quy định lớp `0 car`, `1 van`, `2 truck`, `3 pedestrian`, `4 Person_sitting`, `5 cyclist`, `6 tram`, `7 misc`. Với từng ảnh, đọc file YOLO cùng tên trong `kitti_full/labels/train/`:

- `vru_presence`: có ít nhất một lớp 3/4/5 (`vru`) hoặc không có (`no_vru`).
- `road_vehicle_count_bin`: số đối tượng lớp 0/1/2/6 là 0–1 (`veh_0_1`) hoặc ít nhất 2 (`veh_2plus`). Lớp 7 không dùng để xác định hai trục.
- Nếu thiếu/không đọc được nhãn, ghi `cell_id=unknown`, không tự coi là không có đối tượng. Ô điều kiện là **thành phần đối tượng được gắn nhãn trong ảnh**, không suy ra thời tiết/ngày đêm.

| `cell_id` | Điều kiện | `target` |
| --- | --- | ---: |
| `no_vru_veh_0_1` | Không có lớp 3/4/5; có 0–1 lớp 0/1/2/6 | 15 cảnh |
| `no_vru_veh_2plus` | Không có lớp 3/4/5; có ≥2 lớp 0/1/2/6 | 15 cảnh |
| `vru_veh_0_1` | Có lớp 3/4/5; có 0–1 lớp 0/1/2/6 | 15 cảnh |
| `vru_veh_2plus` | Có lớp 3/4/5; có ≥2 lớp 0/1/2/6 | 15 cảnh |

Quota 15 cảnh/ô là mục tiêu cân bằng **cho PoC**, không phải yêu cầu vận hành hay kết luận thống kê. Cả bốn ô đều có ảnh trong kiểm tra nhãn sơ bộ; quota không được chỉnh theo số cảnh sau gộp. Một cảnh có thể xuất hiện ở nhiều ô khi thành phần đối tượng thay đổi; chỉ đếm cảnh đó một lần **trong mỗi ô**.

**Quy tắc gộp và kiểm.** Tính pHash 64 bit cho tất cả ảnh; khoảng cách Hamming ≤ 8 chỉ tạo cặp **ứng viên**. Trước khi dùng số liệu cuối, xem **cả 120 ảnh** để lập nhóm cảnh theo mốc nền/góc máy; kiểm trực quan cả 7 cặp ứng viên và đối chiếu nhóm kiểm tay để tìm cặp cùng cảnh mà pHash bỏ sót. Ghi vào `pairs.csv`: `grouped=true/false` theo kết quả ngưỡng, `near_duplicate=true/false` theo kiểm trực quan, `reference` trỏ tới ghi chú ID và lý do trong báo cáo; ghi cả gộp sai và bỏ sót. Quan sát sơ bộ thấy `000028` và `000130` có cùng nền cố định dù pHash cách nhau 16; đây là ca cần hai thành viên kiểm lại, chưa phải nhãn cuối. Không dùng script pHash làm bằng chứng kiểm tay.

**Bảng phải xuất và cách tính.** Với mỗi ô, báo `target`, `n_images` (đối chứng), `n_scenes_known` (số `scene_id` khác `unknown`), `n_scene_unknown` (số ảnh chưa xác định cảnh), `gap_images=max(0,target-n_images)` và khoảng thiếu cảnh. Nếu gọi `K=n_scenes_known`, `U=n_scene_unknown`, thì số cảnh thật nằm trong `[K,K+U]`; khoảng thiếu nằm trong `[max(0,target-(K+U)), max(0,target-K)]`. Khi `U=0`, khoảng này thành một số chính xác. Báo riêng ảnh có `cell_id=unknown`; không tính chúng vào bốn ô hoặc coi mỗi ảnh không rõ cảnh là một cảnh độc lập. Bảng trong báo cáo cần dẫn tới `data_manifest.csv`, `evidence/observations.csv`, `evidence/pairs.csv`, `evidence/quota.csv` và ghi số cặp đã kiểm, ca sai/giới hạn, kế hoạch thu bù từng ô.

**Tình trạng CSV hiện tại:** `data_manifest.csv` và `observations.csv` vẫn mang mã cảnh chung và ô `day_unknown` từ lần chạy sơ bộ; `pairs.csv` đang có 7 giá trị `near_duplicate=true` do **phiên bản script cũ** tự điền. Các giá trị này **không phù hợp protocol đã chốt** và phải được thay bằng kết quả gán nhãn/kiểm tay trước khi tính bảng cuối hoặc chuyển `status` khỏi `draft`. Script `analyze_duplicates.py` hiện tại chỉ ghi `phash_candidates.csv`, nên có thể chạy lại mà không ghi đè các CSV cần kiểm tay.

## Nộp bài theo 4 bước

1. Sao chép cả thư mục mẫu của đề D. Giữ nguyên tên tệp và tiêu đề cột CSV.
2. Mở `submission.json`. Điền mã nhóm vào `group_id` và cấu hình thử nghiệm vào mục `protocol`. Giữ nguyên `schema` và `track`. Đổi `status` thành `completed` nếu đã hoàn thành, hoặc `partial` nếu nộp phần đã làm. Với bài chạy lỗi, ghi bước lỗi, log và hướng sửa trong báo cáo.
3. Điền `data_manifest.csv` và các bảng trong `evidence/` rồi lưu CSV dạng UTF-8. Hoàn thành phần **Khung báo cáo nộp bài** bên dưới.
4. Chuẩn bị một link repo hoặc notebook mà người chấm có quyền xem. Đặt README, JSON và CSV cùng bài nộp. Nếu dùng notebook, đính kèm hoặc liên kết tới các tệp minh chứng từ notebook. Xem thông báo của Lab Coach về kênh nộp, thời hạn và ai cần gửi link.

## Cách làm và ghi kết quả

- Khai báo các trục trong `protocol.coverage_axes`, ví dụ thời điểm × thời tiết. Trong `evidence/quota.csv`, mỗi dòng ghi một ô cần đo (`cell_id`) và số cảnh mục tiêu (`target`, số nguyên dương). Giữ cả ô có chỉ tiêu nhưng chưa có ảnh.
- Trong `evidence/observations.csv`, điền một dòng cho mỗi cặp mẫu và ô. Ghi `cell_id=unknown` nếu chưa biết điều kiện, hoặc `scene_id=unknown` nếu chưa biết cảnh. Đặt chỉ tiêu cho các ô đã định nghĩa.
- Dùng `scene_basis=verified` khi đã xác minh cảnh. Khi cả `scene_id` và `group_id` của manifest cùng chỉ một cảnh, dùng cùng mã. Dùng `scene_basis=estimate` nếu chỉ có cụm ảnh ước lượng và nêu giới hạn.
- Trong `evidence/pairs.csv`, `grouped` cho biết thuật toán đã gộp cặp hay chưa. `near_duplicate` cho biết kết quả kiểm bằng mắt. Một ca gộp sai có `grouped=true` và `near_duplicate=false`. Nếu chưa gặp ca này, ghi số cặp đã kiểm và giới hạn.
- Báo số ảnh trước gộp, số cảnh sau gộp, số cảnh thiếu từng ô và kế hoạch thu bù. Nếu một cảnh thuộc nhiều ô, tổng thiếu tính theo lượt cảnh trong ô.

## Các cột dễ nhầm

| Trường | Cách điền |
| --- | --- |
| `group_id` | Trong `submission.json` là mã **nhóm học viên**. Trong `data_manifest.csv` là mã **cảnh, chuyến, phiên thu hoặc người tham gia** dùng để gom mẫu liên quan. Dùng `unknown` khi chưa xác định. |
| `sample_id`, `source_item_id` | `sample_id` là mã nhóm đặt để nối manifest với các bảng minh chứng. `source_item_id` là mã mẫu tại nguồn. |
| `role` | `train` = huấn luyện, `dev` = phát triển, `pool` = kho ứng viên hoặc nguồn đang phân tích, `test` = kiểm tra độc lập, `excluded` = loại khỏi thử nghiệm. Tách các nhóm mẫu liên quan khi chúng thuộc những tập cần độc lập. |
| Quyền sử dụng | Ghi nguồn, URL, giấy phép hoặc điều khoản dùng, mục đích dùng, ngày và người kiểm quyền. `rights_status` dùng `allowed`, `review` hoặc `blocked`. `share_allowed` dùng `yes`, `no` hoặc `review`. Đưa mẫu chưa rõ quyền dùng vào `excluded`. Chỉ chia sẻ tư liệu gốc khi có quyền chia sẻ. |
| `seed`, `reference` | `seed` là số nguyên để có thể lặp lại lựa chọn ngẫu nhiên. Dùng `null` cho cách chạy tất định. `reference` ghi vị trí bằng chứng đã kiểm trong báo cáo hoặc tệp được phép chia sẻ. Các cờ trong CSV dùng `true` hoặc `false`. |

## Ví dụ điền mẫu

Các ID, số liệu và nguồn dưới đây là dữ liệu giả lập. Khi nộp, thay bằng dữ liệu của nhóm.

`submission.json`

```json
{
  "schema": "day16-codex-v1",
  "group_id": "NHOM-DEMO",
  "track": "D",
  "status": "completed",
  "protocol": {
    "pool": "kho-demo-v1",
    "evaluation_unit": "scene",
    "baseline": {
      "name": "Đếm ảnh trước khi gộp",
      "seed": null
    },
    "proposed": {
      "name": "Đếm cảnh sau khi gộp",
      "seed": null
    },
    "split_rule": "So sánh hai cách đếm trên cùng tập ảnh và cùng các ô.",
    "verification_rule": "Đối chiếu mã cảnh và xem lại cặp ảnh gần trùng.",
    "scene_basis": "verified",
    "coverage_axes": [
      "thoi_diem",
      "thoi_tiet"
    ],
    "grouping_rule": "Dùng mã cảnh đã xác minh để gộp."
  }
}
```

`data_manifest.csv` minh họa một dòng. Thêm một dòng cho mỗi mẫu dùng trong các bảng minh chứng.

```csv
sample_id,source_name,source_url,source_version,source_item_id,access_date,license_ref,rights_status,approved_use,rights_checked_on,rights_checked_by,share_allowed,transformations,checksum,role,group_id
img-01,DuLieuDemo,https://example.org/day16-demo,v1,goc-01,2026-11-29,Giay-phep-demo,allowed,lab,2026-11-29,Nguoi-kiem-demo,no,none,,pool,scene-01
```

`evidence/quota.csv`

```csv
cell_id,target
dem_mua,2
dem_suong,1
```

`evidence/observations.csv`

```csv
sample_id,cell_id,scene_id
img-01,dem_mua,scene-01
img-02,dem_mua,scene-01
img-03,unknown,unknown
```

`evidence/pairs.csv`

```csv
left_id,right_id,grouped,near_duplicate,reference
img-01,img-02,true,true,README.md
```

Ô `dem_mua` có 2 ảnh thuộc 1 cảnh, còn thiếu 1 cảnh. Ô `dem_suong` có 0 ảnh, còn thiếu 1 cảnh. `unknown` được báo riêng.

## Khung báo cáo nộp bài

Điền nội dung thật dưới từng mục sau.

### Vấn đề và nghiên cứu

**Câu hỏi:** cùng một kho 120 ảnh, nếu đếm ảnh thô thay vì cảnh khác nhau thì đánh giá độ phủ của bốn ô đối tượng bị lệch bao nhiêu? Giả thuyết là một số ảnh có cùng góc máy/nền tĩnh nên đếm ảnh có thể lạc quan hơn đếm cảnh. Đây là giả thuyết cần kiểm, **chưa có số cảnh đã xác minh**.

Đã đọc [Christoph Zauner, *Implementation and Benchmarking of Perceptual Image Hash Functions* (2010)](https://www.phash.org/docs/pubs/thesis_zauner.pdf) để hiểu cách dùng dấu vân tay thị giác và các giới hạn khi so sánh ảnh. Đã đối chiếu với [mã nguồn `phash` của ImageHash](https://github.com/JohannesBuchner/imagehash/blob/master/imagehash/__init__.py): bản Python dùng ảnh xám, thu về 32×32, lấy khối hệ số DCT 8×8 và so với trung vị để tạo 64 bit. Khoảng cách Hamming ≤ 8 là **ngưỡng ứng viên do nhóm chọn**, không phải ngưỡng được hai nguồn trên chứng minh là đúng cho KITTI. Ưu điểm là đơn giản, chạy CPU trên 120 ảnh; hạn chế là thay đổi người/xe hoặc góc chụp có thể làm bỏ sót/gộp sai. Vì vậy kiểm trực quan và đối chứng độc lập là bắt buộc.

### Dữ liệu và quyền sử dụng

Kho 120 ảnh được chọn tất định theo tên từ 5.985 ảnh train của bản KITTI do Ultralytics đóng gói; file nhãn YOLO cùng tên dùng cho hai trục độ phủ. [Trang Ultralytics](https://docs.ultralytics.com/datasets/detect/kitti) mô tả bản đóng gói này có 5.985 ảnh train, 1.496 ảnh validation và 8 lớp. [Trang KITTI gốc](https://www.cvlibs.net/datasets/kitti/eval_object.php) mô tả bộ object detection gốc; **bản chia train/validation của mirror không phải chính bộ train 7.481 ảnh của trang gốc**. Chọn 120 ảnh đầu theo tên chỉ là cách lấy mẫu tái lập được, không phải mẫu ngẫu nhiên và không chứng minh quan hệ thời gian/cảnh. Không huấn luyện mô hình, không dùng GPU, không có test set độc lập.

Gói `kitti.zip` đã dùng có SHA-256 `1ab901eec94c6bb53182330aa8b3eaed92bc1df4c55a06b3abd8b8a2eca3b8f7`; script tải kiểm giá trị này. Ảnh/nhãn gốc không đưa lên Git. **Hân đang được giao xác minh điều khoản, nguồn gốc mirror và các cột quyền trong manifest**. Các giá trị `allowed`, giấy phép và `rights_checked_by=group` hiện có trong CSV được tạo sơ bộ, chưa được coi là kết luận kiểm quyền. Nếu chưa chứng minh được quyền dùng một mẫu, phải chuyển sang `review`/`excluded` và ghi lại phạm vi phép đo; không tuyên bố kết quả trên 120 ảnh khi đã loại mẫu.

### Cài đặt và chạy lại

Đã chạy với Python 3.12 trên Windows; các phiên bản thư viện được khóa trong `requirements.txt` (`ImageHash 4.3.2`, `Pillow 13.0.0`, `pandas 3.1.1`, `numpy 2.5.4`, `scipy 1.18.1`, `PyWavelets 1.8.0`, `python-dateutil 4.0.0`, `tzdata 2026.6`). Lệnh từ thư mục repo:

```powershell
python -m pip install -r requirements.txt
python download_kitti.py
python analyze_duplicates.py
python -m unittest discover -s tests -v
# Chỉ sau khi CSV kiểm tay/ô/cảnh đã được sửa:
python evaluate_coverage.py
```

`download_kitti.py` kiểm checksum và chọn 120 ảnh; `analyze_duplicates.py` xét 7.140 cặp, ghi `evidence/phash_candidates.csv` gồm `left_id,right_id,phash_distance`, không ghi đè CSV của người kiểm. `evaluate_coverage.py` kiểm ID, quyền, ô và quota trước khi ghi `evidence/coverage_summary.csv`. Có thể demo ngay việc tạo lại 7 ứng viên; demo bảng độ phủ phải đợi CSV được xác minh.

### Đối chứng và kết quả

Hai cách đếm dùng cùng kho, cùng nhãn tạo ô, cùng quota 15 cảnh/ô: **đối chứng** `n_images` đếm ảnh; **đề xuất** `n_scenes_known` đếm `scene_id` khác nhau. Một cảnh ở nhiều ô được tính một lần trong từng ô. Nếu còn `scene_id=unknown`, báo khoảng `n_scenes_min..n_scenes_max` và `gap_scenes_min..gap_scenes_max`, không công bố một số thiếu chính xác. Cột/bằng chứng: `data_manifest.csv`, `evidence/observations.csv`, `evidence/quota.csv`, `evidence/pairs.csv`, `evidence/phash_candidates.csv`; bảng kết quả sẽ là `evidence/coverage_summary.csv`.

**Kết quả đã đo được:** 120 ảnh tạo 7.140 cặp không thứ tự; có **7/7.140 cặp (0,098%)** đạt pHash ≤ 8. Đây là *tỷ lệ cặp ứng viên*, **không phải** tỷ lệ cặp thật sự cùng cảnh, số cảnh độc lập hay mức cải thiện độ phủ. Hiện chưa có bảng độ phủ hợp lệ: `observations.csv` còn `day_unknown`, không nằm trong bốn ô quota đã chốt. `evaluate_coverage.py` cố ý dừng với lỗi chỉ rõ mẫu `000002`, nên chưa có số cảnh sau gộp hay số cảnh thiếu để báo.

### Phân tích lỗi và bước tiếp theo

Trong kiểm tra trực quan **sơ bộ** trên các ảnh `000028` và `000130`, nền tĩnh/góc máy trông tương ứng nhưng khoảng cách pHash là **16 > 8**. Đây là **ứng viên bỏ sót**, cần Hân kiểm độc lập theo định nghĩa cảnh trước khi kết luận. Ngưỡng pHash có thể bỏ sót khi đối tượng di chuyển trong cùng khung; cũng có thể gộp hai nơi khác nhau có bố cục giống. Việc gán 120 ảnh vào một cảnh theo tên gần nhau ở CSV cũ không có căn cứ. Bước tiếp theo là xem cả 120 ảnh, sửa `group_id`/`scene_id`, gán ô từ nhãn, kiểm mọi ứng viên và ca bỏ sót, rồi mới chạy phép tính đối chứng.

### Demo và đóng góp

**Phong:** đã chuẩn bị script tải/chọn ảnh có checksum, script pHash chỉ tạo ứng viên, phép tính đối chứng có kiểm tra dữ liệu, protocol và hướng dẫn chạy lại. Đã chạy được bước tải lại từ ZIP có sẵn và tạo 7 ứng viên; chưa demo bảng độ phủ hợp lệ. **Hân:** được phân công xác minh nguồn/quyền, xem ảnh và gán cảnh/ô, ghi ca gộp sai/bỏ sót; **chưa ghi là đã hoàn thành** khi chưa nhận bằng chứng. Nhóm sẽ bổ sung log/bước demo thật, kết quả cuối và xác nhận phần đóng góp trước khi đổi `status` khỏi `draft`.

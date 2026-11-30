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

**Quy tắc gộp và kiểm.** Tính pHash 64 bit cho tất cả ảnh; khoảng cách Hamming ≤ 8 chỉ tạo cặp **ứng viên**. Trước khi dùng số liệu cuối, xem **cả 120 ảnh** để lập nhóm cảnh theo mốc nền/góc máy; kiểm trực quan cả 7 cặp ứng viên và đối chiếu nhóm kiểm tay để tìm cặp cùng cảnh mà pHash bỏ sót. Ghi vào `pairs.csv`: `grouped=true/false` theo kết quả ngưỡng, `near_duplicate=true/false` theo kiểm trực quan, `reference` trỏ tới ghi chú ID và lý do trong báo cáo; ghi cả gộp sai và bỏ sót. Ví dụ: `000028` và `000130` có cùng nền cố định dù pHash cách nhau 16; khi kiểm tay đã gộp vào cảnh `S000028` (xem `evidence/pair_review_notes.md`). Không dùng script pHash làm bằng chứng kiểm tay.

**Bảng phải xuất và cách tính.** Với mỗi ô, báo `target`, `n_images` (đối chứng), `n_scenes_known` (số `scene_id` khác `unknown`), `n_scene_unknown` (số ảnh chưa xác định cảnh), `gap_images=max(0,target-n_images)` và khoảng thiếu cảnh. Nếu gọi `K=n_scenes_known`, `U=n_scene_unknown`, thì số cảnh thật nằm trong `[K,K+U]`; khoảng thiếu nằm trong `[max(0,target-(K+U)), max(0,target-K)]`. Khi `U=0`, khoảng này thành một số chính xác. Báo riêng ảnh có `cell_id=unknown`; không tính chúng vào bốn ô hoặc coi mỗi ảnh không rõ cảnh là một cảnh độc lập. Bảng trong báo cáo cần dẫn tới `data_manifest.csv`, `evidence/observations.csv`, `evidence/pairs.csv`, `evidence/quota.csv` và ghi số cặp đã kiểm, ca sai/giới hạn, kế hoạch thu bù từng ô.

**Tình trạng CSV hiện tại:** mã cảnh chung và ô `day_unknown` từ lần chạy sơ bộ đã được thay. `observations.csv` có `cell_id` gán từ nhãn YOLO bằng `assign_cells.py` và `scene_id` gán bằng kiểm tay trên cả 120 ảnh (105 cảnh, 0 ảnh `unknown`); `group_id` trong `data_manifest.csv` dùng cùng mã cảnh. `pairs.csv` được tạo lại bằng `make_pairs.py` từ `scene_id` kiểm tay và `phash_candidates.csv`, gồm 38 cặp đã kiểm. Còn mở: 3 ca ranh giới "cùng vị trí" (051/091, 041/115, 038/111) chờ thành viên thứ hai xác nhận, nên `status` vẫn là `draft`. Các cột nguồn/quyền trong manifest đã được kiểm (xem mục *Dữ liệu và quyền sử dụng*). Script `analyze_duplicates.py` chỉ ghi `phash_candidates.csv`, nên có thể chạy lại mà không ghi đè các CSV kiểm tay.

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

**Câu hỏi:** cùng một kho 120 ảnh, nếu đếm ảnh thô thay vì cảnh khác nhau thì đánh giá độ phủ của bốn ô đối tượng bị lệch bao nhiêu? Giả thuyết là một số ảnh có cùng góc máy/nền tĩnh nên đếm ảnh có thể lạc quan hơn đếm cảnh. Kết quả ở mục *Đối chứng và kết quả* ủng hộ giả thuyết này (ô `vru_veh_0_1`: 16 ảnh nhưng chỉ 10 cảnh); số cảnh vẫn là ước lượng kiểm tay (`scene_basis=estimate`).

Đã đọc [Christoph Zauner, *Implementation and Benchmarking of Perceptual Image Hash Functions* (2010)](https://www.phash.org/docs/pubs/thesis_zauner.pdf) để hiểu cách dùng dấu vân tay thị giác và các giới hạn khi so sánh ảnh. Đã đối chiếu với [mã nguồn `phash` của ImageHash](https://github.com/JohannesBuchner/imagehash/blob/master/imagehash/__init__.py): bản Python dùng ảnh xám, thu về 32×32, lấy khối hệ số DCT 8×8 và so với trung vị để tạo 64 bit. Khoảng cách Hamming ≤ 8 là **ngưỡng ứng viên do nhóm chọn**, không phải ngưỡng được hai nguồn trên chứng minh là đúng cho KITTI. Ưu điểm là đơn giản, chạy CPU trên 120 ảnh; hạn chế là thay đổi người/xe hoặc góc chụp có thể làm bỏ sót/gộp sai. Vì vậy kiểm trực quan và đối chứng độc lập là bắt buộc.

### Dữ liệu và quyền sử dụng

Kho 120 ảnh được chọn tất định theo tên từ 5.985 ảnh train của bản KITTI do Ultralytics đóng gói; file nhãn YOLO cùng tên dùng cho hai trục độ phủ. [Trang Ultralytics](https://docs.ultralytics.com/datasets/detect/kitti) mô tả bản đóng gói này có 5.985 ảnh train, 1.496 ảnh validation và 8 lớp. [Trang KITTI gốc](https://www.cvlibs.net/datasets/kitti/eval_object.php) mô tả bộ object detection gốc; **bản chia train/validation của mirror không phải chính bộ train 7.481 ảnh của trang gốc**. Chọn 120 ảnh đầu theo tên chỉ là cách lấy mẫu tái lập được, không phải mẫu ngẫu nhiên và không chứng minh quan hệ thời gian/cảnh. Không huấn luyện mô hình, không dùng GPU, không có test set độc lập.

Gói `kitti.zip` đã dùng có SHA-256 `1ab901eec94c6bb53182330aa8b3eaed92bc1df4c55a06b3abd8b8a2eca3b8f7`; script tải kiểm giá trị này. Ảnh/nhãn gốc không đưa lên Git.

**Kiểm nguồn và quyền (Hân, 2026-11-30).**

| Nội dung | Căn cứ |
| --- | --- |
| Chủ sở hữu và giấy phép | [Trang KITTI](https://www.cvlibs.net/datasets/kitti/), mục *Copyright*: "All datasets and benchmarks on this page are copyright by us and published under the Creative Commons Attribution-NonCommercial-ShareAlike 3.0 License." Dự án của Karlsruhe Institute of Technology và Toyota Technological Institute at Chicago. |
| Điều kiện | Phải ghi nguồn; không dùng thương mại; tác phẩm phái sinh chỉ được phân phối theo cùng giấy phép ([CC BY-NC-SA 3.0](http://creativecommons.org/licenses/by-nc-sa/3.0/)). Mục *Privacy* của trang KITTI: "This dataset is made available for academic use only", và người xuất hiện trong ảnh có thể yêu cầu gỡ. |
| Bản thực tế đã dùng | `kitti.zip` từ release `v0.0.0` của [ultralytics/assets](https://github.com/ultralytics/assets), SHA-256 ở trên. [Trang Ultralytics](https://docs.ultralytics.com/datasets/detect/kitti/) ghi bộ này do KIT và TTIC phát hành, 5.985 ảnh train/1.496 ảnh val, 8 lớp, và đề nghị trích dẫn bài KITTI. Trang **không nêu giấy phép riêng** cho ảnh/nhãn; giấy phép AGPL-3.0 của repo `ultralytics/assets` áp cho phần mềm, README của repo nhắc người dùng tự xem điều khoản của từng bộ dữ liệu. Vì vậy nhóm áp giấy phép gốc của KITTI cho cả ảnh lẫn nhãn YOLO (nhãn là bản chuyển đổi phái sinh từ nhãn KITTI). |
| Mục đích dùng | Bài lab học thuật, phi thương mại, không huấn luyện hay phân phối mô hình → nằm trong phạm vi cho phép: `rights_status=allowed`, `approved_use=lab_noncommercial_academic` cho cả 120 mẫu; không mẫu nào phải chuyển `review`/`excluded`. |
| Chia sẻ | Giấy phép cho phép phân phối lại phi thương mại có ghi nguồn, nhưng vì dữ liệu có người thật (yêu cầu gỡ theo mục *Privacy*) và mirror không phải nguồn chính thức, nhóm **không đưa ảnh/nhãn lên Git**: `share_allowed=no`. Repo chỉ chứa ID, CSV, mã và mô tả bằng chữ. |
| Truy vết | `source_url` trỏ tới đúng file ZIP đã tải, `source_version` ghi SHA-256 của ZIP, `source_item_id` là đường dẫn ảnh trong ZIP, `checksum` là SHA-256 của từng ảnh PNG đã dùng. |

**Giới hạn:** không đối chiếu được từng ảnh của mirror với bản gốc trên trang KITTI; cách chia train/val và nhãn YOLO là của Ultralytics, không phải của KITTI. Trích dẫn: A. Geiger, P. Lenz, R. Urtasun, *Are we ready for Autonomous Driving? The KITTI Vision Benchmark Suite*, CVPR 2012.

### Cài đặt và chạy lại

Đã chạy với Python 3.12 trên Windows; các phiên bản thư viện được khóa trong `requirements.txt` (`ImageHash 4.3.2`, `Pillow 13.0.0`, `pandas 3.1.1`, `numpy 2.5.4`, `scipy 1.18.1`, `PyWavelets 1.8.0`, `python-dateutil 4.0.0`, `tzdata 2026.6`). Lệnh từ thư mục repo:

```powershell
python -m pip install -r requirements.txt
python download_kitti.py
python analyze_duplicates.py
python assign_cells.py
# scene_id trong observations.csv và group_id trong manifest được điền bằng kiểm tay, không có script
python make_pairs.py
python -m unittest discover -s tests -v
python evaluate_coverage.py
```

`download_kitti.py` kiểm checksum và chọn 120 ảnh; `analyze_duplicates.py` xét 7.140 cặp, ghi `evidence/phash_candidates.csv` gồm `left_id,right_id,phash_distance`, không ghi đè CSV của người kiểm. `assign_cells.py` đọc nhãn YOLO và chỉ cập nhật cột `cell_id` trong `observations.csv`. `make_pairs.py` tạo `evidence/pairs.csv` từ `scene_id` kiểm tay (`near_duplicate`) và ứng viên pHash (`grouped`), cộng thêm danh sách cặp đã xem nhưng kết luận khác cảnh. `evaluate_coverage.py` kiểm ID, quyền, ô và quota trước khi ghi `evidence/coverage_summary.csv`.

Đã chạy lại trên macOS với Python 3.12: 2 test đạt, `evaluate_coverage.py` ghi bảng 4 ô, 120 ảnh, 0 ảnh chưa rõ ô, kết quả trùng với `coverage_summary.csv` đã nộp. Lưu ý: các script dùng cú pháp kiểu `int | str`, nên **cần Python ≥ 3.10**; Python 3.9 sẽ báo `TypeError`.

### Đối chứng và kết quả

Hai cách đếm dùng cùng kho, cùng nhãn tạo ô, cùng quota 15 cảnh/ô: **đối chứng** `n_images` đếm ảnh; **đề xuất** `n_scenes_known` đếm `scene_id` khác nhau. Một cảnh ở nhiều ô được tính một lần trong từng ô. Nếu còn `scene_id=unknown`, báo khoảng `n_scenes_min..n_scenes_max` và `gap_scenes_min..gap_scenes_max`, không công bố một số thiếu chính xác. Cột/bằng chứng: `data_manifest.csv`, `evidence/observations.csv`, `evidence/quota.csv`, `evidence/pairs.csv`, `evidence/phash_candidates.csv`; bảng kết quả sẽ là `evidence/coverage_summary.csv`.

**Kết quả đã đo được** (nguồn: `evidence/coverage_summary.csv`, `scene_basis=estimate`):

| `cell_id` | `target` | Ảnh (đối chứng) | Cảnh (đề xuất) | Thiếu theo ảnh | Thiếu theo cảnh |
| --- | ---: | ---: | ---: | ---: | ---: |
| `no_vru_veh_0_1` | 15 | 13 | 12 | 2 | 3 |
| `no_vru_veh_2plus` | 15 | 68 | 63 | 0 | 0 |
| `vru_veh_0_1` | 15 | 16 | 10 | **0** | **5** |
| `vru_veh_2plus` | 15 | 23 | 20 | 0 | 0 |
| Tổng | 60 | 120 | 105 | 2 | 8 |

Không còn ảnh `cell_id=unknown` hay `scene_id=unknown`, nên khoảng thiếu là một số chính xác. Điểm chính: **đếm ảnh cho rằng ô `vru_veh_0_1` đã đủ quota (16 ≥ 15), nhưng đếm cảnh chỉ có 10, còn thiếu 5.** Nguyên nhân chủ yếu là cảnh `S000028` (sân trường, camera đứng yên) chiếm 6 ảnh. Tổng số cảnh thiếu tăng từ 2 (đếm ảnh) lên 8 (đếm cảnh).

**Độ chính xác của pHash ≤ 8 so với kiểm tay** (38 cặp đã kiểm, chi tiết trong `evidence/pair_review_notes.md`): 7.140 cặp không thứ tự cho 7 ứng viên (0,098%); cả 7 đều đúng cùng cảnh (precision 7/7 = 1,00), không có cặp gộp sai. Nhưng trong 28 cặp cùng cảnh, pHash chỉ bắt được 7 (recall 7/28 = 0,25); 21 cặp bị bỏ sót có khoảng cách 10–24. Nếu chỉ dựa vào pHash để gộp, số cảnh sẽ bị đếm thừa và lỗ hổng ở `vru_veh_0_1` bị che một phần.

### Phân tích lỗi và bước tiếp theo

**Ca sai của pHash.** Không gặp ca gộp sai (`grouped=true, near_duplicate=false`) trong 7 ứng viên. Lỗi chính là **bỏ sót**: cảnh `S000028` có 6 ảnh cùng góc máy cố định, chỉ người đi bộ thay đổi, nhưng pHash ≤ 8 chỉ tạo hai cụm rời {028, 070, 103} và {058, 130}, còn `000054` không vào cụm nào (khoảng cách 14–22). `S000016` cũng bị tách thành hai cụm. Ngược lại, có cặp pHash thấp (12–14) nhưng là hai nơi khác nhau (`000027–000072`, `000080–000128`), nên không thể chỉ nâng ngưỡng để tăng recall.

**Giới hạn.**
- Ba cặp `000051–000091`, `000041–000115`, `000038–000111` đang gộp chung cảnh, nhưng xe đã tiến lên vài mét nên ranh giới "cùng vị trí" là chủ quan; riêng `000038–000111` có xe đỗ khác nhau, có thể là hai lần đi qua cùng chỗ. Các ca này **chờ thành viên thứ hai xác nhận**. Nếu tách cả ba: `vru_veh_0_1` 10 → 11 cảnh (thiếu 4), `no_vru_veh_0_1` 12 → 13 (thiếu 2), `no_vru_veh_2plus` 63 → 64 (vẫn đủ). Kết luận chính (`vru_veh_0_1` thiếu cảnh dù đủ ảnh) không đổi.
- Các cặp ngoài nhóm nghi cùng cảnh và ngoài pHash ≤ 18 chỉ được xem qua thumbnail, nên vẫn có thể còn bỏ sót.
- Không có metadata chuỗi/thời gian, nên `scene_basis=estimate`.
- Ô chỉ dựa trên thành phần đối tượng được gắn nhãn; không nói gì về thời tiết, ngày/đêm hay loại đường.

**Kế hoạch thu bù** (theo lượt cảnh trong ô, quota giữ nguyên 15):
- `vru_veh_0_1`: cần thêm **5 cảnh mới** có người đi bộ/người đi xe đạp và tối đa 1 xe (vỉa hè, khu dân cư, quanh trường học). Lấy từ phần còn lại của tập KITTI train, ưu tiên ảnh khác vị trí với 10 cảnh hiện có; không lấy thêm khung hình từ `S000028`.
- `no_vru_veh_0_1`: cần thêm **3 cảnh mới** đường vắng (không người, tối đa 1 xe).
- Mỗi ảnh thu bù phải đi qua cùng quy trình: gán ô từ nhãn, kiểm tay cảnh so với kho hiện có, rồi chạy lại `evaluate_coverage.py`.

### Demo và đóng góp

**Phong:** đã chuẩn bị script tải/chọn ảnh có checksum, script pHash chỉ tạo ứng viên, phép tính đối chứng có kiểm tra dữ liệu, protocol và hướng dẫn chạy lại. Đã chạy được bước tải lại từ ZIP có sẵn và tạo 7 ứng viên; chưa demo bảng độ phủ hợp lệ. **Hân:** đã xem cả 120 ảnh và gán `scene_id` (105 cảnh), viết `assign_cells.py` (gán ô từ nhãn YOLO) và `make_pairs.py` (tạo `pairs.csv`), kiểm 38 cặp và ghi lý do, ca bỏ sót, giới hạn trong `evidence/pair_review_notes.md`, chạy ra bảng độ phủ cuối; kiểm nguồn/giấy phép và điền các cột quyền, `checksum` trong manifest. Trước khi đổi `status` khỏi `draft`, nhóm cần: Phong xác nhận 3 ca ranh giới và bổ sung log demo.

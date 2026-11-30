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

**Tình trạng CSV hiện tại:** `data_manifest.csv` và `observations.csv` vẫn mang mã cảnh chung và ô `day_unknown` từ lần chạy sơ bộ; `pairs.csv` đang có 7 giá trị `near_duplicate=true` do script điền tự động. Các giá trị này **không phù hợp protocol đã chốt** và phải được thay bằng kết quả gán nhãn/kiểm tay trước khi tính bảng cuối hoặc chuyển `status` khỏi `draft`. Không chạy lại `analyze_duplicates.py` sau khi sửa CSV bằng tay cho tới khi script được tách đầu ra ứng viên để tránh ghi đè.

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

[Nêu phạm vi, giả thuyết, ít nhất một tài liệu kỹ thuật đáng tin cậy đã đọc và lý do chọn phương pháp.]

### Dữ liệu và quyền sử dụng

[Nêu lý do chọn dữ liệu, cách chia tập, số mẫu hoặc số cảnh và những giới hạn. Ghi quyền của dữ liệu, nhãn và mô hình nếu dùng. Nếu tự thu dữ liệu, mô tả cách xin đồng ý, bảo vệ người tham gia và giới hạn quyền xem. Ghi rõ nguồn nếu dùng dữ liệu diễn cảnh hoặc mô phỏng.]

### Cài đặt và chạy lại

[Ghi phiên bản thư viện, lệnh hoặc thứ tự ô notebook, cấu hình và một bước có thể chạy lại khi demo.]

### Đối chứng và kết quả

[Nêu đối chứng, điều kiện so sánh, bảng kết quả, đơn vị đếm và đường dẫn tới bằng chứng. Ghi tử số và mẫu số với các tỷ lệ.]

### Phân tích lỗi và bước tiếp theo

[Mô tả ít nhất một ca sai hoặc một giới hạn của phương pháp. Nêu cách xử lý hoặc cách kiểm chứng tiếp.]

### Demo và đóng góp

[Ghi mỗi thành viên làm gì, bước đã demo và lời giải thích một ca sai. Nếu có thử thách bổ sung, dẫn tới phần minh chứng.]

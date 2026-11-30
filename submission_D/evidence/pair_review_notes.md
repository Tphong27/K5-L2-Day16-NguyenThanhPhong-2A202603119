# Ghi chú kiểm tay cặp ảnh — đề D, nhóm 03119

> **Trạng thái: Đã xác nhận.** Nhóm cảnh dưới đây do Hân soạn khi xem ảnh; Hân đã xem lại ảnh gốc và xác nhận dùng làm nhãn kiểm tay. Ảnh gốc không đưa vào repo (`share_allowed=no`), nên ghi chú chỉ mô tả bằng chữ.

## Quy tắc

- Theo protocol: **cùng cảnh** = cùng vị trí/góc máy, các mốc nền tĩnh (nhà, biển, cột, vạch đường) ở cùng vị trí tương đối; người/xe di chuyển không tạo cảnh mới.
- `grouped=true`: cặp nằm trong `phash_candidates.csv` (pHash ≤ 8). `near_duplicate=true`: hai ảnh có cùng `scene_id` trong `observations.csv`.
- `pairs.csv` được tạo bằng `python make_pairs.py` từ hai file trên, gồm: 7 ứng viên pHash, mọi cặp cùng cảnh và 10 cặp đã xem nhưng kết luận khác cảnh.
- Phạm vi xem: cả 120 ảnh qua trang thumbnail theo ô; xem kỹ ở độ phân giải lớn các nhóm nghi cùng cảnh và mọi cặp có pHash ≤ 18. Các cặp còn lại chỉ xem qua thumbnail, nên vẫn có thể còn bỏ sót.

## Tóm tắt (38 cặp đã kiểm)

| `grouped` | `near_duplicate` | Số cặp | Ý nghĩa                                                                |
| ----------- | ------------------ | -------: | ------------------------------------------------------------------------ |
| true        | true               |        7 | pHash gộp đúng                                                        |
| true        | false              |        0 | pHash gộp sai — không gặp trong 7 ứng viên                         |
| false       | true               |       21 | pHash bỏ sót (khoảng cách 10–24)                                    |
| false       | false              |       10 | Đã xem, khác cảnh (cùng khu vực/tuyến nhưng khác vị trí/góc) |

Trên 28 cặp cùng cảnh: pHash ≤ 8 gộp đúng 7/7 = 1,00 (precision) nhưng chỉ bắt 7/28 = 0,25 (recall).

## Cảnh có nhiều ảnh (cặp `near_duplicate=true`)

| `scene_id` | Ảnh                         | Ô                   | Lý do                                                                                                                                                                                        |
| ------------ | ---------------------------- | -------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| S000028      | 028, 054, 058, 070, 103, 130 | `vru_veh_0_1`      | Sân trường tường gạch xanh, camera đứng yên; chỉ người đi bộ thay đổi. pHash chỉ nối {028, 070, 103} và {058, 130}; 000054 không thuộc cụm nào (khoảng cách 14–22). |
| S000016      | 016, 067, 079, 121           | `no_vru_veh_2plus` | Đường có biển quảng cáo lớn và bãi xe; biển, cột, lề cỏ cùng vị trí; chỉ xe thay đổi. pHash chỉ nối {016, 121} và {067, 079}.                                          |
| S000051      | 051, 091                     | `vru_veh_0_1`      | Đường có cửa hàng Euromaster và rào công trường. **Ca cần bàn:** xe đã tiến lên vài mét, mốc nền lệch nhẹ.                                                       |
| S000041      | 041, 115                     | `no_vru_veh_0_1`   | Đường hàng cây, biển xanh tròn bên phải. **Ca cần bàn** như 051/091 (pHash 16).                                                                                             |
| S000038      | 038, 111                     | `no_vru_veh_2plus` | Phố có khách sạn "Sonne", dải cỏ giữa đường. **Ca cần bàn** như 051/091 (pHash 12).                                                                                        |
| S000065      | 065, 118                     | `vru_veh_2plus`    | Phố quán cà phê, biển nhà thuốc chữ A đỏ, tàu điện phía sau (pHash 16).                                                                                                         |
| S000085      | 085, 100                     | `vru_veh_2plus`    | Phố Löwen-Apotheke có đường ray, xe van trắng bên trái (pHash 12).                                                                                                                   |
| S000108      | 108, 122                     | `vru_veh_2plus`    | Cầu có đường tàu điện, lan can và đèn tín hiệu (pHash 14).                                                                                                                       |
| S000072      | 072, 138                     | `no_vru_veh_2plus` | Đường cạnh ray tàu điện, cánh đồng, toà nhà trắng phía xa; cột điện cùng vị trí (pHash 24).                                                                               |

## Cặp đã xem, kết luận khác cảnh (`near_duplicate=false`)

| Cặp                                           | Lý do                                                                                  |
| ---------------------------------------------- | --------------------------------------------------------------------------------------- |
| 000016–000131                                 | Cùng khu bãi xe với S000016 nhưng vị trí và góc nhìn khác hẳn.               |
| 000029–000094                                 | Cùng một ngõ nhưng nhìn theo hướng ngược nhau.                                 |
| 000110–000120                                 | Cùng khu nhà tối màu nhưng vị trí/góc khác.                                    |
| 000069–000133                                 | Cùng tuyến phố hàng cây, dãy nhà ở khoảng cách khác nhau.                    |
| 000036–000101                                 | Có thể cùng chuyến (xe đỏ phía trước) nhưng trước và sau nút giao.        |
| 000087–000097, 000087–000127, 000097–000127 | Cùng tuyến tiếp cận một nút giao, ở ba vị trí khác nhau.                      |
| 000027–000072                                 | pHash 12 nhưng là hai đoạn đường khác nhau (rào chắn và cánh đồng khác). |
| 000080–000128                                 | pHash 14 nhưng khác nơi: một bên cánh đồng, một bên cầu có lan can.         |

## Ca sai và giới hạn

- **pHash bỏ sót do người/xe di chuyển:** S000028 có 6 ảnh cùng một góc máy cố định, nhưng pHash ≤ 8 chỉ tạo hai cụm rời và bỏ sót hẳn 000054. Nếu chỉ dựa vào pHash, ô `vru_veh_0_1` sẽ bị đếm thừa cảnh.
- **Ranh giới "cùng vị trí" khi xe tiến lên vài mét** (051/091, 041/115, 038/111) là quyết định chủ quan. Nếu tách các cặp này, số cảnh tăng 1 cho mỗi cặp: ô `vru_veh_0_1` tăng từ 10 lên 11, ô `no_vru_veh_0_1` từ 12 lên 13.
- Chưa có metadata chuỗi/thời gian, nên `scene_basis=estimate`.

## Đối chiếu bổ sung các cặp ranh giới (Codex, 2026-11-30)

Trợ lý Codex đã xem lại **ảnh gốc độ phân giải đầy đủ** của ba cặp mà Hân đánh dấu “ca cần bàn”. Đây là đối chiếu thị giác có hỗ trợ AI, **không phải xác minh GPS/sequence metadata hoặc xác nhận trực tiếp của Phong**.

| Cặp | Mốc nền đối chiếu | Quyết định theo protocol |
| --- | --- | --- |
| `000051–000091` | Biển Euromaster, dãy xe bên trái, rào công trường và trục đường cùng chồng lấn; góc máy dịch nhẹ. | Giữ cùng cảnh `S000051`. |
| `000041–000115` | Hàng cây, nhà bên trái, biển tròn và mép đường cùng chồng lấn; xe tiến nhẹ. | Giữ cùng cảnh `S000041`. |
| `000038–000111` | Hotel Sonne, dải cỏ giữa đường, dãy nhà bên phải trùng; xe tiến lên, đây là cặp kém chắc nhất. | Giữ cùng cảnh `S000038` trong ước lượng chính. |

Quyết định giữ cả ba phù hợp quy tắc “cùng góc nhìn gần trùng” đang dùng cho các nhóm khác, nhưng phụ thuộc ranh giới chủ quan. Nếu tách cả ba, tổng cảnh tăng **105 → 108** và tổng thiếu theo cảnh giảm **8 → 6**; ô `vru_veh_0_1` vẫn thiếu **4** dù có **16 ảnh**. Vì vậy kết luận chính không đổi. Báo cáo vẫn dùng `scene_basis=estimate` và không trình bày 105 là ground truth độc lập.

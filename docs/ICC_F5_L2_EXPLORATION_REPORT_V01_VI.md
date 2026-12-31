# ICC F5 — L2 Exploration Report V01: Trạng thái hồi quy hợp thành được, nhiễu bộ nhớ làm hỏng chuỗi sâu

Ngày 2026-12-31 (ICT). Cấp độ: **exploration, chỉ DEV**, 2 seed. Không phải kết quả confirmatory, không ghi lineage. Thiết kế khóa tại [prereg L2](ICC_F5_L2_PREREG_V01_VI.md), commit `5cb066b`.

Bằng chứng: [l2_exploration_summary.json](../e1/results/l2_exploration_summary.json); run thô ở `diagnostics/ICC_F5_L2_EXPLORATION_V01/` (ngoài git). 46/46 lượt huấn luyện hoàn tất, 10.992 CPU-giây (3,05 / 5 CPU-giờ). Verifier độc lập khớp 46/46; bản ghi free-running nhất quán ở mọi run track S.

## 1. Phân xử

| Mã | Dự đoán | Kết quả |
|---|---|---|
| H-L2a | W đạt L2-S (free-running) | **Sai, sát ngưỡng.** Cấu hình tốt nhất trượt ở parity D8 (.942 / .938); một seed còn trượt newid D6–8 (.948 / .938 / .929) |
| H-L2b | W trượt L2-H (id ở mọi D ≥ 2 < .80) | **Đúng.** id D2–8 từ .68 tới .80; parity .50 |
| H-L2c | R đạt L2-H | **Sai, sát ngưỡng.** Mỗi cấu hình tốt có đúng một seed trượt, và chỉ trượt ở parity D8 (.942 hoặc .932) |
| H-L2d | R-O đạt độ sâu và parity ở L2-H | **Đúng.** 1.000 ở mọi độ sâu, kể cả parity D8 |
| H-L2e | C0-fair không đạt .95 ở D 4–8 | **Đúng, nhưng không mang thông tin về độ sâu** (§3) |

## 2. Các cấu hình tốt nhất (seed 1001 / 1002)

| Cấu hình | id D8 | newid D8 | parity D4 | parity D6 | parity D8 | Lật sớm | Đổi thứ tự |
|---|---|---|---|---|---|---|---|
| R_H h32 lr1e-3 | .995 / .998 | .962 / .996 | .999 / 1.000 | .976 / .993 | .942 / .970 | .974 / .987 | .998 / .998 |
| R_H h64 lr1e-3 | .997 / .997 | .962 / .999 | 1.000 / 1.000 | — | .983 / .932 | .988 / .985 | .997 / .995 |
| R-O_H h32 | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 |
| W_S lr1e-3 | .985 / .982 | .929 / .984 | .999 / .999 | .983 / .988 | .942 / .938 | .970 / .954 | .988 / .985 |
| R_S h64 lr1e-3 | .943 / .905 | .898 / .911 | — | — | .881 / .831 | .906 / .857 | .963 / .922 |
| W_H | .677 / .697 | .681 / .697 | — | — | .513 / .498 | .051 / .049 | .502 / .471 |
| C0-fair_H | .582 / .571 | .570 / .564 | — | — | .500 / .500 | .179 / .163 | .312 / .314 |
| C1 (tốt nhất) | ≤ .80 | ≤ .76 | — | — | ≤ .70 | ≤ .52 | ≤ .72 |

Ở R_H, id gần như phẳng theo độ sâu (≥ .995). Parity giảm dần: .999 ở D4, .976 ở D6, .942 ở D8 (seed 1001).

## 3. Quan sát

- **L2-O1 — Ô hồi quy hợp thành được và ngoại suy được độ sâu.** Học ở D ≤ 3, R-O đúng 100% tới D8, kể cả parity. Đây không phải chỗ yếu.
- **L2-O2 — Lỗi của R nằm ở kết quả đọc bộ nhớ, không ở trạng thái.** Phân tích hồi cứu thứ nhất trên DEV: lấy đúng trọng số R_H đã học (h32 seed 1001; h64 seed 1002), chỉ thay kết quả đọc bộ nhớ bằng giá trị sạch. Parity lên 1.000 ở D1, D4 và D8 cho cả hai mô hình. Lỗi tăng theo số lần đọc lại cùng một bản ghi. Ví dụ K3, D6–8: 2,4% lỗi khi có 4 lần đọc lặp, 5,9% khi có 6 lần (seed 1001). Điều này khớp với cơ chế bộ nhớ cố định: mỗi bước truy vấn cũng ghi một cặp token (ví dụ `ID_i → ID_j`, `ID_k → Q`), tạo nhiễu cho lần đọc sau của cùng định danh. Chuỗi càng dài thì nhiễu càng nhiều, và parity lật đáp án ở mỗi lỗi.
- **L2-O3 — Trạng thái ẩn tốt hơn scratchpad.** R_H tốt hơn hẳn R_S ở mọi độ sâu. W_S, dù có cửa sổ thấy kết quả trước, cũng tích lũy lỗi qua output của chính nó và trượt ở D8.
- **L2-O4 — Comparator thông thường không học được bài toán gốc.** C0-fair và C1 dừng ở độ chính xác TRAIN .74–.79, và chỉ đạt .73–.88 trên L1 hồi quy ở D1. Plateau này giống E1/E2. Vì vậy H-L2e đúng, nhưng không nói gì về tổng quát hóa theo độ sâu. Đợt này **không** cho bằng chứng rằng ICC có lợi thế ở trục độ sâu so với mô hình thông thường.

## 4. Cách đọc theo prereg

Rơi vào trường hợp đã khóa: **"R trượt, R-O đạt: ô hồi quy hợp thành được, nhưng chưa ghép được với binding; đợt sau sửa giao diện giữa bộ nhớ và trạng thái."** L2-O2 khoanh vùng cụ thể hơn: chỗ cần sửa là các lần ghi không chọn lọc của bộ nhớ Hebbian cố định. Mọi cặp token liền kề đều được ghi, kể cả các cặp trong phần truy vấn.

Hướng nhất quán với X4 (dùng luật chung thay phần ghép tay) là để backprop học luôn phần ghi của bộ nhớ: ghi cặp nào, với khóa nào. Phép chiếu khóa phải dùng chung cho mọi token, không học riêng từng token, để giữ khả năng tổng quát hóa sang danh tính mới. Việc này bỏ thêm một phần do người thiết kế cấp. Đây là đề xuất, chưa chạy.

## 5. Giới hạn

- Chỉ DEV, 2 seed. Ba trượt quan trọng (H-L2a, H-L2c) đều sát ngưỡng, ở một seed và một độ sâu.
- L2-O2 là phân tích hồi cứu (1/2 lượt cho phép theo quy tắc dừng chẩn đoán). Thay kết quả đọc là can thiệp ngoài phân phối huấn luyện của R, nên nó cho thấy trạng thái đủ sức, không đo được trực tiếp lượng nhiễu.
- C0-fair chỉ có một cấu hình; comparator thông thường chưa được tối ưu cho bài toán này.
- C1 và R trên L2-S chỉ được báo cáo mô tả.

## 6. Tự QA của Author (không phải nghiệm thu độc lập)

- Verifier độc lập (oracle đọc tên token) chấm lại 46/46 run và khớp mọi số đo.
- Token kết quả trong bản ghi free-running trùng với output của mô hình ở mọi run track S. Kiểm tra này đã được thử là bắt được một token bị sửa.
- Các cấu hình được chọn cho confirmation theo quy tắc §5: W_S lr1e-3, W_H, R_H h32 lr1e-3, R-O_H h32, C0-fair_H.

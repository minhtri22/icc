# ICC F5 — X5 Exploration Report V01: Ghi có chọn lọc, được học, sửa được lỗi L2

Ngày 2026-12-31 (ICT). Cấp độ: **exploration, chỉ DEV**, 2 seed. Không phải kết quả confirmatory, không ghi lineage. Thiết kế khóa tại [prereg X5](ICC_F5_X5_PREREG_V01_VI.md), commit `f0db566`.

Bằng chứng: [x5_exploration_summary.json](../e1/results/x5_exploration_summary.json); run thô ở `diagnostics/ICC_F5_X5_EXPLORATION_V01/` (ngoài git). 16/16 lượt huấn luyện hoàn tất, 3.813 CPU-giây (1,06 / 2 CPU-giờ). Verifier độc lập khớp 16/16.

## 1. Phân xử

| Mã | Dự đoán | Kết quả |
|---|---|---|
| X5-a | Có cấu hình RL đạt L2-H | **Đúng**: RL h64 đạt với cả hai lr |
| X5-b | RG đạt và không RK nào đạt | **Sai**: RG đạt cả hai cấu hình, nhưng RK h64 cũng đạt, sát ngưỡng |
| X5-c | Cổng ghi cặp bản ghi ≥ .9 và cặp truy vấn ≤ .1 | **Sai**: cặp bản ghi .98–1.00, nhưng cặp truy vấn .10–.34 |

## 2. Kết quả (seed 1001 / 1002)

| Cấu hình | newid D8 | parity D7 | parity D8 | Lật sớm | Điểm tổng hợp | Đạt |
|---|---|---|---|---|---|---|
| R_H h32 lr1e-3 (L2, đối chiếu) | .962 / .996 | .963 / .988 | .942 / .970 | .974 / .987 | .956 | không |
| **RG h64** (chỉ cổng ghi) | .996 / 1.000 | 1.000 / 1.000 | 1.000 / .999 | 1.000 / .998 | **.995** | **có** |
| RG h32 | .990 / .998 | 1.000 / .999 | .999 / 1.000 | .998 / 1.000 | .991 | có |
| RL h64 lr1e-3 (cổng + khóa) | .963 / .989 | .999 / 1.000 | .993 / .999 | 1.000 / 1.000 | .972 | có |
| RL h64 lr3e-3 | .973 / .981 | 1.000 / .986 | 1.000 / .983 | 1.000 / .998 | .971 | có |
| RL h32 lr1e-3 | .966 / .943 | .983 / 1.000 | .978 / 1.000 | .998 / .998 | .953 | không (newid) |
| RK h64 (chỉ khóa) | .954 / .960 | .994 / .981 | .991 / .966 | .977 / .960 | .957 | có, sát ngưỡng |
| RK h32 | .953 / .970 | .984 / .993 | .973 / .974 | .949 / .979 | .955 | không (lật sớm .949) |

Ở mọi nhánh, id D8 đều ≥ .98.

## 3. Quan sát

- **X5-O1 — Lỗi parity sâu của L2 biến mất khi bộ nhớ ghi có chọn lọc.** RG giữ parity ≥ .999 tới D8 và newid ≥ .99 ở mọi độ sâu. So với R ở L2, chỉ thêm một cổng ghi nhỏ, dùng chung cho mọi cặp token và được học bằng backprop.
- **X5-O2 — Cổng tự học ghi bản ghi, giảm mạnh các cặp gây nhiễu.** Phân tích theo loại cặp, RG h64 seed 1001, tập id D8 K5 (tập newid gần như giống hệt):

  | Cặp | Độ mạnh ghi |
  |---|---|
  | ID → giá trị (bản ghi) | .99 |
  | ID → ID, ID → OUT, ID → Q (phần truy vấn, gây nhiễu) | .20, .27, .13 |
  | Các cặp khác | .01–.08 |

  Cổng không tắt hẳn cặp nhiễu như dự đoán X5-c. Mức giảm 4–8 lần vẫn đủ để qua mọi ngưỡng. Ngưỡng .1 trong X5-c đặt quá chặt so với điều thực sự cần.
- **X5-O3 — Học phép chiếu khóa làm giảm khả năng tổng quát hóa sang danh tính mới.** RL (cổng + khóa) kém RG (chỉ cổng) ở newid: D8 .963–.989 so với .990–1.000; RL h32 còn trượt newid. Ở RL, cổng cũng ít chọn lọc hơn với danh tính mới (cặp ID → ID được ghi .55 ở tập newid, so với .26 ở tập id). Điều này khớp với E2: biểu diễn danh tính được học dễ khớp quá vào danh tính TRAIN.
- **X5-O4 — Phép chiếu khóa một mình chỉ giúp một phần.** RK nhích hơn R ở L2 (điểm .957 so với .956), và h64 qua ngưỡng sát nút. Phần quyết định là ghi có chọn lọc. X5-b sai chỉ vì RK h64 qua sát ngưỡng.

## 4. Hệ quả

- Ứng viên tốt nhất cho L2-H là **RG**: embedding ngẫu nhiên cố định; bộ nhớ Hebbian với cổng ghi được học; trạng thái GRU học bằng backprop. Không có cửa sổ hay ranh giới bước do người thiết kế cấp, và không có bảng học riêng theo token.
- Phần do người thiết kế cấp còn lại: dạng bộ nhớ (cặp liền kề, khóa tied cố định, đọc khi token đến) và embedding ngẫu nhiên cố định.
- So với mô hình thông thường, vẫn chưa có so sánh có nghĩa: C0-fair và C1 không học được bài toán gốc ở L2 (báo cáo L2, L2-O4).

## 5. Giới hạn

- Chỉ DEV, 2 seed. RG là nhánh ablation; nó được chọn ra sau khi đọc DEV, nên kết luận "RG là ứng viên tốt nhất" cần confirmation trên TEST mới.
- Phân tích theo loại cặp là mô tả hồi cứu trên 2 run.
- Chỉ track H; track S không được thử lại.

## 6. Tự QA của Author (không phải nghiệm thu độc lập)

- Verifier độc lập chấm lại 16/16 run và khớp mọi số đo.
- Giá trị cổng được tính lại từ trọng số đã lưu, trên đúng tập DEV đã dùng để đánh giá.
- RK ở trạng thái đầu trùng khít với R (QA trước khóa), nên phần chênh lệch so với L2 đến từ thành phần được học, không từ khác biệt code.

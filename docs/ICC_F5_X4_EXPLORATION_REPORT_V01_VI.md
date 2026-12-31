# ICC F5 — X4 Exploration Report V01: Chỗ yếu là luật ghép tay, không phải kiến trúc

Ngày 2026-12-31 (ICT). Cấp độ: **exploration, chỉ DEV**, 2 seed. Không phải kết quả confirmatory, không ghi lineage. Thiết kế khóa tại [prereg X4](ICC_F5_X4_PREREG_V01_VI.md), commit `13e19b2`.

Bằng chứng: [x4_exploration_summary.json](../e1/results/x4_exploration_summary.json); run thô ở `diagnostics/ICC_F5_X4_EXPLORATION_V01/` (ngoài git). 96/96 lượt huấn luyện hoàn tất, 1.606 CPU-giây (0,45 / 2 CPU-giờ).

## 1. Kết quả

Cùng kiến trúc, đầu vào, giá trị khởi tạo và luồng TRAIN; chỉ khác luật học. Bảng ghi cấu hình có điểm tổng hợp cao nhất của mỗi nhánh, seed 1001 / 1002.

| Điều kiện | S: luật ghép tay (X3), ID | B_sel, ID | B_sel, NEWID | B_sel, LONGK K8 | B_sel đạt | B_all đạt |
|---|---|---|---|---|---:|---:|
| Gốc (c1, r0) | 1.000 / .999 đạt | 1.000 / .998 | 1.000 / 1.000 | .997 / .995 | 3/3 | 3/3 |
| 4 mã mỗi giá trị | .918 / .903 trượt | 1.000 / 1.000 | .999 / 1.000 | .996 / .995 | 5/6 | 5/6 |
| 8 mã mỗi giá trị | .747 / .723 trượt | 1.000 / 1.000 | .999 / 1.000 | .993 / .993 | 6/6 | 6/6 |
| 4 token nhiễu | .981 / .971 trượt | 1.000 / 1.000 | 1.000 / .999 | .997 / .994 | 3/3 | 3/3 |
| 6 token nhiễu | .966 / .951 trượt | 1.000 / 1.000 | .999 / 1.000 | .995 / .997 | 3/3 | 3/3 |
| 8 token nhiễu | .935 / .923 trượt | 1.000 / 1.000 | .999 / 1.000 | .993 / .997 | 3/3 | 3/3 |

X4-a và X4-b đều đúng: cả hai nhánh đạt ở cả 6 điều kiện, tổng cộng 46/48 cấu hình. Hai cấu hình trượt đều ở lr lớn nhất (1e-2), 4 mã.

## 2. Kết luận theo cách đọc đã khóa

**Kiến trúc đủ cho các điều kiện này; chỗ yếu là luật ghép tay.** ICC nên dùng một luật học chung cho phần chọn thông tin và lớp ra, và ngừng thiết kế luật cục bộ riêng cho từng khâu. Đề xuất luật ba yếu tố ở báo cáo X3 §6 không cần cho ICC; nếu theo đuổi thì đó là câu hỏi của PEI.

## 3. Quan sát

- **X4-O1 — Chỉ cần 8 hướng cho mọi điều kiện.** S cần thêm hướng khi nhiễu tăng vì nó giữ cả nhiễu. Backprop bỏ được phần không ích.
- **X4-O2 — Đính chính X3-O4.** Báo cáo X3 quy lỗi ở c ≥ 4 cho lớp khai triển ngẫu nhiên 400 đơn vị. Điều đó sai: B_sel giữ nguyên đúng lớp khai triển ấy mà vẫn đạt ở c = 4 và c = 8. Thứ thiếu là các hướng phân biệt đúng bit và cách học lớp ra, không phải kích thước của lớp khai triển.
- **X4-O3 — Luật chung chưa phải là tất cả.** C2-N của E2 cũng dùng backprop với cửa sổ có cùng kích thước mà trượt 3/3. Khác biệt có thể nằm ở bộ nhớ với khóa tied cố định và việc đọc khi token đến. X4 chưa tách được phần nào quyết định.

## 4. Phần vẫn do người thiết kế cấp

- Bộ nhớ Hebbian với khóa tied ngẫu nhiên: luật ghi và luật đọc vẫn cố định, không được học.
- Ghi theo cặp token liền kề, khớp với ngữ pháp `ID value`; cửa sổ được cho tại OUT.
- Lớp ra và phần chọn học có giám sát ở mọi lớp, không còn là học cục bộ kiểu PEI.

## 5. Giới hạn

- Chỉ DEV, 2 seed, benchmark L1 tổng hợp; mỗi lần phá một trục.
- B_sel đổi cả luật chọn lẫn cách tối ưu lớp ra (Adam thay delta-rule), nên không tách riêng được đóng góp của từng luật.

## 6. Tự QA của Author (không phải nghiệm thu độc lập)

- Trước khi khóa: trạng thái đầu trùng với S của X3; NumPy và PyTorch cho cùng kết quả; B_sel không đổi lớp khai triển; embedding không đổi ở cả hai nhánh.
- Sau khi chạy: verifier độc lập khớp 96/96; dựng lại mô hình cho đúng logits, sai khác 0; lớp khai triển của mọi run B_sel đúng bằng giá trị khởi tạo.

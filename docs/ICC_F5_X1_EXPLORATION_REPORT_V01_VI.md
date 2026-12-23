# ICC F5 — X1 Exploration Report V01: Binding bằng bộ nhớ Hebbian, không backprop

Ngày 2026-12-23 (ICT). Cấp độ: **exploration, chỉ DEV**, 2 seed. Không phải kết quả confirmatory, không ghi lineage. Thiết kế khóa tại [prereg X1](ICC_F5_X1_PREREG_V01_VI.md), commit `881b0d3`.

Bằng chứng: [x1_exploration_summary.json](../e1/results/x1_exploration_summary.json); run thô ở `diagnostics/ICC_F5_X1_EXPLORATION_V01/` (ngoài git).

## 1. Kết quả

78/78 lượt huấn luyện hoàn tất, 784 CPU-giây (0,22 / 1 CPU-giờ). Bảng ghi cấu hình có điểm tổng hợp cao nhất của mỗi nhánh, theo seed 1001 / 1002.

| Nhánh | ID | NEWID | LONGK K8 | Pair thấp nhất | Cấu hình đạt L1 |
|---|---|---|---|---:|---:|
| F: có framing | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / .999 | .999 | **6/6** |
| W_on: ghi mọi cặp liền kề, đọc khi token đến | .999 / .997 | .998 / .980 | .992 / .990 | .993 | **6/6** |
| W: như trên, đọc sau khi ghi hết | .961 / .958 | .864 / .891 | .920 / .916 | .876 | 0/6 |
| N_on: thêm điều kiện không cho vị trí truy vấn | .815 / .806 | .719 / .759 | .749 / .796 | .525 | 0/6 |
| N | .794 / .780 | .728 / .766 | .747 / .762 | .430 | 0/6 |
| F_untied | .699 / .699 | .708 / .727 | .658 / .670 | 0 | 0/3 |
| F_linear | .668 / .731 | .688 / .747 | .659 / .702 | 0 | 0/3 |
| F_nostore (baseline toán tử) | .680 / .694 | .709 / .715 | .675 / .675 | 0 | 0/3 |

| Dự đoán | Kết quả |
|---|---|
| X1-a: F đạt | Đúng |
| X1-b: N và N_on không đạt | Đúng |
| X1-c: ba đối chứng có ID < .90 | Đúng (cao nhất .753) |

## 2. Quan sát

- **X1-O1 — Binding L1 không cần backprop, softmax hay khóa được học.** Khóa ngẫu nhiên cố định, ghi Hebbian một lần và một lớp ra học bằng delta-rule là đủ trên DEV. Chỉ 201–401 trọng số được học, trên tổng khoảng 80 nghìn tham số cố định.
- **X1-O2 — Khớp tied là điều kiện quyết định.** Chỉ đổi embedding truy vấn sang một embedding độc lập thì kết quả rơi về baseline toán tử.
- **X1-O3 — Không cần biết đâu là bản ghi.** W_on ghi mọi cặp token liền kề mà vẫn đạt L1 ở cả 6 cấu hình. Phần framing "bản ghi nằm ở đâu" thay được bằng tính liền kề và thời điểm đọc.
- **X1-O4 — Thời điểm đọc quan trọng.** W khác W_on đúng một điểm: đọc sau khi ghi hết. Khi đó khối truy vấn đã ghi thêm cặp `ID_i → ID_j` lên cùng khóa, và NEWID giảm từ .975–.999 xuống .70–.89 (tính trên cả 6 cấu hình mỗi nhánh).
- **X1-O5 — Phần còn hở là vai trò của truy vấn.** N_on đúng .86–.93 ở ba toán tử, nhưng XOR chỉ .53–.55. Điều này gợi ý giá trị đã được truy xuất, còn lớp khai triển ngẫu nhiên quá nhỏ để tạo tương tác giữa hai giá trị trong đầu vào 8d. X1 chưa tách được nguyên nhân này khỏi việc thiếu framing.

## 3. Giới hạn

- Chỉ DEV, 2 seed, benchmark tổng hợp. Khoảng lr được chọn sau khi chạy thử trên luồng TRAIN (prereg §5).
- W_on vẫn được cho vị trí toán tử và hai truy vấn so với OUT. Ghi theo cặp liền kề cũng khớp sẵn với ngữ pháp `ID value`; bản ghi dài hơn hoặc có token xen giữa chưa được kiểm tra.
- F_linear trượt nên cần khai triển phi tuyến. Lớp này do người thiết kế cấp.
- X1 dùng bộ nhớ Hebbian tĩnh, không dùng lưới phản ứng–khuếch tán của PEI. Đầu ra học cần nhãn và phản hồi ngay. Vì vậy đây không phải bằng chứng cho giả thuyết nổi sinh của PEI.
- Không so một biến với C2-min hay C2-N: X1 khác chúng ở cả bộ nhớ, đầu ra và luật học.
- Fast weights và linear attention là cơ chế đã biết; X1 không tuyên bố tính mới.

## 4. Tự QA của Author (không phải nghiệm thu độc lập)

- Trước khi khóa: kết quả đọc trùng với bộ nhớ d×d ghi tuần tự từng cặp; cập nhật chỉ chạm lớp ra; mọi cấu hình ≤ 82.977 tham số.
- Sau khi chạy: verifier độc lập chấm lại khớp 78/78; dựng lại 78 mô hình từ seed và trọng số đã lưu cho ra đúng logits đã ghi, sai khác 0.

# ICC F5 — X2 Exploration Report V01: Tự tìm vai trò truy vấn bằng học Hebbian không giám sát

Ngày 2026-12-30 (ICT). Cấp độ: **exploration, chỉ DEV**, 2 seed. Không phải kết quả confirmatory, không ghi lineage. Thiết kế khóa tại [prereg X2](ICC_F5_X2_PREREG_V01_VI.md), commit `20687c1`.

Bằng chứng: [x2_exploration_summary.json](../e1/results/x2_exploration_summary.json); run thô ở `diagnostics/ICC_F5_X2_EXPLORATION_V01/` (ngoài git).

## 1. Kết quả

54 lượt huấn luyện và 6 nghiệm ridge hoàn tất, 2.198 CPU-giây (0,61 / 2,5 CPU-giờ). Bảng ghi cấu hình có điểm tổng hợp cao nhất của mỗi nhóm, seed 1001 / 1002.

| Nhánh | Tham số | ID | NEWID | LONGK K8 | XOR (tập ID) | Đạt L1 |
|---|---:|---|---|---|---|---:|
| **S d64 p8**: Hebbian không giám sát | 11.297 | 1.000 / .999 | .999 / 1.000 | .984 / .992 | .998 / .998 | **3/3 lr** |
| S d64 p16 | 18.593 | .995 / .999 | .997 / 1.000 | .979 / .978 | .994 / 1.000 | 2/3 |
| S d32 p8 | 7.649 | .997 / .997 | .993 / .991 | .962 / .965 | .996 / .993 | 3/3 |
| S d32 p16 | 12.897 | .986 / .986 | .988 / .987 | .942 / .937 | .983 / .974 | 0/3 |
| N m = 300 (N_on của X1) | 78.745 | .815 / .806 | .719 / .759 | .749 / .796 | .554 / .532 | 0/3 |
| N m = 1.200 | 310.945 | .952 / .950 | .880 / .870 | .895 / .864 | .892 / .913 | 0/3 |
| N m = 4.800 | 1.239.745 | .973 / .993 | .962 / .966 | .921 / .942 | .972 / .983 | 0/3 |
| N_ridge m = 4.800 | 1.239.745 | .989 / .994 | .670 / .884 | .932 / .947 | .981 / .989 | 0/1 |
| R: hướng ngẫu nhiên, không học | 18.593 | .716 / .701 | .730 / .698 | .708 / .678 | .528 / .519 | 0/3 |
| S_untied | 21.281 | .690 / .694 | .715 / .715 | .690 / .674 | .511 / .530 | 0/3 |

| Dự đoán | Kết quả |
|---|---|
| X2-a: tăng dung lượng tới m = 4.800 vẫn không đủ | Đúng |
| X2-b: S đạt | Đúng (8/12 cấu hình) |
| X2-c: R và S_untied không đạt | Đúng |

## 2. Quan sát

- **X2-O1 — N_on trượt vì đặc trưng ngẫu nhiên phải gánh cả phần nhiễu.** Tăng m từ 300 lên 4.800 kéo XOR từ khoảng .54 lên .98, nên dung lượng có vai trò thật. Nhưng ở mức gấp khoảng 12 lần giới hạn tham số, ID và LONGK K8 vẫn dưới ngưỡng. X2 không loại trừ khả năng m lớn hơn nữa sẽ đạt.
- **X2-O2 — Ở m = 300, nút thắt không phải tốc độ học của delta-rule.** Nghiệm đóng trên cùng đặc trưng cũng chỉ đạt ID .81.
- **X2-O3 — Học Hebbian không giám sát tự tìm ra vai trò.** Năm hướng đầu của S d64 p8 dồn khoảng 98% trọng số vào đúng ba nguồn cần dùng: giá trị đọc được từ truy vấn phải (.20), từ truy vấn trái (.20) và token toán tử (.58–.59). Token định danh thô nhận xấp xỉ 0. Tầng này không thấy nhãn hay sai số nào.
- **X2-O4 — Cần cả học Hebbian lẫn khớp tied.** Bỏ một trong hai thì kết quả rơi về gần baseline toán tử.
- **X2-O5 — Ít hướng tốt hơn nhiều hướng.** p = 8 đạt ở mọi lr; p = 16 đưa thêm nhiễu và chỉ đạt 2/6 cấu hình.

## 3. Ý nghĩa

Trên DEV, S đạt L1 mà không được cho vị trí bản ghi hay vai trò của truy vấn, với đầu vào có cùng prior cửa sổ như C2-N (2 token khi ghi, 4 token tại OUT). C2-N đã trượt trên TEST của E2. Hai mô hình khác nhau ở nhiều điểm nên đây không phải so sánh một biến.

## 4. Giới hạn

- Chỉ DEV, 2 seed. Thiết kế S và khoảng lr được chọn sau khi chạy thử trên luồng TRAIN (prereg §5).
- **Luật Hebbian ở đây giả định phần liên quan có phương sai tập trung.** Benchmark có 2 giá trị, 4 toán tử và 24 định danh, nên giả định đúng. Với giá trị nhiều mã hơn, hoặc nhiễu lặp lại đều đặn, nó có thể chọn sai hướng. X2 chưa thử trường hợp này.
- Vẫn còn hai prior được cho: cửa sổ 4 token tại OUT, và ghi theo cặp liền kề khớp với ngữ pháp `ID value`.
- Luật Sanger dùng thông tin từ các đơn vị đứng trước trong thứ tự, nên chỉ cục bộ một phần.
- Không tuyên bố tính mới: học Hebbian kiểu PCA là kết quả đã biết.

## 5. Tự QA của Author (không phải nghiệm thu độc lập)

- Trước khi khóa: đảo nhãn không làm đổi tầng Hebbian; cập nhật khớp công thức Sanger tính riêng từng thành phần; các phần cố định không đổi.
- Sau khi chạy: verifier độc lập chấm lại khớp 60/60; dựng lại mô hình cho đúng logits, sai khác 0; N m = 300 tái tạo đúng từng bit kết quả N_on của X1.

# ICC F5 — X2 Prereg V01: Vì sao N_on trượt, dung lượng lớp ra hay vai trò truy vấn

Ngày 2026-12-30 (ICT). Owner duyệt: "Mở X2". Cấp độ: **exploration, chỉ DEV**. Không chạm TEST, không ghi lineage. Commit trước khi đọc DEV cho bất kỳ cấu hình X2 nào.

## 1. Câu hỏi

Trong X1, N_on nhận 4 token cuối và 4 kết quả đọc bộ nhớ (đầu vào 8d) mà không được cho biết đâu là toán tử, đâu là truy vấn. Nó trượt L1, chủ yếu ở XOR. Hai cách giải thích:
1. **Dung lượng:** lớp khai triển ngẫu nhiên quá nhỏ.
2. **Vai trò:** cần một cơ chế tự tách phần liên quan khỏi phần nhiễu.

## 2. Nhánh (`e1/x2_roles.py`; mọi nhánh dùng đúng đầu vào của N_on)

| Nhánh | Khác gì N_on | Tham số |
|---|---|---|
| N | m ∈ {300, 1200, 4800}, d32 | 78.745 đến 1.239.745 |
| N_ridge | Cùng đặc trưng, giải lớp ra bằng công thức đóng trên 256.000 mẫu TRAIN | như N |
| S | Thêm tầng Hebbian **không giám sát** (luật Sanger) học p hướng của đầu vào, rồi khai triển p số đó (m = 400) và delta-rule | 7.649 – 18.593 |
| R | Như S nhưng giữ p hướng ngẫu nhiên ban đầu | 18.593 |
| S_untied | Như S, embedding truy vấn độc lập | 21.281 |

- N với m ≥ 1.200 và N_ridge vượt giới hạn 1e5 tham số của S0. Chúng chỉ để **chẩn đoán**, không phải ứng viên.
- Tầng Hebbian của S không nhận nhãn hay sai số. Không có backprop ở bất kỳ nhánh nào.
- S: d ∈ {32, 64}, p ∈ {8, 16}. R và S_untied: d64, p16. lr ∈ {3, 10, 30}.

## 3. Chạy

Seed 1001/1002, 10.000 bước × 128, cùng luồng TRAIN với E1, E2 và X1. 27 cấu hình × 2 seed + 6 nghiệm ridge. Trần 2,5 CPU-giờ. Không thêm cấu hình sau khi đọc DEV.

## 4. Phân xử

"Đạt" như X1: một cấu hình có cả 2 seed đạt mọi ngưỡng L1 và verifier khớp.

| Mã | Dự đoán |
|---|---|
| X2-a | Chỉ tăng dung lượng thì không đủ: không cấu hình N nào đạt, kể cả m = 4.800 |
| X2-b | S đạt |
| X2-c | R và S_untied không đạt |

Cách đọc N_ridge: nếu N_ridge đạt mà N cùng m không đạt, nút thắt là tốc độ học của delta-rule. Nếu cả hai không đạt, nút thắt là đặc trưng ngẫu nhiên trong đầu vào có nhiễu ở các cỡ đã thử.

## 5. Công bố trước

- Đã chạy thử trên luồng TRAIN, seed 9001. Train accuracy sau 2.000 bước: S .93–.997, R .57–.66, S_untied .60–.69. N chỉ chạy 400 bước, đạt .69–.74. Vì vậy các dự đoán không mù với phân phối TRAIN. Chưa có số đo DEV.
- Ý tưởng cho S đến từ phân tích thống kê đầu vào: giá trị chỉ có 2 mã và toán tử có 4 mã nên phương sai dồn vào ít hướng, còn định danh trải trên 24 mã. **Luật này dựa vào giả định "phần liên quan có phương sai tập trung", đúng với benchmark này nhưng không bảo đảm ở bài toán khác.**
- Cửa sổ 4 token tại OUT vẫn là prior được cho, giống C2-N. Ghi theo cặp liền kề vẫn khớp sẵn với ngữ pháp `ID value`.

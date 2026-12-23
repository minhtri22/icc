# ICC F5 — X1 Prereg V01: Binding bằng bộ nhớ Hebbian, khóa tied ngẫu nhiên, không backprop

Ngày 2026-12-23 (ICT). Owner duyệt: "Mở X1". Cấp độ: **exploration, chỉ DEV**. Không chạm TEST, không ghi lineage. Commit trước khi đọc bất kỳ tập DEV nào.

## 1. Câu hỏi

Cơ chế khớp tied của ICC (E2-K01) có hiện thực được bằng học cục bộ kiểu PEI không: ghi Hebbian một lần, khóa ngẫu nhiên cố định, đầu ra học bằng delta-rule?

## 2. Mô hình (`e1/x1_hebb.py`, NumPy, không autograd)

- **Bộ nhớ:** S = 0 đầu mỗi episode; mỗi lần ghi S += value·keyᵀ; đọc S·q. Key, value và query dùng chung một embedding ngẫu nhiên cố định.
- **Đầu ra:** h = ReLU(xR + b) với R, b ngẫu nhiên cố định; chỉ học trọng số lớp cuối bằng Δw = lr·err·h/|h|². Đây là delta-rule một lớp, tương đương gradient của riêng lớp đó. Không có tín hiệu lỗi nào đi xuyên lớp.
- **Tổng tham số ≤ 82.977**, trong đó học được 151–401.

| Nhánh | Ghi gì | Truy vấn |
|---|---|---|
| F | Chỉ K cặp bản ghi (có framing) | Vị trí được cho |
| W | Mọi cặp token liền kề trong chuỗi | Vị trí được cho; đọc sau khi ghi hết |
| W_on | Như W | Vị trí được cho; đọc ngay khi token đến |
| N | Như W | **Không cho**: đọc cả 4 token của cửa sổ tại OUT, cùng prior với C2-N |
| N_on | Như N | Như N, đọc ngay khi token đến |
| F_untied | Như F | Embedding truy vấn độc lập (đối chứng tied) |
| F_linear | Như F | Bỏ lớp khai triển phi tuyến |
| F_nostore | S = 0 | Baseline toán tử |

## 3. Chạy

- Seed 1001/1002, batch 128, 10.000 bước, cùng luồng TRAIN với E1/E2. lr ∈ {3, 10, 30}.
- Kích thước d/m: F, W, W_on ∈ {64/400, 128/200}; N, N_on ∈ {32/300, 64/150}; đối chứng 64/400.
- 39 cấu hình × 2 seed = 78 lượt huấn luyện. Trần 1 CPU-giờ. Không chạy lại, không thêm cấu hình sau khi đọc DEV.

## 4. Phân xử

"Đạt" = có một cấu hình mà **cả 2 seed** đạt mọi ngưỡng L1 của E1 (ID ≥ .99; NEWID, LONGK K6/K8 và mỗi pair kind ≥ .95), ID ở bước 0 < .90, và verifier độc lập khớp. Mỗi nhánh báo cáo cấu hình có điểm tổng hợp trung bình cao nhất.

| Mã | Dự đoán |
|---|---|
| X1-a | F đạt |
| X1-b | Không framing đầy đủ (N và N_on) thì không đạt |
| X1-c | F_untied, F_linear và F_nostore đều có ID < .90 |

W và W_on tách riêng phần "không biết ghi gì" khỏi phần "không biết truy vấn ở đâu". Báo cáo mô tả, không có dự đoán khóa trước.

## 5. Công bố trước

- **Đã chạy thử trên luồng TRAIN, seed 9001, 3.000 bước** để kiểm tra mã và chọn khoảng lr; chưa đọc DEV. Train accuracy khoảng: F 1.0; W_on .98–.998; W đến .965; N và N_on .72–.83; ba đối chứng .69. Vì vậy các dự đoán ở mục 4 không phải dự đoán mù với phân phối TRAIN. NEWID, LONGK và các cặp tối thiểu thì chưa đo.
- W_on và N_on được thêm sau khi thấy W học chậm trong lần chạy thử đó. Trước đó Author đã nói với Owner "không framing thì FAIL"; dự đoán này được giữ ở X1-b cho N và N_on.
- Vị trí tương đối của truy vấn trong W và W_on vẫn là framing một phần.
- Nếu N không đạt, nguyên nhân có thể là lớp khai triển ngẫu nhiên quá nhỏ cho đầu vào 8d, không nhất thiết do thiếu framing.
- F và W dùng đầu ra khác C2-min, nên X1 không phải so sánh một biến với C2-min.

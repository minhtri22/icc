# ICC F5 — X4 Prereg V01: Thay các luật ghép tay bằng một luật chung trên cùng kiến trúc

Ngày 2026-12-31 (ICT). Owner duyệt: "Đồng ý mở bước 1". Cấp độ: **exploration, chỉ DEV**. Không chạm TEST, không ghi lineage. Commit trước khi đọc DEV cho bất kỳ cấu hình X4 nào. X4 thay cho đề xuất luật ba yếu tố ở báo cáo X3 §6, vốn chưa được mở.

## 1. Câu hỏi

X3 làm vỡ mô hình S của X2. Chỗ yếu là **luật học do người chọn** hay là **kiến trúc**?

## 2. Thiết kế (`e1/x4_backprop.py`)

Giữ nguyên từ X3: bộ nhớ Hebbian, khóa tied ngẫu nhiên cố định, cách đọc khi token đến, đầu vào, kích thước, giá trị khởi tạo, luồng TRAIN, DEV. Chỉ thay luật học bằng backprop (Adam, một hàm loss).

| Nhánh | Backprop học | Cố định |
|---|---|---|
| B_sel | Các hướng chọn P, trung bình mu, lớp ra w | Lớp khai triển ngẫu nhiên, embedding |
| B_all | Thêm lớp khai triển | Embedding |

- Điều kiện: (c, r) = (1,0) làm đối chứng dương; (4,0), (8,0), (1,4), (1,6), (1,8) là các điều kiện mà S đã trượt.
- p = 8 ở mọi điều kiện, thêm p = 32 khi c > 1. lr ∈ {1e-3, 3e-3, 1e-2}. Seed 1001/1002, 10.000 bước × 128.
- 48 cấu hình × 2 seed. Trần 2 CPU-giờ. Không thêm cấu hình sau khi đọc DEV.

## 3. Phân xử

"Đạt" như X1–X3: một cấu hình có cả 2 seed đạt mọi ngưỡng L1 và verifier khớp.

| Mã | Dự đoán |
|---|---|
| X4-a | B_sel đạt ở cả 6 điều kiện |
| X4-b | B_all đạt ở cả 6 điều kiện |

**Cách đọc, đã nói với Owner trước khi chạy:**
- Đạt ở mọi điều kiện: kiến trúc đủ cho các điều kiện này, chỗ yếu là luật ghép tay. ICC nên dùng luật chung và ngừng thiết kế luật cục bộ.
- Có điều kiện không đạt: ở điều kiện đó, thay luật không đủ trong ngân sách đã thử; cần xem lại kiến trúc.

## 4. Công bố trước

- Đã chạy thử trên luồng TRAIN, seed 9001, 2.000 bước, tại (1,0), (4,0), (8,0), (1,8): train accuracy của mọi cấu hình .991–1.000. Vì vậy dự đoán không mù với phân phối TRAIN. Chưa có số đo DEV; định danh mới và chuỗi dài chưa được đo.
- So với S, lớp ra cũng đổi từ delta-rule sang Adam. X4 trả lời "luật hay kiến trúc", không tách riêng đóng góp của từng luật bị thay.
- Backprop là học có giám sát ở mọi lớp được học; đây không còn là học cục bộ kiểu PEI.

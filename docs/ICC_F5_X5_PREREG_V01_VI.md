# ICC F5 — X5 Prereg V01: Để luật chung học luôn phần ghi của bộ nhớ

Ngày 2026-12-31 (ICT). Owner duyệt: "Mở đợt tiếp", sau [báo cáo exploration L2](ICC_F5_L2_EXPLORATION_REPORT_V01_VI.md) §4. Cấp độ: **exploration, chỉ DEV**. Không chạm TEST, không ghi lineage. Commit trước khi đọc DEV của X5.

## 1. Câu hỏi

Ở L2, R trượt sát ngưỡng chỉ vì nhiễu đọc từ bộ nhớ Hebbian cố định: mọi cặp token liền kề đều được ghi. Nếu backprop học luôn phần ghi (ghi cặp nào, với khóa nào), R có đạt L2-H không? Phần nào là cần thiết?

## 2. Thiết kế (`e1/l2_models.py` lớp `RL`)

Giữ nguyên từ R của L2: embedding ngẫu nhiên cố định, GRU trên mọi token, đọc khi token đến, benchmark và tập DEV, ngưỡng, luồng TRAIN, seed, 10.000 bước, Adam, clip 1,0, track H.

Hai thành phần mới đều dùng chung cho mọi token, không có bảng riêng theo token:
- **Cổng ghi:** một MLP nhỏ (128 → 32 → 1, sigmoid) nhận hai embedding cố định của cặp (tok_t, tok_t+1) và cho độ mạnh ghi của cặp đó.
- **Phép chiếu khóa:** ma trận A (64 × 64, khởi tạo bằng ma trận đơn vị) dùng chung cho cả khóa và truy vấn (tied).

| Nhánh | Cổng ghi | Phép chiếu khóa | Lưới | Tham số (h32) |
|---|---|---|---|---|
| RL | có | có | h {32, 64} × lr {1e-3, 3e-3} | 26.530 |
| RG | có | không | h {32, 64}, lr 1e-3 | 22.434 |
| RK | không | có | h {32, 64}, lr 1e-3 | 22.369 |

- 8 cấu hình × seed 1001/1002 = 16 lượt huấn luyện.
- **Đối chiếu:** R_H của L2, cùng code, luồng TRAIN, seed và tập DEV; không chạy lại.
- Ở trạng thái đầu, RK trùng khít với R (đã kiểm tra).

## 3. Phân xử

"Đạt": một cấu hình có cả 2 seed qua mọi ngưỡng L2 của prereg L2 §4 và verifier khớp.

| Mã | Dự đoán |
|---|---|
| X5-a | Có cấu hình RL đạt |
| X5-b | Có cấu hình RG đạt, và không cấu hình RK nào đạt: phần cần là ghi có chọn lọc, không phải khóa |
| X5-c | Cổng học được tính chọn lọc. Ở cấu hình tốt nhất của RL và của RG, cả 2 seed, trên DEV id/d8/K5 và newid/d8/K5: độ mạnh ghi trung bình của cặp bản ghi (ID → giá trị) ≥ .9, và của các cặp trong phần truy vấn ≤ .1 |

"Cấu hình tốt nhất" là cấu hình có điểm tổng hợp trung bình 2 seed cao nhất (như L2).

**Cách đọc:**
- **X5-a đúng:** học phần ghi xử lý được nhiễu bộ nhớ. RL là ứng viên cho confirmation L2 (hợp đồng riêng, cần Owner duyệt) và cho L3.
- **X5-a sai nhưng X5-c đúng:** ghi không chọn lọc không phải nguồn lỗi duy nhất. Dùng phân tích hồi cứu thứ hai để tìm nguồn khác.
- **X5-b** trả lời câu hỏi A09: thành phần nào cần thiết.

## 4. Ngân sách

Trần 2 CPU-giờ; 6 tiến trình song song, mỗi tiến trình một luồng; trần 1.800 s mỗi lượt. Ước tính khoảng 1 CPU-giờ.

## 5. QA trước khóa (công bố)

- RK ở trạng thái đầu cho forward trùng khít R, với cùng khởi tạo GRU.
- RL, RG, RK đều nhân quả: đổi token sau một OUT không làm đổi logit tại OUT đó.
- Cả ba học thuộc được tập cố định (1.000).
- Chạy thử 1.500 bước trên luồng TRAIN, seed 9001, h32, lr 1e-3, chỉ D 1–3: độ chính xác trên episode mới 1.000 ở D 1–3 cho cả ba nhánh. Chưa đo D > 3, danh tính mới hay giá trị cổng.

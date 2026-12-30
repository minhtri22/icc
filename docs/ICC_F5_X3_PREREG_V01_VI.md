# ICC F5 — X3 Prereg V01: Thử phá giả định phương sai của tầng Hebbian

Ngày 2026-12-30 (ICT). Owner duyệt: "Mở X3". Cấp độ: **exploration, chỉ DEV**. Không chạm TEST, không ghi lineage. Commit trước khi đọc DEV cho bất kỳ cấu hình X3 nào.

## 1. Câu hỏi

X2-K01 dựa vào một tầng Hebbian chọn các hướng có phương sai lớn nhất. Khi phần cần dùng không còn có phương sai tập trung nhất, tầng này còn chọn đúng không?

## 2. Hai trục phá (`e1/x3_stress.py`)

Episode, nhãn và cách chia tập giữ nguyên như L1; chỉ đổi token bề mặt.

| Trục | Thay đổi | Mức |
|---|---|---|
| c: nhiều mã giá trị | Mỗi bit hiện ra bằng một trong c token thay thế nhau, chọn ngẫu nhiên | 1, 2, 4, 8 |
| r: nhiễu lặp lại | Thêm r token giữa truy vấn và OUT; mỗi token là một trong 2 ký hiệu riêng của vị trí đó, tung đồng xu độc lập. Cửa sổ được cho dài 4 + r | 0, 2, 4, 6, 8 |

Đổi một trục mỗi lần. Các cặp tối thiểu cũng rút lại token bề mặt độc lập ở hai vế, nên khó hơn L1 gốc.

**Phân tích số hướng cần giữ.** Phương sai mỗi hướng: giá trị ở c = 1 và mỗi token nhiễu khoảng .5; toán tử .25; giá trị có c mã khoảng .5/c. Số hướng phải giữ để đủ thông tin:
- trục r: 2 (giá trị) + r (nhiễu) + 3 (toán tử) = **5 + r**, vì nhiễu đứng trước toán tử;
- trục c: 2(2c − 1) + 3 = **4c + 1**, vì trục phân biệt bit không nổi bật hơn các hướng mã khác.

## 3. Nhánh

- **S:** đúng mô hình X2 (d64, m400), p ∈ {8, 16}, thêm p = 32 ở trục c.
- **O:** đối chứng biết vai trò. Đầu vào chỉ gồm ba phần cần dùng; mọi thứ khác giống S. O đạt mà S trượt thì lỗi nằm ở khâu chọn hướng.
- lr ∈ {10, 30}. Seed 1001/1002, 10.000 bước × 128. 72 cấu hình × 2 seed. Trần 3 CPU-giờ. Không thêm cấu hình sau khi đọc DEV.

**Độ giữ** = phần của hướng cần dùng nằm trong không gian p hướng đã học, tính riêng cho trục bit của mỗi truy vấn và cho toán tử. Đây là số đo trực tiếp của khâu chọn, không phụ thuộc lớp ra.

## 4. Phân xử

"Đạt" như X1 và X2: một cấu hình có cả 2 seed đạt mọi ngưỡng L1 và verifier khớp.

| Mã | Dự đoán |
|---|---|
| X3-a | c = 1, r = 0: S p8 đạt (đối chứng dương, lặp lại X2) |
| X3-b | r ≥ 6: S p8 không đạt và độ giữ toán tử < .2 ở mọi seed; O p8 đạt ở mọi r |
| X3-c | c ≥ 4: S p8 không đạt và độ giữ trục bit < .5 ở mọi seed |
| X3-d | Đủ hướng thì chọn lại đúng: S p16 ở mọi r, và S p32 ở c = 4, có mọi độ giữ ≥ .9 |

Nếu X3-b hoặc X3-c đúng, giả định phương sai là **điều kiện thật** của X2-K01, và phạm vi của nó phải ghi theo số hướng cần giữ. Việc S có đạt L1 khi tăng p hay không được báo cáo mô tả, không có dự đoán khóa trước.

## 5. Công bố trước

- Đã chạy thử trên luồng TRAIN, seed 9001, 2.000 bước, lr 30, tại c = 2, 4, 8 và r = 4, 8. Độ giữ đã thấy: r = 8 p8, toán tử .00; c = 4 p8, trục bit .22–.23; c = 4 p32, .97–.98. Train accuracy: c = 4 p32 .77; r = 8 p16 .88. Các ngưỡng ở mục 4 vì vậy không mù với TRAIN. Chưa có số đo DEV.
- X3 không thử cách sửa nào.

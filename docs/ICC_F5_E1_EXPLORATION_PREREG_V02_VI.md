# ICC F5 — E1 Exploration V02 — Prereg

Ngày 2026-12-19 (ICT). Owner duyệt V02 trong hội thoại ("Duyệt V02"), dựa trên [báo cáo V01](ICC_F5_E1_EXPLORATION_REPORT_V01_VI.md) §5. Parent `7cccdb9`.

Tầng **EXPLORATION, chỉ DEV**. TEST vẫn niêm phong, hash seed không đổi. Mọi điều khoản của [prereg V01](ICC_F5_E1_BINDING_SYMBOL_RANDOMIZATION_PREREG_V01_VI.md) giữ nguyên, trừ những điểm ghi dưới đây.

## 1. Lý do

- V01 không phân xử được liệu C0/C1 có học được binding hay không, vì loss còn ở plateau ≈0,48 tại bước 3000 (E1-O1).
- NEWID của C2 kẹt ở .90–.94 và không tăng theo bước (E1-O3).

Cả hai thay đổi chỉ dựa trên DEV.

## 2. V02-A — ngân sách bước cho baseline

- Cấu hình: C0 abs lr 1e-3, C0 abs lr 3e-3, C1 lr 3e-3. Các phần khác giữ như V01.
- 20.000 bước, batch 128, seed 1001 và 1002: 6 run. Đánh giá DEV ở mọi bước bội số của 2.000.
- Câu hỏi: baseline có thoát plateau không, và có đạt ID/NEWID/LONGK/cặp ở mức ngưỡng confirmation hay không?
- Chọn `abs` thay vì `nope` vì chi phí: ở V01, nope chậm hơn khoảng 1,8 lần mà điểm tương đương. Đây là giới hạn đã công bố.

## 3. V02-B — biến thể nhận diện danh tính cho C2

lr 1e-2, 3000 bước, seed 1001 và 1002, mỗi biến thể 2 run:

| ID | Biến thể | Giả thuyết |
|---|---|---|
| B1 | `freeze_id`: 32 hàng embedding danh tính (token 10–41) cố định ở giá trị khởi tạo (gradient các hàng này bằng 0); W_q tách riêng | Danh tính đã học và chưa thấy cùng phân phối, nên phép khớp học được áp dụng được cho danh tính mới. |
| B2 | `tied`: truy vấn dùng chính W_k (W_q = W_k, dùng chung cho hai vai trò) | Phép khớp đối xứng xác định dương ưu tiên tự khớp với mọi vector. |
| B3 | `freeze_id` + `tied` | Kết hợp B1 và B2. |

**Dự đoán có thể bác bỏ (H-E1-V02B):** ít nhất một biến thể đạt NEWID ≥ .99 trên cả 2 seed, trong khi ID, LONGK và năm loại cặp đều giữ ≥ .99. Nếu không biến thể nào đạt thì giả thuyết bị bác bỏ ở tầng exploration.

## 4. Ngân sách và an toàn

- Phần còn lại của ngân sách đợt: 8 − 1,232 = 6,768 CPU-giờ.
- Driver chỉ khởi chạy run mới khi: đã tiêu + (số run đang chạy + 1) × trần mỗi run ≤ phần còn lại.
- Trần mỗi run: 50 phút (V02-A), 30 phút (V02-B). Mỗi run 1 luồng, tối đa 4 run song song.
- Ước tính: V02-A khoảng 3 CPU-giờ, V02-B dưới 0,1 CPU-giờ.

## 5. Quy tắc chọn cho confirmation V02 (khóa trước kết quả)

- **C0 và C1:** chọn trong toàn bộ cấu hình V01 và V02-A theo điểm DEV tổng hợp trung bình 2 seed ở bước cuối; hòa thì chọn ít bước hơn, rồi ít tham số hơn. Số bước confirmation bằng số bước của cấu hình được chọn.
- **C2:** chọn trong bốn cấu hình C2 của V01 và B1–B3 theo cùng quy tắc.
- Ngưỡng confirmation giữ nguyên như V01 §6.

Ràng buộc đã biết: theo đo đạc, C0 ở FP64 tốn khoảng 0,067 s/bước. Nếu chọn cấu hình 20.000 bước cho cả C0 và C1, confirmation FP64 có thể vượt trần 2 CPU-giờ. Khi đó Author trình Owner chọn giữa tăng ngân sách và đổi precision; không tự thay đổi.

## 6. Tự QA bổ sung

- `freeze_id` giữ nguyên tuyệt đối 32 hàng embedding danh tính sau các bước Adam; các hàng không phải danh tính vẫn được cập nhật.
- `tied` không có tham số W_q riêng; số tham số khớp.
- Cấu hình mặc định của V01 không đổi về số tham số và đầu ra.
- Đường TEST vẫn bị chặn.

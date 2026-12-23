# ICC F5 — X1 Confirmation Contract V01

Ngày 2026-12-23 (ICT). Owner duyệt: "Mở confirmation" cho F và W_on trên một TEST mới. Căn cứ: [prereg X1](ICC_F5_X1_PREREG_V01_VI.md), [báo cáo exploration X1](ICC_F5_X1_EXPLORATION_REPORT_V01_VI.md). Hợp đồng được commit trước release; sau release không sửa.

## 1. Cấu hình khóa (`e1/confirm_x1.py`)

Lấy cấu hình có điểm tổng hợp DEV cao nhất của mỗi nhánh. Seed 113/227/349, batch 128, 10.000 bước.

| Nhánh | d / m | lr | Tham số cố định + học được |
|---|---|---:|---|
| F: chỉ ghi K cặp bản ghi | 128 / 200 | 10 | 82.376 + 201 |
| W_on: ghi mọi cặp token liền kề, đọc khi token đến | 128 / 200 | 30 | 82.376 + 201 |

Không chạy đối chứng trên TEST: Owner duyệt hai nhánh. Vì vậy các kết luận về F_untied, W, N và N_on vẫn ở mức exploration.

## 2. TEST

- Seed mới, SHA-256 `08b784dc…fe16` (`TEST_SEED_SHA256_BY_ROUND["X1"]`); seed nằm ngoài git tại `diagnostics/X1_TEST_CUSTODY/`.
- Truy vấn NEWID dùng định danh 28–31, chưa có trong TRAIN và DEV.
- 1 lần release, 0 retry. Mọi mô hình huấn luyện đủ 10.000 bước cố định; TEST không ảnh hưởng tới huấn luyện.

## 3. Phân xử

- Seed PASS khi đạt mọi ngưỡng L1: ID ≥ .99; NEWID, LONGK K6/K8 và mỗi pair kind ≥ .95; ID bước 0 < .90.
- Seed INVALID nếu verifier độc lập không khớp, nạp lại không tái tạo đúng logits, cấu hình khác bản khóa, hoặc hợp đồng pool sai.
- Gộp theo nhánh: INVALID > UNRESOLVED > FAIL_SCOPED > PASS_SCOPED.
- **H-X1a:** F PASS_SCOPED. **H-X1b:** W_on PASS_SCOPED.

## 4. Ngân sách

Mỗi seed một tiến trình, trần 600 s; tổng ≤ 0,5 CPU-giờ. Quá trần thì UNRESOLVED.

## 5. Công bố trước release

- Dry-run seed giả: 3/3 tiến trình bị chốt chặn TEST chặn, không tạo tệp TEST.
- Dry-run đường TEST dùng DEV thay chỗ, 300 bước, seed 113 và 227. Author đã thấy điểm DEV của hai seed này: F đạt ở cả hai; W_on đạt ở 113, trượt sát ở 227 (ID .989). Không đổi cấu hình hay số bước sau đó.
- Trọng số ra khởi tạo bằng 0, nên logits ở bước 0 hòa nhau và bị tính là sai (ID = 0). Điều kiện "ID bước 0 < .90" do đó luôn đạt và không cung cấp thêm thông tin.
- Vị trí toán tử và hai truy vấn so với OUT vẫn được cho ở cả hai nhánh.

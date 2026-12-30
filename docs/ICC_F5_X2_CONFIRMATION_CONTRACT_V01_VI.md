# ICC F5 — X2 Confirmation Contract V01

Ngày 2026-12-30 (ICT). Owner duyệt: "Mở confirmation" cho nhánh S trên một TEST mới. Căn cứ: [prereg X2](ICC_F5_X2_PREREG_V01_VI.md), [báo cáo exploration X2](ICC_F5_X2_EXPLORATION_REPORT_V01_VI.md). Hợp đồng được commit trước release; sau release không sửa.

## 1. Cấu hình khóa (`e1/confirm_x2.py`)

Một nhánh, cấu hình có điểm tổng hợp DEV cao nhất: **S, d64, p8, m400, lr 30**; 10.000 bước × 128; seed 113/227/349.

| Phần | Số tham số | Học bằng |
|---|---:|---|
| Embedding và lớp khai triển ngẫu nhiên | 6.288 | cố định |
| Tầng Hebbian (hướng và trung bình) | 4.608 | luật Sanger, không nhãn, không sai số |
| Lớp ra | 401 | delta-rule |
| **Tổng** | **11.297** | không backprop |

Không chạy đối chứng trên TEST, vì Owner duyệt riêng nhánh S. Kết luận về N, R và S_untied vẫn ở mức exploration.

## 2. TEST

- Seed mới, SHA-256 `0ae96ff6…1ba6` (`TEST_SEED_SHA256_BY_ROUND["X2"]`); seed nằm ngoài git tại `diagnostics/X2_TEST_CUSTODY/`.
- 1 lần release, 0 retry. TEST không ảnh hưởng tới huấn luyện hay số bước.

## 3. Phân xử

- Seed PASS khi đạt mọi ngưỡng L1: ID ≥ .99; NEWID, LONGK K6/K8 và mỗi pair kind ≥ .95; ID bước 0 < .90. Trọng số ra khởi tạo bằng 0 nên điều kiện cuối luôn đạt và không thêm thông tin.
- Seed INVALID nếu verifier độc lập không khớp, nạp lại không tái tạo đúng logits, cấu hình khác bản khóa, hoặc hợp đồng pool sai.
- Gộp: INVALID > UNRESOLVED > FAIL_SCOPED > PASS_SCOPED.
- **H-X2:** S PASS_SCOPED.
- Trọng số theo vị trí của 5 hướng Hebbian đầu được báo cáo mô tả, không có ngưỡng.

## 4. Ngân sách

Mỗi seed một tiến trình, trần 600 s; tổng ≤ 0,5 CPU-giờ. Quá trần thì UNRESOLVED.

## 5. Dry-run

- Seed giả: 3/3 tiến trình bị chốt chặn TEST chặn, không tạo tệp TEST.
- Đường TEST dùng DEV thay chỗ, seed 9001, 1.000 bước: các nhánh PASS, UNRESOLVED và INVALID đều chạy đúng. Ba seed confirmation chưa từng được chạy với mô hình này.

## 6. Prior vẫn được cho

- Cửa sổ 4 token tại OUT; ghi theo cặp liền kề, khớp với ngữ pháp `ID value`.
- Luật Hebbian giả định phần liên quan có phương sai tập trung, đúng với benchmark này.

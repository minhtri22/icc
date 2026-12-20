# ICC F5 — E2 Confirmation Contract V01

Ngày 2026-12-20 (ICT). Căn cứ:
- [prereg E2](ICC_F5_E2_PREREG_V01_VI.md) §4–§6 (commit `3906d19`);
- [báo cáo exploration E2](ICC_F5_E2_EXPLORATION_REPORT_V01_VI.md) §4, §7, §8.

Owner đã duyệt 1 lần release TEST cho E2 và trần confirmation 9 CPU-giờ (quyết định 2026-12-20). Hợp đồng này được commit trước release; sau release không sửa.

## 1. Cấu hình khóa

Chung cho mọi run: FP32, batch 128, Adam (0.9, 0.999, eps 1e-8), clip 1.0, 1 luồng BLAS, round "E2", TEST đánh giá ở bước 0 và bước cuối. Seed 113 / 227 / 349.

| Ứng viên | Cấu hình | Bước | Tham số | Trần/run |
|---|---|---:|---:|---:|
| C2-min | C2, tied, mlp head, lr 1e-2 | 3.000 | 3.075 | 300 s |
| C2-N | lr 1e-3 | 10.000 | 13.063 (11.719 trainable) | 700 s |
| C3 | frozen_emb = False, tied_qk = True, lr 1e-3 | 20.000 | 63.618 | 5.100 s |
| C0-fair | 4 lớp, d48, ff96, abs PE, lr đỉnh 1e-3, warmup 500 + cosine | 20.000 | 79.586 | 6.500 s |

Mã: `e1/confirm_e2.py` (`SELECTED`, `plan()`), chạy qua `e1/run.py`.

## 2. TEST

- TEST mới của E2: seed cam kết SHA-256 `66c29c85…fabd` (`e1/bench.py`, `TEST_SEED_SHA256_BY_ROUND["E2"]`).
- Seed nằm ngoài git tại `diagnostics/E2_TEST_CUSTODY/`.
- 1 lần release, 0 retry, không dùng lại thư mục output đã có.

## 3. Phân xử

- Ngưỡng L1 như E1 V02:
  - ID ≥ .99; NEWID ≥ .95;
  - LONGK K6 và K8 ≥ .95;
  - mỗi pair kind ≥ .95;
  - ID ở bước 0 < .90.
- Verifier độc lập (`e1/verify.py`) phải khớp, nếu không thì run INVALID.
- Gộp theo ứng viên: INVALID > UNRESOLVED > FAIL_SCOPED > PASS_SCOPED.
- H-E2a..c = ứng viên tương ứng PASS_SCOPED.
- H-E2d = NEWID của C0-fair < .95 ở ít nhất một seed.
  - Bác bỏ khi NEWID ≥ .95 ở cả 3 seed.
  - Thiếu seed thì UNRESOLVED.
  - Có run INVALID thì INVALID.

## 4. Ngân sách và thứ tự chạy

- Trần tổng 32.400 CPU-giây; 4 worker.
- Driver chỉ khởi chạy run khi `đã tiêu + đang giữ chỗ + trần run ≤ 32.400`. Run nào không khởi chạy được thì UNRESOLVED.
- Trần từng run ≈ 1,15 × wall lớn nhất đo trong exploration E2, kể cả lúc máy bận:
  - C0-fair 5.647 s;
  - C3 4.399 s;
  - C2-N 606 s;
  - C2-min 63 s.
- Chạy run dài trước. Đã mô phỏng lại logic giữ chỗ trong 3 kịch bản tốc độ:

| Kịch bản | Tổng CPU | Không khởi chạy |
|---|---:|---|
| Máy bận như lúc exploration | 8,93 giờ | không có |
| Tốc độ đợt bổ sung | 4,73 giờ | không có |
| Máy rảnh | 1,86 giờ | không có |

  Nếu chạy run ngắn trước, kịch bản máy bận sẽ không khởi chạy được một seed C0-fair.
- **Rủi ro còn lại (công bố):** nếu máy bận hơn lúc exploration, các run cuối có thể không được khởi chạy, gồm C2-N và C2-min (chạy sau cùng); khi đó chúng sẽ UNRESOLVED. Lúc khóa hợp đồng, tải CPU khoảng 10%.

## 5. Dry-run (đã làm trước release)

- **Seed giả, đúng trần và đúng driver:** 12/12 run dừng ở chốt chặn TEST ("seed does not match committed hash"), không có tệp dữ liệu TEST nào được tạo. Phân xử ra UNRESOLVED cho mọi ứng viên và giả thuyết.
- **Đường TEST với DEV thay chỗ, 30 bước:**
  - cả 4 cấu hình dựng đúng số tham số và ghi `test` ở bước 0 và bước cuối;
  - verifier khớp;
  - phân xử đi đúng các nhánh FAIL_SCOPED, UNRESOLVED và SUPPORTED.

## 6. Giới hạn

- Kết quả chỉ trong phạm vi L1 ở S0, 3 seed, FP32 và bộ cấu hình trên.
- Với C2-N, C3 và C0-fair, exploration đã cho thấy DEV kẹt ở baseline toán tử. Confirmation kiểm tra điều đó trên TEST mới, không tinh chỉnh thêm.
- Tự QA của Author không phải nghiệm thu độc lập.

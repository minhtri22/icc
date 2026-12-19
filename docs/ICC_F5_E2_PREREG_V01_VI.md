# ICC F5 — E2 Prereg V01: Binding không cần framing, tối giản ICC-Bind

Ngày 2026-12-19 (ICT). Owner duyệt [đề xuất E2](ICC_F5_E2_PROPOSAL_V01_VI.md) ("Duyệt E2"), gồm ngân sách exploration ≤ 6 CPU-giờ, confirmation ≤ 3 CPU-giờ FP32 và 1 TEST mới. Khóa trước mọi run E2.

Benchmark, objective, luồng TRAIN, DEV, verifier và ngưỡng L1 giữ nguyên như [prereg E1 V01](ICC_F5_E1_BINDING_SYMBOL_RANDOMIZATION_PREREG_V01_VI.md).

## 1. TEST mới

- Seed niêm phong mới, lưu ngoài git tại `diagnostics/E2_TEST_CUSTODY/test_seed.hex`.
- SHA-256 `66c29c85929a19efd362569b742f1f6c21edc306e00ed7515d085b2ed556fabd` được commit trong `e1/bench.py` (`TEST_SEED_SHA256_BY_ROUND["E2"]`).
- Pool danh tính TEST giữ 28–31; cỡ tập như E1. TEST E1 không dùng lại.
- Chốt chặn TEST từ chối mọi seed không khớp hash của đúng vòng.

## 2. Ứng viên (≤ 1e5 tham số)

| ID | Cấu hình | Tham số (trainable) |
|---|---|---:|
| C2 ablation | Ba thành phần {tied, freeze_id, routed head}; thêm biến thể khớp cosine (E1-O9) | 2.307–4.099 |
| C2-N | Embedding ngẫu nhiên cố định cho mọi token; cửa sổ nhân quả 2 token tạo bản ghi; cửa sổ 4 token tại OUT cho truy vấn và toán tử; khớp tied trên toàn chuỗi; head routing | 13.063 (11.719) |
| C3 | Transformer 2 lớp d64, abs PE, embedding ngẫu nhiên cố định, W_Q = W_K mọi head; Adam lr hằng như C0 của E1 | 63.618 (60.930) |
| C0-fair | Transformer 4 lớp, **d48, ff96**, 4 head, abs PE, warmup 500 bước + cosine decay về 0 | 79.586 |

**Sai lệch so với đề xuất (công bố):** đề xuất ghi C0-fair 4 lớp d64. Cấu hình đó có 138.882 tham số, vượt giới hạn ≤ 1e5 mà chính đề xuất đặt ra. Author giữ giới hạn tham số và dùng d48.

Giới hạn của C2-N: hai cửa sổ cục bộ (2 và 4) là prior vị trí tương đối tổng quát, khớp với độ dài bản ghi và khối truy vấn của ngữ pháp. Không vị trí nào được suy ra từ K, và attention phủ toàn chuỗi gồm BOS, SEP và các token truy vấn.

## 3. Exploration (chỉ DEV, seed 1001/1002, FP32, batch 128, Adam, clip 1.0)

| Phần | Run | Bước, lr |
|---|---|---|
| A ablation C2 | Mới: {tied, freeze, mlp}, {tied, mlp}, {freeze, mlp}, {mlp} (W_q tách riêng), {tied, freeze, routed, cosine}, {tied, routed, cosine}. Dùng lại từ E1 V02 (cùng seed): {tied, freeze, routed}, {tied, routed}, {freeze, routed}; từ V01: {routed} W_q tách riêng | 3000; 1e-2 |
| B C2-N | lr ∈ {1e-3, 3e-3, 1e-2} | 10.000 |
| C C3 | {frozen + tied}, {chỉ tied} | 20.000; 1e-3 |
| D C0-fair | một cấu hình | 20.000; 1e-3 đỉnh |

24 run mới. Trần mỗi run: A 600 s, B 1800 s, C 4500 s, D 6000 s. Driver chỉ khởi chạy run khi `đã tiêu + đang giữ chỗ + trần ≤ 6 CPU-giờ`. Ước tính khoảng 4,4 CPU-giờ.

**Tự QA trước khi chạy:**
- Mọi ứng viên mới học thuộc được tập cố định nhỏ.
- Embedding cố định không đổi sau các bước cập nhật.
- Tied thì không có W_k riêng.
- Cấu hình E1 tái tạo bitwise logits đã lưu.
- Chốt chặn TEST đúng theo vòng.

## 4. Quy tắc chọn cho confirmation (khóa trước kết quả)

- **C2-min:** trong tập con của {tied, freeze_id, routed} (không cosine), chọn phiên bản **ít thành phần nhất** mà cả 2 seed DEV đều đạt mọi ngưỡng L1. Hòa thì chọn điểm tổng hợp trung bình cao hơn, rồi ít tham số hơn. Nếu chỉ C2 đầy đủ đạt, C2-min = C2 đầy đủ và H-E2a không được ủng hộ ngay từ exploration (ghi rõ, vẫn confirm C2 đầy đủ).
- **C2-N, C3:** chọn cấu hình có điểm DEV tổng hợp trung bình 2 seed cao nhất; hòa thì chọn ít bước hơn, rồi ít tham số hơn.
- **C0-fair:** cấu hình duy nhất.

## 5. Confirmation

- 4 ứng viên × seed 113/227/349, FP32, TEST đánh giá ở bước 0 và bước cuối.
- Ngưỡng seed PASS và cách gộp theo ứng viên như E1 V02: INVALID > UNRESOLVED > FAIL_SCOPED > PASS_SCOPED. Verifier độc lập phải khớp.
- **Giả thuyết:**
  - H-E2a: C2-min (ít thành phần hơn C2 đầy đủ) PASS_SCOPED.
  - H-E2b: C2-N PASS_SCOPED.
  - H-E2c: C3 PASS_SCOPED.
  - H-E2d: NEWID của C0-fair < .95 ở ít nhất một seed. Bác bỏ khi NEWID ≥ .95 ở cả 3 seed. Thiếu seed thì UNRESOLVED.
- **Ngân sách ≤ 3 CPU-giờ.** Trần từng run và số worker được tính từ thời gian đo ở exploration, ghi vào hợp đồng confirmation trước release. Driver được dry-run với đúng trần (seed giả, không chạm dữ liệu TEST).
  - Nếu dự báo vượt 3 CPU-giờ: dừng và trình Owner, không tự đổi.
  - Trong trần: Owner đã duyệt 1 lần release TEST cho E2, nên Author release sau khi commit hợp đồng.
- 1 lần release, 0 retry.

## 6. Cách đọc kết quả

Như đề xuất §2. Kết quả E2 là claim mới; không sửa E1-K01..K03.

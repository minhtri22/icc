# ICC F5 — L2 Confirmation Contract V01 (RG và RL)

Ngày 2026-12-31 (ICT). Owner duyệt: "Mở confirmation". Căn cứ: [prereg L2](ICC_F5_L2_PREREG_V01_VI.md), [báo cáo exploration L2](ICC_F5_L2_EXPLORATION_REPORT_V01_VI.md), [prereg X5](ICC_F5_X5_PREREG_V01_VI.md), [báo cáo exploration X5](ICC_F5_X5_EXPLORATION_REPORT_V01_VI.md). Hợp đồng được commit trước khi release TEST; sau release không sửa.

## 1. Câu hỏi

Mô hình hồi quy có bộ nhớ Hebbian với cổng ghi được học có giải được chuỗi truy vấn phụ thuộc của L2 tới độ sâu 8 trên một TEST niêm phong mới không? Bài kiểm tra gồm danh tính mới, parity sâu, K dài, các cặp chống lối tắt và hồi quy L1.

## 2. Cấu hình khóa (`e1/confirm_l2.py`)

Mỗi ứng viên lấy cấu hình có điểm tổng hợp DEV trung bình 2 seed cao nhất, theo quy tắc của prereg L2 §5 và X5 §3 (`best` trong `e1/results/x5_exploration_summary.json`).

| Nhánh | Thành phần | h | lr | Điểm DEV | Lý do chọn |
|---|---|---|---|---|---|
| RG | Cổng ghi được học; khóa tied cố định | 64 | 1e-3 | .995 | Cấu hình tốt nhất của X5 |
| RL | Cổng ghi và phép chiếu khóa được học | 64 | 1e-3 | .972 (lr 3e-3: .971) | Dự đoán đã khóa X5-a |

- Track H, 10.000 bước × 128, Adam, clip 1,0, luồng TRAIN như L2. Seed 113 / 227 / 349.
- 2 nhánh × 3 seed = 6 mô hình.
- **Không chạy các nhánh khác trên TEST**: R, RK, W, R-O, C1, C0-fair. Phạm vi Owner duyệt là RG và RL, và thêm nhánh là ngoài hợp đồng. Vì vậy, kết luận "cổng ghi là phần sửa lỗi của R" vẫn chỉ là bằng chứng exploration trên DEV (X5-O1, X5-O4); confirmation chỉ phân xử việc RG và RL có đạt L2-H hay không.

## 3. TEST

- Seed mới, SHA-256 `a4310aa3…61fe` (`TEST_SEED_SHA256_BY_ROUND["L2"]` trong `e1/bench.py`). Seed nằm ngoài git, tại `diagnostics/L2_TEST_CUSTODY/`.
- Các tập L2 (`l2_bench.eval_sets("test", …)`, cỡ TEST) và các tập hồi quy L1 (`bench.eval_sets("test", …, "L2")`) đều rút từ seed niêm phong này. Danh tính mới lấy từ TEST_NEW_POOL (28–31), chưa từng dùng ở TRAIN hay DEV.
- 1 lần release, 0 retry. TEST không ảnh hưởng tới huấn luyện, số bước hay việc chọn cấu hình.

## 4. Phân xử

- **Seed PASS** khi đạt mọi ngưỡng của prereg L2 §4, chấm bằng verifier độc lập `e1/l2_verify.py`: id D1–3 ≥ .99 và D4–8 ≥ .95; newid và parity ≥ .95 ở mỗi D; ba loại cặp ≥ .95; longk K6 và K8 ≥ .95; mọi ngưỡng L1. Kết quả hòa tính là sai. Huấn luyện kết thúc không hữu hạn tính là FAIL.
- **Seed INVALID** khi có một trong các lỗi sau:
  - verifier không khớp với số đo đã báo;
  - nạp lại `final.pt` không tái tạo đúng từng bit logits;
  - token trong bản ghi thô khác các tập dựng lại từ seed niêm phong;
  - cấu hình khác bản khóa;
  - embedding cố định bị thay đổi;
  - hợp đồng pool danh tính sai.
- **Seed UNRESOLVED** khi lượt chạy quá trần hoặc lỗi tiến trình.
- Gộp theo nhánh: INVALID > UNRESOLVED > FAIL_SCOPED > PASS_SCOPED.
- **H-L2C-RG:** RG PASS_SCOPED. **H-L2C-RL:** RL PASS_SCOPED.
- Kỳ vọng trước release, theo DEV: cả hai đều SUPPORTED. Rủi ro lớn nhất là newid của RL (DEV D8 .963 / .989; RL h32 đã trượt newid).

## 5. Ngân sách

- Mỗi (nhánh, seed) chạy một tiến trình đơn luồng, trần 1.800 s; 6 tiến trình song song. Tổng tối đa 3 CPU-giờ.
- Ước tính khoảng 0,6 CPU-giờ: X5 h64 mất khoảng 280 CPU-s, cộng phần đánh giá trên tập TEST lớn gấp đôi.

## 6. Dry-run (trước khóa, không chạm TEST)

- **Đường TEST dùng DEV thay chỗ**, 400 bước, đủ 3 seed confirmation. Các trường hợp FAIL, INVALID (sửa một logit) và UNRESOLVED (giả lập quá trần) đều được phân xử đúng; pool, nạp lại, dữ liệu, cấu hình và embedding đều đạt. Các mô hình 400 bước này chỉ để thử đường chạy và đã bị bỏ đi.
- **Run X5 DEV đã huấn luyện đầy đủ, đổi tên vào khung phân xử:** các trường hợp PASS, FAIL (RL h32: newid) và INVALID (cấu hình lệch) đều đúng. Trên các run này, nạp lại `final.pt` tái tạo đúng từng bit logits.
- **Chốt chặn TEST:** với seed giả, `l2_run` và `confirm_l2 run` đều từ chối trước khi tạo tệp TEST nào.

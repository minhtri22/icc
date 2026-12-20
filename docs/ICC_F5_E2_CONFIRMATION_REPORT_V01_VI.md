# ICC F5 — E2 Confirmation Report V01

Ngày 2026-12-20 (ICT). Cấp độ: **scientific confirmation**, trong phạm vi L1 ở S0.

Căn cứ:
- [prereg E2](ICC_F5_E2_PREREG_V01_VI.md) (khóa tại `3906d19`);
- [báo cáo exploration](ICC_F5_E2_EXPLORATION_REPORT_V01_VI.md);
- [hợp đồng confirmation](ICC_F5_E2_CONFIRMATION_CONTRACT_V01_VI.md), khóa tại `33706cc44d3fdcb3f2119b67ed9a3c1f2221a57d` trước release TEST.

Bằng chứng:
- [ledger](../e1/results/e2_confirmation_ledger.json);
- [adjudication](../e1/results/e2_confirmation_adjudication.json);
- [tự QA](../e1/results/e2_confirmation_qa.json);
- run thô: `diagnostics/ICC_F5_E2_CONFIRMATION_V01/` (ngoài git).

## 1. Thực thi

- 1 lần release TEST E2, 0 retry. 12/12 run COMPLETED, không TIMEOUT, không run nào bị chặn vì ngân sách.
- Tiêu 9.438 / 32.400 CPU-giây (2,62 / 9 CPU-giờ); wall 46 phút. Máy nhẹ tải hơn lúc exploration.
- Mã đã khóa (`confirm_e2.py`, `run.py`, `models.py`, `bench.py`, `verify.py`) không đổi kể từ commit hợp đồng.

## 2. Kết quả TEST (3 seed 113/227/349, min–max)

| Ứng viên | ID | NEWID | LONGK K6 / K8 | Pair min | SWAP | Phán quyết |
|---|---|---|---|---|---|---|
| C2-min {tied, mlp} | 1.000 | .963–.988 (.988 / .975 / .963) | 1.000 / 1.000 | 1.000 | 1.000 | **PASS_SCOPED** (3/3) |
| C2-N | .777–.932 | .690–.836 | .72–.92 / .72–.92 | .325 (sel) | .33–.57 | **FAIL_SCOPED** (3/3) |
| C3 {chỉ tied} | .748–.755 | .747–.751 | .59–.71 / .68–.71 | .224 (sel) | 0 | **FAIL_SCOPED** (3/3) |
| C0-fair | .754–.755 | .746–.753 | .70–.71 / .66–.72 | .226 (sel) | 0 | **FAIL_SCOPED** (3/3) |

ID ở bước 0 nằm trong khoảng .37–.58 ở mọi run, dưới ngưỡng .90.

| Giả thuyết | Kết quả |
|---|---|
| H-E2a: C2-min, ít thành phần hơn C2 đầy đủ, PASS | **SUPPORTED** |
| H-E2b: C2-N PASS | **FAIL_SCOPED** (không được ủng hộ) |
| H-E2c: C3 PASS | **FAIL_SCOPED** (không được ủng hộ) |
| H-E2d: NEWID của C0-fair < .95 ở ít nhất một seed | **SUPPORTED** (cả 3 seed ≤ .753) |

## 3. Tự QA của Author (không phải nghiệm thu độc lập)

- **Verifier độc lập:** chấm lại từ token và logits thô, khớp 12/12.
- **Nạp lại checkpoint:** tính lại toàn bộ logits và token TEST cho 12 checkpoint, trùng bitwise với dữ liệu đã lưu.
- **Cấu hình:** run.json của cả 12 run trùng đúng `plan()` đã khóa.
- **Hợp đồng pool TEST:**
  - tập ID và pair chỉ dùng định danh 0–23;
  - truy vấn NEWID dùng 28–31, các bản ghi khác dùng 0–23;
  - đạt trên 33.400 episode.
- **Trùng dòng TEST–DEV (thông tin):** 24 / 33.400 dòng TEST trùng nguyên văn một dòng DEV, đều ở tập pair K3.
  - Đây là trùng ngẫu nhiên: DEV và TEST được rút độc lập từ cùng phân phối pool huấn luyện, như dòng TRAIN.
  - Prereg không cam kết tách rời DEV và TEST ở các tập này, và DEV không bao giờ đi vào huấn luyện.
  - Ảnh hưởng không đáng kể: tập NEWID không thể trùng vì pool khác nhau.
- **Accuracy TEST theo toán tử** (tập ID, K3–K5):

| Ứng viên | AND | XOR | op2 | op3 |
|---|---|---|---|---|
| C0-fair, C3 | .83–.84 | .66–.69 | .749 | .759 |
| C2-N s227 | .99 | .98 | 1.0 | .759 |
| C2-N s113 | .75 | .88 | .78 | .97 |
| C2-N s349 | .84 | .68 | .79 | .81 |
| C2-min | 1.0 | 1.0 | 1.0 | 1.0 |

  - Ở C0-fair và C3, op2 và op3 bằng đúng tỉ lệ lớp đa số. Chúng đoán hằng theo toán tử và chỉ nhỉnh hơn baseline ở AND/XOR.
  - C2-N học được binding cho một phần toán tử, khác nhau theo seed, nhưng không seed nào đủ cả bốn.

## 4. Tri thức rút ra

1. **Thành phần tối thiểu của ICC-Bind (khi framing được cung cấp) là khớp tied W_q = W_k.**
   - Bản 1 thành phần {tied, mlp head}, 3.075 tham số, đạt mọi ngưỡng L1 trên TEST mới ở 3/3 seed.
   - Đóng băng embedding định danh và head routing kiểu B306 không cần thiết cho L1.
   - Exploration cho thấy chúng tăng biên NEWID (C2 đầy đủ: .994/.980/.978; C2-min: .988/.975/.963). Seed 349 của C2-min có biên mỏng (.963 so với ngưỡng .95).
2. **Bỏ framing thì mất binding.** C2-N giữ tied matching nhưng phải tự tìm vị trí bản ghi và truy vấn bằng cửa sổ cục bộ trên toàn chuỗi; nó FAIL ở 3/3. Đây là khoảng cách chính còn mở: binding hiện vẫn dựa vào cấu trúc ngữ pháp được cung cấp.
3. **Đưa prior của ICC (tied QK, embedding cố định) vào Transformer chung không đủ.** C3 kẹt ở đúng mức baseline toán tử như C0.
4. **Thất bại của Transformer chung không đến từ lịch học hay độ sâu đã thử.** C0-fair (4 lớp, warmup + cosine, 20k bước, 79.586 tham số) có NEWID ≤ .753 ở mọi seed và kẹt cùng mức với C0 của E1. H-E2d được ủng hộ.

## 5. Giới hạn

- Phạm vi: L1 ở S0, benchmark tổng hợp (4 toán tử Boolean, K ≤ 8, 32 định danh), FP32, 3 seed, đúng các cấu hình và ngân sách bước trên.
- Các FAIL_SCOPED không phải claim chung về Transformer hay về C2-N. Chưa tách được nguyên nhân (tối ưu hóa hay quy nạp). Ngân sách bước 10k–20k là cố định.
- Với C2-N và C3, cấu hình được chọn trên chênh lệch điểm tổng hợp DEV rất nhỏ giữa các biến thể (exploration §8).
- Tự QA của Author không phải nghiệm thu độc lập.
- Kiến trúc vẫn ở L0 (chưa khóa). F5 vẫn OPEN; không có thực nghiệm mới nào được tự động mở.

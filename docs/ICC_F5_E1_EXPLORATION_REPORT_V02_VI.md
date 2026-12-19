# ICC F5 — E1 Exploration V02: Báo cáo đợt

Ngày 2026-12-19 (ICT). [Prereg V02](ICC_F5_E1_EXPLORATION_PREREG_V02_VI.md), mã khóa tại commit `9b3ab4b85ab9e556a2e97ed0904f4f75ee90976a` trước khi chạy.

**EXPLORATION, chỉ DEV. Không phải PASS/FAIL khoa học, không ghi vào lineage.** TEST vẫn niêm phong.

## 1. Thực thi và tự QA

- 12/12 run `COMPLETED`. Verifier độc lập chấm lại khớp 12/12.
- V02 tiêu 3,417 CPU-giờ; thời gian tường 59 phút.
- Kiểm tra kỹ thuật bổ sung tốn khoảng 0,19 CPU-giờ: C0 và C1 đều học thuộc 256 episode cố định (loss 0, độ chính xác 1.0). Vì vậy plateau của C0 không phải do lỗi hiện thực thô.
- Tổng ngân sách đợt E1 đã dùng ≈ 1,232 + 3,417 + 0,19 = **4,84 trên 8 CPU-giờ**.
- Tóm tắt: [summary V02](../e1/results/exploration_v02_summary.json), [ledger V02](../e1/results/exploration_v02_ledger.json). Raw evidence tại `diagnostics/ICC_F5_E1_EXPLORATION_V02/`.

## 2. V02-A — baseline 20.000 bước (DEV ở bước cuối, từng seed)

| Cấu hình | ID | NEWID | LONGK K6/K8 | Cặp (min) | Train loss cuối |
|---|---:|---:|---:|---:|---:|
| C0 abs lr 1e-3 (s1001 / s1002) | .750 / .762 | .760 / .760 | .75/.69 · .72/.66 | 0 (SWAP) | .479 / .481 |
| C0 abs lr 3e-3 | .753 / .756 | .756 / .758 | .74/.68 · .70/.62 | 0 (SWAP) | .486 / .486 |
| C1 lr 3e-3 | .993 / .992 | .789 / .794 | .98/.91 · .97/.92 | .984 / .977 | .026 / .025 |

- **E1-O6 — C0 vẫn kẹt.** Train loss ≈.48 từ bước 2.000 tới 20.000 (2,56 triệu episode), SWAP = 0 ở mọi run. Ở cỡ 2 lớp, d=64 và ngân sách này, Transformer không thoát plateau. Chưa tách được nguyên nhân là độ sâu/năng lực hay động học tối ưu hóa. Không suy rộng sang Transformer nói chung.
- **E1-O7 — C1 học được binding trên danh tính đã thấy nhưng không tổng quát hóa sang danh tính mới.** ID ≈.99, các cặp tối thiểu ≈.98, LONGK K8 ≈.91. NEWID dao động .79–.84 và giảm dần ở cuối (s1001: .836 ở bước 4.000 → .789 ở bước 20.000). Mẫu hình phù hợp với việc model gắn binding vào biểu diễn riêng của từng danh tính.

## 3. V02-B — biến thể nhận diện danh tính của C2 (bước 3000)

| Biến thể | Tham số | NEWID s1001 / s1002 | Các trục khác |
|---|---:|---:|---|
| V01 tốt nhất: W_q tách riêng | 3.331 | .935 / .910 | 1.000 |
| B1 freeze_id (W_q tách riêng) | 3.331 | .954 / .965 | 1.000 |
| B2 tied (W_q = W_k) | 2.307 | .960 / .977 | 1.000 |
| **B3 tied + freeze_id** | **2.307** | **.984 / .997** | **1.000** |

- **H-E1-V02B (NEWID ≥ .99 trên cả 2 seed): không đạt ở tầng exploration**; B3 chỉ đạt .984 ở seed 1001. Tuy vậy B3 vượt ngưỡng confirmation NEWID ≥ .95 trên cả hai seed, và mọi trục khác giữ 1.000.
- **E1-O8 — hai can thiệp cộng hưởng.** Mỗi can thiệp đơn lẻ (cùng phân phối cho danh tính, phép khớp đối xứng) đều cải thiện; kết hợp cải thiện nhiều nhất, với ít tham số hơn.
- **E1-O9 — phân tích còn dư (nhận định toán học, chưa kiểm chứng thực nghiệm).** Với điểm khớp `eᵀ W_kᵀ W_k e'` (bilinear nửa xác định dương), Cauchy–Schwarz chỉ cho `eᵢᵀA eⱼ ≤ √(eᵢᵀA eᵢ · eⱼᵀA eⱼ)`. Như vậy một bản ghi có chuẩn `‖W_k eⱼ‖` lớn vẫn có thể thắng phép tự khớp. Nếu chuẩn hóa (cosine dưới metric A), tự khớp là cực đại nghiêm ngặt trừ khi hai vector cùng phương. Đây là ứng viên cho một đợt sau, chưa chạy.

## 4. Lựa chọn cho confirmation V02 (quy tắc prereg V02 §5)

| Ứng viên | Cấu hình | Bước | Điểm DEV tổng hợp trung bình |
|---|---|---:|---:|
| C0 | nope, lr 1e-3 | 3.000 | .000 |
| C1 | lr 3e-3 | 20.000 | .791 |
| C2 | tied + freeze_id, lr 1e-2 | 3.000 | .9905 |

Dự báo từ DEV (không phải kết quả): C2 có khả năng đạt mọi ngưỡng; C0 và C1 có khả năng không đạt (H-E1c có thể được ủng hộ). Hợp đồng chạy: [Confirmation contract V02](ICC_F5_E1_CONFIRMATION_CONTRACT_V02_VI.md).

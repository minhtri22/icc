# ICC F5 — E1 Confirmation V02: Báo cáo phân xử (ĐÓNG)

Ngày 2026-12-19 (ICT). Theo [hợp đồng confirmation V02](ICC_F5_E1_CONFIRMATION_CONTRACT_V02_VI.md): khóa tại `f62e31c`, chế độ hoàn tất roster tại `4f6959b`.
- Owner release TEST với FP32, trần 2 CPU-giờ.
- Sau đó Owner duyệt hoàn tất 3 run chưa khởi chạy, trần bổ sung 0,6 CPU-giờ.
- TEST được release một lần; không retry, không đổi cấu hình.

## 1. Thực thi

- **Đợt chính:** 6/9 run COMPLETED; 3 run NOT_LAUNCHED_BUDGET (C0 s227, C0 s349, C2 s227). Tiêu 6.950 / 7.200 CPU-giây.
  - Nguyên nhân là Author ước tính sai: hợp đồng §3 ước tính FP32 khoảng 1,4 CPU-giờ và ghi tổng trần từng run là 7.200 s, trong khi tổng thật là 9.900 s. Khi chạy song song 4 run, C1 tốn khoảng 0,10 s/bước so với 0,058 khi đo đơn lẻ.
  - Đây là blocker ngân sách, không phải kết quả khoa học.
- **Hoàn tất roster:** 3/3 run COMPLETED, tiêu 658 / 2.160 CPU-giây. Ledger gốc giữ nguyên tại `ledger_initial.json`.
- **Tổng:** 2,11 CPU-giờ cho 9/9 run. RSS tối đa 347 MiB.
- Tóm tắt: [adjudication](../e1/results/confirmation_v02_adjudication.json), [ledger](../e1/results/confirmation_v02_ledger.json), [ledger gốc](../e1/results/confirmation_v02_ledger_initial.json). Raw evidence tại `diagnostics/ICC_F5_E1_CONFIRMATION_V02/`.

## 2. Kết quả TEST (verifier độc lập, ngưỡng V01)

| Seed | ID | NEWID | LONGK K6/K8 | Cặp min | Bước 0 ID | Seed |
|---|---:|---:|---:|---:|---:|---|
| C0 113 / 227 / 349 | .747 / .749 / .746 | .745 / .745 / .743 | ≈.73 / ≈.72 | .000 (SWAP) | .441 / .509 / .470 | FAIL × 3 (mọi ngưỡng) |
| C1 113 | .995 | .883 | .978 / .936 | .984 | .559 | FAIL (NEWID, K8) |
| C1 227 | .982 | .753 | .925 / .864 | .951 | .441 | FAIL (ID, NEWID, K6, K8) |
| C1 349 | .990 | .715 | .947 / .878 | .960 | .517 | FAIL (ID, NEWID, K6, K8) |
| **C2 113 / 227 / 349** | **1.000** | **.994 / .980 / .978** | **1.000 / 1.000** | **1.000** | .441 / .559 / .559 | **PASS × 3** |

Giá trị bước 0 bằng .441 hoặc .559 là độ chính xác của bộ dự đoán hằng (một lớp) trên tập ID; điều kiện acquisition (< .90) đạt ở mọi seed.

## 3. Phân xử

| Giả thuyết | Kết quả |
|---|---|
| H-E1a: C0 (Transformer 2 lớp, nope) L1 PASS | **FAIL_SCOPED**: 0/3 seed; SWAP = 0 ở mọi seed |
| H-E1b: C2 (ICC-Bind tied + freeze_id) L1 PASS | **PASS_SCOPED**: 3/3 seed |
| H-E1c: NEWID của C1 (GRU) < .95 ở mọi seed | **ỦNG HỘ**: .883 / .753 / .715; C1 FAIL_SCOPED |

## 4. Tự QA (Author, theo AGENTS.md 2026-12-14; không phải nghiệm thu độc lập)

- 9/9 run khớp verifier: oracle parse tên token và chấm lại từ raw logits, sai lệch ≤ 1e-12 so với số runner báo.
- Nạp lại `final.pt` của 3 run C2 tái tạo bitwise 100.200 dòng logits TEST đã lưu. Token tái sinh trùng khớp token đã lưu.
- Hợp đồng pool trên 33.400 episode TEST (38 tập):
  - NEWID truy vấn danh tính 28–31, các bản ghi khác thuộc 0–23;
  - các tập còn lại chỉ dùng 0–23;
  - pool held-out của DEV (24–27) không xuất hiện;
  - mọi danh tính truy vấn đều có trong bản ghi.
- Lần đầu, phép kiểm tra pool của Author đặt sai điều kiện (đòi mọi bản ghi NEWID thuộc 28–31). Sau khi đối chiếu prereg §2, đã sửa đúng điều kiện và kiểm tra lại.
- Ledger gốc được bảo toàn; các run đã hoàn tất không bị chạm hoặc chạy lại. Bước 0 và bước cuối là hai lần đánh giá TEST duy nhất mỗi run.

## 5. Phạm vi và giới hạn

- **Phạm vi:** S0/L1; benchmark tổng hợp hữu hạn (4 phép Boolean, K ≤ 8, 32 danh tính); FP32; một lần sinh TEST.
- **C2 dùng framing ngữ pháp đã biết** (vị trí bản ghi và truy vấn suy ra từ K). Kết quả chứng minh binding nội dung có địa chỉ chuyển sang danh tính mới và K dài hơn, nhưng không chứng minh model tự học cấu trúc chuỗi thô.
- **FAIL của C0 và C1** chỉ có hiệu lực ở đúng cấu hình và ngân sách đã chọn (C0: 2 lớp, d64, 3000 bước; C1: GRU 128, 20.000 bước). Không suy rộng sang Transformer hay RNN nói chung.
- Ở exploration, NEWID của C2 nhạy với seed (.984–.997 trên DEV; .978–.994 trên TEST). Phân tích chuẩn hóa phép khớp (E1-O9) chưa được kiểm chứng.

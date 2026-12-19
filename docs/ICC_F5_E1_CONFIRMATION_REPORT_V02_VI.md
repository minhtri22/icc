# ICC F5 — E1 Confirmation V02: Báo cáo (CHƯA ĐÓNG)

Ngày 2026-12-19 (ICT). Theo [hợp đồng confirmation V02](ICC_F5_E1_CONFIRMATION_CONTRACT_V02_VI.md), commit khóa `f62e31c`. Owner release TEST: FP32, trần 2 CPU-giờ. Đã release TEST một lần; không retry.

## 1. Thực thi

| Run | Trạng thái | Wall (s) |
|---|---|---:|
| C1 s113 / s227 / s349 | COMPLETED | 2077 / 2080 / 2079 |
| C0 s113 | COMPLETED | 510 |
| C2 s113 / s349 | COMPLETED | 139 / 66 |
| **C0 s227, C0 s349, C2 s227** | **NOT_LAUNCHED_BUDGET** | 0 |

- Đã tiêu 6.950 / 7.200 CPU-giây. RSS tối đa 345 MiB.
- 6/6 run hoàn tất khớp verifier độc lập (oracle chấm lại từ raw logits). TEST chỉ được đánh giá ở bước 0 và bước cuối.

**Blocker ngân sách (kỹ thuật, không phải kết quả khoa học), do Author ước tính sai:**
- Hợp đồng §3 ước tính FP32 tốn khoảng 1,4 CPU-giờ, và §3a ghi tổng trần từng run là 7.200 s. Tổng thật là 3×2100 + 3×900 + 3×300 = 9.900 s.
- Khi chạy song song 4 run, C1 tốn khoảng 0,10 s/bước (đo đơn lẻ: 0,058).
- Tổng nhu cầu thực khoảng 8.050 s, vượt trần 7.200 s. Driver xử lý đúng thiết kế: không khởi chạy run vượt trần, ghi NOT_LAUNCHED_BUDGET. Không run nào bị dừng giữa chừng hoặc chạy lặp lại.

## 2. Kết quả TEST (verifier độc lập)

| Seed | ID | NEWID | LONGK K6/K8 | Cặp min | Bước 0 ID | Seed |
|---|---:|---:|---:|---:|---:|---|
| C0 113 | .747 | .745 | .733/.719 | .000 (SWAP) | .441 | FAIL (mọi ngưỡng) |
| C1 113 | .995 | .883 | .978/.936 | .984 | .559 | FAIL (NEWID, K8) |
| C1 227 | .982 | .753 | .925/.864 | .951 | .441 | FAIL (ID, NEWID, K6, K8) |
| C1 349 | .990 | .715 | .947/.878 | .960 | .517 | FAIL (ID, NEWID, K6, K8) |
| C2 113 | 1.000 | .994 | 1.000/1.000 | 1.000 | .441 | PASS |
| C2 349 | 1.000 | .978 | 1.000/1.000 | 1.000 | .559 | PASS |

## 3. Phân xử theo hợp đồng

- **C1: FAIL_SCOPED** (3/3 seed hoàn tất, cả 3 FAIL). **H-E1c (NEWID C1 < .95 ở mọi seed): ỦNG HỘ** (.883/.753/.715).
- **C0: UNRESOLVED** vì thiếu 2 seed. Seed 113 hoàn tất và FAIL mọi ngưỡng, nên C0 không còn khả năng đạt PASS_SCOPED; nhãn vẫn giữ UNRESOLVED theo thứ tự ưu tiên của hợp đồng.
- **C2: UNRESOLVED** vì thiếu seed 227. Hai seed hoàn tất đều PASS mọi ngưỡng. H-E1b chưa phân xử được.

Chưa ghi lineage: đợi đóng confirmation để ghi một lần cho nhất quán.

## 4. Lựa chọn cho Owner

1. **Hoàn tất roster:** chạy đúng 3 run chưa khởi chạy (C0 s227, C0 s349, C2 s227), giữ nguyên cấu hình, seed và code đã khóa, ghi vào cùng root. Không run nào bị chạy lại, nên đây không phải retry. Cần thêm ngân sách khoảng 0,33 CPU-giờ thực tế (trần 0,6 CPU-giờ: C0 900 s, C2 300 s).
2. **Đóng như hiện tại:** C0 và C2 giữ UNRESOLVED; C1 FAIL_SCOPED, H-E1c được ủng hộ.

Author đề xuất phương án 1: roster đã khai báo trước, việc hoàn tất không phụ thuộc kết quả đã thấy, và chỉ ghi kết quả của các run đó.

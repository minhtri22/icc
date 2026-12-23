# ICC F5 — X1 Confirmation Report V01

Ngày 2026-12-23 (ICT). Cấp độ: **scientific confirmation**, phạm vi L1 ở S0. [Hợp đồng](ICC_F5_X1_CONFIRMATION_CONTRACT_V01_VI.md) khóa tại `1ccfdd1fdd49545e054996a30aebe0774646e1cd` trước release TEST.

Bằng chứng: [ledger](../e1/results/x1_confirmation_ledger.json), [adjudication](../e1/results/x1_confirmation_adjudication.json); run thô ở `diagnostics/ICC_F5_X1_CONFIRMATION_V01/` (ngoài git).

## 1. Kết quả TEST (seed 113 / 227 / 349)

| Nhánh | ID | NEWID | LONGK K6 | LONGK K8 | Pair thấp nhất | Phán quyết |
|---|---|---|---|---|---:|---|
| F | 1.000 / 1.000 / 1.000 | 1.000 / 1.000 / 1.000 | 1.000 / 1.000 / 1.000 | 1.000 / .997 / 1.000 | .9995 | **PASS_SCOPED** |
| W_on | 1.000 / .998 / 1.000 | .991 / .994 / .998 | 1.000 / .992 / .998 | .996 / .986 / .991 | .993 | **PASS_SCOPED** |

H-X1a và H-X1b đều được ủng hộ. 1 lần release, 0 retry, 6/6 mô hình hoàn tất, 1.049 / 1.800 giây.

## 2. Tự QA của Author (không phải nghiệm thu độc lập)

- Verifier độc lập chấm lại khớp 6/6.
- Dựng lại mô hình từ seed và trọng số đã lưu tái tạo đúng logits TEST 6/6.
- Cấu hình khớp bản khóa 6/6. Hợp đồng pool đạt trên 33.400 episode.

## 3. Tri thức

1. **Binding L1 không cần backprop, softmax hay khóa được học.** Khóa tied ngẫu nhiên cố định, ghi Hebbian một lần và một lớp ra học bằng delta-rule (201 trọng số) là đủ.
2. **Không cần cho biết đâu là bản ghi.** Ghi mọi cặp token liền kề và đọc ngay khi token đến vẫn đạt mọi ngưỡng.

## 4. Giới hạn

- Benchmark tổng hợp: 4 toán tử Boolean, K ≤ 8, 32 định danh, 3 seed.
- Vị trí toán tử và hai truy vấn so với OUT được cho sẵn. Khi bỏ điều đó (N, N_on), exploration không đạt.
- Ghi theo cặp liền kề khớp sẵn với ngữ pháp `ID value`. Bản ghi dài hơn hoặc có token xen giữa chưa được kiểm tra.
- Lớp khai triển phi tuyến ngẫu nhiên do người thiết kế cấp. Phần lớn tham số là cố định (82.376).
- Vai trò thiết yếu của khớp tied và của thời điểm đọc trong mô hình này mới có bằng chứng exploration; các đối chứng không chạy trên TEST.
- X1 không dùng lưới phản ứng–khuếch tán của PEI, và delta-rule cần nhãn cùng phản hồi ngay. Đây không phải bằng chứng cho giả thuyết nổi sinh của PEI.
- Không tuyên bố tính mới: fast weights và linear attention là cơ chế đã biết.
- Kiến trúc vẫn ở L0, F5 vẫn OPEN.

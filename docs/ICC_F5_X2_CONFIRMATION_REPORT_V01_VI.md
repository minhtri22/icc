# ICC F5 — X2 Confirmation Report V01

Ngày 2026-12-30 (ICT). Cấp độ: **scientific confirmation**, phạm vi L1 ở S0. [Hợp đồng](ICC_F5_X2_CONFIRMATION_CONTRACT_V01_VI.md) khóa tại `4376f0cb646bcf939486d29750e1c4d1a57cd5a9` trước release TEST.

Bằng chứng: [ledger](../e1/results/x2_confirmation_ledger.json), [adjudication](../e1/results/x2_confirmation_adjudication.json); run thô ở `diagnostics/ICC_F5_X2_CONFIRMATION_V01/` (ngoài git).

## 1. Kết quả TEST

| Seed | ID | NEWID | LONGK K6 | LONGK K8 | Pair thấp nhất | Phán quyết |
|---|---:|---:|---:|---:|---:|---|
| 113 | .9990 | .9998 | .999 | .990 | .997 | PASS |
| 227 | .9988 | .9998 | .997 | .985 | .998 | PASS |
| 349 | .9993 | .9998 | .998 | .993 | .999 | PASS |

**Nhánh S: PASS_SCOPED. H-X2 được ủng hộ.** 1 lần release, 0 retry, 490 / 1.800 giây.

Trọng số theo vị trí của 5 hướng Hebbian đầu (mô tả, không có ngưỡng):

| Seed | Đọc từ truy vấn phải | Đọc từ truy vấn trái | Token toán tử | Còn lại |
|---|---:|---:|---:|---:|
| 113 | .200 | .201 | .583 | .016 |
| 227 | .201 | .200 | .483 | .116 |
| 349 | .199 | .201 | .576 | .024 |

Ở seed 227, một phần trọng số nằm ở kết quả đọc của token OUT (.089), nhưng mô hình vẫn đạt mọi ngưỡng.

## 2. Tự QA của Author (không phải nghiệm thu độc lập)

Verifier độc lập chấm lại khớp 3/3; dựng lại mô hình cho đúng logits TEST 3/3; cấu hình khớp bản khóa 3/3; hợp đồng pool đạt trên 33.400 episode.

## 3. Tri thức

**Binding L1 đạt được bằng học cục bộ, không cần cho vị trí bản ghi hay vai trò truy vấn.** Ba phần cùng làm việc:
1. khóa tied ngẫu nhiên và bộ nhớ Hebbian để truy xuất;
2. tầng Hebbian không giám sát để tách phần liên quan khỏi phần nhiễu;
3. lớp ra 401 trọng số học bằng delta-rule.

Tổng cộng 11.297 tham số, không backprop.

## 4. Giới hạn

- Benchmark tổng hợp: 4 toán tử Boolean, 2 giá trị, K ≤ 8, 32 định danh, 3 seed.
- **Luật Hebbian dựa vào giả định phần liên quan có phương sai tập trung.** Chưa kiểm tra khi giá trị có nhiều mã, hoặc khi có nhiễu lặp lại đều đặn.
- Vẫn được cho: cửa sổ 4 token tại OUT; ghi theo cặp liền kề khớp với ngữ pháp `ID value`.
- Vai trò thiết yếu của tầng Hebbian và khớp tied mới có bằng chứng exploration trên DEV.
- Không so sánh một biến với C2-N, và không nói gì về lưới vật lý của PEI hay năng lực so với LLM.
- Các thành phần là cơ chế đã biết (fast weights, PCA kiểu Hebbian); không tuyên bố tính mới.
- Mới ở cấp L1 trong năm cấp L1–L5. Kiến trúc vẫn ở L0, F5 vẫn OPEN.

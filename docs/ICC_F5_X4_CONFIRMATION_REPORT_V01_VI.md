# ICC F5 — X4 Confirmation Report V01

Ngày 2026-12-31 (ICT). Cấp độ: **scientific confirmation**, phạm vi L1 ở S0 và 6 biến thể bề mặt. [Hợp đồng](ICC_F5_X4_CONFIRMATION_CONTRACT_V01_VI.md) khóa tại `ff64ddd8783e9a8250b44185a3a4553d06d5d899` trước release TEST.

Bằng chứng: [ledger](../e1/results/x4_confirmation_ledger.json), [adjudication](../e1/results/x4_confirmation_adjudication.json); run thô ở `diagnostics/ICC_F5_X4_CONFIRMATION_V01/` (ngoài git).

## 1. Kết quả TEST

36/36 mô hình hoàn tất, 1 lần release, 0 retry, 1.565 giây (0,43 CPU-giờ). Cả 12 cặp (nhánh, điều kiện) đều **PASS_SCOPED**, mỗi cặp 3/3 seed.

| Điều kiện | B_sel: ID thấp nhất | B_sel: NEWID thấp nhất | B_sel: LONGK K8 thấp nhất | B_all |
|---|---:|---:|---:|---|
| Gốc | .9998 | .9998 | .9955 | PASS 3/3 |
| 4 mã mỗi giá trị | .9998 | .9981 | .993 | PASS 3/3 |
| 8 mã mỗi giá trị | .9993 | .9981 | .9905 | PASS 3/3 |
| 4 token nhiễu | .9988 | .999 | .9845 | PASS 3/3 |
| 6 token nhiễu | .9993 | .9988 | .9865 | PASS 3/3 |
| 8 token nhiễu | .9998 | .9998 | .9875 | PASS 3/3 |

Trên toàn bộ 18 mô hình mỗi nhánh, giá trị thấp nhất:

| Nhánh | ID | NEWID | LONGK K6 | LONGK K8 | Pair |
|---|---:|---:|---:|---:|---:|
| B_sel | .9988 | .9981 | .9955 | .9845 | .9967 |
| B_all | .9983 | .9983 | .995 | .9815 | .9938 |

**H-X4a và H-X4b đều được ủng hộ.**

## 2. Tự QA của Author (không phải nghiệm thu độc lập)

- Verifier độc lập chấm lại trên token đã đổi về dạng gốc, khớp 36/36.
- Dựng lại mô hình tái tạo đúng logits TEST 36/36.
- Cấu hình khớp bản khóa 36/36; B_sel giữ nguyên lớp khai triển cố định ở cả 18 mô hình.
- Hợp đồng pool đạt ở cả 6 điều kiện.

## 3. Tri thức

**Trên kiến trúc S của X2, một luật học chung (backprop) đạt binding L1 ở mọi biến thể đã làm vỡ các luật ghép tay**: tới 8 mã mỗi giá trị và tới 8 token nhiễu lặp lại. Mô hình được cho cửa sổ token tại OUT nhưng không được cho vị trí bản ghi hay vai trò truy vấn. B_sel chỉ học phần chọn và lớp ra; bộ nhớ, khóa tied ngẫu nhiên và lớp khai triển đều cố định.

## 4. Giới hạn

- **Vế "luật ghép tay trượt" chỉ có bằng chứng exploration trên DEV** (X3): nhánh S không chạy trên TEST. Kết luận "chỗ yếu là luật, không phải kiến trúc" vì vậy chỉ được confirm một nửa.
- Benchmark L1 tổng hợp; mỗi lần phá một trục; 3 seed.
- Cửa sổ tại OUT và cách ghi theo cặp liền kề vẫn được cho sẵn.
- Học có giám sát ở mọi lớp được học, không phải học cục bộ kiểu PEI.
- Kiến trúc vẫn ở L0, F5 vẫn OPEN.

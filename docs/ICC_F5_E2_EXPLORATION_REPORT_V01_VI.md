# ICC F5 — E2 Exploration Report V01

Ngày 2026-12-19 (ICT). Cấp độ: **exploration** (chỉ DEV, seed 1001/1002). Đây không phải kết quả confirmatory. Thiết kế khóa tại [prereg E2](ICC_F5_E2_PREREG_V01_VI.md), commit `3906d19`.

Bằng chứng:
- Run thô: `diagnostics/ICC_F5_E2_EXPLORATION_V01/` (ngoài git).
- Tổng hợp: [e2_exploration_summary.json](../e1/results/e2_exploration_summary.json).
- Sổ ngân sách: [e2_exploration_ledger.json](../e1/results/e2_exploration_ledger.json).

## 1. Thực thi và ngân sách

- Đã tiêu 21.141 / 21.600 CPU-giây (5,87 / 6 CPU-giờ); 4 worker; wall khoảng 2 giờ.
- **11/24 run mới hoàn tất. 13 run `NOT_LAUNCHED_BUDGET`**: driver từ chối khởi chạy khi `đã tiêu + đang giữ chỗ + trần > 6 CPU-giờ`. Đúng quy tắc prereg §3; không có run nào bị cắt giữa chừng, không TIMEOUT, không lỗi.
- **Nguyên nhân là technical blocker, không phải kết quả khoa học.** Máy 8 lõi đang chạy song song khoảng 15 tiến trình Python của các dự án khác. Thời gian thực tế so với số đo một luồng khi máy rảnh:

| Phần | Bước | Đo khi rảnh (s/run) | Thực tế (s/run) | Hệ số |
|---|---:|---:|---:|---:|
| D C0-fair | 20.000 | ~1.360 | 5.629–5.647 | ~4,1× |
| C C3 | 20.000 | ~760 | 3.937–4.399 | ~5,5× |
| B C2-N | 10.000 | ~87 | 606 | ~7× |
| A C2 ablation | 3.000 | ~30–50 | 53–258 | ~2–5× |

- Lỗi kế hoạch của Author: driver chạy run dài trước. Khi run dài gần chạm trần từng run, phần ngân sách còn lại không đủ cho B và một phần A.

| Phần | Hoàn tất | Không khởi chạy |
|---|---|---|
| A | {tied,freeze,mlp} ×2, {tied,mlp} ×2, {freeze,mlp} ×2, {mlp} s1001 | {mlp} s1002; hai biến thể cosine ×2 |
| B | lr 1e-3 s1002 | 5 run còn lại |
| C | {frozen+tied} ×2 | {chỉ tied} ×2 |
| D | ×2 | — |

## 2. Kết quả DEV

Verifier độc lập chấm lại khớp ở mọi run (`all_verified = true`).

| Cấu hình | Tham số | NEWID theo seed | Tổng hợp | Đạt L1 cả 2 seed |
|---|---:|---|---:|---|
| C2 {tied, freeze, mlp} | 3.075 | .989 / .997 | .993 | có |
| C2 {tied, freeze, routed} (E1 V02) | 2.307 | .984 / .997 | .991 | có |
| C2 {tied, mlp} | 3.075 | .975 / .968 | .972 | có |
| C2 {tied, routed} (E1 V02) | 2.307 | .960 / .977 | .969 | có |
| C2 {freeze, routed} (E1 V02) | 3.331 | .954 / .965 | .959 | có |
| C2 {freeze, mlp} | 4.099 | .960 / .909 | .935 | không |
| C2 {routed} (E1 V01) | 3.331 | .935 / .910 | .922 | không |
| C2 {mlp} | 4.099 | .868 / — | — | không (s1001 trượt) |
| C2-N lr 1e-3 | 13.063 | — / .728 | 0 | không |
| C3 {frozen + tied} | 63.618 | .753 / .759 | 0 | không |
| C0-fair | 79.586 | .758 / .755 | 0 | không |

Ghi chú: mọi cấu hình C2 đều đạt ID, LONGK và mọi pair kind = 1.0. Chỉ NEWID phân biệt chúng.

## 3. Quan sát (exploration, chưa confirm)

- **E2-O1 — tied là thành phần quyết định của C2.** Mọi tập con có tied đều đạt L1 trên cả 2 seed. Trong các tập con không có tied, chỉ {freeze, routed} đạt, và sát ngưỡng (.954). Không có thành phần nào (.868) thì trượt. Thêm tied vào bất kỳ tập con nào đều tăng NEWID khoảng +.04 đến +.10.
- **E2-O2 — C3 (embedding cố định + W_Q = W_K trong Transformer thường) không đạt chế độ của C2.** C3 kẹt ở ID ≈ .75 và SWAP = 0, giống C0 của E1. Ít nhất ở 20k bước và lr 1e-3, chỉ ràng buộc tied/frozen là không đủ khi đặt vào kiến trúc chung.
- **E2-O3 — C0-fair (4 lớp, warmup + cosine) cũng kẹt ở cùng mức (NEWID .755/.758).** Đây là bằng chứng exploration cùng chiều với H-E2d: thất bại của C0 không đến từ lịch học hay độ sâu đã thử.
- **E2-O4 — mức kẹt ≈ .75 gần với baseline đoán theo toán tử, không phải binding một phần.** Tính lại từ logits DEV thô (tập ID, K3–K5):

| Run | AND | XOR | op2 | op3 |
|---|---:|---:|---:|---:|
| C0-fair | .84–.86 | .66 | .773 | .743 |
| C3 | .83–.84 | .66–.69 | .773 | .743 |
| C2-N | 1.0 | .61 | .773 | .743 |

  - op2 và op3 giống hệt nhau giữa các run, đúng bằng tỉ lệ lớp đa số. Nghĩa là các run này đoán hằng theo toán tử.
  - AND và XOR chỉ nhỉnh hơn baseline (.75 / .50).
  - Kết luận: các learner chung hầu như chưa học truy xuất giá trị theo định danh. QA trước chạy cho thấy chúng vẫn học thuộc được tập cố định, nên đây là vấn đề học/quy nạp, không phải dung lượng.
- **E2-O5 — C2-N chỉ có 1 run, chưa kết luận được.** Run duy nhất cũng ở chế độ baseline toán tử; chưa biết lr khác có thoát ra không.

## 4. Áp quy tắc chọn prereg §4

| Ứng viên | Chọn | Xác định được? |
|---|---|---|
| C2-min | {tied, mlp head}, 1 thành phần, 3.075 tham số | **Có.** Tập 0 thành phần đã trượt ở s1001, nên thiếu s1002 không đổi được kết quả. Trong các tập 1 thành phần, chỉ tied đạt. |
| C0-fair | cấu hình duy nhất | **Có.** |
| C3 | {frozen + tied} | **Không.** Biến thể {chỉ tied} chưa chạy. |
| C2-N | — | **Không.** Mới có 1/6 run; quy tắc cần trung bình 2 seed mỗi lr. |

H-E2a đã có ứng viên hợp lệ ít thành phần hơn C2 đầy đủ.

## 5. Dự báo ngân sách confirmation (prereg §5)

| Ứng viên | Bước | Theo thời gian đo trong exploration (s/run) | ×3 seed |
|---|---:|---:|---:|
| C0-fair | 20.000 | ~5.640 | ~16.900 |
| C3 | 20.000 | ~4.170 | ~12.500 |
| C2-N | 10.000 | ~600 | ~1.800 |
| C2-min | 3.000 | ~62 | ~190 |
| **Tổng** | | | **~31.400 s ≈ 8,7 CPU-giờ** |

- Dự báo này **vượt trần 3 CPU-giờ**.
- Nếu máy rảnh và dùng số đo một luồng, tổng khoảng 6.700 s ≈ 1,9 CPU-giờ. Nhưng prereg yêu cầu tính từ thời gian đo ở exploration.
- Theo prereg §5, **Author dừng và trình Owner**. Chưa khóa hợp đồng confirmation, chưa chạm TEST E2.

## 6. Giới hạn

- Mỗi cấu hình chỉ có 2 seed DEV, hoặc 1 với {mlp} và C2-N.
- Mọi quan sát ở mục 3 là exploration, không phải claim confirmatory, và không ghi vào lineage.
- Hai biến thể cosine (thông tin phụ, không thuộc quy tắc chọn C2-min) chưa chạy.
- Tự QA của Author (verifier chấm lại, tính lại theo toán tử từ logits thô) không phải nghiệm thu độc lập.

## 7. Quyết định Owner — 2026-12-20

Owner chọn phương án "Bổ sung 7 run + confirm đủ":

- **Exploration bổ sung:** chỉ 7 run mà quy tắc chọn §4 cần.
  - C3 {chỉ tied} s1001/s1002.
  - C2-N lr 1e-3 s1001; lr 3e-3 và lr 1e-2, mỗi lr cả 2 seed.
  - Trần thêm 3,5 CPU-giờ (12.600 s).
  - Cấu hình, seed và trần từng run giữ nguyên như prereg §3; ghi vào cùng thư mục với sổ riêng `ledger_supplement.json`.
  - Không chạy {mlp} s1002 và hai biến thể cosine.
- **Confirmation:** đủ 4 ứng viên × seed 113/227/349, FP32. Trần nâng từ 3 lên **9 CPU-giờ**. Các điều khoản khác của prereg §5 giữ nguyên.
- Không đổi ngưỡng, giả thuyết, quy tắc chọn hay số lần release TEST.

## 8. Kết quả exploration bổ sung (2026-12-20)

- 7/7 run hoàn tất. Tiêu 5.808 / 12.600 CPU-giây; wall 38 phút (máy đã nhẹ tải hơn).
- Tổng exploration E2: 26.949 CPU-giây ≈ 7,49 CPU-giờ, trên tổng trần đã duyệt 9,5 CPU-giờ.
- Verifier chấm lại khớp ở mọi run.

| Cấu hình | ID trung bình | NEWID theo seed | Tổng hợp |
|---|---:|---|---:|
| C2-N lr 1e-3 | .814 | .675 / .728 | .328 |
| C2-N lr 3e-3 | .719 | .735 / .738 | 0 |
| C2-N lr 1e-2 | .687 | .709 / .715 | 0 |
| C3 {chỉ tied} | .760 | .753 / .765 | .049 |
| C3 {frozen + tied} | .755 | .753 / .759 | 0 |

- **E2-O5 (cập nhật):** C2-N không đạt L1 ở lr nào. Mọi lr đều nằm quanh mức baseline toán tử. Run lr 1e-3 s1001 có ID .85 nên nhỉnh nhất, nhưng NEWID vẫn chỉ .675.
- **E2-O2 (cập nhật):** C3 cũng kẹt ở cả hai biến thể. Bỏ hay giữ frozen embedding không đổi kết quả.
- **Quy tắc chọn §4 giờ đã xác định đủ cho cả 4 ứng viên:**
  - C2-min = {tied, mlp};
  - C2-N = lr 1e-3;
  - C3 = {chỉ tied};
  - C0-fair = cấu hình duy nhất.
  - Với C2-N và C3, quy tắc chọn chênh nhau trên các điểm tổng hợp rất nhỏ. Kết quả chọn đúng theo quy tắc khóa trước, nhưng không phản ánh khác biệt thực chất giữa các biến thể.

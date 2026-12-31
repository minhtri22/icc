# ICC F5 — X3 Exploration Report V01: Giả định phương sai của tầng Hebbian vỡ ở đâu

Ngày 2026-12-30 (ICT). Cấp độ: **exploration, chỉ DEV**, 2 seed. Không phải kết quả confirmatory, không ghi lineage. Thiết kế khóa tại [prereg X3](ICC_F5_X3_PREREG_V01_VI.md), commit `6fc35cd`.

Bằng chứng: [x3_exploration_summary.json](../e1/results/x3_exploration_summary.json); run thô ở `diagnostics/ICC_F5_X3_EXPLORATION_V01/` (ngoài git). 144/144 lượt huấn luyện hoàn tất, 2.006 CPU-giây (0,56 / 3 CPU-giờ).

## 1. Phân xử

| Mã | Dự đoán | Kết quả |
|---|---|---|
| X3-a | S p8 đạt L1 trên benchmark gốc | **Đúng**, trùng số với X2 |
| X3-b | r ≥ 6: S p8 trượt vì mất toán tử (độ giữ < .2); O đạt ở mọi r | **Đúng**: độ giữ toán tử .00 |
| X3-c | c ≥ 4: S p8 trượt và độ giữ trục bit < .5 ở mọi seed | **Sai**: S p8 trượt như dự đoán, nhưng ở c = 4 một seed có độ giữ .73. Ngưỡng .5 lấy từ một seed TRAIN duy nhất |
| X3-d | Tăng p thì chọn lại đúng (độ giữ ≥ .9) | **Đúng** ở các điều kiện đã nêu |

X3-b đúng, nên theo prereg giả định phương sai là **điều kiện thật** của X2-K01.

## 2. Trục nhiễu lặp lại (ID, seed 1001 / 1002, lr 30)

| r | S p8 | Độ giữ toán tử, p8 | S p16 | Độ giữ toán tử, p16 | O p8 (biết vai trò) |
|---:|---|---|---|---|---|
| 0 | 1.000 / .999 **đạt** | .98 / .97 | .995 / .999 **đạt** | .98 / .97 | 1.000 / 1.000 **đạt** |
| 2 | 1.000 / .995 **đạt** | .97 / .96 | .992 / .984 | .97 / .96 | 1.000 / 1.000 **đạt** |
| 4 | .944 / .984 | .69 / .67 | .981 / .971 | .96 / .96 | 1.000 / 1.000 **đạt** |
| 6 | .525 / .579 | .00 / .00 | .966 / .951 | .93 / .95 | 1.000 / 1.000 **đạt** |
| 8 | .535 / .579 | .00 / .00 | .935 / .923 | .92 / .93 | 1.000 / 1.000 **đạt** |

## 3. Trục nhiều mã giá trị (ID, lr 30)

| c | S p8 | S p16 | S p32 | O p8 | O p16 | O p32 |
|---:|---|---|---|---|---|---|
| 1 | 1.000 / .999 **đạt** | .995 / .999 **đạt** | .990 / .969 | **đạt** | **đạt** | **đạt** |
| 2 | 1.000 / .990 **đạt** | .986 / .981 | .925 / .924 | .998 / .990 **đạt** | .998 / .997 **đạt** | .996 / .998 **đạt** |
| 4 | .853 / .747 | .918 / .903 | .860 / .783 | .819 / .730 | .971 / .938 | .978 / .966 |
| 8 | .665 / .654 | .709 / .701 | .748 / .720 | .696 / .679 | .759 / .767 | .831 / .800 |

## 4. Quan sát

- **X3-O1 — Ngưỡng vỡ khớp với phép đếm hướng.** Trục r cần 5 + r hướng. Với p = 8, S còn đạt ở r = 2 (cần 7), hụt một phần ở r = 4 (cần 9) và mất hẳn toán tử ở r = 6 (cần 11).
- **X3-O2 — Tăng p không cứu được S.** Với p = 16, thông tin cần dùng được giữ lại (≥ .92) nhưng nhiễu cũng được giữ theo. Từ r = 4 trở lên, không cấu hình S nào đạt L1. Tầng Hebbian này chọn theo độ lớn phương sai, không theo mức hữu ích cho nhiệm vụ.
- **X3-O3 — Trên trục r, nút thắt là khâu chọn.** O đạt ở mọi r với cùng lớp ra và p = 8.
- **X3-O4 — Từ c = 4 có thêm một nút thắt khác: lớp ra.** O p32 giữ đủ mọi hướng ở c = 4 (độ giữ 1.00) mà vẫn chỉ đạt ID .978 / .966. Khi giá trị có nhiều mã, lớp khai triển ngẫu nhiên 400 đơn vị không đủ, kể cả khi vai trò được cho sẵn. Vì vậy trục c không tách riêng được lỗi của tầng Hebbian.
  - **Đính chính 2026-12-31:** X4 cho thấy cách quy lỗi này sai. Cùng lớp khai triển 400 đơn vị vẫn đạt L1 ở c = 4 và c = 8 khi phần chọn và lớp ra học bằng backprop. Xem [báo cáo X4](ICC_F5_X4_EXPLORATION_REPORT_V01_VI.md), X4-O2.

## 5. Hệ quả cho X2-K01

Kết quả X2-K01 vẫn đúng trong phạm vi đã ghi, và phạm vi đó hẹp. Trên DEV, mô hình S chỉ chịu được tới r = 2 token nhiễu hoặc c = 2 mã mỗi giá trị trong các mức đã thử. "Tự tìm ra vai trò" ở X2 nghĩa là chọn các hướng có phương sai lớn, không phải nhận ra phần nào có ích.

## 6. Hướng sửa (chưa thử)

Khâu chọn cần tín hiệu về kết quả, không chỉ thống kê đầu vào. Luật Hebbian **ba yếu tố** (hoạt động trước × hoạt động sau × tín hiệu kết quả) là ứng viên tự nhiên: nó vẫn cục bộ, không backprop, và là luật học gốc của PEI. XOR là chỗ khó, vì từng giá trị riêng lẻ không tương quan với nhãn.

## 7. Giới hạn

- Chỉ DEV, 2 seed; mỗi lần chỉ phá một trục; chỉ thử lr 10 và 30, m = 400.
- Các cặp tối thiểu rút lại token bề mặt ở hai vế, nên khó hơn L1 gốc.
- Chưa tách được ảnh hưởng của kích thước m trên trục c.

## 8. Tự QA của Author (không phải nghiệm thu độc lập)

- Trước khi khóa: ở c = 1, r = 0, mô hình trùng từng bit với X2; phép biến đổi token giữ nguyên nhãn và đảo lại được; đầu vào của O đúng bằng ba phần tương ứng của S.
- Sau khi chạy: verifier độc lập khớp 144/144; dựng lại mô hình cho đúng logits (sai khác 0) và đúng độ giữ; 4 cấu hình trùng với X2 cho cùng số đo.

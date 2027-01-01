# ICC F5 — X6 Confirmation Report V01 (RG so với RA)

Ngày 2027-01-01 (ICT). Theo [hợp đồng confirmation X6](ICC_F5_X6_CONFIRMATION_CONTRACT_V01_VI.md), khóa tại `b6636d9` trước khi release TEST. Release 1 lần, 0 retry. Bằng chứng: `e1/results/x6_confirmation_adjudication.json`, `e1/results/x6_confirmation_ledger.json`. Dữ liệu thô nằm ngoài git, tại `diagnostics/ICC_F5_X6_CONFIRMATION_V01/`.

## 1. Kết luận

| Giả thuyết | Kết quả |
|---|---|
| H-X6C-RG: RG PASS_SCOPED trên L2-H | **SUPPORTED**, 3/3 seed |
| H-X6C-RA: RA (embedding cố định, lr 3e-3) FAIL_SCOPED | **SUPPORTED**, 3/3 seed trượt ở cả hai điểm đo |
| Luật dừng C | **Lợi thế được confirm. Bước sau: đề xuất L3** |

Lợi thế đã confirm **hẹp hơn nhiều so với trên DEV**. RA đạt mọi ngưỡng hợp thành (id, parity, cặp chống lối tắt, K dài), như trên DEV. Trên TEST, ở chuỗi L2 với danh tính mới, RA đạt ngưỡng ở 2/3 seed. Điểm trượt chung của cả 3 seed là hồi quy L1 với danh tính mới (L1/newid .86–.92, ngưỡng .95).

## 2. Số đo (verifier độc lập `e1/l2_verify.py`)

**RG**: điểm cuối, 10.000 bước.

| Seed | Composite | newid D1–8 (min) | L1/newid | id (min) | parity (min) | longk (min) |
|---|---|---|---|---|---|---|
| 113 | .9955 | .9988 | .9998 | 1.000 | .9983 | .9955 |
| 227 | .9960 | .9996 | 1.000 | .9996 | .9996 | .998 |
| 349 | .9938 | .9938 | 1.000 | .9996 | .9983 | .9955 |

**RA**: seed PASS nếu đạt ở một trong hai điểm đo.

| Seed | Điểm đo | Composite | newid D1–8 (min) | L1/newid | Ngưỡng trượt |
|---|---|---|---|---|---|
| 113 | 10k | .919 | .9688 | .919 | L1/newid |
| 113 | 20k | .917 | .9558 | .917 | L1/newid |
| 227 | 10k | .861 | .9663 | .861 | L1/newid |
| 227 | 20k | .856 | .9554 | .856 | L1/newid |
| 349 | 10k | .914 | .9479 | .914 | newid D5, L1/newid |
| 349 | 20k | .898 | .9367 | .898 | newid D2, D4–8, L1/newid |

- RA: mọi số đo không liên quan tới danh tính mới (id, parity, các loại cặp, longk và các hồi quy L1 khác) đều ≥ .998 ở mọi seed và điểm đo.
- RA ở mọi seed kém đi từ 10k tới 20k, giống DEV.
- L1/newid của RA giảm khi số bản ghi tăng. Ví dụ seed 227: K3 .920, K4 .862, K5 .786. RG ở mọi K đều ≥ .9993.

## 3. So với DEV

| | newid L2 của RA (min D1–8) | L1/newid của RA |
|---|---|---|
| DEV (pool danh tính mới của DEV, seed 1001/1002) | .85–.87 | trượt |
| TEST (pool 28–31, seed 113/227/349) | .937–.969 | .856–.919 |

Trên TEST, RA gần ngưỡng hơn rõ rệt ở chuỗi L2. Hai khác biệt là pool danh tính mới và seed huấn luyện. Thiết kế này không tách được nguyên nhân nào gây ra chênh lệch. Diễn giải hợp lý nhất: khả năng tổng quát danh tính mới của RA phụ thuộc vào việc các danh tính đó rơi vào đâu trong không gian embedding được chiếu, nên không ổn định. RG đạt ≥ .99 trên cả hai pool.

## 4. Tự QA

- **Verifier và dữ liệu (6/6 mô hình, 9/9 điểm đo):** verifier độc lập khớp số đo đã báo. Nạp lại checkpoint tái tạo đúng từng bit logits. Token thô khớp với các tập dựng lại từ seed niêm phong. Cấu hình và bước khớp bản khóa. Buffer cố định không đổi. Hợp đồng pool đạt.
- **Tính lại bằng đường riêng:** L1/newid của RA được tính trực tiếp từ token và logits thô bằng oracle của `bench`: .9171 / .8560 / .8981, khớp verifier. Kết luận "RA trượt" ở seed 113 và 227 dựa hoàn toàn vào ngưỡng này. Ngưỡng này đã khóa từ prereg L2 §4 và cách ngưỡng ít nhất .03.
- **Ngân sách:** 1,01 CPU-giờ. Tổng wall là 1,9 giờ, trong trần 4 giờ. Mỗi lượt RA mất khoảng 1.490 s, RG khoảng 785 s, cả hai đều dưới trần 2.400 s mỗi lượt.
- Đây là tự QA của Author, không phải nghiệm thu độc lập.

## 5. Giới hạn

- Chỉ có một baseline trên TEST, là baseline tốt nhất theo DEV. T và GLA trượt ngay cả TRAIN trong X6; bằng chứng về chúng chỉ là exploration trên DEV.
- Lợi thế hẹp: RA làm được mọi phép hợp thành và gần đạt danh tính mới ở chuỗi L2. Khoảng cách chắc chắn nhất là L1/newid khi K lớn.
- Chưa thử các biến thể baseline khác có thể thu hẹp khoảng cách, chẳng hạn khóa attention không qua phép chiếu được học, hoặc tăng đa dạng danh tính khi huấn luyện. Chúng nằm ngoài hợp đồng.
- S0, benchmark tổng hợp L2, track H, học có giám sát bằng backprop.

## 6. Tri thức

- **X6C-K01:** RG đạt L2-H trên một TEST niêm phong độc lập thứ hai, xác nhận lại L2-K01.
- **X6C-K02:** Baseline thông thường tốt nhất của X6 là GRU + attention, huấn luyện gấp đôi số bước và được chấm theo hai điểm đo. Baseline này trượt L2-H ở 3/3 seed. Điểm trượt là danh tính mới, chủ yếu ở hồi quy L1; mọi phép hợp thành đều đạt.
- Theo luật dừng C, bước sau là đề xuất L3. Đề xuất L3 là hợp đồng riêng, cần Owner duyệt. Nên nhắm vào chính điểm khác biệt còn lại: binding với danh tính mới ở quy mô lớn hơn (nhiều bản ghi hơn, pool danh tính lớn hơn), đồng thời giữ RA làm đối chứng.

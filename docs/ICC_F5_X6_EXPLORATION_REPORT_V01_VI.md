# ICC F5 — X6 Exploration Report V01: Baseline thông thường công bằng

Ngày 2027-01-01 (ICT). Cấp độ: **exploration, chỉ DEV**, 2 seed. Không phải kết quả confirmatory, không ghi lineage. Thiết kế khóa tại [prereg X6](ICC_F5_X6_PREREG_V01_VI.md), commit `f94abbb`.

- **Bằng chứng:** [x6_exploration_summary.json](../e1/results/x6_exploration_summary.json), [ledger](../e1/results/x6_exploration_ledger.json); run thô ở `diagnostics/ICC_F5_X6_EXPLORATION_V01/` (ngoài git).
- **Thực thi:** 18/18 lượt hoàn tất. 6,48 CPU-giờ; tổng wall 7,4 / 12 giờ. Verifier độc lập khớp ở cả hai điểm đo (10k và 20k) của cả 18 lượt.

## 1. Phân xử

| Mã | Dự đoán | Kết quả |
|---|---|---|
| X6-a | Không cấu hình T nào đạt | **Đúng** |
| X6-b | Không cấu hình GLA nào đạt | **Đúng** |
| X6-c | Có cấu hình RA đạt | **Sai**: RA chỉ trượt ở danh tính mới |

**Luật dừng: kết quả C.** Không cấu hình nào, ở giai đoạn 1 hay giai đoạn 2, đạt L2-H. Theo luật đã khóa, bước tiếp theo là confirm RG cùng baseline có điểm tổng hợp cao nhất (RA, embedding cố định, lr 3e-3) trên một TEST mới. Đây là hợp đồng riêng, cần Owner duyệt.

## 2. Kết quả ở 20k bước (seed 1001 / 1002)

| Cấu hình | id D8 | newid D4 | newid D8 | parity D8 | Cặp lật sớm | K8 | Điểm tổng hợp | Độ chính xác TRAIN |
|---|---|---|---|---|---|---|---|---|
| T, học, lr 3e-4 / 1e-3 | .68–.71 | .71–.75 | .71–.73 | .50 | .13–.18 | .72 | 0 | .745 |
| GLA, học, lr 1e-3 / 3e-3 | .70–.72 | .59–.72 | .57–.69 | .50 | .15–.16 | .71–.72 | 0 | .746 |
| RA, học, lr 1e-3 | 1.000 / 1.000 | .745 / .809 | .748 / .785 | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 | .745 | 1.000 |
| RA, học, lr 3e-3 | 1.000 / 1.000 | .728 / .900 | .708 / .872 | .994 / 1.000 | 1.000 / 1.000 | 1.000 | .783 | 1.000 |
| T, cố định, lr 3e-4 | .72 | .74 | .73 | .50 | .14–.17 | .72 | 0 | .747 |
| GLA, cố định, lr 1e-3 | .68–.73 | .74–.75 | .64–.74 | .50 | .15–.17 | .71–.72 | 0 | .746 |
| **RA, cố định, lr 3e-3** | 1.000 / 1.000 | .878 / .862 | .888 / .863 | 1.000 / 1.000 | 1.000 / .999 | 1.000 | **.833** | 1.000 |
| *RG h64 (X5, 10k bước, Adam)* | *1.000 / 1.000* | *.994 / 1.000* | *.996 / 1.000* | *1.000 / .999* | *1.000 / .998* | *.996* | *.995* | *1.000* |

Ở mốc 10k, không cấu hình nào đạt.

## 3. Quan sát

- **X6-O1 — T và GLA không học được ngay cả phân phối TRAIN.** Dù dùng RoPE, AdamW, warmup + cosine, 20k bước và gấp 2,5–3 lần tham số của RG, cả 8 lượt của hai họ đều dừng ở độ chính xác TRAIN khoảng .745. Đó là mức đoán theo toán tử, cùng mức kẹt của C0 ở E1/E2/L2. Embedding cố định không giúp gì. Như vậy, thất bại của Transformer ở các đợt trước không phải do bảng vị trí tuyệt đối.
- **X6-O2 — Phần hợp thành của L2 không riêng gì ICC.** RA, một GRU + attention chuẩn, đạt 1.000 ở id mọi độ sâu, parity D8, cả ba loại cặp và K dài. Hồi quy phi tuyến cộng truy xuất theo nội dung là đủ cho hợp thành độ sâu 8, với phân phối danh tính đã thấy.
- **X6-O3 — Khác biệt duy nhất còn lại là tổng quát hóa sang danh tính mới.** RA trượt newid ở mọi độ sâu, kể cả D1, và trượt cả newid của L1. Lỗi vì vậy nằm ở binding với danh tính chưa thấy, không nằm ở độ sâu.
  - Embedding cố định nâng newid D8 của RA từ .71–.87 lên .86–.89, vẫn dưới ngưỡng .95.
  - Ở RA lr 3e-3 seed 1002, điểm tổng hợp ở 10k là .927, xuống .869 ở 20k: train lâu hơn làm khớp quá vào danh tính TRAIN.
- **X6-O4 — Khớp với E1, E2 và X5.** Ở RA, khóa và truy vấn là các phép chiếu được học trên trạng thái GRU. Ở RG, khóa là embedding cố định được so khớp tied, không qua phép chiếu học được nào. Trong X5, thêm phép chiếu khóa được học (RL) làm giảm newid. Nhất quán qua bốn đợt: **so khớp theo nội dung bằng khóa tied cố định** là thành phần giúp tổng quát hóa sang danh tính mới.

## 4. Hệ quả cho câu hỏi "có nên dừng ICC"

- Theo luật đã khóa, ICC **chưa bị bác bỏ** ở S0: không baseline thông thường nào đạt L2-H trên DEV.
- Lợi thế hẹp hơn nhiều so với cách đọc "ICC đạt, thông thường trượt":
  - hợp thành và độ sâu không phải lợi thế, vì RA làm được;
  - lợi thế chỉ còn ở **binding với danh tính chưa thấy**, nhờ khóa tied cố định.
- Dự đoán của Author trong bản tổng kết trước ("nhiều khả năng baseline công bằng sẽ đạt") sai trên DEV.

## 5. Giới hạn

- Chỉ DEV, 2 seed; chưa confirm.
- **T và GLA không học được TRAIN,** nên chúng là đối chứng yếu cho câu hỏi binding. Có thể phản biện rằng giám sát ở mọi bước (track S), curriculum hay số bước lớn hơn nhiều sẽ giúp chúng. Công trình đã công bố về nhớ liên kết thường giám sát mọi truy vấn. X6 không kiểm tra những điều này; RA là đối chứng có thông tin nhất.
- RA chỉ là một dạng GRU + attention. Các dạng khác, như khóa tied hay attention trên embedding thô, chưa được thử. Thêm chúng lúc này là ngoài prereg.
- Baseline được gấp đôi số bước và dùng công thức khác RG (AdamW, lịch học). Sự khác biệt này nghiêng về phía baseline.

## 6. Tự QA của Author (không phải nghiệm thu độc lập)

- Verifier độc lập chấm lại 36 bộ bằng chứng (18 lượt × 2 điểm đo), khớp tất cả.
- Quy tắc chọn giai đoạn 2 chạy tự động trong campaign, khớp với bảng điểm giai đoạn 1.
- Số tham số được học khớp prereg §3. Mọi lượt kết thúc hữu hạn và COMPLETED.

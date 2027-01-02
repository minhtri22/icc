# ICC F5 — L3 Exploration Report V01: Binding danh tính mới khi tăng quy mô

Ngày 2027-01-02 (ICT). Theo [prereg L3](ICC_F5_L3_PREREG_V01_VI.md), khóa tại `ca3bfbd` trước khi chạy DEV. Cấp độ: **exploration, chỉ DEV**, không ghi lineage. Bằng chứng: `e1/results/l3_exploration_summary.json`, `e1/results/l3_exploration_ledger.json`. Dữ liệu thô nằm ngoài git, tại `diagnostics/ICC_F5_L3_EXPLORATION_V01/`.

## 1. Kết luận

**Kết quả A theo luật dừng: RA, baseline thông thường, đạt L3-H16.** RA còn đạt cả L3-H32 ở lr 1e-3. Theo luật đã khóa, bước tiếp theo là confirm RA trên một TEST mới. Nếu RA đạt PASS_SCOPED ở đó, **nhánh kiến trúc ICC dừng**. Confirmation là hợp đồng riêng, cần Owner duyệt.

| Nhánh | Đạt L3-H16 | Đạt L3-H32 | Composite16 trung bình 2 seed, theo lr (1e-3 / 3e-3) |
|---|---|---|---|
| RA (GRU + attention thông thường) | **Có**, cả 2 lr | Có, ở lr 1e-3 | .986 / .971 |
| RS (khóa tied cố định, đọc softmax) | Có, ở lr 3e-3 | Có, ở lr 3e-3 | .941 / .969 |
| RG (ICC: bộ nhớ Hebbian tuyến tính) | **Không** | Không | .938 / .943 |

| Dự đoán | Kết quả |
|---|---|
| L3-a: RA trượt L3-H16 | **Sai** |
| L3-b: RG trượt L3-H16 | Đúng |
| L3-c: RS đạt L3-H16 | Đúng |
| L3-d: không cấu hình nào đạt L3-H32 | Sai (RA lr 1e-3 và RS lr 3e-3 đều đạt) |

## 2. Hồ sơ theo K

Bảng dưới lấy lr đại diện của mỗi nhánh, điểm cuối, trung bình 2 seed. Mỗi ô là giá trị nhỏ nhất theo D.

| K | RA lr 1e-3 (id / newid / allnew) | RS lr 3e-3 | RG lr 3e-3 |
|---|---|---|---|
| 4 | 1.000 / .996 / .996 | .999 / .969 / .998 | .999 / .999 / 1.000 |
| 8 | 1.000 / .993 / .993 | 1.000 / .998 / 1.000 | .995 / .994 / .995 |
| 16 | 1.000 / .986 / .990 | 1.000 / .999 / 1.000 | **.943** / .960 / .970 |
| 32 | .999 / .964 / .970 | 1.000 / 1.000 / 1.000 | **.868 / .874 / .873** |

- **RG gãy ở K16 vì dung lượng, đúng như phép tính giải tích trong đề xuất.** RG trượt cả với danh tính TRAIN (id D4–D8 ở K16: .935–.958), nên đây không phải vấn đề danh tính mới mà là nhiễu chéo của bộ nhớ tuyến tính. Ở K32 còn .855–.907. Phép tính giải tích dự báo .85 ở K16 và .62 ở K32 cho D8, nên GRU có khử được một phần nhiễu, nhưng không đủ.
- **RS không giảm theo K:** 1.000 ở mọi ô K32. Điểm yếu duy nhất của nó là newid ở K4 (.969 với lr 3e-3; seed 1002 lr 1e-3 trượt newid D8 K4 ở .93). Điểm yếu này không đi theo K.
- **RA có giảm theo K nhưng chậm:** newid và allnew từ .996 ở K4 xuống .964–.970 ở K32, vẫn trên ngưỡng. RA ở điểm đo 10k yếu hơn điểm cuối (composite16 .965 so với .986 ở lr 1e-3), ngược với X6 khi RA kém đi lúc train lâu hơn.

## 3. Điều thay đổi so với X6

Ở X6 và confirmation X6, RA trượt danh tính mới ngay từ K3–K5. Ở L3, với cùng kiến trúc, cùng công thức huấn luyện và embedding cố định, RA binding danh tính mới tốt tới K32. L3 đổi ba thứ cùng lúc:

1. 192 danh tính TRAIN thay vì 24;
2. K huấn luyện 3–8 thay vì 3–5;
3. ma trận embedding mới 266 hàng, cùng phân phối.

Thiết kế không tách được nguyên nhân. Giải thích hợp lý nhất là (1): khi chỉ thấy 24 danh tính lúc huấn luyện, phép chiếu q/k được học của RA khớp quá sát với 24 vector đó; khi thấy 192 danh tính, nó buộc phải học một phép so khớp tổng quát. Nếu đúng như vậy, **lợi thế "binding danh tính mới" mà X6 đã confirm là hệ quả của chế độ dữ liệu ít danh tính, không phải của kiến trúc ICC.**

## 4. Tri thức rút ra (mức exploration, chưa confirm)

- **L3-O1:** một GRU + attention thông thường, với embedding cố định và 192 danh tính TRAIN, binding được danh tính chưa từng thấy tới K32 (gấp 4 lần K huấn luyện) và độ sâu 8.
- **L3-O2:** bộ nhớ Hebbian tuyến tính của RG với khóa ngẫu nhiên 64 chiều gãy ở K16 vì nhiễu chéo, kể cả với danh tính TRAIN. Đây là giới hạn dung lượng của chính thành phần bộ nhớ ICC.
- **L3-O3:** thay phép đọc tuyến tính bằng softmax trên chính các khóa cố định (RS) loại bỏ giới hạn đó, nhưng RS chỉ ngang RA ở đây, không vượt.
- **Hệ quả cho câu hỏi "có nên dừng ICC":** nếu confirmation giữ kết quả A, ICC không còn lợi thế kiến trúc nào đo được ở S0. Tri thức còn giá trị là các quan sát về cơ chế: khóa tied cố định, giới hạn dung lượng của bộ nhớ tuyến tính, và vai trò của độ đa dạng danh tính khi huấn luyện.

## 5. Tự QA

- 12/12 lượt COMPLETED, huấn luyện hữu hạn. Verifier độc lập khớp số đo đã báo ở cả 16 điểm đo (12 điểm cuối + 4 điểm 10k của RA).
- Kiểm tra ngẫu nhiên 4 điểm đo (RA lr 1e-3 s1001 ở điểm cuối và ở 10k, RG lr 3e-3 s1002, RS lr 3e-3 s1001): nạp lại checkpoint tái tạo đúng từng bit logits, token khớp tập DEV dựng lại, buffer cố định không đổi.
- Ô sát ngưỡng nhất của cấu hình đạt: RA lr 1e-3 s1001 có newid và allnew D8 K32 đúng .950, nằm trong L3-H32 chứ không thuộc L3-H16. Với L3-H16, RA có khoảng dư thoải mái: ô thấp nhất .9825 / .99.
- Ngân sách: 1,76 CPU-giờ; tổng wall 2,9 giờ, trong trần 4. Lượt RA mất khoảng 1.650 s, gấp khoảng 2,5 lần ước tính từ pilot, do phần đánh giá chuỗi dài và tranh chấp khi chạy song song. Vẫn dưới trần 3.600 s mỗi lượt. Không lượt nào NOT_LAUNCHED.
- Đây là tự QA của Author, không phải nghiệm thu độc lập.

## 6. Giới hạn

- Chỉ DEV, 2 seed, chưa confirm.
- Ba thay đổi so với X6 bị gộp (§3), nên nguyên nhân RA cải thiện chỉ là giả thuyết.
- RS chỉ được chạy ở exploration. Kết quả C (RS thay bộ nhớ tuyến tính) không phải kết cục của luật dừng, vì RA đã đạt.
- S0, benchmark tổng hợp, học có giám sát bằng backprop.

## 7. Bước tiếp theo theo luật dừng

Confirm RA trên một TEST niêm phong mới, với một hợp đồng riêng:
- cấu hình đại diện RA lr 1e-3, điểm đo 10k và 20k như X6;
- 3 seed 113 / 227 / 349;
- ≤ 3 CPU-giờ theo đề xuất.

Nếu RA đạt PASS_SCOPED: nhánh kiến trúc ICC dừng, và closeout F5 ghi tri thức ở §4. Nếu RA trượt: ghi lại, rồi quay về luật dừng với một đề xuất mới.

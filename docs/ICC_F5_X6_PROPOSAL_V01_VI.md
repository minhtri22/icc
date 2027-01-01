# ICC F5 — Đợt X6: Phép thử quyết định với baseline thông thường công bằng (ĐỀ XUẤT)

Ngày 2027-01-01 (ICT). Owner yêu cầu: "Viết đề xuất X6". Trạng thái: **đề xuất, chưa có quyền chạy**. Căn cứ: [báo cáo confirmation L2](ICC_F5_L2_CONFIRMATION_REPORT_V01_VI.md) (L2-K01, L2-K02) và [báo cáo exploration L2](ICC_F5_L2_EXPLORATION_REPORT_V01_VI.md).

## 1. Vì sao cần X6

ICC đã confirm RG đạt L2-H: GRU với bộ nhớ Hebbian, cổng ghi được học, embedding ngẫu nhiên cố định. Nhưng kết luận "ICC đạt, mô hình thông thường trượt" chưa có căn cứ, vì các baseline đã dùng đều yếu:

- **C0-fair (Transformer) có bảng vị trí tuyệt đối được học.** Chuỗi TRAIN dài tối đa 20 token (K5, D3), còn DEV/TEST dài tới 30 (K5, D8). Các vị trí 21–30 không bao giờ được train. Hơn nữa, nó kẹt ở khoảng .74 ngay trên TRAIN. Đó là lỗi tối ưu hoặc thiết lập, không phải giới hạn năng lực của Transformer.
- **C1 là GRU không có bộ nhớ kiểu attention.** Nó không phải đối thủ tương xứng với một mô hình có bộ nhớ.
- **Kiến trúc của RG rất gần một họ đã có:** fast weights / linear attention có cổng. Nếu baseline thông thường làm được điều tương tự, ICC không còn lý do xây kiến trúc riêng cho B-scale.

X6 trả lời một câu hỏi duy nhất: **khi baseline thông thường được dựng và chỉnh đúng cách, ICC còn lợi thế đo được ở L2 không?** Luật dừng được khóa trước khi chạy (§5).

## 2. Giữ nguyên từ L2

- Benchmark L2 track H, tập DEV `L2-DEV-V01`, toàn bộ ngưỡng L2-H (gồm hồi quy L1) và verifier `e1/l2_verify.py`.
- Luồng TRAIN giống hệt: D 1–3, K 3–5, danh tính TRAIN. Objective BCE tại OUT cuối. Seed DEV 1001/1002.
- Đối chiếu là RG h64 lr 1e-3, đã có trên DEV (.995) và TEST (L2-K01); không chạy lại.

## 3. Baseline (công thức thông thường)

Mọi baseline dùng cùng công thức huấn luyện chuẩn: embedding được học, mọi phép chiếu được học, AdamW (weight decay 0,01), warmup 1.000 bước rồi cosine về 0, clip 1,0, batch 128, **20.000 bước (gấp đôi RG)**. Số tham số gấp 2–3 lần RG (41.474 tham số được học). Cả hai điểm này đều nghiêng về phía baseline.

| Họ | Kiến trúc | Tham số | Vì sao chọn |
|---|---|---|---|
| **T** | Transformer decoder, pre-LN, RoPE, 4 lớp, d48, 4 head, ff 192 | ≈115.000 | Dòng chính hiện nay. RoPE mã hóa vị trí tương đối, nên không có vị trí nào chưa được train ở độ dài 21–30 |
| **GLA** | Gated linear attention, 2 lớp, d64, 4 head; cổng quên α và cổng ghi β phụ thuộc dữ liệu | ≈104.000 | Họ hàng thông thường gần nhất của bộ nhớ Hebbian có cổng, nhưng Q/K/V được học |
| **RA** | GRU(64) → attention softmax nhân quả trên các trạng thái GRU trước đó → GRU(64) | ≈77.000 | Bản thông thường của chính RG: cùng kiểu hồi quy phi tuyến, nhưng dùng attention chuẩn thay cho bộ nhớ khóa cố định và cổng ghi |

Số tham số đo từ bản mẫu dùng để bấm giờ; prereg sẽ tính lại chính xác.

**Hai giai đoạn:**

1. **Embedding được học** (dạng thông thường). T: lr {3e-4, 1e-3}; GLA và RA: lr {1e-3, 3e-3}. 3 họ × 2 lr × 2 seed = 12 lượt.
2. **Embedding ngẫu nhiên cố định**: dùng chính ma trận E của RG, cộng một phép chiếu tuyến tính dùng chung được học. Chạy ở lr tốt nhất của từng họ trong giai đoạn 1, chọn theo điểm tổng hợp trung bình cao nhất ở 20k bước; quy tắc chọn khóa từ bây giờ. 3 họ × 2 seed = 6 lượt. Giai đoạn này trả lời: nếu ICC có lợi thế, lợi thế đó có chỉ đến từ embedding cố định không (gợi ý từ E2)?

DEV được đo ở 10k bước (cùng số bước với RG) và ở 20k bước (mốc chính).

## 4. Dự đoán có thể bác bỏ

| Mã | Dự đoán | Căn cứ |
|---|---|---|
| X6-a | Không cấu hình T nào đạt L2-H; T trượt ở parity và/hoặc id khi D lớn | Transformer vốn khó ngoại suy độ dài cho các phép tính tuần tự kiểu parity |
| X6-b | Không cấu hình GLA nào đạt; GLA trượt parity ở D ≥ 5 | Hồi quy tuyến tính với cổng dương được biết là khó theo dõi parity |
| X6-c | Có cấu hình RA đạt L2-H | Không chắc (khoảng 50/50): RA có đúng hai thứ RG dùng, là hồi quy phi tuyến và truy xuất theo nội dung |

Nếu X6-c đúng, ưu thế của RG không nằm ở bộ nhớ Hebbian mà ở tổ hợp "GRU + truy xuất", vốn là thành phần thông thường.

## 5. Luật dừng (khóa trước khi chạy)

"Đạt": một cấu hình có cả 2 seed qua mọi ngưỡng L2-H ở 20k bước, và verifier khớp.

| Kết quả DEV | Ý nghĩa | Bước tiếp theo |
|---|---|---|
| **A.** Có cấu hình giai đoạn 1 đạt | Tương đương thông thường | Confirm baseline tốt nhất trên TEST mới, 3 seed. Nếu PASS_SCOPED: **dừng nhánh kiến trúc ICC**; closeout F5 khuyến nghị dùng họ thông thường |
| **B.** Không cấu hình giai đoạn 1 nào đạt, có cấu hình giai đoạn 2 đạt | Lợi thế chỉ là embedding ngẫu nhiên cố định, một mẹo ghép được vào kiến trúc thông thường | Confirm baseline đó trên TEST. Nếu PASS_SCOPED: **dừng nhánh kiến trúc ICC** và ghi tri thức về embedding cố định |
| **C.** Không cấu hình nào đạt | ICC có lợi thế ở S0 (mức exploration) | Confirm RG và baseline có điểm tổng hợp cao nhất cùng trên TEST mới. Nếu RG PASS_SCOPED và baseline FAIL_SCOPED: lợi thế được confirm, đề xuất L3 với baseline đó làm đối chứng thường trực |

- Đạt ở 20k nhưng chưa đạt ở 10k vẫn tính là tương đương. Khoảng cách hằng số (gấp 2 số bước, gấp 2–3 tham số) không đủ biện minh cho một kiến trúc riêng ở B-scale; nó chỉ được ghi mô tả.
- Không thêm cấu hình, số bước hay baseline sau khi đọc DEV, theo bất kỳ hướng nào.

## 6. Ngân sách

- **Exploration ≤ 12 CPU-giờ, chỉ DEV.** 18 lượt, 6 tiến trình đơn luồng chạy song song, trần 5.400 s mỗi lượt. Dừng khởi chạy lượt mới khi phần đã tiêu vượt trần trừ 1,5 giờ.
- **Ước tính từ đo tốc độ:** T ≈ .11 s/bước, GLA ≈ .07, RA ≈ .05 (RG ≈ .03). Tổng khoảng 8 CPU-giờ khi chạy đơn lẻ, khoảng 10–11 giờ khi chạy song song.
- **Đính chính:** trong bản tổng kết trước, mình ước tính phép thử này tốn 2–3 CPU-giờ. Con số đó quá thấp, vì baseline công bằng cần gấp đôi số bước và mỗi bước đắt hơn 2–4 lần. Nếu cần tiết kiệm, có thể bỏ giai đoạn 2 (bớt khoảng 3 CPU-giờ), nhưng khi đó không phân biệt được kết quả B với C.
- **Confirmation ≤ 4 CPU-giờ:** hợp đồng riêng, TEST mới, cần Owner duyệt sau exploration.

## 7. QA trước khóa (làm trong prereg, không chạm DEV)

- Kiểm tra nhân quả cho cả ba họ: đổi token sau một vị trí không được làm đổi logit tại vị trí đó. Riêng hàng attention đầu tiên của RA phải không nhìn được token tương lai; ở bản mẫu bấm giờ, lỗi này có và sẽ được sửa.
- Cả ba học thuộc được một tập cố định.
- Chạy thử 1.500 bước chỉ trên luồng TRAIN, D 1–3.
- Chạy smoke verifier trên tập QA riêng.
- Tính tham số chính xác.

## 8. Ngoài phạm vi và giới hạn đã biết

- **Không chạy DeltaNet hay Mamba.** Vòng lặp tuần tự của chúng chậm trên CPU; GLA đại diện cho nhóm hồi quy tuyến tính có cổng.
- **Không dùng curriculum, không chạy track S.** Mọi mô hình dùng chung một luồng TRAIN. Nếu mọi baseline trượt, vẫn có thể phản biện rằng curriculum sẽ giúp chúng; kết luận C vì vậy chỉ có phạm vi trong công thức này.
- Không mở F6, không khóa kiến trúc, không làm hạ tầng. Kết quả X6 không sửa L2-K01 hay L2-K02.

## 9. Owner cần quyết

1. Duyệt ba họ baseline, hai giai đoạn và ba dự đoán.
2. Duyệt luật dừng ở §5, gồm cam kết dừng nhánh kiến trúc ICC khi gặp kết quả A hoặc B được confirm.
3. Ngân sách: exploration ≤ 12 CPU-giờ trên DEV; confirmation ≤ 4 CPU-giờ, quyết riêng sau.

# ICC F5 — Đợt L3: Binding danh tính mới khi tăng quy mô (ĐỀ XUẤT)

Ngày 2027-01-02 (ICT). Owner yêu cầu: "Viết đề xuất L3". Trạng thái: **đề xuất, chưa có quyền chạy**. Căn cứ: [báo cáo confirmation X6](ICC_F5_X6_CONFIRMATION_REPORT_V01_VI.md) (X6C-K01, X6C-K02), luật dừng C của [prereg X6](ICC_F5_X6_PREREG_V01_VI.md).

## 1. Vì sao cần L3

X6 confirm rằng RG đạt L2-H còn RA (GRU + attention, baseline thông thường tốt nhất) trượt. Nhưng lợi thế rất hẹp:

- RA làm được mọi phép hợp thành. Nó chỉ trượt ở danh tính chưa từng thấy, và trượt nặng hơn khi số bản ghi K tăng (L1/newid của RA ở seed 227: .92 ở K3, .79 ở K5).
- Trên DEV và TEST, RA cho kết quả rất khác nhau (newid .85–.87 so với .94–.97). Pool danh tính mới chỉ có 4 danh tính, quá nhỏ để ước lượng ổn định.
- L2 chỉ thử tới K8. Nếu lợi thế này là thật và có ý nghĩa cho B-scale, nó phải giữ được khi bộ nhớ phải chứa nhiều bản ghi hơn và khi danh tính mới đa dạng hơn.

L3 trả lời: **khi số bản ghi và số danh tính tăng, lợi thế binding danh tính mới của ICC rộng ra, giữ nguyên hay biến mất? Và nó đến từ thành phần nào?**

## 2. Một rủi ro đã tính trước cho chính RG

Bộ nhớ của RG cộng tuyến tính các cặp (khóa, giá trị). Khóa là embedding ngẫu nhiên cố định 64 chiều, không trực giao: độ tương đồng giữa hai khóa khác nhau có độ lệch chuẩn khoảng .125. Khi đọc, mỗi bản ghi khác cộng thêm nhiễu chéo, nên nhiễu tăng theo √(K−1).

Mô phỏng giải tích của riêng phép đọc, không huấn luyện, không dùng dữ liệu DEV:

| K | Lỗi mỗi lần đọc | Độ chính xác ước tính, chuỗi D8 (9 lần đọc, XOR cộng dồn lỗi) |
|---|---|---|
| 8 | 0,1% | .99 (RG thực đo longk K8: .994, khớp) |
| 16 | 2% | .85 |
| 32 | 7,5% | .62 |

Số danh tính (32 hay 256) gần như không ảnh hưởng; nhiễu phụ thuộc vào K và số chiều. GRU và cổng ghi có thể giảm một phần nhiễu, nhưng cổng ghi theo từng cặp không loại được nhiễu giữa các khóa danh tính, vì mọi cặp danh tính → giá trị đều phải được ghi. **Dự đoán thẳng: RG d64 nhiều khả năng trượt ở K16.** L3 được thiết kế để phép thử này có thể bác bỏ chính ICC, không chỉ baseline.

## 3. Benchmark L3 (mở rộng L2, track H)

| | L2 | L3 |
|---|---|---|
| Số danh tính | 32 (TRAIN 24, DEV-new 4, TEST-new 4) | **256** (TRAIN 192, DEV-new 32, TEST-new 32) |
| K khi huấn luyện | 3–5 | **3–8** |
| K khi đánh giá | 3–5, longk 6 và 8 | **4, 8, 16, 32** (16 và 32 là ngoại suy ×2 và ×4) |
| D | huấn luyện 1–3, đánh giá 1–8 | huấn luyện 1–3, đánh giá **1, 4, 8** |
| Tập đánh giá | id, newid, parity, cặp, longk, hồi quy L1 | **id** (danh tính TRAIN), **newid** (mọi bản ghi được đọc là danh tính mới, còn lại TRAIN), **allnew** (cả K bản ghi đều là danh tính mới) |

- Phép toán và cách sinh chuỗi giữ nguyên như L2: 4 phép, nhãn cuối cân bằng 50/50, verifier oracle độc lập phân tích chuỗi token.
- Không đánh giá lại parity và các cặp chống lối tắt: X6 đã cho thấy cả RG lẫn RA làm được hợp thành. L3 tập trung vào binding.
- Embedding cố định: 266 vector đơn vị ngẫu nhiên 64 chiều, cùng phân phối với E hiện tại, sinh từ seed mô hình.
- DEV công khai `L3-DEV-V01`, 400 episode mỗi ô; TEST niêm phong mới ở confirmation, 800 mỗi ô.
- Mã L3 nằm trong module riêng; đường chạy L1 và L2 không đổi.

**Ngưỡng (khóa trong prereg):**
- **L3-H16** (tiêu chí chính): mọi ô (id, newid, allnew) × K ∈ {4, 8, 16} × D ∈ {1, 4, 8} ≥ .95; 27 ô. Kết quả hòa tính là sai.
- **L3-H32** (mức thứ hai, có ngưỡng nhưng không dùng trong luật dừng): thêm 9 ô K32, mỗi ô ≥ .95.

## 4. Nhánh

| Nhánh | Mô hình | Vai trò |
|---|---|---|
| **RG** | Đúng RG đã confirm (L2-K01, X6C-K01): GRU h64, bộ nhớ Hebbian tuyến tính, khóa tied cố định, cổng ghi được học | Mô hình ICC |
| **RS** | Giống RG, nhưng phép đọc là softmax với nhiệt độ được học trên chính các khóa tied cố định đó, thay cho tổng tuyến tính cộng cổng ghi | Phân định thành phần: nếu lợi thế đến từ "khóa tied cố định", RS phải giữ được; softmax làm sắc phép chọn và có thể loại nhiễu chéo |
| **RA** | Đúng RA của X6: GRU → attention với q/k/v được học → GRU, embedding cố định + phép chiếu được học | Đối chứng thông thường thường trực |

- **Huấn luyện.** RG và RS dùng công thức của RG: Adam, 10.000 bước, clip 1,0. RA dùng công thức X6: AdamW, warmup rồi cosine, 20.000 bước. RA vẫn được nhiều bước hơn.
- **lr.** Mọi nhánh có 2 lr {1e-3, 3e-3}, 2 seed DEV 1001/1002. Tổng 3 × 2 × 2 = 12 lượt.
- **Chọn cấu hình.** Cấu hình đại diện của mỗi nhánh là lr có điểm tổng hợp trung bình cao nhất trên L3-H16. RA được chấm ở cả 10k và 20k bước, đạt ở điểm nào cũng tính.
- **Tùy chọn Owner: RG-d256.** RG với khóa 256 chiều, 4 lượt, khoảng 0,5 CPU-giờ. Nhánh này trả lời trực tiếp câu hỏi của B-scale: dung lượng bộ nhớ ICC có tăng theo số chiều như phép tính giải tích dự báo không (K32: lỗi khoảng 0,2% mỗi lần đọc). Nhưng nó không công bằng với RA d64, nên chỉ dùng để mô tả và không tham gia luật dừng. Mình đề xuất **không** chạy nhánh này ở L3, trừ khi Owner muốn.

## 5. Dự đoán có thể bác bỏ

| Mã | Dự đoán | Căn cứ |
|---|---|---|
| L3-a | RA trượt L3-H16; newid và allnew của RA giảm dần theo K | X6C-K02: L1/newid của RA giảm theo K |
| L3-b | RG trượt L3-H16, ở K16 với D ≥ 4 | Phép tính nhiễu chéo ở §2 (ước tính D8 .85) |
| L3-c | RS đạt L3-H16 | Softmax trên khóa cố định: với K16, khóa đúng có cos 1 còn khóa nhiễu lớn nhất khoảng .2–.3, nên nhiệt độ vừa phải là tách được |
| L3-d | Không nhánh nào đạt L3-H32 | K32 với D8 là ngoại suy ×4; ngay cả softmax cũng phải giữ GRU ổn định trên chuỗi 83 token |

Nếu L3-b và L3-c cùng đúng: thành phần tạo lợi thế là **so khớp theo nội dung bằng khóa tied cố định**, còn bộ nhớ Hebbian tuyến tính là nút thắt dung lượng. Khi đó kiến trúc ICC nên thay phép đọc tuyến tính bằng softmax. Kết quả này cũng có nghĩa là "ICC" gần với một attention thông thường có một ràng buộc (khóa không qua phép chiếu được học) hơn là một kiến trúc riêng. Đây là tri thức quan trọng cho quyết định B-scale, theo hướng nào cũng vậy.

## 6. Luật dừng (khóa trước khi chạy)

"Đạt" trên DEV: một cấu hình có cả 2 seed qua L3-H16, và verifier khớp.

| Kết quả DEV | Ý nghĩa | Bước tiếp theo |
|---|---|---|
| **A.** RA đạt | Baseline thông thường binding được danh tính mới ở quy mô này | Confirm RA trên TEST mới. Nếu PASS_SCOPED: **dừng nhánh kiến trúc ICC** |
| **B.** RA trượt, RG đạt | Lợi thế ICC giữ được khi tăng quy mô | Confirm RG so với RA (cùng RS nếu RS đạt). Nếu RG PASS_SCOPED và RA FAIL_SCOPED: lợi thế được confirm ở L3 |
| **C.** RA trượt, RG trượt, RS đạt | Lợi thế nằm ở khóa tied cố định; bộ nhớ Hebbian tuyến tính không mở rộng được | Confirm RS so với RA. Nếu được confirm: ghi tri thức, phép đọc softmax trên khóa cố định thay bộ nhớ tuyến tính trong các đợt sau; kiến trúc vẫn ở L0 |
| **D.** Không nhánh nào đạt | Cả ba đều gặp giới hạn ở K16 với d64 | Không confirm. Báo cáo điểm gãy theo K cho từng nhánh; mọi bước sau là đề xuất mới |

- Confirmation nào cũng là hợp đồng riêng, cần Owner duyệt.
- Không thêm cấu hình, số bước, nhánh hay ngưỡng sau khi đọc DEV.
- L3-H32 và điểm gãy theo K được ghi để mô tả, không đổi kết quả của luật dừng.

## 7. Ngân sách

- **Exploration ≤ 4 CPU-giờ, chỉ DEV.** 12 lượt, 6 tiến trình đơn luồng chạy song song, trần 3.600 s mỗi lượt.
- **Ước tính từ đo tốc độ hôm nay** (đơn lẻ, chuỗi huấn luyện dài 25 token): RG .017 s/bước, RA .032 s/bước. Chạy song song chậm hơn khoảng 1,7 lần.
  - RG và RS: khoảng 300 s mỗi lượt.
  - RA: khoảng 1.100 s mỗi lượt.
  - Phần đánh giá (14.400 episode, dài tới 83 token) chỉ mất vài giây.
  - Tổng khoảng 2–2,5 CPU-giờ.
- **Confirmation ≤ 3 CPU-giờ:** hợp đồng riêng, TEST mới, cần Owner duyệt sau exploration.

## 8. QA trước khóa (làm trong prereg, không chạm DEV)

- Bench L3:
  - pool TRAIN, DEV-new và TEST-new không giao nhau;
  - nhãn cân bằng;
  - oracle độc lập khớp generator trên tập QA riêng;
  - ở newid, mọi bản ghi được đọc đều mới; ở allnew, mọi bản ghi đều mới.
- Kiểm tra nhân quả cho RS: đổi token ở sau một vị trí không được làm đổi logit tại vị trí đó.
- Cả ba nhánh học thuộc được một tập cố định. Chạy thử 1.000 bước chỉ trên luồng TRAIN.
- Chạy smoke verifier ở cả điểm đo trung gian lẫn điểm cuối. Sửa một logit thì verifier phải báo lỗi.
- Đường chạy L2 không đổi: chạy lại một RG 30 bước trên tập QA của L2, verifier khớp.

## 9. Ngoài phạm vi và giới hạn đã biết

- Không có Transformer hay GLA: X6 cho thấy chúng không học được ngay cả TRAIN trong công thức này.
- Không chạy track S, không dùng curriculum. Embedding được học không tổng quát được sang danh tính chưa từng thấy ngay từ thiết kế (hàng embedding của chúng không bao giờ được train), nên mọi nhánh dùng embedding cố định.
- Vẫn là S0, benchmark tổng hợp, học có giám sát bằng backprop. Không mở F6, không khóa kiến trúc, không làm hạ tầng. Kết quả L3 không sửa L2-K01, X6C-K01 hay X6C-K02.

## 10. Owner cần quyết

1. Duyệt benchmark L3: 256 danh tính; K huấn luyện 3–8; K đánh giá tới 32; ba tập id, newid và allnew; ngưỡng L3-H16 (chính) và L3-H32 (mức thứ hai).
2. Duyệt ba nhánh RG, RS và RA, bốn dự đoán, và luật dừng ở §6, gồm cam kết dừng nhánh kiến trúc ICC nếu kết quả A được confirm.
3. Có chạy nhánh tùy chọn RG-d256 không (mình đề xuất không).
4. Ngân sách: exploration ≤ 4 CPU-giờ trên DEV; confirmation ≤ 3 CPU-giờ, quyết riêng sau.

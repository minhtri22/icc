# ICC F5 — Đợt E2: Binding không cần framing, và tối giản ICC-Bind (ĐỀ XUẤT)

Ngày 2026-12-19 (ICT). Author đề xuất cho Owner duyệt. Nền: [chương trình kiến trúc mở V01](ICC_BSCALE_OPEN_ARCHITECTURE_PROGRAM_PROPOSAL_V01_VI.md) và [phân xử E1](ICC_F5_E1_CONFIRMATION_REPORT_V02_VI.md) (lineage E1-K01..K03). Chưa chạy gì; mọi điều khoản sẽ được khóa trong prereg sau khi Owner duyệt.

## 1. E1 để lại gì

1. **C2 đạt L1 (E1-K01), nhưng nhờ framing.** Vị trí bản ghi và truy vấn được suy ra từ K. Một kiến trúc scale được không thể biết trước ngữ pháp. Câu hỏi then chốt: nguyên lý của C2 có còn đứng vững khi model phải tự tìm cấu trúc?
2. **Quy tắc đã khóa của E1:** "Chỉ C2 đạt → chạy ablation từng thành phần (A09)". Exploration V02 cho thấy trên DEV, mỗi prior đơn lẻ đã cho NEWID trên .95: chỉ freeze_id cho .954/.965, chỉ tied cho .960/.977. Như vậy có thể C2 đang mang thành phần thừa, trái nguyên tắc MSM.
3. **Comparator thông thường còn yếu.** C0 2 lớp kẹt ở plateau (E1-K02), chưa tách được nguyên nhân là độ sâu hay tối ưu hóa. Theo A06, lợi thế của ICC chỉ có giá trị khi so với một baseline đã được cho cơ hội công bằng.
4. **Giả thuyết cơ chế rút ra từ E1:** binding tổng quát hóa sang danh tính mới cần hai prior:
   - phép khớp đối xứng (khóa và truy vấn cùng một ánh xạ);
   - biểu diễn danh tính không bị học riêng từng token.

   Cả hai đều cấy được vào kiến trúc thông thường, nên ta có thể kiểm tra trực tiếp.

## 2. Câu hỏi và dự đoán có thể bác bỏ

**Câu hỏi:** có model nào đạt L1 mà không cần framing ngữ pháp? Hai prior của ICC-Bind có phải là thứ tạo ra năng lực đó, kể cả khi đặt trong một Transformer?

| ID | Dự đoán | Bác bỏ khi |
|---|---|---|
| H-E2a (A09/MSM) | Trong C2 có ít nhất một thành phần thừa: phiên bản rút gọn (bỏ freeze_id, hoặc thay head routing bằng MLP) vẫn đạt L1 3/3 trên TEST. | Mọi phiên bản rút gọn được chọn đều FAIL. |
| H-E2b | **C2-N** (ICC-Bind native, không framing) đạt L1 3/3. | Có seed dưới ngưỡng. |
| H-E2c | **C3** (Transformer 2 lớp + embedding ngẫu nhiên cố định + W_Q = W_K) đạt L1 3/3. | Có seed dưới ngưỡng. |
| H-E2d | **C0-fair** (Transformer 4 lớp, warmup + cosine decay, 20.000 bước, embedding học tự do) **không** đạt NEWID ≥ .95. | Đạt NEWID ≥ .95 trên 3/3 seed. |

**Cách đọc kết quả** (khóa trước):
- C3 đạt và C0-fair không đạt: hai prior ICC là thành phần cần, và mang được sang kiến trúc thông thường. Theo §2.3 của chương trình, ứng viên chính cho bước tiếp là C3 (nền thông thường cộng thành phần ICC).
- C0-fair đạt: L1 là conventional equivalence. Trọng tâm ICC dời sang L2/L3, như chương trình đã định.
- C2-N đạt, C3 không đạt: kiến trúc chuyên biệt có lợi thế thật; C2-N đi tiếp.
- Cả C2-N và C3 đều FAIL trong khi C2 đạt: framing là thứ chịu lực. Đợt sau phải giải bài toán tự học cấu trúc bản ghi trước khi lên L2.

## 3. Ứng viên

Mọi ứng viên ≤ 1e5 tham số; cùng benchmark, objective và luồng TRAIN như E1.

| ID | Mô tả | Khác C2 / C0 |
|---|---|---|
| C2-min | C2 bỏ thành phần theo kết quả ablation trên DEV (§4-A) | Ít thành phần hơn |
| C2-N | Embedding ngẫu nhiên cố định cho **mọi** token (model không biết token nào là danh tính). Short causal conv (cửa sổ 2) tạo bản ghi từ cặp token liền kề. Attention W_q = W_k trên **toàn chuỗi** (không cắt theo K), hai head cho hai vai trò. Đọc toán tử bằng conv cửa sổ 4 tại OUT. Head routing kiểu B306. | Không framing: phải tự học bỏ qua BOS/SEP và vị trí truy vấn |
| C3 | Transformer C0 2 lớp (abs PE) với embedding ngẫu nhiên cố định và W_Q = W_K ở mọi head | Hai prior ICC trên nền thông thường |
| C0-fair | Transformer 4 lớp, d64, warmup 500 bước, cosine decay | Baseline được cho cơ hội công bằng |

C2-N vẫn dùng một số giả định cục bộ tổng quát (conv ngắn) chứ không dùng vị trí tính từ K. Đây là giới hạn sẽ công bố, không phải framing ngữ pháp.

## 4. Exploration (chỉ DEV), đề xuất ≤ 6 CPU-giờ

- **A — Ablation C2 (A09):** bỏ freeze_id; bỏ tied; thay head routing bằng MLP cùng độ rộng; thêm biến thể khớp cosine (E1-O9). 2 seed, 3000 bước. Khoảng 0,2 CPU-giờ.
- **B — C2-N:** tối đa 3 cấu hình (lr × số bước ≤ 10.000), 2 seed. Khoảng 0,6 CPU-giờ.
- **C — C3 và C0-fair:** 20.000 bước, 2 seed mỗi ứng viên; C3 thêm một biến thể chỉ có tied, không frozen. Khoảng 3,5 CPU-giờ.
- **Kiểm tra kỹ thuật:** mọi ứng viên mới phải học thuộc được tập cố định nhỏ, cộng các QA như E1.
- **Quy tắc chọn** (khóa trước): mỗi ứng viên chọn cấu hình có điểm DEV tổng hợp trung bình 2 seed cao nhất; hòa thì chọn ít bước hơn, rồi ít tham số hơn. **C2-min** là phiên bản ít thành phần nhất mà cả 2 seed DEV đều đạt mọi ngưỡng L1; nếu không có thì C2-min là C2 đầy đủ, và H-E2a xem như không được ủng hộ ngay từ exploration.

## 5. Confirmation, đề xuất ≤ 3 CPU-giờ FP32

- Ứng viên: C2-min, C2-N, C3, C0-fair; seed 113/227/349; ngưỡng L1 giữ nguyên như E1.
- **TEST mới:** seed niêm phong mới, commit hash khi khóa prereg. Pool danh tính TEST giữ 28–31 (chưa model nào được train trên các danh tính này), sinh episode mới. TEST E1 không dùng lại.
- **Ngân sách tính cả hệ số song song:** E1 cho thấy chạy 4 run song song làm chậm khoảng 1,5 lần. Ước tính: C0-fair 4 lớp ≈ 3 × 45 phút, C3 ≈ 3 × 25 phút, C2-min và C2-N < 0,3 giờ. Tổng ≈ 2,8 CPU-giờ. Driver sẽ được dry-run với đúng trần trước khi release để tránh lặp lại lỗi NOT_LAUNCHED của E1.
- 1 lần release, 0 retry. RSS ≤ 4 GiB.

## 6. Ngoài phạm vi E2

- L2 Composition và L3 State tracking để sang E3. Ứng viên vào E3 là những model đạt L1 không framing ở E2. Shortlist L1 của chương trình cần đạt S0 trên L1–L3.
- Không scale lên S1, không đụng hạ tầng.
- Không sửa E1-K01..K03; kết quả E2 là claim mới với phạm vi riêng.

## 7. Owner cần quyết

1. Duyệt E2 với 4 ứng viên và 4 giả thuyết như trên.
2. Ngân sách: exploration ≤ 6 CPU-giờ; confirmation ≤ 3 CPU-giờ FP32, 1 TEST mới.
3. Việc còn treo từ trước, độc lập với E2:
   - merge nhánh E1 vào main, gồm lineage E1-K01..K03 và cập nhật roadmap §4l;
   - grant KF-RB01;
   - merge nhánh NSI01.

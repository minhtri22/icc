# ICC F5 — E1: Binding dưới ngẫu nhiên hóa ký hiệu — Prereg V01

Ngày 2026-12-19 (ICT). Thẩm quyền: Owner duyệt chương trình kiến trúc mở và mở đợt E1 ([roadmap §4m](../roadmap.md); [đề xuất](ICC_BSCALE_OPEN_ARCHITECTURE_PROGRAM_PROPOSAL_V01_VI.md) §9). Nhánh `research/f5-e1-binding-symbol-randomization-v01`, parent main `0379ff7`.

Phạm vi: nấc **S0**, ICC-Bench **L1**. Tầng **Exploration** chạy trên DEV ngay sau khi khóa prereg. Tầng **Confirmation** được khóa hợp đồng ở đây nhưng chỉ chạy khi Owner release TEST. Kiến trúc ở mức L0 (mở). Không sửa Charter, lineage hay receipt nào.

## 1. Câu hỏi và dự đoán

Ứng viên nào hình thành được binding identity→value và truy cập vai trò có thứ tự từ token thô, chỉ bằng supervision trên token trả lời, và tổng quát hóa sang (a) danh tính chưa thấy, (b) số bản ghi K lớn hơn, (c) các cặp tối thiểu bất biến hoặc phụ thuộc?

- **H-E1a:** C0 (Transformer) đạt L1 PASS_SCOPED.
- **H-E1b:** C2 (ICC-Bind) đạt L1 PASS_SCOPED.
- **H-E1c:** C1 (GRU) **không** đạt NEWID ≥0.95 ở bất kỳ seed nào.

Các dự đoán được phân xử độc lập. Kết quả so sánh chỉ mô tả; không claim ưu thế nếu không matched compute.

## 2. ICC-Bench L1 (mã: `e1/bench.py`)

- **Vocab 42:** PAD 0, BOS 1, SEP 2, OUT 3, Q0–Q3 (4–7), V0/V1 (8–9), ID_0–ID_31 (10–41).
- **Chuỗi:** `BOS (ID v)×K SEP Qo ID_i ID_j OUT`, độ dài 2K+6. Dự đoán tại vị trí OUT, trên vocab trả lời {0,1}.
- **Toán tử** (bảng chân trị theo chỉ số 2a+b, a = giá trị vai trò trái): Q0 AND 0001, Q1 XOR 0110, Q2 trái→phải 1101, Q3 phải→trái 1011. Nhãn toán tử là mờ (opaque) với learner.
- **Episode:** danh tính rút không hoàn lại từ pool của split; giá trị iid Bernoulli(.5); toán tử đều; hai vai trò là hai bản ghi khác nhau, có thứ tự; thứ tự bản ghi ngẫu nhiên. Danh tính được ngẫu nhiên hóa ở mọi episode.

| Tập | Pool danh tính | K | Kích thước (DEV / TEST) |
|---|---|---|---|
| TRAIN | ID_0–23 | mỗi batch đều trên {3,4,5} | sinh vô hạn từ seed run |
| ID (trong phân phối) | 0–23 | 3, 4, 5 | 700 / 1400 mỗi K |
| NEWID | i, j từ pool held-out (DEV 24–27, TEST 28–31); các bản ghi khác từ 0–23 | 3, 4, 5 | 700 / 1400 mỗi K |
| LONGK | 0–23 | 6, 8 | 1000 / 2000 mỗi K |
| Cặp IRR | lật giá trị một bản ghi không được truy vấn (oracle giữ nguyên) | 3, 4, 5 | 350 / 700 cặp mỗi K |
| Cặp SER | hoán vị thứ tự bản ghi (oracle giữ nguyên) | như trên | như trên |
| Cặp RELABEL | đổi tên nhất quán toàn bộ danh tính sang danh tính mới trong 0–23 (oracle giữ nguyên) | như trên | như trên |
| Cặp SEL | lật giá trị được truy vấn sao cho oracle đổi | như trên | như trên |
| Cặp SWAP | Q2/Q3, hai giá trị khác nhau, đảo i↔j (oracle đổi) | như trên | như trên |

- **Seed:** DEV seed công khai `E1-DEV-V01`. TEST seed là 32 byte ngẫu nhiên giữ ngoài repo (`diagnostics/E1_TEST_CUSTODY/test_seed.hex` trên máy Owner). SHA-256 của file seed: `b5fddae05151b38394fc6c48186d1dcf5cce27a914fd21807e2e1adb33a5e0a0`. Code exploration không có đường đọc TEST.
- **Oracle độc lập (A08):** `oracle_tokens` parse chuỗi bằng tên token và bảng chuỗi riêng, không dùng chung code tính nhãn của generator. Self-QA bắt buộc hai bên khớp 100%.

## 3. Ứng viên (≤1e5 tham số)

| ID | Mô tả | Ghi chú thông tin |
|---|---|---|
| C0 | Decoder Transformer: embed 64, 2 lớp pre-norm, 4 head, FFN 128, causal mask, LayerNorm cuối, Linear 64→2 tại OUT. PE ∈ {abs (learned, 32 vị trí), nope}. | Không biết cấu trúc ngữ pháp. |
| C1 | Embed 64 → GRU 128 → Linear 128→2 trên trạng thái cuối. | Không biết cấu trúc ngữ pháp. |
| C2 | **ICC-Bind**: embedding chung E (d=32); khóa bản ghi `k_r = W_k E[id_r]`; giá trị `b_r = σ(w·E[v_r]+c)`; truy vấn vai trò `q_l = W_q E[i]`, `q_r = W_q E[j]` (cùng W_q, địa chỉ dùng chung); `u = softmax(q_l·K/√16)·b`, tương tự v; toán tử `s = softmax(W_o E[o])` (simplex 4); head kiểu B306: `ReLU(M[u,v,s]+b) → 2 logits`, ẩn 32. Ablation exploration: W_q tách riêng cho hai vai trò. | **Được cấp framing ngữ pháp** (vị trí bản ghi/truy vấn suy ra từ K, giống KF-RB01). Đây là inductive bias đã công bố, không phải oracle đáp án. |

C3 (hybrid) không chạy trong E1 V01.

## 4. Huấn luyện

- Adam (β .9/.999, ε 1e-8), không weight decay, clip norm 1.0, batch 128.
- Objective: cross-entropy chỉ trên token trả lời; không auxiliary loss, không supervision latent.
- Exploration: FP32, 3000 bước. Đánh giá DEV ở bước 0, 500, 1000, …, 3000.
- Mỗi run dùng 1 luồng; tối đa 4 run song song.

## 5. Exploration (chạy ngay)

**Lưới:**
- C0: pe {abs, nope} × lr {1e-3, 3e-3}.
- C1: lr {1e-3, 3e-3}.
- C2: lr {3e-3, 1e-2} × W_q {shared, separate}.

Mỗi cấu hình 2 seed exploration (1001, 1002): tổng 20 run.

**Ngân sách:** ≤8 CPU-giờ, tính bằng tổng thời gian tường × luồng. Mỗi run tối đa 30 phút. Driver ngừng khởi chạy run mới khi dự phóng vượt trần.

**Điểm DEV tổng hợp** = min trên các đại lượng sau (logic ACS: mọi mục đều phải đạt):
- độ chính xác ID, NEWID, LONGK;
- tỷ lệ cặp đúng cả hai đầu ở IRR, SER, RELABEL, SEL, SWAP.

**Quy tắc chọn cho confirmation:** mỗi ứng viên chọn cấu hình có trung bình điểm tổng hợp qua 2 seed cao nhất ở bước cuối; hòa thì chọn ít tham số hơn. Kết quả exploration **không phải PASS**.

## 6. Hợp đồng confirmation (khóa ở đây, chạy khi Owner release TEST)

- Cấu hình đã chọn ở exploration cho C0, C1, C2; seed 113, 227, 349; 3000 bước; **FP64**. Các phần khác giữ như §4.
- 9 run, 1 lần release TEST, 0 retry, ≤2 CPU-giờ, RSS ≤4 GiB.
- Learner chỉ nhận TRAIN.
- Lưu raw logits và token của toàn bộ tập TEST. Verifier `e1/verify.py` chấm lại từ raw logits bằng oracle độc lập, không gọi model.

**Seed PASS** khi ở bước cuối đạt đồng thời:
- ID ≥0.99;
- NEWID ≥0.95;
- LONGK ≥0.95 (cả K=6 và K=8);
- mỗi loại cặp (IRR, SER, RELABEL, SEL, SWAP) đúng cả hai đầu ≥0.95;
- acquisition: độ chính xác ID ở bước 0 <0.90.

**Ứng viên L1 PASS_SCOPED** khi đủ 3/3 seed PASS. Một seed bất kỳ không đạt → FAIL_SCOPED. Thiếu evidence → UNRESOLVED. Vi phạm giao thức (rò rỉ, sai split, vượt trần) → INVALID.

Không đổi ngưỡng, seed, bước hay cấu hình sau khi đã thấy TEST.

## 7. Tự QA trước khi chạy (`e1/qa.py`)

1. Nhãn generator khớp oracle độc lập trên mọi tập DEV và một mẫu TRAIN.
2. Không danh tính ≥24 nào xuất hiện trong TRAIN. NEWID dùng đúng pool. Hai pool held-out của DEV và TEST rời nhau.
3. Các cặp tối thiểu đúng loại: oracle giữ nguyên với IRR/SER/RELABEL, oracle đổi với SEL/SWAP.
4. Mask causal của C0 đúng: đổi token ở vị trí >t không làm đổi trạng thái ở vị trí t.
5. Số tham số; tính tất định theo seed; code exploration không có đường gọi TEST.

## 8. Giới hạn đã biết

- S0, miền Boolean tổng hợp, một bậc truy vấn (không hợp thành, không trạng thái thời gian).
- C2 được cấp framing ngữ pháp, còn C0/C1 không: so sánh giữa ứng viên không matched về thông tin cấu trúc.
- TEST custody là procedural assurance trong môi trường tin cậy, không phải cách ly OS.
- Kết quả L1 không suy ra L2–L5 hay B-scale.

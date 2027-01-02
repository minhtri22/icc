# ICC F5 — L3 Prereg V01: Binding danh tính mới khi tăng quy mô

Ngày 2027-01-02 (ICT). Owner duyệt [đề xuất L3](ICC_F5_L3_PROPOSAL_V01_VI.md): "Duyệt L3". Không chạy nhánh tùy chọn RG-d256. Cấp độ: **exploration, chỉ DEV**. Không chạm TEST, không ghi lineage. Tài liệu này được commit trước khi đọc bất kỳ số đo DEV nào của L3.

## 1. Mã

| Tệp | Vai trò |
|---|---|
| `e1/l3_bench.py` | Benchmark L3. Dùng lại `Chains`, `tokens`, `layout` của L2, track H; 256 danh tính; ba tập id, newid, allnew |
| `e1/l2_models.py` | Thêm `fixed_E(seed, vocab)` và tham số `vocab` cho RG/RL, RA, `Embed`; thêm nhánh RS. Khi `vocab` vắng mặt, mọi mô hình L1/L2 giữ nguyên, kể cả ma trận E |
| `e1/l3_run.py` | Huấn luyện và đánh giá một cấu hình. Vòng lặp giống `l2_run`; bằng chứng thô gồm token, logits, `final.pt`, `run.json` |
| `e1/l3_verify.py` | Verifier độc lập: bảng tên token và bảng chân trị riêng, kiểm tra độ dài chuỗi đúng (K, D) của tên tập, đủ 36 ô |
| `e1/campaign_l3.py` | 12 lượt, 6 tiến trình đơn luồng song song |
| `e1/summarize_l3.py` | Chấm lại bằng verifier ở mọi điểm đo; phân xử dự đoán và luật dừng |
| `e1/qa_l3.py` | QA trước khóa (§7) |

## 2. Benchmark

- **Danh tính.** 256 danh tính, token 10–265. TRAIN 0–191, DEV-new 192–223, TEST-new 224–255.
- **Luồng TRAIN.** K 3–8, D 1–3, chỉ dùng danh tính TRAIN, nhãn cân bằng, batch 128, seed luồng `l3/train/H`.
- **Tập DEV `L3-DEV-V01`.** Mỗi ô (tập, K, D) có 400 episode, với K ∈ {4, 8, 16, 32} và D ∈ {1, 4, 8}; tổng 36 ô, 14.400 episode.
  - **id**: mọi bản ghi là danh tính TRAIN; các bước đọc bất kỳ bản ghi nào.
  - **newid**: K/2 bản ghi mang danh tính mới, mọi bước chỉ đọc các bản ghi này; các bản ghi còn lại là danh tính TRAIN, làm nhiễu.
  - **allnew**: cả K bản ghi đều mang danh tính mới; các bước đọc bất kỳ bản ghi nào.
- **Định dạng.** Phép toán, cách sinh chuỗi và định dạng giữ nguyên như L2. Chuỗi dài 2K + 2D + 4 token, tối đa 84 ở K32 D8.
- **Embedding cố định L3.** 266 vector đơn vị Gaussian 64 chiều, sinh từ seed mô hình. Đo được: độ tương đồng chéo có độ lệch chuẩn .125, cùng phân phối với E của L2.

## 3. Ngưỡng và định nghĩa "đạt"

- Số đo mỗi ô là độ chính xác của câu trả lời cuối, chấm bằng verifier độc lập. Kết quả hòa tính là sai.
- **L3-H16 (tiêu chí chính):** 27 ô có K ≤ 16, mỗi ô ≥ .95.
- **L3-H32 (mức thứ hai):** cả 36 ô, mỗi ô ≥ .95. Không dùng trong luật dừng.
- **Composite16** là giá trị nhỏ nhất trên 27 ô của L3-H16.
- **Một cấu hình đạt** khi ở cùng một điểm đo, cả 2 seed qua ngưỡng, verifier khớp và huấn luyện kết thúc hữu hạn. RA có hai điểm đo (10.000 bước và 20.000 bước), đạt ở điểm nào cũng tính. RG và RS chỉ có điểm cuối.
- **Một nhánh đạt** khi có ít nhất một lr đạt.

## 4. Nhánh và cấu hình (khóa)

Các cấu hình chung: track H, clip 1,0, `vocab` 266, seed 1001/1002, lr ∈ {1e-3, 3e-3}.

| Nhánh | Mô hình | Huấn luyện | Tham số được học |
|---|---|---|---|
| RG | RL với `keyproj=False`: GRU h64, bộ nhớ Hebbian tuyến tính các cặp kề nhau, khóa tied cố định, cổng ghi MLP 128-32-1 | Adam, 10.000 bước | 41.474 |
| RS | Như RG, nhưng phép đọc là softmax trên các cặp trước đó với nhiệt độ học được (khởi tạo 8) và một ô rỗng (logit học được, giá trị 0); không có cổng ghi | Adam, 10.000 bước | 37.315 |
| RA | GRU(64) → attention nhân quả với q/k/v học được → GRU(64); embedding cố định + phép chiếu học được | AdamW (wd 0,01), warmup 1.000 bước rồi cosine, 20.000 bước; điểm đo 10.000 và 20.000 | 78.913 |

- 3 nhánh × 2 lr × 2 seed = 12 lượt.
- **lr đại diện** của mỗi nhánh (dùng cho hồ sơ mô tả theo K và cho confirmation sau này): lr có composite16 trung bình 2 seed cao nhất ở điểm cuối; khi bằng nhau, lấy lr nhỏ hơn.

## 5. Dự đoán (giữ nguyên đề xuất §5)

| Mã | Dự đoán |
|---|---|
| L3-a | RA trượt L3-H16 |
| L3-b | RG trượt L3-H16 |
| L3-c | RS đạt L3-H16 |
| L3-d | Không cấu hình nào đạt L3-H32 |

Mô tả đi kèm, không có ngưỡng: với lr đại diện của mỗi nhánh, ghi giá trị nhỏ nhất theo D của từng tập ở mỗi K (trung bình 2 seed, điểm cuối). Đề xuất dự đoán newid và allnew của RA giảm theo K, và RG gãy ở K16 với D ≥ 4.

## 6. Luật dừng (giữ nguyên đề xuất §6)

| Kết quả DEV | Bước tiếp theo |
|---|---|
| **A.** RA đạt | Confirm RA trên TEST mới. Nếu PASS_SCOPED: **dừng nhánh kiến trúc ICC** |
| **B.** RA trượt, RG đạt | Confirm RG so với RA, cùng RS nếu RS đạt |
| **C.** RA trượt, RG trượt, RS đạt | Confirm RS so với RA. Nếu được confirm: phép đọc softmax trên khóa cố định thay bộ nhớ tuyến tính trong các đợt sau; kiến trúc vẫn ở L0 |
| **D.** Không nhánh nào đạt | Không confirm. Báo cáo điểm gãy theo K; mọi bước sau là đề xuất mới |

- Confirmation nào cũng là hợp đồng riêng, cần Owner duyệt.
- Không thêm cấu hình, số bước, nhánh hay ngưỡng sau khi đọc DEV.

## 7. QA trước khóa (đã chạy, không chạm số đo DEV)

- **Bench** (`qa_l3 bench`):
  - ba pool không giao nhau và phủ đủ 0–255;
  - trên 2.160 episode QA (seed riêng `L3-QA-V01`): hợp đồng từng tập đúng, nhãn cân bằng, oracle độc lập khớp generator;
  - tập DEV: chỉ kiểm tra cấu trúc và pool, không có mô hình, không đọc kết quả;
  - luồng TRAIN chỉ dùng danh tính TRAIN, K 3–8, D 1–3;
  - E của L2 không đổi, đúng ma trận Stress, kích thước 42 × 64;
  - seed TEST giả bị từ chối.
- **Nhân quả** (`qa_l3 causal`): đổi token sau một vị trí không làm đổi logit tại hay trước vị trí đó; độ lệch 0,0 cho cả RG, RS và RA.
- **Pilot** (`qa_l3 fit`, luồng TRAIN, 1.000 bước, Adam), đo khi 6 tiến trình chạy song song:

| Nhánh | lr | Học thuộc tập cố định | Độ chính xác TRAIN sau 1.000 bước | Tốc độ |
|---|---|---|---|---|
| RG | 1e-3 / 3e-3 | 1.000 / 1.000 | .997 / .999 | 25 ms/bước |
| RS | 1e-3 / 3e-3 | 1.000 / 1.000 | .999 / 1.000 | 24 ms/bước |
| RA | 1e-3 / 3e-3 | 1.000 / 1.000 | .707 / .714 | 32 ms/bước |

  RA học chậm trong 1.000 bước đầu, như trong pilot của X6. Nó được 20.000 bước.
- **Smoke** (`qa_l3 smoke`, tập QA, 60 bước, điểm đo 30):
  - verifier khớp ở cả hai điểm đo cho cả ba nhánh;
  - sửa một logit thì verifier báo lỗi;
  - `l3_run` từ chối seed TEST giả trước khi tạo tệp nào.
- **Hồi quy L2:** một RG 30 bước trên tập QA của X6 qua `l2_run`, verifier khớp; khóa của `run.json` không đổi.
- **Dry-run toàn bộ campaign** (12 lượt × 40 bước trên tập QA):
  - đủ 12/12 lượt, verifier khớp ở mọi điểm đo;
  - summarizer cho kết cục D;
  - khi giả lập một nhánh đạt, summarizer cho đúng C (RS), B (RG) và A (RA, cả khi chỉ đạt ở điểm đo giữa).

## 8. Ngân sách

- Trần 4 CPU-giờ, tính theo tổng wall của các lượt. 6 tiến trình đơn luồng song song, trần 3.600 s mỗi lượt. Dừng khởi chạy lượt mới khi phần đã tiêu vượt trần trừ 3.600 s; lượt không chạy được ghi NOT_LAUNCHED.
- Ước tính từ pilot khoảng 1,3–1,6 CPU-giờ: RA khoảng 650 s mỗi lượt, RG và RS khoảng 260 s mỗi lượt, cộng phần đánh giá.

## 9. Chênh lệch so với đề xuất (chỉ làm rõ, không đổi thiết kế)

- **newid:** đề xuất ghi "mọi bản ghi được đọc là danh tính mới, còn lại TRAIN". Prereg chốt số bản ghi mới là K/2.
- **RS:** thêm một ô rỗng để vị trí chưa có cặp nào trước đó (hoặc không khớp cặp nào) có thể không đọc gì. Nếu không có ô này, softmax trên một hàng rỗng không xác định.
- **Độ dài chuỗi tối đa:** 84 token, không phải 83 như đề xuất ghi.

# ICC F5 — L2 Prereg V01: Hợp thành truy vấn phụ thuộc (exploration)

Ngày 2026-12-31 (ICT). Owner duyệt [đề xuất L2](ICC_F5_L2_PROPOSAL_V01_VI.md): "Duyệt L2". Cấp độ: **exploration, chỉ DEV**. Không chạm TEST, không ghi lineage. Tài liệu này được commit trước khi đọc bất kỳ số đo DEV nào của L2. Confirmation cần hợp đồng riêng và một TEST mới.

## 1. Mã

| Tệp | Nội dung |
|---|---|
| `e1/l2_bench.py` | Generator, hai track, các tập DEV/TEST, ngưỡng |
| `e1/l2_verify.py` | Oracle độc lập đọc tên token với bảng chân trị riêng; chấm lại; kiểm tra free-running |
| `e1/l2_models.py` | 5 ứng viên |
| `e1/l2_run.py` | Huấn luyện và đánh giá một cấu hình |
| `e1/campaign_l2.py` | Lưới exploration và trần ngân sách |
| `e1/qa_l2.py` | QA trước khóa, chỉ trên phân phối TRAIN |

## 2. Benchmark (chi tiết hóa đề xuất §2)

- **Episode:** `BOS (ID v)×K SEP Q1 ID_i ID_j [OUT r1] Q2 ID_k [OUT r2] … QD ID_m OUT`. Bước 1 đọc hai bản ghi khác nhau; các bước sau đọc một bản ghi bất kỳ, được phép lặp. Token kết quả r là token giá trị 0/1.
- **Track S:** khi train, r là kết quả đúng (teacher forcing). Khi đánh giá, vị trí r ban đầu để PAD và lần lượt được điền bằng chính output của mô hình. **Track H:** chỉ có OUT cuối.
- **Mục tiêu học:** binary cross-entropy tại mọi OUT (S) hoặc tại OUT cuối (H). Phân xử chỉ dùng đáp án cuối.
- **TRAIN:** mỗi batch 128 episode, K ∈ {3, 4, 5} và D ∈ {1, 2, 3} rút cho cả batch. Danh tính 0–23; toán tử rút đều; nhãn cuối cân bằng 50/50 bằng rejection. Luồng TRAIN giống nhau giữa các ứng viên cho cùng seed và track.
- **DEV** (seed công khai `L2-DEV-V01`), mỗi tập một cặp (K, D) cố định:

| Tập | Nội dung | Cỡ |
|---|---|---|
| id | D 1–8 × K 3–5, danh tính TRAIN | 400 mỗi (D, K) |
| newid | D 1–8 × K 3–5. min(K, 4) bản ghi mang danh tính DEV-new 24–27 và mọi bước chỉ đọc các bản ghi đó | 400 mỗi (D, K) |
| parity | D 1–8 × K 3–5, chỉ XOR | 400 mỗi (D, K) |
| longk | K 6 và 8, D = 3 | 1.000 mỗi K |
| Cặp lật sớm, không liên quan, đổi thứ tự | D ∈ {4, 8} × K 3–5, định nghĩa như đề xuất §2.4. Lật sớm: bản ghi chỉ được đọc ở bước 1 hoặc chỉ ở bước ⌈D/2⌉ | 200 cặp mỗi (loại, D, K) |
| L1 hồi quy | Toàn bộ tập DEV L1 của E1 | như E1 |

- Mọi tập trừ các cặp đều cân bằng nhãn cuối.
- Dự đoán ra 0 đúng bằng 0 (hòa) được tính là sai.

## 3. Ứng viên và lưới

Mọi ứng viên học bằng Adam với binary cross-entropy. Seed DEV 1001/1002.

| Ứng viên | Mô tả | Lưới | Bước | Tham số (cố định + học) |
|---|---|---|---|---|
| W | X4 B_sel: cửa sổ 4 token kết thúc tại mỗi OUT; P, mu, w được học; lớp khai triển và embedding cố định; trạng thái đầu giống hệt X4. Không clip gradient (như X4). | L2-S: p8, lr {1e-3, 3e-3, 1e-2}. L2-H: p8, lr 3e-3 | 10.000 | 11.297 |
| R | Embedding cố định và bộ nhớ Hebbian như W; GRU trên mọi token với đầu vào [embedding, kết quả đọc]; logit tuyến tính tại OUT | S và H × trạng thái {32, 64} × lr {1e-3, 3e-3} | 10.000 | 18.273 / 40.001 |
| R-O | R, nhưng kết quả đọc được thay bằng embedding giá trị đúng tại mỗi định danh trong phần truy vấn | H × trạng thái {32, 64}, lr 3e-3 | 10.000 | như R |
| C1 | GRU thông thường, embedding 64 chiều được học | S và H × trạng thái {32, 64} × lr {1e-3, 3e-3} | 10.000 | 12.129 / 27.713 |
| C0-fair | Transformer của E2 (abs PE, 4 lớp, d48, 4 head, ff96), bảng vị trí 64, warmup 500 rồi cosine | H, lr 1e-3 | 20.000 | 81.073 |

R, R-O, C1 và C0-fair clip gradient ở 1,0, như run.py của E1/E2. Tổng cộng 23 cấu hình × 2 seed = 46 lượt huấn luyện.

## 4. Ngưỡng (đề xuất §2.5, khóa)

- id: D 1–3 ≥ .99; từng D 4–8 ≥ .95.
- newid: từng D 1–8 ≥ .95.
- parity: từng D 1–8 ≥ .95.
- Mỗi loại cặp, tỷ lệ đúng cả hai vế ≥ .95.
- longk K6, K8 ≥ .95.
- Mọi ngưỡng L1 trên tập L1 hồi quy.

"Đạt" (exploration): một cấu hình có cả 2 seed qua mọi ngưỡng và verifier khớp.

## 5. Dự đoán và cách phân xử trên DEV

| Mã | Dự đoán | Đúng khi |
|---|---|---|
| H-L2a | W đạt L2-S, free-running | Có cấu hình W_S đạt |
| H-L2b | W trượt L2-H | id ở mọi D 2–8 < .80 trên cả 2 seed |
| H-L2c | R đạt L2-H | Có cấu hình R_H đạt |
| H-L2d | R-O đạt các ngưỡng độ sâu và parity của L2-H | Có cấu hình R-O qua mọi ngưỡng id_d* và parity_d* trên cả 2 seed |
| H-L2e | C0-fair không đạt .95 ở D 4–8 của L2-H | Có seed với ít nhất một id_d4…d8 < .95 |

- C1 (cả hai track) và R trên L2-S chỉ được báo cáo mô tả, không có giả thuyết.
- Cách đọc kết quả giữ nguyên như đề xuất §4.
- **Quy tắc chọn cho confirmation:** mỗi nhóm (ứng viên, track) có giả thuyết, tức W_S, W_H, R_H, R-O_H và C0-fair_H, lấy cấu hình có điểm tổng hợp trung bình 2 seed cao nhất. Điểm tổng hợp là giá trị nhỏ nhất trong các số đo có ngưỡng.
- Không thêm cấu hình, seed hay bước sau khi đọc DEV.

## 6. Ngân sách

- Trần 5 CPU-giờ cho cả đợt. Tối đa 6 tiến trình song song, mỗi tiến trình một luồng; trần 5.400 s mỗi lượt.
- Dừng khởi chạy lượt mới khi phần đã tiêu vượt trần trừ 1.800 s. Lượt không chạy ghi NOT_LAUNCHED.
- Ước tính từ chạy thử: khoảng 3 CPU-giờ.

## 7. QA trước khóa (công bố)

**Kiểm tra code và dữ liệu:**
- Generator và oracle độc lập khớp 100% trên toàn bộ 110 tập DEV × 2 track. Ở track S, token kết quả mang theo khớp với kết quả đúng.
- Nhãn cuối cân bằng .5. Cặp lật sớm và đổi thứ tự luôn đổi đáp án; cặp không liên quan luôn giữ đáp án.
- Ở newid, mọi bản ghi được đọc đều mang danh tính mới.
- W tái tạo đúng forward của X3/X4 arm S trên token L1 (sai khác 0).
- Cả 5 ứng viên đều nhân quả: đổi token sau một OUT không làm đổi logit tại OUT đó.
- R-O chỉ nhận giá trị đúng tại vị trí các định danh trong phần truy vấn.
- Chạy smoke trên tập QA riêng (không phải DEV): verifier khớp; sửa một token kết quả trong bản ghi free-running thì verifier báo lỗi.

**Học thuộc:** cả 8 cặp (ứng viên, track) học thuộc một tập cố định 384 episode (1.000).

**Chạy thử 1.500 bước** (luồng TRAIN seed 9001, chỉ D 1–3, danh tính TRAIN; không đo D > 3 hay danh tính mới):

| Ứng viên, track | Độ chính xác trên episode mới, D 1 / 2 / 3 |
|---|---|
| W_S | 1.000 / 1.000 / .998 |
| W_H | 1.000 / .737 / .737 |
| R_S, R_H, R-O_H | ≥ .997 ở mọi D |
| C1_S, C1_H, C0-fair_H | .70–.82 (chưa học xong ở 1.500 bước) |

Vì vậy các dự đoán không mù với hành vi ở D ≤ 3. Chúng vẫn mù với D 4–8, parity sâu, danh tính mới và các cặp.

## 8. Lệch so với đề xuất (chi tiết hóa, công bố trước)

- Định nghĩa newid: mọi bản ghi được đọc đều mới, tối đa 4.
- Các cặp đo ở D 4 và 8.
- W_H và R-O dùng lr 3e-3. Chính sách clip như §3.
- Hòa tính là sai.

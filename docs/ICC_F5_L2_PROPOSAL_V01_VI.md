# ICC F5 — Đợt L2: Hợp thành truy vấn phụ thuộc (ĐỀ XUẤT)

Ngày 2026-12-31 (ICT). Author đề xuất cho Owner duyệt. Nền: [chương trình kiến trúc mở V01](ICC_BSCALE_OPEN_ARCHITECTURE_PROGRAM_PROPOSAL_V01_VI.md) §5 (ICC-Bench L2) và các kết quả L1 đã confirm (E1-K01, E2-K01, X1-K01..K02, X2-K01, X4-K01..K02). Chưa chạy gì. Mọi điều khoản sẽ được khóa trong prereg sau khi Owner duyệt. Kiến trúc vẫn ở mức L0.

## 1. Vì sao lên L2 bây giờ

1. **L1 đã có đủ bằng chứng.** Binding với danh tính chưa thấy đã được confirm ở nhiều thiết kế. X4 cho thấy chỉ cần một luật học chung, không cần luật ghép tay.
2. **L1 chưa đòi trạng thái.** Mỗi truy vấn L1 đọc hai bản ghi rồi trả lời ngay. Câu hỏi riêng của ICC là continuation: giữ đúng phần thông tin cần cho các bước tính sau. L1 chưa chạm tới câu hỏi đó.
3. **Chương trình đặt L2 là điều kiện của shortlist.** Shortlist cần đạt S0 trên L1–L3. Đây cũng là vùng mà prior art ghi nhận mô hình thông thường yếu, đặc biệt khi phải tổng quát hóa ra độ sâu lớn hơn lúc train.

## 2. Benchmark L2

### 2.1 Dạng episode

Mở rộng trực tiếp L1, cùng bộ token, pool danh tính và oracle:

`BOS (ID v)×K SEP  Q1 ID_i ID_j [OUT r1]  Q2 ID_k [OUT r2]  …  QD ID_m OUT`

- Bước 1 giống hệt L1: y1 = op1(v_i, v_j).
- Từ bước 2: y_t = op_t(y_{t-1}, v_k). Kết quả bước trước là toán hạng trái của bước sau.
- Độ sâu D = 1 chính là L1, nên L2 tự mang theo kiểm tra hồi quy L1.

### 2.2 Hai track

| Track | Kết quả trung gian | Câu hỏi |
|---|---|---|
| **L2-S** (scratchpad) | Mỗi bước kết thúc bằng OUT và token kết quả được ghi vào chuỗi. Train dùng teacher forcing; DEV/TEST chạy free-running, chèn chính output của mô hình. | Continuation qua output của chính mô hình (A05). Lỗi có tích lũy theo độ sâu không? |
| **L2-H** (trạng thái ẩn) | Chỉ có một OUT ở cuối; kết quả trung gian không bao giờ xuất hiện. | Mô hình có tự giữ trạng thái vừa đủ qua các bước, và áp dụng lặp lại cùng quy tắc ở độ sâu chưa train không? |

L2-S được tách riêng vì nó phân rã được thành các bước L1: kết quả bước trước nằm ngay trong cửa sổ đọc. L2-H mới là câu hỏi hợp thành thật sự.

### 2.3 Phân phối và held-out

- **TRAIN:** D ∈ {1, 2, 3}; K ∈ {3, 4, 5}; danh tính 0–23 rút lại mỗi episode như L1. Toán tử mỗi bước rút đều từ 4 toán tử; nhãn cuối được cân bằng 50/50 theo từng độ sâu bằng rejection sampling.
- **DEV/TEST:**
  - D = 1–8 với danh tính TRAIN;
  - D = 1–8 với danh tính mới (DEV 24–27, TEST 28–31);
  - K = 6 và 8 ở D = 3.

### 2.4 Phát hiện khi kiểm tra khả thi, và cách sửa

Với toán tử rút đều, AND và các toán tử bất đối xứng hay "xóa" lịch sử: một lối tắt chỉ nhìn **3 bước cuối** đã đạt .896 ở D = 8. Chỉ 2,3% chuỗi D = 8 đổi đáp án khi lật toán hạng đầu tiên. Nếu chỉ đo độ chính xác theo độ sâu, một mô hình bỏ qua đầu chuỗi gần như qua ngưỡng .95. Vì vậy L2 thêm bốn bộ đo:

| Bộ đo | Nội dung | Tiên đề |
|---|---|---|
| Parity | Chuỗi chỉ có XOR, D = 1–8. Mọi bước đều ảnh hưởng tới đáp án; lối tắt chỉ đạt .5. | A05 |
| Lật sớm | Đổi giá trị bản ghi được đọc ở bước 1 hoặc bước ⌈D/2⌉, chỉ trong các chuỗi mà oracle nói đáp án đổi. Phải đúng cả hai vế. | A02 |
| Bản ghi không liên quan | Đổi một bản ghi không bước nào đọc; đáp án phải giữ nguyên. | A04 |
| Đổi thứ tự | Hoán đổi hai bước liền kề có toán tử khác nhau, trong các chuỗi mà đáp án đổi. | A05 |

### 2.5 Ngưỡng đề xuất (khóa trong prereg)

- Danh tính TRAIN: D 1–3 ≥ .99; từng độ sâu 4–8 ≥ .95.
- Danh tính mới: từng độ sâu 1–8 ≥ .95.
- Parity: từng độ sâu 1–8 ≥ .95.
- Mỗi loại cặp (lật sớm, không liên quan, đổi thứ tự): tỷ lệ đúng cả hai vế ≥ .95.
- K = 6 và 8 ở D = 3 ≥ .95.
- Mọi ngưỡng L1 vẫn phải đạt ở D = 1.

Oracle độc lập được mở rộng để đọc chuỗi nhiều bước từ tên token, như L1 (A08).

## 3. Ứng viên

Mọi ứng viên ≤ 1e5 tham số và học bằng backprop, theo kết quả X4. Không dùng luật cục bộ ghép tay.

| ID | Mô tả | Vai trò |
|---|---|---|
| W | Kiến trúc X4 B_sel: bộ nhớ Hebbian, đọc khi token đến, **cửa sổ cố định do người thiết kế cấp** tại mỗi OUT. Dự đoán ở mọi OUT. | Ứng viên L2-S; đối chứng cấu trúc ở L2-H, vì cửa sổ không thấy được các bước trước. |
| R | Cùng bộ nhớ Hebbian và cách đọc, nhưng **thay cửa sổ bằng một trạng thái hồi quy** (GRU nhỏ) chạy trên từng token với đầu vào [embedding, kết quả đọc]. Mô hình tự học ngữ pháp; không ai cấp cửa sổ hay ranh giới bước. | Ứng viên chính: nguyên lý continuation tường minh của ICC ở dạng tối giản. Bớt một phần do người thiết kế cấp so với W. |
| R-O | Cùng ô hồi quy của R, nhưng mỗi bước nhận sẵn giá trị đúng của bản ghi (không cần binding). | Đối chứng: tách năng lực hợp thành khỏi binding, như nhánh O của X3. |
| C1 | GRU thông thường, không có bộ nhớ Hebbian. | Comparator thông thường, rẻ (A06). |
| C0-fair | Transformer 4 lớp của E2 (warmup, cosine, 20.000 bước). Chỉ chạy L2-H. | Comparator thông thường cho câu hỏi tổng quát hóa theo độ sâu. |

E1/E2 cho thấy C1 và C0-fair trượt NEWID ở L1. Vì vậy với hai comparator này, khả năng tổng quát hóa theo độ sâu được đọc trên danh tính TRAIN, tách khỏi binding.

## 4. Dự đoán có thể bác bỏ

| ID | Dự đoán | Bác bỏ khi |
|---|---|---|
| H-L2a | W đạt mọi ngưỡng L2-S khi chạy free-running. | Có seed dưới ngưỡng. |
| H-L2b | W trượt L2-H: độ chính xác ở mọi độ sâu ≥ 2 dưới .80 (cửa sổ chỉ thấy bước cuối). | Có độ sâu ≥ 2 đạt từ .80. |
| H-L2c | R đạt mọi ngưỡng L2-H, gồm độ sâu 4–8 và parity. | Có seed dưới ngưỡng. |
| H-L2d | R-O đạt các ngưỡng độ sâu và parity của L2-H. | Có seed dưới ngưỡng. |
| H-L2e | C0-fair không đạt .95 ở độ sâu 4–8 của L2-H, kể cả trên danh tính TRAIN. | Đạt ở mọi độ sâu 4–8 trên 3/3 seed. |

**Cách đọc kết quả** (khóa trước):

- **R đạt, C0-fair trượt:** trạng thái hồi quy cộng bộ nhớ binding là ứng viên ICC cho L3. Có lợi thế đo được so với nền thông thường ở trục độ sâu.
- **R trượt, R-O đạt:** ô hồi quy hợp thành được, nhưng chưa ghép được với binding. Đợt sau sửa giao diện giữa bộ nhớ và trạng thái.
- **R-O trượt:** một ô hồi quy học từ độ sâu ≤ 3 không tự lặp được quy tắc ra độ sâu lớn hơn trong ngân sách này. Đợt sau phải thử cơ chế continuation khác, ví dụ trạng thái rời rạc hoặc lặp tường minh.
- **C0-fair đạt:** L2 là conventional equivalence; trọng tâm chuyển sang L3.
- **H-L2a trượt:** lỗi tích lũy qua output của chính mô hình là vấn đề riêng, cần đo trước khi lên L3.

## 5. Exploration (chỉ DEV), đề xuất ≤ 5 CPU-giờ

- **Cấu hình:**
  - W: p8, lr ∈ {1e-3, 3e-3, 1e-2} trên L2-S; một cấu hình trên L2-H.
  - R và C1: trạng thái {32, 64} × lr {1e-3, 3e-3} trên cả hai track.
  - R-O: 2 cấu hình trên L2-H.
  - C0-fair: 1 cấu hình trên L2-H.
  - 2 seed DEV, 10.000 bước (C0-fair 20.000).
- **QA trước khi khóa:**
  - Generator và oracle độc lập khớp nhau.
  - Nhãn cân bằng theo độ sâu; công bố số đo lối tắt.
  - Teacher forcing và free-running cho cùng kết quả khi mô hình đúng hoàn toàn.
  - Mọi ứng viên mới phải học thuộc được một tập cố định nhỏ.
- **Quy tắc chọn:** mỗi ứng viên lấy cấu hình có điểm DEV tổng hợp trung bình 2 seed cao nhất. Không thêm cấu hình sau khi đọc DEV.

## 6. Confirmation, đề xuất ≤ 3 CPU-giờ

- Ứng viên và giả thuyết như §4, mỗi ứng viên một cấu hình theo quy tắc chọn. Seed 113/227/349.
- TEST mới: seed niêm phong mới, commit hash khi khóa hợp đồng; pool danh tính 28–31.
- L2-S trên TEST chỉ chạy free-running.
- 1 lần release, 0 retry. Driver được dry-run với đúng trần trước khi release.

## 7. Ngoài phạm vi

- L3 (KEEP/RESET, độ trễ, hoán vị S3/S5), L4, L5 và scale S1.
- Không sửa claim L1 nào; kết quả L2 là claim mới với phạm vi riêng.
- Không mở F6, không khóa kiến trúc, không làm hạ tầng.

## 8. Owner cần quyết

1. Duyệt benchmark L2 với hai track, bốn bộ đo chống lối tắt và ngưỡng ở §2.5.
2. Duyệt 5 ứng viên và 5 giả thuyết.
3. Ngân sách: exploration ≤ 5 CPU-giờ trên DEV; confirmation ≤ 3 CPU-giờ với một TEST mới.
4. Việc còn treo, độc lập với L2:
   - merge nhánh nghiên cứu F5 vào main (lineage E1–X4);
   - grant KF-RB01;
   - merge nhánh NSI01.

# ICC F5 — E1 Exploration V01: Báo cáo đợt

Ngày 2026-12-19 (ICT). [Prereg V01](ICC_F5_E1_BINDING_SYMBOL_RANDOMIZATION_PREREG_V01_VI.md), mã khóa tại commit `e080c613476c97d959cb39989a2034589da2c786` trước khi chạy.

**Tầng EXPLORATION trên DEV. Đây không phải PASS/FAIL khoa học và không ghi vào lineage.** TEST vẫn niêm phong, chưa release.

## 1. Thực thi và tự QA

- 20/20 run `COMPLETED`: lưới đúng như prereg §5, seed 1001 và 1002.
- Chi phí: 1,232 trên trần 8 CPU-giờ; thời gian tường của cả đợt 18,8 phút (4 run song song, mỗi run 1 luồng). RSS cao nhất 348 MiB.
- Verifier độc lập (`e1/verify.py`) chấm lại raw logits của 20/20 run bằng oracle parse tên token; khớp tuyệt đối với metric mà runner báo cáo. Tự QA trước khi chạy đạt toàn bộ (prereg §7).
- Raw evidence (logits, token, checkpoint) nằm ngoài repo tại `diagnostics/ICC_F5_E1_EXPLORATION_V01/` trên máy Owner. Bản tóm tắt và ledger nằm trong repo: [summary](../e1/results/exploration_v01_summary.json), [ledger](../e1/results/exploration_v01_ledger.json).

## 2. Kết quả DEV ở bước 3000 (trung bình 2 seed)

| Cấu hình | Tham số | ID | NEWID | LONGK K6/K8 | IRR | SER | RELABEL | SEL | SWAP | Tổng hợp |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| C0 abs, lr 1e-3 | 71.938 | .748 | .756 | .688/.665 | .624 | .719 | .740 | .221 | .000 | .000 |
| C0 abs, lr 3e-3 | 71.938 | .745 | .754 | .706/.672 | .640 | .706 | .717 | .178 | .000 | .000 |
| C0 nope, lr 1e-3 | 69.890 | .753 | .761 | .752/.696 | .639 | .730 | .735 | .204 | .000 | .000 |
| C0 nope, lr 3e-3 | 69.890 | .755 | .763 | .738/.687 | .650 | .740 | .733 | .181 | .000 | .000 |
| C1 GRU, lr 1e-3 | 77.442 | .752 | .712 | .756/.708 | .629 | .723 | .736 | .215 | .000 | .000 |
| C1 GRU, lr 3e-3 | 77.442 | .861 | .799 | .786/.706 | .756 | .804 | .750 | .634 | .654 | .634 |
| C2 shared W_q, lr 3e-3 | 2.819 | 1.000 | .904 | 1.000/1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | .904 |
| C2 shared W_q, lr 1e-2 | 2.819 | 1.000 | .905 | 1.000/1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | .905 |
| C2 separate W_q, lr 3e-3 | 3.331 | 1.000 | .921 | 1.000/1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | .921 |
| C2 separate W_q, lr 1e-2 | 3.331 | 1.000 | .922 | 1.000/1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | .922 |

Độ chính xác ID ở bước 0 nằm trong khoảng .42–.58 ở mọi run, tức là chưa có năng lực trước khi học.

Lựa chọn theo quy tắc prereg (cấu hình có điểm tổng hợp trung bình cao nhất cho từng ứng viên): C0 nope lr 1e-3 (.000), C1 lr 3e-3 (.634), C2 separate W_q lr 1e-2 (.922).

## 3. Quan sát (descriptive, không phải claim khoa học)

- **E1-O1 — C0/C1 bị giới hạn bởi ngân sách bước.** Train loss của mọi cấu hình C0 và C1 lr 1e-3 dừng ở plateau ≈0,48 từ khoảng bước 1000 đến 3000. Độ chính xác ≈.75 trên ID và NEWID như nhau, SWAP = 0: model chỉ khai thác được một phần thông tin (ví dụ prior theo toán tử), chưa hình thành binding có thứ tự. Riêng C1 lr 3e-3 bắt đầu thoát plateau ở bước 2500 (loss .42 → .33, ID .77 → .86). Với ngân sách 3000 × 128 episode, đợt này **chưa phân xử được** liệu C0/C1 có thể học binding hay không. Không suy ra "Transformer không học được".
- **E1-O2 — C2 đạt exact trên mọi trục trừ danh tính chưa thấy.** ID, LONGK (K=6, 8 ngoại suy) và cả năm loại cặp tối thiểu đều 1.000, đạt từ bước 500. Loss về ≈0 từ bước 1000.
- **E1-O3 — NEWID của C2 kẹt ở .90–.94 và không cải thiện theo bước** (ví dụ .937 ở bước 500, .935 ở bước 3000). NEWID giảm dần khi K tăng (K3 .91–.96, K5 .88–.91). Giới hạn này không phải do thiếu bước. Giải thích phù hợp nhất (giả thuyết, chưa kiểm chứng): embedding của danh tính held-out vẫn là vector khởi tạo ngẫu nhiên chưa được huấn luyện, trong khi phép khớp `E[i]ᵀW_qᵀW_k E[id]` đã đồng thích nghi với embedding của danh tính đã học. Kết quả này khớp với chẩn đoán D3 của đề xuất: địa chỉ phụ thuộc biểu diễn riêng của từng token chưa tổng quát hóa đầy đủ.
- **E1-O4 — W_q tách riêng cho NEWID cao hơn W_q dùng chung** (.921–.922 so với .904–.905), ngược với kỳ vọng "địa chỉ dùng chung" của KF. Chỉ 2 seed, chênh lệch nhỏ: chỉ là quan sát.
- **E1-O5 — Chi phí.** C2 dùng ít hơn khoảng 25 lần tham số và 10–20 lần thời gian tường so với C0/C1. Nhưng C2 được cấp framing ngữ pháp; so sánh không matched về thông tin (prereg §8).

## 4. Hệ quả cho confirmation

Theo hợp đồng V01 đã khóa (3000 bước), kết quả DEV dự báo cả ba ứng viên đều không đạt: C0/C1 dưới mọi ngưỡng, C2 có NEWID dưới .95. Release TEST lúc này sẽ dùng mất lượt one-shot chỉ để xác nhận một kết quả đã đoán trước, và phần lớn nguyên nhân là ngân sách. Vì vậy **Author không đề nghị release TEST theo V01**. TEST vẫn niêm phong; seed hash không đổi.

## 5. Đề xuất bước kế tiếp: E1 V02 (chờ Owner duyệt)

Mọi thay đổi chỉ dựa trên DEV, có version mới và nêu lý do, và nằm trong phần còn lại của ngân sách đợt đã duyệt (khoảng 6,7 CPU-giờ).

1. **Exploration V02-A — ngân sách bước cho baseline.**
   - C0 abs (lr 1e-3, 3e-3) và C1 (lr 3e-3), 20.000 bước, 2 seed. Ước tính khoảng 3 CPU-giờ.
   - Câu hỏi: baseline thông thường có thoát plateau và đạt binding/NEWID không?
   - Lý do: E1-O1.
2. **Exploration V02-B — biến thể nhận diện danh tính cho C2.** Hai giả thuyết có thể bác bỏ, mỗi biến thể 2 seed, 3000 bước, dưới 0,2 CPU-giờ:
   - (i) đóng băng embedding danh tính ở phân phối khởi tạo, để danh tính đã học và chưa thấy có cùng phân phối;
   - (ii) buộc `W_q = W_k`, để phép khớp đối xứng ưu tiên tự khớp.
   - Dự đoán: NEWID ≥ .99 mà các trục khác không suy giảm.
   - Lý do: E1-O3.
3. **Sau V02:** khóa prereg confirmation V02 (cấu hình, số bước, ngưỡng giữ nguyên như V01) rồi mới xin release TEST.

Không mở F6. Không thêm hạ tầng. Kiến trúc vẫn ở L0.
